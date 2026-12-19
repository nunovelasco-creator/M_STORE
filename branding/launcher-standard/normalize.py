#!/usr/bin/env python3
"""Normalize installed launcher artwork to the native ID7 140 px contract.

Only already qualified, published app archives are inputs. Validate every
archive member and publish fresh versioned packages; never change dependencies
or executable payloads. Keep independent upstream version selection separate.
"""
import copy
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import urllib.parse
from pathlib import Path, PurePosixPath
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from sync_catalog import read_url, api, resolve_asset, verify_asset, verify_retained_entry, version_tuple

REPO = 'nunovelasco-creator/M_STORE'
BASE = 'https://github.com/' + REPO + '/releases/download/'
SIZE, ART = 140, 124
ICONS = {
    'cluster_themes': 'M_Cluster', 'edrive': 'M_eDrive',
    'm_tube_v2': 'M_Tube', 'redline': 'M_Redline',
    'service': 'M_Service', 'warmup': 'M_WarmUp',
    'car_vitals': 'M_Healt', 'dtc_scanner': 'M_Scanner',
    'dyno': 'M_Dyno', 'ambient_config': 'M_LED',
    'live_data': 'M_signals', 'zf8hp': 'M_Transmition',
    'live_adjustments': 'M_Engine', 'sys_monitor': 'M_System',
    'id7_cockpit_plus': 'M_Cockpit-Plus',
}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def normalize(data):
    with Image.open(io.BytesIO(data)) as original:
        im = original.convert('RGBA')
    assert im.size == (352, 352)
    assert im.getchannel('A').getextrema() == (0, 255)
    bounds = im.getchannel('A').getbbox()
    assert bounds and all(0 <= p <= 352 for p in bounds)
    im = im.crop(bounds)
    im.thumbnail((ART, ART), Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (SIZE, SIZE))
    canvas.paste(im, ((SIZE-im.width)//2, (SIZE-im.height)//2))
    bounds = canvas.getchannel('A').getbbox()
    assert bounds and max(bounds[2]-bounds[0], bounds[3]-bounds[1]) <= ART
    assert min(bounds[0], bounds[1], SIZE-bounds[2], SIZE-bounds[3]) >= 8
    out = io.BytesIO()
    canvas.save(out, format='PNG', optimize=True)
    return out.getvalue()

def members(data):
    out = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        for m in archive:
            p = PurePosixPath(m.name)
            assert not p.is_absolute() and '..' not in p.parts
            assert p.parts and p.parts[0] == 'package', m.name
            assert m.name not in out and (m.isfile() or m.isdir()), m.name
            out[m.name] = (copy.copy(m), archive.extractfile(m).read() if m.isfile() else None)
    return out

def version_bytes(raw, name, cid, old, new):
    spec = json.loads(raw)
    obj = spec.get('application', spec) if name.endswith('/application.json') else spec
    assert obj.get('name',obj.get('id')) == cid, (name, obj.get('name'), obj.get('id'))
    actual = obj['version']
    # Previous HD Alpha and Redline packages bumped package/spec but not RHMI.
    assert version_tuple(actual) <= version_tuple(old), (name, actual, old)
    assert version_tuple(actual)[:2] == version_tuple(old)[:2], (name, actual, old)
    pattern=rb'("version"\s*:\s*")'+re.escape(actual.encode())+rb'(")'
    expected,n=re.subn(pattern,lambda z:z.group(1)+new.encode()+z.group(2),raw,count=1)
    assert n==1, name
    obj['version']=new
    assert json.loads(expected)==spec, name
    return expected

def repack(data, cid, old, new, icon):
    before=members(data)
    expected=copy.deepcopy(before)
    rhmi='package/rhmiData/application.json'
    mandatory={'package/package.json','package/javascript/kit/app-spec.json',rhmi}
    assert mandatory <= set(before), (cid, sorted(mandatory-set(before)))
    spec=json.loads(before[rhmi][1])['application']
    names={x['icon'] for x in spec['entryPoints']}
    assert names == {cid+'_icon.png'}, (cid,names)
    launcher='package/rhmiData/variantGroups/Common/images/'+cid+'_icon.png'
    assert launcher in before, (cid,launcher)
    assert not any('/node_modules/oap-sdk/' in x for x in before)
    changed=set()
    for name,(m,raw) in expected.items():
        if raw is None: continue
        if name in mandatory:
            output=version_bytes(raw,name,cid,old,new)
        elif name == launcher or (name.startswith('package/rhmiDataStartWidget/') and name.endswith('/'+cid+'_widget_icon.png')):
            assert raw[:8]==b'\x89PNG\r\n\x1a\n',name
            output=icon
        else: continue
        expected[name]=(m,output)
        if output!=raw: changed.add(name)
    assert mandatory <= changed, (cid,changed)
    dest=io.BytesIO()
    with gzip.GzipFile(filename='',fileobj=dest,mode='wb',mtime=0) as g:
        with tarfile.open(fileobj=g,mode='w',format=tarfile.PAX_FORMAT) as t:
            for name,(m,raw) in expected.items():
                m=copy.copy(m)
                if raw is not None:
                    m.size=len(raw);m.pax_headers=copy.copy(m.pax_headers)
                    m.pax_headers.pop('size',None)
                    t.addfile(m,io.BytesIO(raw))
                else: t.addfile(m)
    result=dest.getvalue()
    after=members(result)
    assert set(before)==set(after)
    assert {k for k in before if before[k][1]!=after[k][1]}==changed
    for name,(m,raw) in after.items():
        assert raw==expected[name][1],name
        old_m=before[name][0]
        assert (m.mode,m.type,m.uid,m.gid,m.mtime)==(old_m.mode,old_m.type,old_m.uid,old_m.gid,old_m.mtime),name
    return result, sorted(changed)

def gh(*args):
    return subprocess.check_output(['gh',*args],text=True).strip()

def download_verified(entry):
    art=entry['artifact']
    path=urllib.parse.urlparse(art['url']).path.split('/')
    repo='/'.join(path[1:3])
    assert repo.startswith('nunovelasco-creator/')
    indexed={}
    asset=resolve_asset(repo,art['url'],art['name'],indexed)
    verify_asset(asset,art['sha256'],art['size'])
    assert art['size']<=50*1024*1024
    data=read_url(asset['browser_download_url'],art['size'])
    assert len(data)==art['size'] and sha(data)==art['sha256']
    return data

def verify_published(entry):
    # The exact retained diagnostic is an approved pre-release, never a generic feed.
    if entry.get('id')=='redline' and '/releases/download/m-rline-diag-2.1.38/' in entry['artifact']['url']:
        verify_retained_entry(entry)
        return
    for name,url,digest,size in (
        (entry['artifact']['name'],entry['artifact']['url'],entry['artifact']['sha256'],entry['artifact']['size']),
        (urllib.parse.unquote(Path(urllib.parse.urlparse(entry['icon']).path).name),entry['icon'],entry['iconSha256'],None),
    ):
        a=resolve_asset(REPO,url,name,{})
        verify_asset(a,digest,size)

def upgrade_version(*versions):
    a,b,c=max(map(version_tuple,versions))
    return f'{a}.{b}.{c+1}'

def apply(raw, previous, prior_evidence, out):
    catalog=copy.deepcopy(raw)
    previous_idx={e['id']:e for e in previous['components']}
    evidence={}
    out.mkdir(parents=True,exist_ok=True)
    pending=[]
    frozen=json.loads((ROOT/'sources.json').read_text()).get('ownerFinalReleases',{})
    for e in catalog['components']:
        cid=e['id']
        if cid in frozen:
            pin=frozen[cid]
            prior=previous_idx.get(cid,e)
            if any((v['version'],v['artifact']['sha256'],v.get('iconSha256')) != (pin['version'],pin['sha256'],pin['iconSha256']) for v in (e,prior)):
                raise ValueError('Owner-frozen app identity changed: '+cid)
            verify_published(e)
            if cid in prior_evidence:
                evidence[cid]=prior_evidence[cid]
            continue
        if cid not in ICONS or e['kind']!='app': continue
        old=e['version']
        assert not e.get('build') or e['build'] != 'unit',cid
        icon=normalize((ROOT/'branding/hd-352'/f'{ICONS[cid]}.png').read_bytes())
        ih=sha(icon)
        prior=previous_idx.get(cid,e)
        checked=prior_evidence.get(cid,{})
        if (checked.get('inputSha256')==e['artifact']['sha256']
                and checked.get('iconSha256')==ih
                and checked.get('outputSha256')==prior['artifact']['sha256']
                and checked.get('inputVersion')==old):
            verify_published(prior)
            e.update(version=prior['version'],artifact=prior['artifact'],icon=prior['icon'],iconSha256=ih)
            if 'highest' in e: e['highest']=prior['version']
            evidence[cid]=checked
            continue
        new=upgrade_version(old,prior['version'],e.get('highest',old))
        original=download_verified(e)
        result,changed=repack(original,cid,old,new,icon)
        filename=f'{cid}@{new}.tgz'
        png=f'{cid}.png'
        tag=f'launcher-{cid}-{new}-{sha(result)[:12]}'
        folder=out/tag
        folder.mkdir(exist_ok=True)
        (folder/filename).write_bytes(result)
        (folder/png).write_bytes(icon)
        proof={'inputVersion':old,'inputSha256':sha(original),'outputVersion':new,'outputSha256':sha(result),
               'iconSha256':ih,'modifiedArchiveMembers':changed,'physicalValidation':'pending'}
        (folder/'qualification.json').write_text(json.dumps(proof,indent=2)+'\n')
        e.update(version=new,artifact={'name':filename,'size':len(result),'sha256':sha(result),'url':BASE+tag+'/'+urllib.parse.quote(filename,safe='')},
                 icon=BASE+tag+'/'+png,iconSha256=ih)
        if 'highest' in e: e['highest']=new
        evidence[cid]=proof
        pending.append((tag,folder,e))
        print(cid, old,'->',new,changed,flush=True)
    # Complete qualification of every app before uploading any release.
    for tag,folder,entry in pending:
        exists=subprocess.run(['gh','release','view',tag,'--repo',REPO],capture_output=True).returncode==0
        if not exists:
            gh('release','create',tag,*map(str,sorted(folder.iterdir())),'--repo',REPO,'--target','main','--latest=false',
               '--title',entry['title']+' '+entry['version']+' — ID7 launcher size',
               '--notes','140 px launcher; exact original runtime payload and dependency contract preserved. Physical MGU validation pending.')
        verify_published(entry)
    assert {e['id'] for e in catalog['components']}=={e['id'] for e in raw['components']}
    for before,after in zip(raw['components'],catalog['components']):
        if before['id'] not in evidence: assert before==after
        else:
            assert {k:v for k,v in before.items() if k not in ('version','highest','artifact','icon','iconSha256')}=={k:v for k,v in after.items() if k not in ('version','highest','artifact','icon','iconSha256')}
            assert version_tuple(after['version'])>=version_tuple(previous_idx.get(before['id'],before)['version'])
    return catalog,evidence

def main():
    raw_path=Path('catalog.json')
    prior_path=Path(os.environ['M_STORE_DISPLAY_PREVIOUS'])
    raw=json.loads(raw_path.read_text())
    previous=json.loads(prior_path.read_text())
    status=Path('status.json')
    st=json.loads(status.read_text())
    foreground_pins_path = Path('tools/foreground_policy/active-pins.json')
    foreground_pins = None
    if foreground_pins_path.exists():
        import sys
        sys.path.insert(0,str(foreground_pins_path.parent.resolve()))
        from pins import restore as restore_foreground, apply as apply_foreground
        foreground_pins=json.loads(foreground_pins_path.read_text())
        previous=restore_foreground(previous,st,foreground_pins)
    # Persistent evidence is kept separately from source qualification pins.
    ep=Path('branding/launcher-standard/evidence.json')
    prior_evidence=json.loads(ep.read_text()) if ep.exists() else {}
    output,proof=apply(raw,previous,prior_evidence,Path(os.environ.get('RUNNER_TEMP','/tmp'))/'launcher-qualified')
    def write(path,obj):
        path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
    write(Path('branding/launcher-standard/baseline.json'),raw)
    write(ep,proof)
    st['launcher_normalization']={'nativeCanvas':[SIZE,SIZE],'maxArtwork':[ART,ART],'components':proof}
    if foreground_pins is not None:
        output,st=apply_foreground(output,st,foreground_pins)
    write(raw_path,output)
    write(status,st)

if __name__=='__main__': main()
