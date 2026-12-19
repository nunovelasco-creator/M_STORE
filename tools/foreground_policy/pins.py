#!/usr/bin/env python3
"""Keep the owner's exact foreground-only candidates in the served catalogue.
Ordinary source synchronization continues independently. Do not silently replace a
policy candidate with an upstream binary that has not passed this policy.
"""
import argparse, copy, json, re, subprocess
from pathlib import Path
from urllib.parse import quote

REPO='nunovelasco-creator/M_STORE'
TAG='foreground-cpu20-20261219'
TARGETS={'car_vitals','cluster_themes','dtc_scanner','dyno','edrive','live_adjustments',
         'live_data','service','sys_monitor','warmup','zf8hp'}
PROTECTED={'redline','ambient_config','m_tube_v2','m_tube','m_tube_g','m_tube_pcm','m_tube_v2_g'}
URL=f'https://github.com/{REPO}/releases/download/{TAG}/'
PINFILE=Path('tools/foreground_policy/active-pins.json')
STATUS=Path('status.json')
def read(p): return json.loads(Path(p).read_text())
def write(p,v): Path(p).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def req(ok,msg):
    if not ok: raise ValueError(msg)
def version(v):
    req(re.fullmatch(r'\d+\.\d+\.\d+',v) is not None,'Unsupported version '+v)
    return tuple(map(int,v.split('.')))
def index(c):
    result={x['id']:x for x in c['components']}
    req(len(result)==len(c['components']),'Duplicate catalog component')
    return result
def validate_pins(pins):
    req(pins['release']==TAG and pins['qualificationRun']==50501990407,'Wrong qualification')
    records=pins['apps']; req(set(records)==TARGETS and not set(records)&PROTECTED,'Wrong policy scope')
    for cid,r in records.items():
        b,c=r['baseline'],r['entry'];a=c['artifact']
        req(b['id']==c['id']==cid and b['kind']==c['kind']=='app','Identity '+cid)
        req(version(c['version'])>version(b['version']),'Version '+cid)
        req(c.get('requires')==b.get('requires') and c.get('mguHmi')==b.get('mguHmi'),'Contract '+cid)
        req(c.get('icon')==b.get('icon') and c.get('iconSha256')==b.get('iconSha256'),'Icon '+cid)
        req(a['name']==cid+'@'+c['version']+'.tgz' and a['url']==URL+quote(a['name'],safe=''),'Asset URL '+cid)
        req(re.fullmatch(r'[0-9a-f]{64}',a['sha256']) and type(a['size']) is int and a['size']>0,'Integrity '+cid)
        req(0<r['cpuLimit']<=20 and r['physicalValidation']=='pending','Qualification '+cid)
    return records
def verify_release(records):
    release=json.loads(subprocess.check_output(['gh','api',f'repos/{REPO}/releases/tags/{TAG}'],text=True))
    req(not release['draft'] and release['prerelease'] and release['tag_name']==TAG,'Release not an experimental public asset')
    assets={a['name']:a for a in release['assets'] if a['state']=='uploaded'}
    for cid,r in records.items():
        a=r['entry']['artifact'];found=assets.get(a['name'],{})
        req(found.get('digest')=='sha256:'+a['sha256'] and found.get('size')==a['size'],'Published asset mismatch '+cid)
def restore(catalog,status,pins):
    records=validate_pins(pins); underlying=status.get('foreground_cpu20',{}).get('underlyingCatalog',{})
    out=copy.deepcopy(catalog)
    for i,c in enumerate(out['components']):
        if c['id'] not in records: continue
        r=records[c['id']]
        if c['version']==r['entry']['version'] and c['artifact']['sha256']==r['entry']['artifact']['sha256']:
            base=underlying.get(c['id'],r['baseline'])
            req(base['id']==c['id'] and base['kind']=='app','Invalid underlying entry')
            out['components'][i]=copy.deepcopy(base)
    return out
def apply(catalog,status,pins,verify=True):
    records=validate_pins(pins)
    if verify: verify_release(records)
    out=copy.deepcopy(catalog);st=copy.deepcopy(status);idx=index(out)
    req(TARGETS<=idx.keys(),'Target app missing in synchronized source catalog')
    underlying={}
    prior_underlying=st.get('foreground_cpu20',{}).get('underlyingCatalog',{})
    for i,c in enumerate(out['components']):
        cid=c['id']
        if cid not in records:continue
        pin=records[cid]['entry']
        underlying[cid]=copy.deepcopy(prior_underlying.get(cid,records[cid]['baseline']) if
            c['version']==pin['version'] and c['artifact']['sha256']==pin['artifact']['sha256'] else c)
        out['components'][i]=copy.deepcopy(pin)
    after=index(out)
    for cid in TARGETS:
        for dep,v in after[cid].get('requires',{}).items():
            req(dep in after and version(after[dep]['version'])>=version(v),'Unresolved dependency '+dep+' for '+cid)
    # No mutation of unrelated components, their order, dependencies or protected packages.
    req(all(idx[cid]==after[cid] for cid in idx.keys()-TARGETS),'Unrelated catalog entry changed')
    st['foreground_cpu20']={'status':'published_experimental','qualification_run':pins['qualificationRun'],
        'qualification_commit':pins['qualificationCommit'],'release':TAG,'physical_validation':'pending',
        'components':{cid:{'version':r['entry']['version'],'sha256':r['entry']['artifact']['sha256'],
          'cpuLimit':r['cpuLimit'],'autostart':False,'shutdown':'MainApp inactive request; physical validation pending'}
          for cid,r in records.items()},
        'underlyingCatalog':underlying}
    channel=st.setdefault('experimental_channel',{});channel.setdefault('components',{}).update(
        {cid:r['entry']['version'] for cid,r in records.items()});channel['physical_validation']='pending'
    resolved=st.setdefault('resolved_dependencies',{})
    for cid in TARGETS:
        resolved[cid]={dep:{'minimum':v,'selected':after[dep]['version']} for dep,v in after[cid].get('requires',{}).items()}
    return out,st
def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['restore','apply']);p.add_argument('catalog',type=Path,nargs='?',default=Path('catalog.json'));a=p.parse_args()
    if not PINFILE.exists():return
    pins=read(PINFILE);cat=read(a.catalog);st=read(STATUS)
    if a.action=='restore':write(a.catalog,restore(cat,st,pins))
    else:
        cat,st=apply(cat,st,pins);write(a.catalog,cat);write(STATUS,st)
if __name__=='__main__':main()
