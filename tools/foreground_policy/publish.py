#!/usr/bin/env python3
"""Promote only exact host-qualified candidates following explicit owner approval.
This script runs from the live main checkout under the shared m-store-sync lock.
"""
import argparse, copy, hashlib, json, sys, tarfile
from pathlib import Path
from urllib.parse import quote
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from scripts.build_foreground_cpu20 import members,PKG,SPEC,RUNTIME,LIFECYCLE,WIDGET
from pins import REPO,TAG,URL,TARGETS,req,read,write,apply,validate_pins
RUN=50501990407
COMMIT='9dc001dc4cad798d1f846dc0b0b552111c0b217f'
EXACT={
'car_vitals':('2.28.24','bea327fb82039df21e08cfe31de3b78bf9e2b308372627dffd28b424a6e32636'),
'cluster_themes':('0.19.16','d88704f1112f570b5ab705ff0243e392fa133f43ee3e8b56dc893adce253c52c'),
'dtc_scanner':('2.15.21','cc1ed2acb4a75c8900d9f68c6d75b62262ff2a39240b49ccfceb3176904ec87c'),
'dyno':('1.7.7','7405f2a5ca917ec48f98f4800461af989c459b9c787668f53a8161e925850a46'),
'edrive':('2.11.32','718b71f75db7ad2d76dc43853e1578778229c24452f81547f224402c3fd09086'),
'live_adjustments':('0.9.32','ffbedbe195c26633e75915495674e8b4d855886cf542752c84ad7d2e1b7ed211'),
'live_data':('1.2.25','1d557c0bf947ff2eec2e072fd823bce37078a7f6f338937c249d63621b2d5396'),
'service':('1.7.15','84cbd27ea5362368cab9dad2b4ff0fdef1af63c932458dc541e89faaf2b93eca'),
'sys_monitor':('1.0.15','41148768feee44ad365f00061828e0c543d483d6f554977ea77006560a2bba5a'),
'warmup':('1.12.18','7e2aaf42e84d52131778a576c8597d30afa686ef7dc9faadec76b740bc8c759c'),
'zf8hp':('1.5.26','6ba118de4f1c14de267ef64a59800254571e54dee3b8b0a939d8a4ba0d8e3b4e')}
WARN=' | Experimental CPU 20 foreground-only: parked MGU shutdown validation pending.'
def prepare(folder,catalog):
    q=read(folder/'qualification.json');req(q.get('errors')==[],'Qualification failures')
    by={e['id']:e for e in q['apps']};req(set(by)==TARGETS|{'m_oem_visibility_lab'},'Qualification coverage')
    req(set(q['excluded'])=={'ambient_config','m_tube_v2','redline'},'Qualification exclusions')
    bases={c['id']:c for c in catalog['components']}
    records={}
    for cid,(v,digest) in EXACT.items():
        e=by[cid];b=bases[cid];req(b['version']==e['inputVersion'] and b['artifact']['sha256']==e['inputSha256'],
            'Concurrent catalog advance; requalify '+cid)
        name=cid+'@'+v+'.tgz';raw=(folder/name).read_bytes()
        req(e['candidateVersion']==v and e['sha256']==digest==hashlib.sha256(raw).hexdigest() and e['size']==len(raw),'Candidate SHA/size '+cid)
        files=members(raw);pkg=json.loads(files[PKG][1]);spec=json.loads(files[SPEC][1]);cap=pkg['oapAppSettings']['cpuLimit']
        req(pkg['name']==spec['id']==cid and pkg['version']==spec['version']==v,'Candidate manifest '+cid)
        req(0<cap<=20 and cap==e['cpuLimit'] and not pkg.get('mguAppStartType') and not spec.get('startWidget') and not spec.get('autostart'),'Owner policy '+cid)
        req(not any(n==WIDGET or n.startswith(WIDGET+'/') for n in files),'Widget still present '+cid)
        req(b'foregroundLifecycle.change(shown)' in files[RUNTIME][1] and b'registerInactive' in files[LIFECYCLE][1],'Lifecycle patch '+cid)
        c=copy.deepcopy(b);c['version']=v
        if 'highest' in c:c['highest']=v
        c['artifact']={'name':name,'size':len(raw),'sha256':digest,'url':URL+quote(name,safe='')}
        c['description']=c.get('description','')+WARN
        for lang,t in c.get('texts',{}).items():
            if 'description' in t:
                t['description']+=(' | Experimental: validação do encerramento no MGU pendente. Testar com o veículo parado.'
                    if lang in ('pt','pt-PT','pt-BR') else WARN)
        records[cid]={'baseline':b,'entry':c,'cpuLimit':cap,'physicalValidation':'pending'}
    p={'release':TAG,'qualificationRun':RUN,'qualificationCommit':COMMIT,'ownerApproval':'2026-12-19: publish for installation and testing','apps':records}
    validate_pins(p);return p
def patch_sync(source,normalizer):
    # The existing workflows invoke these files for both regular synchronization
    # and launcher-only publication. Do not edit Actions workflow files with GITHUB_TOKEN.
    s=source.read_text()
    if "previous_foreground_status = None" not in s:
        old="""    prev=ROOT/'status.json'
    if prev.exists():
        old=json.loads(prev.read_text())
        check_previous_sources(old, status, conf)
    for name,obj in [('catalog.json',catalog),('status.json',{'sources':status,'component_sources':owners})]:"""
        new="""    prev=ROOT/'status.json'
    previous_foreground_status = None
    if prev.exists():
        old=json.loads(prev.read_text())
        check_previous_sources(old, status, conf)
        previous_foreground_status = old.get('foreground_cpu20')
    new_status={'sources':status,'component_sources':owners}
    if previous_foreground_status is not None:
        new_status['foreground_cpu20']=previous_foreground_status
    for name,obj in [('catalog.json',catalog),('status.json',new_status)]:"""
        req(s.count(old)==1,'Unknown source status anchor')
        source.write_text(s.replace(old,new,1))
    s=normalizer.read_text()
    if "foreground_pins_path = " not in s:
        old="""    st=json.loads(status.read_text())
    # Persistent evidence"""
        new="""    st=json.loads(status.read_text())
    foreground_pins_path = Path('tools/foreground_policy/active-pins.json')
    foreground_pins = None
    if foreground_pins_path.exists():
        import sys
        sys.path.insert(0,str(foreground_pins_path.parent.resolve()))
        from pins import restore as restore_foreground, apply as apply_foreground
        foreground_pins=json.loads(foreground_pins_path.read_text())
        previous=restore_foreground(previous,st,foreground_pins)
    # Persistent evidence"""
        req(s.count(old)==1,'Unknown previous normalizer anchor')
        s=s.replace(old,new,1)
        old="""    write(raw_path,output)
    write(status,st)"""
        new="""    if foreground_pins is not None:
        output,st=apply_foreground(output,st,foreground_pins)
    write(raw_path,output)
    write(status,st)"""
        req(s.count(old)==1,'Unknown output normalizer anchor')
        normalizer.write_text(s.replace(old,new,1))
def main():
    a=argparse.ArgumentParser();a.add_argument('phase',choices=['prepare','apply']);a.add_argument('folder',type=Path);args=a.parse_args()
    if args.phase=='prepare':
        p=prepare(args.folder,read('catalog.json'))
        write(args.folder/'active-pins.json',p)
        print('Exact owner-approved candidates verified: '+', '.join(sorted(p['apps'])))
    else:
        p=read(args.folder/'active-pins.json')
        req(p==prepare(args.folder,read('catalog.json')),'Main catalog changed since preflight')
        dst=Path('tools/foreground_policy');dst.mkdir(parents=True,exist_ok=True)
        (dst/'pins.py').write_bytes((HERE/'pins.py').read_bytes());write(dst/'active-pins.json',p)
        (dst/'README.md').write_bytes((HERE/'README.md').read_bytes())
        cat,st=apply(read('catalog.json'),read('status.json'),p)
        write('catalog.json',cat);write('status.json',st)
        patch_sync(Path('scripts/sync_catalog.py'),Path('branding/launcher-standard/normalize.py'))
        print('Eleven exact experimental catalog entries prepared; every unrelated entry preserved.')
if __name__=='__main__':main()
