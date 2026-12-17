"""Stage replacements only when an independently reviewed exact artifact is approved."""
import copy
from sync_catalog import version_tuple
from include_experimental import validate_dependencies, validate_no_downgrade

def stage(current, candidates, approvals):
    result = copy.deepcopy(current)
    index = {c['id']: i for i,c in enumerate(result)}
    validate_dependencies(result)
    for repo, entry in candidates:
        cid = entry['id']
        if cid not in index:
            continue
        old = result[index[cid]]
        if old['kind'] != 'tool' or entry['kind'] != 'tool':
            continue
        if version_tuple(entry['version']) <= version_tuple(old['version']):
            continue
        key = (repo, cid, entry['version'], entry['artifact']['sha256'])
        if key not in approvals:
            continue
        if entry.get('requires', {}) != old.get('requires', {}):
            raise ValueError('Runtime dependency contract changed: ' + cid)
        result[index[cid]] = copy.deepcopy(entry)
    validate_dependencies(result)
    validate_no_downgrade(result, current, set())
    return result
