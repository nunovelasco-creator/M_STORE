#!/usr/bin/env python3
"""Build a standalone ID7 OAP source package for the public/private tile experiment."""
import copy
import gzip
import hashlib
import io
import json
import os
import struct
import subprocess
import tarfile
import tempfile
import uuid
import zlib
from pathlib import Path
from sync_catalog import api, verify_asset, read_url

ROOT=Path(__file__).resolve().parents[1]
REPO='nunovelasco-creator/M_STORE'
CID='m_oem_visibility_lab'
VERSION='0.4.0'
TAG='m-oem-visibility-lab-0.4.0'
NAME=CID+'@'+VERSION+'.tgz'
SRC=ROOT/'tools/oem_visibility_lab'
def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'https://github.com/'+REPO+'/'+CID+'/'+s))
def digest(b):
    return hashlib.sha256(b).hexdigest()
def png(private):
    # Original, simple contrasting icons, with identical dimensions.
    def chunk(t,b):
        return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
    rows=[]
    for y in range(140):
        row=bytearray()
        for x in range(140):
            ring=46**2 <= (x-70)**2+(y-70)**2 <= 55**2
            eye=((x-70)/33)**2+((y-70)/17)**2<=1
            pupil=(x-70)**2+(y-70)**2<=8**2
            slash=private and abs(x-y)<=4 and 25<x<115
            rgb=(245,247,250) if slash or (eye and not pupil) else (219,90,67) if private and ring else (69,163,245) if ring else (16,26,40)
            row.extend(rgb)
        rows.append(b'\x00'+row)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',140,140,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')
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
    pkg={'name':CID,'version':VERSION,'description':'Disposable ID7 public/private tile experiment','private':True,'main':'javascript/runner.js','mguHmi':['ID7'],'mguLocalOnly':True,'engines':{'node':'>=8.7.0'},'oapAppSettings':{'maxDiskUsage':20971520,'cpuLimit':10,'memoryThresholdKB':131072,'priority':'PRIO_LOW','visibility':'FOREGROUND','latencyClass':'FOREGROUND','loggingId':'MOEM','userLoginRequired':False,'backgroundPriority':150,'someipManifest':'manifest.json'},'dependencies':{'oap-sdk':'24.10.2'},'author':'M_STORE','license':'UNLICENSED'}
    proxies={k:'*' for k in ('de.bmw.infotainment.telematic.oapcontroller.OAPController','de.bmw.infotainment.hmi.remote.RemoteHmi','de.bmw.infotainment.hmi.remote.RemoteHmiApplication','de.bmw.infotainment.hmi.entrypoint.EntryPoint','de.bmw.infotainment.hmi.entrypoint.EntryPointManager','de.bmw.infotainment.hmi.resourcemanagement.ResourceManager','de.bmw.infotainment.hmi.resourcemanagement.ResourceBundle','de.bmw.infotainment.hmi.resourcemanagement.StringBundle','de.bmw.infotainment.certification.Certification')}
    proxies['de.bmw.infotainment.telematic.oap.PrivateEntryPoint']={'instances':['${userId}'],'methods':['registerEntryPoint','unregisterEntryPoint','setSelected','setAvailability']}
    manifest={'proxies':proxies,'services':{'de.bmw.infotainment.telematic.oap.AppStatus':{'instances':['${userId}']}}}
    xml='<?xml version="1.0" encoding="UTF-8"?><application><container id="1" type="state" widget="LT_State_Wide"><layoutGroup id="102" name="Titlebar"><component id="10" type="title"><property id="2" value="1"/></component></layoutGroup><layoutGroup id="103" name="List"><component id="20" type="label" widget="LT_Label_4Row_1TextDyn"><property id="2" value="1"/><property id="3" value="0"/></component></layoutGroup></container></application>'
    def comp(t,n,sid):
        return {'type':t,'name':n,'properties':{'Visible':{'value':1,'type':'UInt'},'Focusable':{'value':0,'type':'UInt'}},'rows':[{'Text':{'value':sid,'type':'StringId'}}]}
    ui={'schemaVersion':'1.3.0','containers':{'1':{'type':'state','name':'M_OEM_Lab_State','components':{'10':comp('title','labTitle','SID_TITLE'),'20':comp('label','labInfo','SID_INFO')}}}}
    strings={'SID_TITLE':'M_OEM Visibility Lab','SID_PUBLIC':'M_OEM Public','SID_PRIVATE':'M_OEM Private','SID_INFO':'Disposable test. No BMW applications modified.'}
    source={'schema':1,'id':CID,'version':VERSION,'tree':'package','modules':['src/main.js'],'sdk':['oap-sdk/src/core/OnlineApp.js']}
    p='package/rhmiData/'
    j=lambda x:(json.dumps(x,indent=2)+'\n').encode()
    return {'mgu-app.json':j(source),'src/main.js':(SRC/'main.js').read_bytes(),
      'package/package.json':j(pkg),'package/manifest.json':j(manifest),
      'package/permissions.json':j({'masterAccessTable':[],'masterRegistrationTable':[]}),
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
    assert not any('node_modules' in n for n in data)
    return result
def gh(*args):
    return subprocess.check_output(['gh',*args,'--repo',REPO],text=True).strip()
def main():
    if os.environ.get('GITHUB_REPOSITORY')!=REPO or os.environ.get('GITHUB_REF')!='refs/heads/main':
        raise ValueError('Publication restricted to M_STORE main')
    subprocess.run(['node','--check',str(SRC/'main.js')],check=True)
    subprocess.run(['node',str(SRC/'test.js')],check=True)
    blob=pack(); assert pack()==blob
    sha=digest(blob)
    path=ROOT/'catalog.json';status_path=ROOT/'status.json'
    data=json.loads(path.read_text());status=json.loads(status_path.read_text())
    if any(x['id']==CID for x in data['components']): raise ValueError('Unexpected stable duplicate')
    previous=json.loads(Path(os.environ['M_STORE_PREVIOUS_CATALOG']).read_text())
    old=next((x for x in previous['components'] if x['id']==CID),None)
    if old and (old['version']!=VERSION or old['artifact']['sha256']!=sha): raise ValueError('Immutable release mismatch')
    with tempfile.TemporaryDirectory() as td:
        file=Path(td)/NAME;file.write_bytes(blob)
        if subprocess.run(['gh','release','view',TAG,'--repo',REPO],capture_output=True).returncode:
            gh('release','create',TAG,'--target',os.environ['GITHUB_SHA'],'--title','M_OEM Visibility Lab 0.4.0','--notes','Optional experimental ID7 source package. Public/private tile comparison; no OEM writes. Physical validation pending.','--latest=false')
        release=api(REPO+'/releases/tags/'+TAG)
        if release.get('draft') or release.get('prerelease'): raise ValueError('Release not published')
        a=next((a for a in release['assets'] if a['name']==NAME),None)
        if a is None:
            gh('release','upload',TAG,str(file))
            a=next(a for a in api(REPO+'/releases/tags/'+TAG)['assets'] if a['name']==NAME)
        verify_asset(a,sha,len(blob))
        if read_url(a['browser_download_url'],1024*1024)!=blob: raise ValueError('Published bytes mismatch')
    data['components'].append({'id':CID,'kind':'app','title':'M_OEM Visibility Lab','description':'Experimental ID7 public/private tile test. No OEM writes. Test parked; donor SDK linked on unit.','version':VERSION,'mguHmi':['ID7'],'optional':True,'uninstallable':True,'build':'unit','requires':{'mgu-deploy':'0.8.47'},'artifact':{'name':NAME,'size':len(blob),'sha256':sha,'url':a['browser_download_url']}})
    data['offers']=[x for x in data.get('offers',[]) if x['id']!=CID]
    status['component_sources'][CID]=REPO
    status['oem_visibility_lab']={'version':VERSION,'source_commit':os.environ['GITHUB_SHA'],'sha256':sha,'qualification_run':os.environ['GITHUB_RUN_ID'],'host_tests':'passed','physical_validation':'pending'}
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    status_path.write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n')
    print('Verified lab source package '+sha)
if __name__=='__main__':main()
