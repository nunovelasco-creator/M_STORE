"""Qualify exact published Engine and Transmition packages against the current Store baseline.
Host regression is not native renderer or physical vehicle evidence; no publication here.
"""
import json, tempfile
from pathlib import Path
from sync_catalog import load_source
from qualify_shared_renderer_apps import verify_bytes, identity, RUNTIMES
from include_experimental import validate_dependencies, validate_no_downgrade
from test_shared_renderer_host import overlay, run
UPSTREAM='9a04014fa14f5d160dc7649cf026c658d76ae140'
CANDIDATES={
    'live_adjustments':('M_Engine','0.9.28','7e02c3f5501137bcef0882a9fc1f04d850571fcd629a5b08e990d5a2c832207f'),
    'zf8hp':('M_Transmition','1.5.22','2b8b69c684562a3b0f163caaed76a792d21955aed4bfdb69a779b6ee95870c7d'),
}
REQUIRES={'idrive7-renderd':'2.1.18','mgu-inputgate':'1.1.0'}
def main():
    catalog=json.loads(Path('catalog.json').read_text())
    index={c['id']:c for c in catalog['components']}
    report={'scope':'exact package and shared runtime byte integrity; original host regression on packaged JavaScript','native_runtime_execution':'not tested','physical_MGU_validation':'pending','publishable':False,'runtimes':{},'apps':{}}
    pins=dict(RUNTIMES, **{'mgu-deploy':('0.8.47','94cce696a2a5fc1971d9e420e44bc67cd91e04c36db7adc34391dbf2d53cfd82')})
    for cid,pin in pins.items():
        tool=index[cid]
        if tool['kind']!='tool' or identity(tool)!=pin: raise ValueError('Runtime pin changed: '+cid)
        report['runtimes'][cid]={'version':pin[0],'sha256':pin[1],'bytes_verified':verify_bytes(tool)}
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)/'upstream'
        run('git','clone','--quiet','--filter=blob:none','https://github.com/cauliflowermossgrape/idrive7-apps.git',str(base))
        run('git','-C',str(base),'checkout','--detach',UPSTREAM)
        for cid,(repo,version,digest) in CANDIDATES.items():
            entries=load_source('nunovelasco-creator/'+repo)
            if not entries or len(entries)!=1: raise ValueError('Expected app-only release '+repo)
            entry=entries[0]
            if entry['id']!=cid or entry['kind']!='app' or identity(entry)!=(version,digest) or entry.get('requires')!=REQUIRES or 'ID7' not in entry.get('mguHmi',[]): raise ValueError('Candidate identity or dependency contract changed: '+cid)
            if cid in index: raise ValueError('Candidate unexpectedly already in baseline')
            count=verify_bytes(entry)
            work=Path(tmp)/cid
            run('git','-C',str(base),'worktree','add','--detach',str(work),UPSTREAM)
            files=overlay(entry,work)
            tools=work/'kit'/'tools'
            if cid=='live_adjustments':
                tests=sorted(p.name for p in tools.glob('test_live_adjustments*.js'))+['test_bm3_protocol.js','test_xdrive_live.js','test_car_gear.js','test_diag_replies.js','test_panic.js']
                assert any(t.startswith('test_live_adjustments') for t in tests)
            else: tests=['test_zf8hp.js']
            for test in tests: run('node',str(tools/test),cwd=work)
            report['apps'][cid]={'repo':repo,'version':version,'sha256':digest,'bytes_verified':count,'javascript_files_checked':files,'tests':tests,'result':'success'}
            index[cid]=entry
    validate_dependencies(list(index.values()))
    validate_no_downgrade(list(index.values()),catalog['components'],set())
    Path('next-apps-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
