"""Qualify exact approved icon releases against unchanged, already pinned runtime archives."""
import hashlib, io, json, tarfile
from pathlib import Path
import qualify_shared_renderer_apps as q
import test_shared_renderer_host as host
from include_experimental import validate_no_downgrade
PINS = {
 'dyno': ('M_Dyno','1.7.4','b413b3f1e5322126d8d8889b6d340e97fa26241a8b42fe39f47c3f627c7a7fa4',{'idrive7-renderd':'2.1.15'}),
 'ambient_config': ('M_Led','2.8.18','27abcbe742f32fd78782f23fe6826b7e25c2ccd5b109a44a14382dd8b53aad85',{'idrive7-renderd':'2.1.18','mgu-inputgate':'1.1.0'}),
 'live_data': ('M_signals','1.2.22','59590167792418a0b2d62a667964e7df111bf006821ae9f52eb53e1d7d147d5a',{'idrive7-renderd':'2.1.18','mgu-inputgate':'1.1.0'}),
}
ICONS = {
 'dyno':'78775ee0071990f622e6305c24ce7b9546e3e240b8121989465549154e420dcb',
 'ambient_config':'6d59cf2b1db94a44ee41edaf0140cc934913218aa839ab53040c1951920b22bf',
 'live_data':'570f953466fbd0005bd366219c2077b8ee98aaca12451d05678da15eb897878d',
}
def main():
    before=json.loads(Path('catalog.json').read_text())
    old={e['id']:e for e in before['components']}
    base=dict(before,components=[e for e in before['components'] if e['id'] not in PINS])
    def exact(repo):
        matches=q.load_source(repo)
        assert matches and len(matches)==1
        return matches
    staged,evidence=q.stage(base,source_loader=exact,candidates=PINS)
    validate_no_downgrade(staged['components'],before['components'],set())
    for entry in staged['components']:
        cid=entry['id']
        if cid not in PINS: continue
        assert entry['requires']==old[cid]['requires']
        assert entry['iconSha256']==ICONS[cid]
        art=entry['artifact']
        raw=q.read_url(art['url'],art['size']+1)
        assert len(raw)==art['size'] and hashlib.sha256(raw).hexdigest()==art['sha256']
        with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
            image=archive.extractfile('package/rhmiData/variantGroups/Common/images/'+cid+'_icon.png').read()
            assert hashlib.sha256(image).hexdigest()==ICONS[cid]
            assert not any('oap-sdk' in member.name for member in archive)
        evidence['apps'][cid]['icon_sha256']=ICONS[cid]
    Path('shared-renderer-candidate.json').write_text(json.dumps(staged,indent=2)+'\n')
    Path('shared-renderer-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
    host.CANDIDATES=PINS
    host.main()
if __name__=='__main__': main()
