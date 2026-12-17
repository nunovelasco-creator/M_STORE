"""Admit only the separately qualified experimental app-only releases."""
import hashlib
from sync_catalog import load_source, read_url

APPROVED = {
    "zf8hp": {
        "repo": "nunovelasco-creator/M_Transmition",
        "version": "1.5.23",
        "sha256": "b35c7af83b2da3fe30b0f41d759794867c8c71940a9f2d7c2bd9ab6a80a9d41a",
        "iconSha256": "b2399d50bcc153be7009b6399c9a6a1552ef53dc4eebc21902af60826567192a",
        "requires": {
            "idrive7-renderd": "2.1.18",
            "mgu-inputgate": "1.1.0"
        },
        "qualificationRun": 50083414973,
        "qualificationCommit": "f3802914e292f6e6e0df8b2d1d6e35b31c44bb1f"
    },
    "live_adjustments": {
        "repo": "nunovelasco-creator/M_Engine",
        "version": "0.9.29",
        "sha256": "c92447c32cc7b7820a2092555a65acc56975c45c1852d21f8788a11c270032f0",
        "iconSha256": "83cf75605d8f7d13fa63005d363b12805478ff7015e4026afe146d922359cf1f",
        "requires": {
            "idrive7-renderd": "2.1.18",
            "mgu-inputgate": "1.1.0"
        },
        "qualificationRun": 50083414973,
        "qualificationCommit": "f3802914e292f6e6e0df8b2d1d6e35b31c44bb1f"
    },
    "sys_monitor": {
        "repo": "nunovelasco-creator/M_System",
        "version": "1.0.11",
        "sha256": "bb4ef32eb60f05a9cebe6402f338bb4fa9e542f2a1ad1a8ed338237bfdfb2426",
        "iconSha256": "98fd7a3e4812e1c637cc38d15a99910aa6d0f62d7d234fa3ddbad791ef6a220e",
        "requires": {
            "idrive7-renderd": "2.1.7",
            "mgu-inputgate": "1.0.0"
        },
        "qualificationRun": 50083414973,
        "qualificationCommit": "f3802914e292f6e6e0df8b2d1d6e35b31c44bb1f"
    }
}

def verify_icon(entry, digest):
    if entry.get('iconSha256')!=digest or hashlib.sha256(read_url(entry['icon'],128*1024)).hexdigest()!=digest:
        raise ValueError('Approved icon bytes mismatch: '+entry['id'])

def include_additional_apps(catalog,status,previous,conf,loader=load_source,verify=None,icon_check=verify_icon):
    from qualify_shared_renderer_apps import stage,verify_bytes,identity
    from include_experimental import validate_no_downgrade
    records=conf.get('experimentalAdditionalAppPins',{})
    if not records:
        return catalog
    if records!=APPROVED:
        raise ValueError('Additional app pins do not match exact successful qualification')
    if set(records)&set(conf.get('withdrawnIds',[])):
        raise ValueError('Cannot publish withdrawn additional app')
    candidates={cid:(r['repo'].split('/')[1],r['version'],r['sha256'],r['requires']) for cid,r in records.items()}
    by_repo={r['repo']:cid for cid,r in records.items()}
    def exact(repo):
        cid=by_repo[repo]
        r=records[cid]
        if cid in previous and identity(previous[cid])==(r['version'],r['sha256']):
            entries=[previous[cid]]
        else:
            entries=loader(repo)
        if not entries or len(entries)!=1:
            raise ValueError('Expected exactly one app from '+repo)
        if entries[0].get('iconSha256')!=r['iconSha256']:
            raise ValueError('Approved icon identity mismatch: '+cid)
        icon_check(entries[0],r['iconSha256'])
        return entries
    result,_=stage(catalog,source_loader=exact,verify=verify or verify_bytes,candidates=candidates)
    for entry in result['components']:
        cid=entry['id']
        if cid not in records:
            continue
        r=records[cid]
        if cid in previous:
            validate_no_downgrade([entry],[previous[cid]],set())
        warning='Experimental: parked MGU validation pending.'
        entry['description']=entry.get('description','').replace(' | Candidate only: functional MGU runtime validation pending.','')
        if warning not in entry['description']:
            entry['description']+=' | '+warning
        status['sources'][r['repo']]={'status':'included_experimental','components':1,'runtime_contract':r['requires'],'physical_validation':'pending','qualification_run':r['qualificationRun'],'qualification_commit':r['qualificationCommit'],'pinned_sha256':r['sha256']}
        status['component_sources'][cid]=r['repo']
    return result
