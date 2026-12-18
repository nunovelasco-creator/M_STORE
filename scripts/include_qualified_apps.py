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

# Exact new HD packages, qualified in their source workflows.
APPROVED_HD = {
    "zf8hp": {
        "repo": "nunovelasco-creator/M_Transmition",
        "version": "1.5.24",
        "sha256": "6d64022187de29c29db497721078d8904fd825f3851f04f6ec83084f5208a643",
        "iconSha256": "8adf758388c4e24447e350bc3cb0deae9a1d6725a3c6b028db092ad8795b6d44",
        "requires": {
            "idrive7-renderd": "2.1.18",
            "mgu-inputgate": "1.1.0"
        },
        "qualificationRun": 50178190112,
        "qualificationCommit": "395fd0ab8bc171d55abbc4bed8d41b554a03d708"
    },
    "live_adjustments": {
        "repo": "nunovelasco-creator/M_Engine",
        "version": "0.9.30",
        "sha256": "017f943e6fe1b7ada5bf46677601c12ea3a72527d66bbe47b24e6336422e99d9",
        "iconSha256": "7f1e3cb440d50bac1a6021ac392d19a5703da264606b6439cc812b1570a94df5",
        "requires": {
            "idrive7-renderd": "2.1.18",
            "mgu-inputgate": "1.1.0"
        },
        "qualificationRun": 50178100338,
        "qualificationCommit": "0ac6d06aec3bcc6da25333828468b26dc963cd85"
    },
    "sys_monitor": {
        "repo": "nunovelasco-creator/M_System",
        "version": "1.0.12",
        "sha256": "2bb921019b3970c4166e00e010ce1b178b5c347cfbe566b5ad263305f365eadd",
        "iconSha256": "aaea15bb2498a6710308d2035e26282c4ff94991f99c0efc5f7cf7aaa63244fd",
        "requires": {
            "idrive7-renderd": "2.1.7",
            "mgu-inputgate": "1.0.0"
        },
        "qualificationRun": 50178274960,
        "qualificationCommit": "bb90c1e21be9af48632f40275b2c754ca026ae62"
    }
}

# CPU Log is independently qualified and already published in the central catalog.
APPROVED_CPU_LOG = dict(APPROVED_HD, sys_monitor={
    "repo": "nunovelasco-creator/M_System",
    "version": "1.0.13",
    "sha256": "5f21fa2c5e081878d7282eba25adecad8f88780ed95e4b6aae13638bc9d9c96b",
    "iconSha256": "aaea15bb2498a6710308d2035e26282c4ff94991f99c0efc5f7cf7aaa63244fd",
    "requires": {
        "idrive7-renderd": "2.1.7",
        "mgu-inputgate": "1.0.0"
    },
    "qualificationRun": 50350646122,
    "qualificationCommit": "0b048c96ae56d87e47405ca06e8682fdd96b57f5"
})

def verify_icon(entry, digest):
    if entry.get('iconSha256')!=digest or hashlib.sha256(read_url(entry['icon'],128*1024)).hexdigest()!=digest:
        raise ValueError('Approved icon bytes mismatch: '+entry['id'])

def include_additional_apps(catalog,status,previous,conf,loader=load_source,verify=None,icon_check=verify_icon):
    from qualify_shared_renderer_apps import stage,verify_bytes,identity
    from include_experimental import validate_no_downgrade
    records=conf.get('experimentalAdditionalAppPins',{})
    if not records:
        return catalog
    if records not in (APPROVED,APPROVED_HD,APPROVED_CPU_LOG):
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
        elif cid=='sys_monitor' and r==APPROVED_CPU_LOG['sys_monitor'] and loader is load_source:
            entries=loader(repo,'v1.0.13')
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
