"""Generate a candidate catalog without changing the production catalog."""
import copy
import json
from pathlib import Path
from dependency_evidence import approve
from dependency_qualification_plan import PROVIDERS, verify_bytes
from dependency_replacement import stage
from dependency_rollback import snapshot
from sync_catalog import load_source

def stage_catalog(catalog, records, *, load=load_source, verify=verify_bytes, qualify=approve):
    if not records:
        return copy.deepcopy(catalog), None, None
    if len(records)!=1:
        raise ValueError('Qualify one dependency at a time against the current graph')
    record=records[0]
    cid=record['id']
    repo=record['repo']
    provider=PROVIDERS.get(cid)
    if not provider or provider[0]!=repo or provider[2] not in ('official','project-owned'):
        raise ValueError('Candidate provider is not approved')
    # load_source validates an official publication catalog and its assets.
    # Direct release-only providers lacking a verified native manifest are
    # discovery-only until a separate reviewed source adapter exists.
    entries=[entry for entry in load(repo) or [] if entry['id']==cid and entry['version']==record['version']
             and entry['artifact']['sha256']==record['sha256']]
    if len(entries)!=1:
        raise ValueError('Exact candidate not found in approved source')
    entry=entries[0]
    evidence=qualify(catalog['components'],repo,entry,record)
    verify(entry['artifact'])
    key=(repo,cid,entry['version'],entry['artifact']['sha256'])
    result=copy.deepcopy(catalog)
    result['components']=stage(catalog['components'],[(repo,entry)],{key})
    previous=next(c for c in catalog['components'] if c['id']==cid)
    verify(previous['artifact'])
    rollback=snapshot(catalog,result)
    return result,evidence,rollback

def check_frozen(conf):
    if 'm_tube_v2' in conf.get('ownerFinalReleases',{}) and any(r.get('id') in ('m-tube-player','m-tube-sabr-player') for r in conf.get('qualifiedDependencyArtifacts',[])):
        raise ValueError('Owner-frozen dedicated M_Tube player is not eligible for automatic staging')

def main():
    catalog=json.loads(Path('catalog.json').read_text())
    conf=json.loads(Path('sources.json').read_text())
    check_frozen(conf)
    result,evidence,rollback=stage_catalog(catalog,conf.get('qualifiedDependencyArtifacts',[]))
    Path('dependency-candidate.json').write_text(json.dumps(result,indent=2)+'\n')
    if evidence is not None:
        Path('dependency-approved-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
        Path('dependency-rollback.json').write_text(json.dumps(rollback,indent=2)+'\n')

if __name__=='__main__':
    main()
