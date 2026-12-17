"""Integrate approved app-only updates against a pinned experimental runtime set."""
import copy
import hashlib
import json
import os
from pathlib import Path
from sync_catalog import read_url, load_source, version_tuple, verify_retained_entry

URL='https://github.com/nunovelasco-creator/M_STORE/releases/download/experimental-9da94bb0b72c/catalog.json'
SHA='b2b2abbf605e710c876cfe6de77581636e4e763f1d7d757eb21928c505463d5c'
EXPECTED={'dtc_scanner':'2.15.11','car_vitals':'2.28.9','idrive7-renderd':'2.1.19','mgu-inputgate':'1.2.2','mgu-python':'1.0.3','mgu-deploy':'0.8.47'}

def compatible_app(c, base):
    return (c['id']==base['id'] and c['kind']=='app'
            and c.get('requires')==base.get('requires')
            and set(c.get('mguHmi',[]))==set(base.get('mguHmi',[])))

def select_app(base, upgrades, previous=None, verify=verify_retained_entry):
    # Different minimum versions are not runtime provider conflicts. Only accept
    # app-only updates retaining the exact previously reviewed dependency contract.
    best=copy.deepcopy(base)
    if previous is not None:
        if not compatible_app(previous,base):
            raise ValueError('Previously distributed app contract changed: '+base['id'])
        if version_tuple(previous['version'])>=version_tuple(best['version']):
            best=verify(previous)
    for c in upgrades:
        if not compatible_app(c,base):
            continue
        if version_tuple(c['version'])==version_tuple(best['version']):
            if c['artifact']['sha256']!=best['artifact']['sha256']:
                raise ValueError('Different binary for existing app version: '+c['id'])
        elif version_tuple(c['version'])>version_tuple(best['version']):
            best=copy.deepcopy(c)
    return best

def validate_dependencies(components):
    index={c['id']:c for c in components}
    if len(index)!=len(components):
        raise ValueError('Duplicate component ID')
    def check(cid,trail):
        if cid in trail: raise ValueError('Dependency cycle '+cid)
        for dep,v in index[cid].get('requires',{}).items():
            if dep not in index or version_tuple(index[dep]['version'])<version_tuple(v):
                raise ValueError('Unresolved dependency '+dep+' for '+cid)
            check(dep,trail+[cid])
    for cid in index: check(cid,[])

def validate_no_downgrade(components, previous, withdrawn):
    index={c['id']:c for c in components}
    for old in previous:
        cid=old['id']
        if cid in withdrawn:
            if cid in index: raise ValueError('Withdrawn app still distributed: '+cid)
            continue
        if cid not in index or version_tuple(index[cid]['version'])<version_tuple(old['version']):
            raise ValueError('Refusing to remove or downgrade '+cid)
        if index[cid]['version']==old['version'] and index[cid]['artifact']['sha256']!=old['artifact']['sha256']:
            raise ValueError('Different binary for existing component version: '+cid)

def include_pinned_test_apps(catalog, status, previous, conf, loader=load_source, verify=None):
    """Owner-approved experimental distribution, never a native-runtime pass."""
    from qualify_shared_renderer_apps import CANDIDATES, identity, stage, verify_bytes
    pins=conf.get('experimentalPinnedAppSources', {})
    if not pins:
        return catalog
    expected={cid:'nunovelasco-creator/'+record[0] for cid,record in CANDIDATES.items()}
    approval=conf.get('experimentalPinnedAppApproval', {})
    if pins!=expected or approval.get('qualificationRun')!=50040659406 or approval.get('qualificationCommit')!='95378d888b93b63bfbf3fbb03ada357ce546a314':
        raise ValueError('Experimental approval does not match exact tested packages')
    # Only an exact, separately qualified app-only upgrade can replace an approved pin.
    # This record is tied to the successful byte/host test of the published 1.7.2
    # package; all 38 executable JS files were identical to the existing 1.7.1.
    approved_upgrade = {'dyno': {'version':'1.7.2',
        'sha256':'840c209ab33178660e3a1d554237933ea817376ff2fb53d89106d03f9b4cc494',
        'qualificationRun':50068022257,
        'qualificationCommit':'9d254a3fb51d5c3db36b5da8439801d75be7e2a0'}}
    upgrades=conf.get('experimentalPinnedAppUpgrades', {})
    approved_foreground_upgrade = {'dyno': {'version':'1.7.3',
        'sha256':'eeed4a896e3bf495a78ec5c6abe53ec574612b69f875794eaac678c9f3604f0a',
        'qualificationRun':50071426312,
        'qualificationCommit':'c0284cb4a9c8f26a053094ce0e9287a0700f994b'}}
    # Exact approved icon packages, host regressions and archive validation: run 50078947779.
    approved_premium_icons = {
        "dyno": {
            "version": "1.7.4",
            "sha256": "b413b3f1e5322126d8d8889b6d340e97fa26241a8b42fe39f47c3f627c7a7fa4",
            "qualificationRun": 50078947779,
            "qualificationCommit": "34fb06a25a3283d3125ff63cfbcd557f401e5be8"
        },
        "ambient_config": {
            "version": "2.8.18",
            "sha256": "27abcbe742f32fd78782f23fe6826b7e25c2ccd5b109a44a14382dd8b53aad85",
            "qualificationRun": 50078947779,
            "qualificationCommit": "34fb06a25a3283d3125ff63cfbcd557f401e5be8"
        },
        "live_data": {
            "version": "1.2.22",
            "sha256": "59590167792418a0b2d62a667964e7df111bf006821ae9f52eb53e1d7d147d5a",
            "qualificationRun": 50078947779,
            "qualificationCommit": "34fb06a25a3283d3125ff63cfbcd557f401e5be8"
        }
    }
    # Exact HD upgrades: successful source qualification and immutable package digests.
    approved_hd_icons = {
        "dyno": {
            "version": "1.7.5",
            "sha256": "4c2a7826e8d862983446fe5640434a6f008743d55baf73a689020d2494a40184",
            "iconSha256": "21275bf1f34472038d741ff97e88865c2b124ed4e1dcf7eaa0879d47b9763401",
            "qualificationRun": 50178094122,
            "qualificationCommit": "f4e68a0bbd4eb679c9b2d491bc9502ec85042bf2"
        },
        "ambient_config": {
            "version": "2.8.19",
            "sha256": "1b7301474fe8fdb786b11271b3b22e8c979d180d77de29d9c8150cf613b75cd5",
            "iconSha256": "33cb24b50e09a69393c58f7c9433af982dc33765d8e621962088678a35cf9b62",
            "qualificationRun": 50178178700,
            "qualificationCommit": "7340c759bfa8554d55a9fea9d5d5b8f37c3a9346"
        },
        "live_data": {
            "version": "1.2.23",
            "sha256": "29c1137211851646739f7e4b58d8b9078a4cd5297788c5e6261a11642164d5d8",
            "iconSha256": "a3e1a93a161053b905cea1ba980a6ae5eca87168c118e7052f52bf79a6d72177",
            "qualificationRun": 50178260959,
            "qualificationCommit": "b078abe61dff4459ccca7a72bc11a4b130954c01"
        }
    }
    if upgrades not in ({}, approved_upgrade, approved_foreground_upgrade, approved_premium_icons, approved_hd_icons):
        raise ValueError('Experimental upgrade approval does not match exact tested package')
    candidates=dict(CANDIDATES)
    for cid,upgrade in upgrades.items():
        repo,_,_,requirements=candidates[cid]
        candidates[cid]=(repo,upgrade['version'],upgrade['sha256'],requirements)
    if set(pins)&set(conf.get('withdrawnIds', [])):
        raise ValueError('Cannot publish withdrawn experimental app')
    by_repo={repo:cid for cid,repo in pins.items()}
    def exact_source(repo):
        cid=by_repo[repo]
        if cid in previous:
            # Only replace an existing pin when an exact new qualification has been approved.
            if cid not in upgrades or identity(previous[cid])==candidates[cid][1:3]:
                return [previous[cid]]
        return loader(repo)
    staged,evidence=stage(catalog,source_loader=exact_source,verify=verify or verify_bytes,candidates=candidates)
    for entry in staged['components']:
        cid=entry['id']
        if cid not in pins:
            continue
        if cid in upgrades and 'iconSha256' in upgrades[cid]:
            from include_qualified_apps import verify_icon
            verify_icon(entry,upgrades[cid]['iconSha256'])
        entry['description']=entry.get('description','').replace(' | Candidate only: functional MGU runtime validation pending.','')
        warning='Experimental: parked MGU validation pending.'
        if warning not in entry['description']:
            entry['description']+=' | '+warning
        status['sources'][pins[cid]]={'status':'included_experimental','components':1,
            'runtime_contract':entry.get('requires',{}),'physical_validation':'pending',
            'qualification_run':upgrades.get(cid,approval)['qualificationRun'],
            'qualification_commit':upgrades.get(cid,approval)['qualificationCommit'],'pinned_sha256':entry['artifact']['sha256']}
        status['component_sources'][cid]=pins[cid]
    return staged

def main():
    conf=json.loads(Path('sources.json').read_text())
    prior=json.loads(Path(os.environ['M_STORE_PREVIOUS_CATALOG']).read_text())
    previous={c['id']:c for c in prior['components']}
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
    for cid,c in selected.items():
        if c['version']!=EXPECTED[cid]:
            raise ValueError('Unexpected experimental baseline '+cid)
    status_path=Path('status.json')
    status=json.loads(status_path.read_text())
    for cid,repo in conf['experimentalAppSources'].items():
        if cid not in selected or selected[cid]['kind']!='app':
            raise ValueError('Unapproved experimental app '+cid)
        selected[cid]=select_app(selected[cid],load_source(repo) or [],previous.get(cid))
        status['sources'][repo]={'status':'included_experimental','components':1,
            'runtime_contract':selected[cid].get('requires',{}),
            'physical_validation':'pending'}
        status['component_sources'][cid]=repo
    for cid,c in selected.items():
        if cid in existing:
            # Never replace a stable package with an experimental one.
            if cid in conf['experimentalAppSources']:
                raise ValueError('Experimental app duplicated by stable feed: '+cid)
            continue
        if cid not in conf['experimentalAppSources']:
            status['component_sources'][cid]='pinned experimental channel'
        if 'Experimental: parked MGU validation pending.' not in c.get('description',''):
            c['description']=c.get('description','')+' | Experimental: parked MGU validation pending.'
        catalog['components'].append(c)
    catalog['offers']=[c for c in catalog.get('offers',[]) if c['id'] not in selected]
    catalog=include_pinned_test_apps(catalog,status,previous,conf)
    from include_qualified_apps import include_additional_apps
    catalog=include_additional_apps(catalog,status,previous,conf)
    validate_dependencies(catalog['components'])
    validate_no_downgrade(catalog['components'],prior['components'],set(conf.get('withdrawnIds',[])))
    status['experimental_channel']={'release':URL,'components':{cid:c['version'] for cid,c in selected.items()},
        'physical_validation':'pending'}
    status['resolved_dependencies']={c['id']:{dep:{'minimum':v,'selected':next(x['version'] for x in catalog['components'] if x['id']==dep)}
        for dep,v in c.get('requires',{}).items()} for c in catalog['components'] if c.get('requires')}
    # Physical acceptance applies only to the exact owner-tested binary.
    for entry in catalog['components']:
        cid=entry['id']
        approval=conf.get('ownerPhysicalApprovals',{}).get(cid)
        if entry['kind']!='app' or approval!={'version':entry['version'],'sha256':entry['artifact']['sha256']}:
            continue
        repo=status['component_sources'][cid]
        record=status['sources'][repo]
        record['status']='included'
        record['physical_validation']='owner_confirmed'
        record['physical_validation_date']='2026-12-17'
        entry['description']=entry.get('description','').replace(' | Experimental: parked MGU validation pending.','').replace(' | Candidate only: functional MGU runtime validation pending.','')
        status['experimental_channel']['components'].pop(cid,None)
    p.write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+'\n')
    status_path.write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__': main()
