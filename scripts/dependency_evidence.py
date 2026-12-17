"""Fail-closed evidence gate for dependency candidates."""
from dependency_inventory import inventory

def approve(current, repo, candidate, evidence):
    cid = candidate['id']
    deps = inventory(current)
    if cid not in deps:
        raise ValueError('Unknown dependency consumer graph')
    index = {c['id']: c for c in current}
    digest = candidate['artifact']['sha256']
    for consumer in deps[cid]['transitive_consumers']:
        component = index[consumer]
        matches = [e for e in evidence if
            e.get('repo') == repo and e.get('dependency') == cid
            and e.get('version') == candidate['version']
            and e.get('sha256') == digest
            and e.get('consumer') == consumer
            and e.get('consumer_sha256') == component['artifact']['sha256']
            and e.get('result') == 'success'
            and e.get('run_id')]
        if not matches:
            raise ValueError('Missing compatibility evidence: ' + consumer)
    return {'repo': repo, 'id': cid, 'version': candidate['version'], 'sha256': digest}
