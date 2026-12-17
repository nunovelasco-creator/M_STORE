"""Qualify exact published apps against unchanged pinned shared runtime packages."""
import hashlib, io, json, tarfile, tempfile
from pathlib import Path
import qualify_shared_renderer_apps as q
import test_shared_renderer_host as host
from include_experimental import validate_no_downgrade

PINS={
 'zf8hp':('M_Transmition','1.5.23','b35c7af83b2da3fe30b0f41d759794867c8c71940a9f2d7c2bd9ab6a80a9d41a',{'idrive7-renderd':'2.1.18','mgu-inputgate':'1.1.0'}),
 'live_adjustments':('M_Engine','0.9.29','c92447c32cc7b7820a2092555a65acc56975c45c1852d21f8788a11c270032f0',{'idrive7-renderd':'2.1.18','mgu-inputgate':'1.1.0'}),
}
ICONS={'zf8hp':'b2399d50bcc153be7009b6399c9a6a1552ef53dc4eebc21902af60826567192a','live_adjustments':'83cf75605d8f7d13fa63005d363b12805478ff7015e4026afe146d922359cf1f'}
UPSTREAM='9a04014fa14f5d160dc7649cf026c658d76ae140'
TESTS={'zf8hp':['test_zf8hp.js'],'live_adjustments':['test_bm3_protocol.js','test_xdrive_live.js','test_car_gear.js','test_diag_replies.js','test_panic.js']}

def main():
    before=json.loads(Path('catalog.json').read_text())
    staged,evidence=q.stage(before,candidates=PINS)
    validate_no_downgrade(staged['components'],before['components'],set())
    index={c['id']:c for c in staged['components']}
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)/'upstream'
        host.run('git','clone','--quiet','--filter=blob:none','https://github.com/cauliflowermossgrape/idrive7-apps.git',str(base))
        host.run('git','-C',str(base),'checkout','--detach',UPSTREAM)
        for cid in PINS:
            entry=index[cid]
            assert entry['iconSha256']==ICONS[cid]
            raw=q.read_url(entry['artifact']['url'],entry['artifact']['size']+1)
            assert len(raw)==entry['artifact']['size'] and hashlib.sha256(raw).hexdigest()==entry['artifact']['sha256']
            with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
                assert not any('oap-sdk' in member.name for member in archive)
                image=archive.extractfile('package/rhmiData/variantGroups/Common/images/'+cid+'_icon.png').read()
                assert hashlib.sha256(image).hexdigest()==ICONS[cid]
            assert hashlib.sha256(q.read_url(entry['icon'],128*1024)).hexdigest()==ICONS[cid]
            work=Path(tmp)/cid
            host.run('git','-C',str(base),'worktree','add','--detach',str(work),UPSTREAM)
            count=host.overlay(entry,work)
            tests=list(TESTS[cid])
            if cid=='live_adjustments':
                extra=sorted(p.name for p in (work/'kit/tools').glob('test_live_adjustments*.js'))
                assert extra
                tests=extra+tests
            for test in tests:
                host.run('node',str(work/'kit/tools'/test),cwd=work)
            evidence['apps'][cid].update(icon_sha256=ICONS[cid],javascript_files_checked=count,tests=tests,host_result='success',upstream_test_commit=UPSTREAM)
    evidence['physical_MGU_validation']='pending'
    Path('remaining-apps-candidate.json').write_text(json.dumps(staged,indent=2)+'\n')
    Path('remaining-apps-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence,indent=2))
if __name__=='__main__': main()
