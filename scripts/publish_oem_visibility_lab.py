#!/usr/bin/env python3
"""Build a standalone ID7 OAP source package for the public/private tile experiment."""
import copy
import gzip
import hashlib
import io
import json
import os
import subprocess
import tarfile
import tempfile
import uuid
from pathlib import Path
from sync_catalog import api, verify_asset, read_url

ROOT=Path(__file__).resolve().parents[1]
REPO='nunovelasco-creator/M_STORE'
CID='m_oem_visibility_lab'
VERSION='0.4.3'
TAG='m-oem-visibility-lab-'+VERSION
NAME=CID+'@'+VERSION+'.tgz'
SRC=ROOT/'tools/oem_visibility_lab'
def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'https://github.com/'+REPO+'/'+CID+'/'+s))
def digest(b):
    return hashlib.sha256(b).hexdigest()
ICON_SHA='9c86abb1eb528b8a839edf0ab212976ffaffb351886b7cbf562dea88aeafc838'
ICON_NAME='m_oem.png'
def png(private):
    # Both disposable entries use the approved M_OEM launcher artwork.
    # Their distinct UUIDs, names, text IDs, and private flags remain unchanged.
    image=(SRC/'icon.png').read_bytes()
    assert digest(image)==ICON_SHA and image.startswith(b'\x89PNG\r\n\x1a\n')
    assert image[16:24]==b'\x00\x00\x00\x8c\x00\x00\x00\x8c'
    return image
def files():
    ep=[]
    for private in (False,True):
        kind='private' if private else 'public'
        ep.append({'name':CID+'_'+kind,'uuid':uid(kind),'textId':'SID_'+kind.upper(),
          'icon':kind+'.png','insertionStateId':20974,'insertionFocusId':2,
          'insertionMode':'INSERT_BELOW','insertionOrder':0,'insertionPriority':0,
          'previewType':'NONE','bookmarkable':False,'private':private,
          'appearance':'DEFAULT','isGroupHeader':False,'insertionGroup':0})
    # Two distinct identities, with identical placement and lifecycle settings.
    desc={'schemaVersion':'1.3.0','application':{'uuid':uid('app'),'type':'OnlineApp','name':CID,'vendor':'M_STORE','version':VERSION,'defaultLanguage':'en_GB','uiDescriptions':[{'applicationFilePath':'./uiDescriptions/ID7/application.xml','uiDescriptionFilePath':'./uiDescriptions/ID7/uiDescription.json','hmi':['ID7']}],'stringBundleUuid':uid('strings'),'resourceBundleUuid':uid('resources'),'variantGroups':[{'stringsPath':'./variantGroups/Common/texts','resourcesPath':'./variantGroups/Common/images','hmi':['ID7'],'brands':['BMW']}],'entryPoints':ep}}
    pkg={'name':CID,'version':VERSION,'description':'Disposable ID7 public/private tile experiment','private':False,'main':'javascript/runner.js','mguHmi':['ID7'],'mguLocalOnly':True,'engines':{'node':'>=8.7.0'},'oapAppSettings':{'maxDiskUsage':20971520,'cpuLimit':10,'memoryThresholdKB':131072,'priority':'PRIO_LOW','visibility':'FOREGROUND','latencyClass':'FOREGROUND','loggingId':'MOEM','userLoginRequired':False,'backgroundPriority':150,'someipManifest':'manifest.json'},'dependencies':{'oap-sdk':'24.10.2'},'files':['package.json','npm-shrinkwrap.json','permissions.json','manifest.json','rhmiData','javascript'],'author':'M_STORE','license':'UNLICENSED'}
    proxies={k:'*' for k in ('de.bmw.infotainment.telematic.oapcontroller.OAPController','de.bmw.infotainment.hmi.remote.RemoteHmi','de.bmw.infotainment.hmi.remote.RemoteHmiApplication','de.bmw.infotainment.hmi.entrypoint.EntryPoint','de.bmw.infotainment.hmi.entrypoint.EntryPointManager','de.bmw.infotainment.hmi.resourcemanagement.ResourceManager','de.bmw.infotainment.hmi.resourcemanagement.ResourceBundle','de.bmw.infotainment.hmi.resourcemanagement.StringBundle','de.bmw.infotainment.certification.Certification')}
    proxies['de.bmw.infotainment.telematic.oap.PrivateEntryPoint']={'instances':['${userId}'],'methods':['registerEntryPoint','unregisterEntryPoint','setSelected','setAvailability']}
    manifest={'proxies':proxies,'services':{'de.bmw.infotainment.telematic.oap.AppStatus':{'instances':['${userId}']}}}
    xml='<?xml version="1.0" encoding="UTF-8"?><application><container id="1" type="state" widget="LT_State_Wide"><layoutGroup id="102" name="Titlebar"><component id="10" type="title"><property id="2" value="1"/></component></layoutGroup><layoutGroup id="103" name="List"><property id="3" value="1"/><component id="20" type="label" widget="LT_Label_4Row_1TextDyn"><property id="2" value="1"/><property id="3" value="0"/></component></layoutGroup></container></application>'
    def comp(t,n,sid):
        return {'type':t,'name':n,'properties':{'Visible':{'value':1,'type':'UInt'},**({'Focusable':{'value':0,'type':'UInt'}} if t!='title' else {})},'rows':[{'Text':{'value':sid,'type':'StringId'}}]}
    ui={'schemaVersion':'1.3.0','containers':{'1':{'type':'state','name':'M_OEM_Lab_State','components':{'10':comp('title','labTitle','SID_TITLE'),'20':comp('label','labInfo','SID_INFO')}}}}
    strings={'SID_TITLE':'M_OEM Visibility Lab','SID_PUBLIC':'M_OEM Public','SID_PRIVATE':'M_OEM Private','SID_INFO':'Disposable test. No BMW applications modified.'}
    source={'schema':1,'id':CID,'version':VERSION,'tree':'package','modules':['src/main.js'],'sdk':['oap-sdk/src/core/OnlineApp.js'],'fastStart':True}
    p='package/rhmiData/'
    j=lambda x:(json.dumps(x,indent=2)+'\n').encode()
    return {'mgu-app.json':j(source),'src/main.js':(SRC/'main.js').read_bytes(),
      'package/package.json':j(pkg),'package/manifest.json':j(manifest),
      'package/permissions.json':(SRC/'permissions.json').read_bytes(),
      'package/npm-shrinkwrap.json':j({'name':CID,'version':VERSION,'lockfileVersion':1,'requires':True,'dependencies':{}}),
      p+'application.json':j(desc),p+'uiDescriptions/ID7/application.xml':xml.encode(),
      p+'uiDescriptions/ID7/uiDescription.json':j(ui),p+'variantGroups/Common/texts/en_GB.json':j(strings),
      p+'variantGroups/Common/images/public.png':png(False),p+'variantGroups/Common/images/private.png':png(True)}
def pack():
    data=files()
    raw=io.BytesIO()
    with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') as gz:
        with tarfile.open(fileobj=gz,mode='w',format=tarfile.USTAR_FORMAT) as tar:
            for n,b in sorted(data.items()):
                i=tarfile.TarInfo(n);i.size=len(b);i.mode=0o644;i.mtime=0;tar.addfile(i,io.BytesIO(b))
    result=raw.getvalue()
    with tarfile.open(fileobj=io.BytesIO(result),mode='r:gz') as t:
        assert sorted(t.getnames())==sorted(data)
        assert all(t.extractfile(n).read()==b for n,b in data.items())
    ep=json.loads(data['package/rhmiData/application.json'])['application']['entryPoints']
    assert [e['private'] for e in ep]==[False,True] and ep[0]['uuid']!=ep[1]['uuid']
    ignored={'name','uuid','textId','icon','private'}
    assert {k:v for k,v in ep[0].items() if k not in ignored}=={k:v for k,v in ep[1].items() if k not in ignored}
    assert all(digest(data['package/rhmiData/variantGroups/Common/images/'+k+'.png'])==ICON_SHA for k in ('public','private'))
    assert not any('node_modules' in n for n in data)
    return result
def verify_target_build(blob):
    # Execute the real 0.8.47 linker and packer with upstream's synthetic donor.
    # No proprietary SDK is distributed or implied by this host regression.
    upstream=Path(os.environ['M_OEM_DEPLOY_TEST_ROOT']).resolve()
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        source=root/'source';source.mkdir()
        with tarfile.open(fileobj=io.BytesIO(blob),mode='r:gz') as archive:
            for member in archive:
                if not member.isfile() or Path(member.name).is_absolute() or '..' in Path(member.name).parts:
                    raise ValueError('Unsafe source package member')
                p=source/member.name;p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(archive.extractfile(member).read())
        subprocess.run(['node',str(SRC/'test_target_build.js'),str(upstream),str(source),str(root)],check=True)
        with tarfile.open(root/'built.tgz','r:gz') as archive:
            names=set(archive.getnames())
            assert {'package.json','javascript/app.js','javascript/runner.js','javascript/build.json','manifest.json','permissions.json','npm-shrinkwrap.json','rhmiData/application.json'}<=names
            desc=json.load(archive.extractfile('rhmiData/application.json'))
            assert [e['private'] for e in desc['application']['entryPoints']]==[False,True]

def gh(*args):
    return subprocess.check_output(['gh',*args,'--repo',REPO],text=True).strip()
def main():
    if os.environ.get('GITHUB_REPOSITORY')!=REPO or os.environ.get('GITHUB_REF')!='refs/heads/main':
        raise ValueError('Publication restricted to M_STORE main')
    subprocess.run(['node','--check',str(SRC/'main.js')],check=True)
    subprocess.run(['node',str(SRC/'test.js')],check=True)
    blob=pack(); assert pack()==blob
    verify_target_build(blob)
    sha=digest(blob)
    path=ROOT/'catalog.json';status_path=ROOT/'status.json'
    data=json.loads(path.read_text());status=json.loads(status_path.read_text())
    if any(x['id']==CID for x in data['components']): raise ValueError('Unexpected stable duplicate')
    previous=json.loads(Path(os.environ['M_STORE_PREVIOUS_CATALOG']).read_text())
    old=next((x for x in previous['components'] if x['id']==CID),None)
    if old:
        # Permit only known, immutable previously distributed versions.
        if old['version']=='0.4.0':
            assert old['artifact']['sha256']=='28f3c898de80d3eccced2a45106706c7e842f4dd859362c5927ad8625ac94053'
        elif old['version']=='0.4.1':
            assert old['artifact']['sha256']=='3c476e11b87e628874fc876be5a1b20505898aa78b3e1749fcd4bfa3270747c1'
        elif old['version']=='0.4.2':
            assert old['artifact']['sha256']=='e5217dc0754437f5774920fc2b4a1c60fb3528284642017faad6b791449e6c19'
        elif old['version']!=VERSION or old['artifact']['sha256']!=sha:
            raise ValueError('Immutable release mismatch')
        if old['version']==VERSION:
            assert old.get('iconSha256')==ICON_SHA
    with tempfile.TemporaryDirectory() as td:
        file=Path(td)/NAME;file.write_bytes(blob)
        art=Path(td)/ICON_NAME;art.write_bytes(png(False))
        if subprocess.run(['gh','release','view',TAG,'--repo',REPO],capture_output=True).returncode:
            gh('release','create',TAG,'--target',os.environ['GITHUB_SHA'],'--title','M_OEM Visibility Lab '+VERSION,'--notes','Optional experimental ID7 source package. Public/private tile comparison; no OEM writes. Physical validation pending.','--latest=false')
        release=api(REPO+'/releases/tags/'+TAG)
        if release.get('draft') or release.get('prerelease'): raise ValueError('Release not published')
        a=next((a for a in release['assets'] if a['name']==NAME),None)
        if a is None:
            gh('release','upload',TAG,str(file))
            a=next(a for a in api(REPO+'/releases/tags/'+TAG)['assets'] if a['name']==NAME)
        verify_asset(a,sha,len(blob))
        if read_url(a['browser_download_url'],1024*1024)!=blob: raise ValueError('Published bytes mismatch')
        release=api(REPO+'/releases/tags/'+TAG)
        icon=next((x for x in release['assets'] if x['name']==ICON_NAME),None)
        if icon is None:
            gh('release','upload',TAG,str(art))
            icon=next(x for x in api(REPO+'/releases/tags/'+TAG)['assets'] if x['name']==ICON_NAME)
        verify_asset(icon,ICON_SHA,art.stat().st_size)
        assert read_url(icon['browser_download_url'],128*1024)==art.read_bytes()
    data['components'].append({'id':CID,'kind':'app','title':'M_OEM Visibility Lab','description':'Experimental ID7 public/private tile test. No OEM writes. Test parked; donor SDK linked on unit.','version':VERSION,'mguHmi':['ID7'],'optional':True,'uninstallable':True,'build':'unit','requires':{'mgu-deploy':'0.8.47'},'artifact':{'name':NAME,'size':len(blob),'sha256':sha,'url':a['browser_download_url']},'icon':icon['browser_download_url'],'iconSha256':ICON_SHA})
    data['offers']=[x for x in data.get('offers',[]) if x['id']!=CID]
    status['component_sources'][CID]=REPO
    status['oem_visibility_lab']={'version':VERSION,'source_commit':os.environ['GITHUB_SHA'],'sha256':sha,'qualification_run':os.environ['GITHUB_RUN_ID'],'host_tests':'passed','physical_validation':'pending'}
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    status_path.write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n')
    print('Verified lab source package '+sha)
if __name__=='__main__':main()
