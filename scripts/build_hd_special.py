#!/usr/bin/env python3
"""Create icon-only upgrades from two exact, already distributed archives."""
import copy, gzip, hashlib, io, json, re, struct, tarfile
from pathlib import Path, PurePosixPath
from sync_catalog import read_url

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'hd-special-dist'
TAG='hd-launchers-20261217'
PREFIX='https://github.com/nunovelasco-creator/M_STORE/releases/download/'+TAG+'/'
BASE='https://github.com/nunovelasco-creator/M_STORE/releases/download/packages-1ad6bac0c8f3962eecac/'
PINS={
 'm_tube_v2':('2.0.3','2.0.4','f47b2c166b48da37a3d797484b8724fedc76c27329cff09b904fac142bf8d716',1723834,'M_Tube','42f669ff13d24de6ddfa685e431c5442c6c212e98697245d1213d7a816e42142'),
 'redline':('2.1.33','2.1.34','704547586aa501d7f422b630a471e94f5a395714245f4ba7dfaae05dd37467d6',1546624,'M_Redline','cf0941103f1d3c613159c0ec95a961267917e2759e8596eb321b8f5c6e1c095d'),
}
def sha(b): return hashlib.sha256(b).hexdigest()
def members(data):
    result={}
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
        for m in t:
            p=PurePosixPath(m.name)
            assert not p.is_absolute() and '..' not in p.parts and p.parts[0]=='package',m.name
            assert m.name not in result and (m.isfile() or m.isdir()),m.name
            result[m.name]=(copy.copy(m),t.extractfile(m).read() if m.isfile() else None)
    return result
def upgrade(cid,entry):
    old,new,oldhash,size,brand,iconhash=PINS[cid]
    assert entry['version']==old and entry['artifact']['sha256']==oldhash and entry['artifact']['size']==size
    data=read_url(BASE+cid+'%40'+old+'.tgz',size)
    assert len(data)==size and sha(data)==oldhash
    icon=(ROOT/'branding/hd-352'/f'{brand}.png').read_bytes()
    assert sha(icon)==iconhash and len(icon)<=128*1024
    assert icon[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',icon[16:24])==(352,352) and icon[25]==6
    before=members(data)
    expected=copy.deepcopy(before)
    changed=set()
    for name,(m,raw) in expected.items():
        if raw is None: continue
        if name in ('package/package.json','package/javascript/kit/app-spec.json'):
            spec=json.loads(raw)
            assert spec.get('name',spec.get('id'))==cid and spec.get('version')==old,name
            # Replace only the version value; preserve all other manifest bytes.
            pattern=rb'("version"\s*:\s*")'+re.escape(old.encode())+rb'(")'
            output,n=re.subn(pattern,lambda z:z.group(1)+new.encode()+z.group(2),raw,count=1)
            assert n==1 and json.loads(output)==dict(spec,version=new)
        elif name.startswith('package/rhmiData/') and name.rsplit('/',1)[-1] in (cid+'_icon.png',cid+'_widget_icon.png'):
            assert raw[:8]==b'\x89PNG\r\n\x1a\n',name
            output=icon
        else: continue
        expected[name]=(m,output);changed.add(name)
    assert {'package/package.json','package/javascript/kit/app-spec.json','package/rhmiData/variantGroups/Common/images/'+cid+'_icon.png'}<=changed,changed
    path=OUT/f'{cid}@{new}.tgz'
    with path.open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as g:
            with tarfile.open(fileobj=g,mode='w',format=tarfile.PAX_FORMAT) as t:
                for name,(m,raw) in expected.items():
                    if raw is not None:
                        m.size=len(raw);t.addfile(m,io.BytesIO(raw))
                    else:t.addfile(m)
    after=members(path.read_bytes())
    assert set(before)==set(after)
    for name,(m,raw) in after.items():
        assert raw==expected[name][1],name
        assert (m.mode,m.type,m.uid,m.gid)==(before[name][0].mode,before[name][0].type,before[name][0].uid,before[name][0].gid),name
        if name not in changed: assert raw==before[name][1],name
    assert not any('/node_modules/oap-sdk/' in x for x in after)
    iconpath=OUT/(cid+'.png');iconpath.write_bytes(icon)
    result=copy.deepcopy(entry);result.update(version=new,artifact={'name':path.name,'size':path.stat().st_size,'sha256':sha(path.read_bytes()),'url':PREFIX+cid+'%40'+new+'.tgz'},icon=PREFIX+iconpath.name,iconSha256=iconhash)
    print(cid, 'verified exact unchanged archive payload outside',sorted(changed))
    return result
def main():
    OUT.mkdir(exist_ok=True)
    old=json.loads((ROOT/'catalog.json').read_text())
    idx={e['id']:e for e in old['components']}
    results=[upgrade(cid,idx[cid]) for cid in PINS]
    (OUT/'catalog.json').write_text(json.dumps({'schema':2,'components':results},indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
