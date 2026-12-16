"""Opt-in experimental entries in the main feed; never replace stable entries."""
import json
import hashlib
from pathlib import Path
from sync_catalog import read_url, load_source, version_tuple

URL='https://github.com/nunovelasco-creator/M_STORE/releases/download/experimental-9da94bb0b72c/catalog.json'
SHA='b2b2abbf605e710c876cfe6de77581636e4e763f1d7d757eb21928c505463d5c'
EXPECTED={'dtc_scanner':'2.15.11','car_vitals':'2.28.9','idrive7-renderd':'2.1.19','mgu-inputgate':'1.2.2','mgu-python':'1.0.3','mgu-deploy':'0.8.47'}

def main():
    data=read_url(URL,2*1024*1024)
    if hashlib.sha256(data).hexdigest()!=SHA:
        raise ValueError('Experimental catalog digest mismatch')
    candidate=json.loads(data)
    p=Path('catalog.json')
    catalog=json.loads(p.read_text())
    existing={c['id']:c for c in catalog['components']}
    selected={c['id']:c for c in candidate['components'] if c['id'] in EXPECTED}
    if set(selected)!=set(EXPECTED):
        raise ValueError('Missing experimental components')
    # This app already ships from the experimental channel. Permit an app-only
    # update with exactly its existing dependency and platform contract; do not
    # take runtime packages from its feed or relax the general conflict gate.
    previous = selected['dtc_scanner']
    upgrades = load_source('nunovelasco-creator/M_FaultScanner') or []
    eligible = [c for c in upgrades if c['id'] == 'dtc_scanner'
                and c['kind'] == 'app' and c.get('requires') == previous.get('requires')
                and set(c.get('mguHmi', [])) == set(previous.get('mguHmi', []))
                and version_tuple(c['version']) > version_tuple(previous['version'])]
    expected = dict(EXPECTED)
    if eligible:
        selected['dtc_scanner'] = max(eligible, key=lambda c: version_tuple(c['version']))
        expected['dtc_scanner'] = selected['dtc_scanner']['version']
    # M_HEALT is already in this channel. Import only the reviewed icon-only
    # package, without accepting any provider runtime or platform change.
    previous = selected['car_vitals']
    upgrades = load_source('nunovelasco-creator/M_Healt') or []
    eligible = [c for c in upgrades if c['id'] == 'car_vitals'
                and c['kind'] == 'app' and c['version'] == '2.28.10'
                and c.get('requires') == previous.get('requires')
                and set(c.get('mguHmi', [])) == set(previous.get('mguHmi', []))
                and c.get('artifact', {}).get('sha256') == '2763ac68b8c9137dc1b2bc204aa8af0e1bf7d4010d3c858c3ee340d14934d3c5'
                and c.get('iconSha256') == 'a4f09a23ce594e1210772e4c18007e0320ed4132fdebafd32c3019969c7beccc']
    if eligible:
        selected['car_vitals'] = eligible[0]
        expected['car_vitals'] = eligible[0]['version']
    for cid,c in selected.items():
        if c['version']!=expected[cid]:
            raise ValueError('Unexpected experimental version '+cid)
        if cid not in existing:
            c['description']=c.get('description','')+' | Experimental: parked MGU validation pending.'
            catalog['components'].append(c)
    catalog['offers']=[c for c in catalog.get('offers',[]) if c['id'] not in selected]
    # Check all declared minimum dependencies without replacing stable packages.
    index={c['id']:c for c in catalog['components']}
    def check(cid,trail):
        if cid in trail: raise ValueError('Dependency cycle '+cid)
        for dep,v in index[cid].get('requires',{}).items():
            if dep not in index or version_tuple(index[dep]['version'])<version_tuple(v):
                raise ValueError('Unresolved dependency '+dep)
            check(dep,trail+[cid])
    for cid in index: check(cid,[])
    p.write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+'\n')
    p=Path('status.json'); status=json.loads(p.read_text())
    status['experimental_channel']={'release':URL,'components':expected,'physical_validation':'pending'}
    p.write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__': main()
