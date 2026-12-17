"""Qualify all three icon-only releases against the exact currently distributed packages."""
import hashlib,io,json,tarfile,tempfile
from pathlib import Path
from PIL import Image
from sync_catalog import load_source,read_url
from qualify_shared_renderer_apps import RUNTIMES,identity,verify_bytes
from include_experimental import validate_dependencies,validate_no_downgrade
PINS={
'car_vitals':('M_Healt','2.28.17','872dc89d61d0001604d97fba639666e7d26aab7b999ae0eb1773e157761e2343','2.28.18','e347cedfaaf0b11d02c041da203ccb7b484a3ec4092b4197b9765e02244aeda5','e50ee66a9c06d0d7b6322e35496a03c4a2b2f25e46813b98f048ffaba93e5c23'),
'dtc_scanner':('M_FaultScanner','2.15.16','fd38af789ebb047fa0d2788550ba17236468b3e79ef9b39667c435dd712a97f2','2.15.17','ca69165cf5e04f48c64e51212b671eb2493defae5df1feef0de583f908e63c19','615e20222f3e29964e40443c434147e0aa9af7fa7b0eb6ae2cb07218d691f1c2'),
'dyno':('M_Dyno','1.7.2','840c209ab33178660e3a1d554237933ea817376ff2fb53d89106d03f9b4cc494','1.7.3','eeed4a896e3bf495a78ec5c6abe53ec574612b69f875794eaac678c9f3604f0a','6a7445e930649509143d9f61add51b9e826536a164c57dd48e75f7bf4361c9da')}
def files(entry):
    a=entry['artifact']
    data=read_url(a['url'],a['size']+1)
    assert len(data)==a['size'] and hashlib.sha256(data).hexdigest()==a['sha256']
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
        return {m.name:t.extractfile(m).read() for m in t if m.isfile()}
def main():
    cat=json.loads(Path('catalog.json').read_text())
    idx={c['id']:c for c in cat['components']}
    report={'scope':'exact package comparison and transparent icon geometry; source CI passed; no physical vehicle validation','apps':{},'runtimes':{}}
    for cid,pin in RUNTIMES.items():
        tool=idx[cid];assert tool['kind']=='tool' and identity(tool)==pin
        report['runtimes'][cid]={'version':pin[0],'sha256':pin[1],'bytes_verified':verify_bytes(tool)}
    for cid,(repo,ov,oh,nv,nh,ih) in PINS.items():
        old=idx[cid];assert identity(old)==(ov,oh)
        src=load_source('nunovelasco-creator/'+repo)
        assert len(src)==1
        new=src[0];assert new['id']==cid and new['kind']=='app' and identity(new)==(nv,nh)
        assert old.get('requires')==new.get('requires') and old['mguHmi']==new['mguHmi']
        assert new['iconSha256']==ih
        a,b=files(old),files(new)
        assert set(a)==set(b),cid
        js=[n for n in a if n.endswith('.js')]
        assert js and all(a[n]==b[n] for n in js),(cid,[n for n in js if a[n]!=b[n]])
        icon=f'package/rhmiData/variantGroups/Common/images/{cid}_icon.png'
        assert a[icon]!=b[icon] and hashlib.sha256(b[icon]).hexdigest()==ih
        assert read_url(new['icon'],128*1024)==b[icon]
        changes=[n for n in a if a[n]!=b[n]]
        assert all(n==icon or n.endswith(('.json','.xml','.txt')) for n in changes),changes
        im=Image.open(io.BytesIO(b[icon])).convert('RGBA')
        assert im.size==(140,140)
        alpha=im.getchannel('A'); box=alpha.getbbox()
        assert box and min(box[0],box[1],140-box[2],140-box[3])>=15,(cid,box)
        filled=sum(v>0 for v in alpha.getdata())
        assert filled<140*140*.42,(cid,filled)
        idx[cid]=new
        report['apps'][cid]={'version':nv,'sha256':nh,'icon_sha256':ih,'identical_js_files':len(js),'changed_files':changes,'alpha_bounds':box,'nontransparent_pixels':filled}
    validate_dependencies(list(idx.values()))
    validate_no_downgrade(list(idx.values()),cat['components'],set())
    Path('launcher-icon-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
