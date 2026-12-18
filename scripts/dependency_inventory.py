"""Inventory the published dependency graph, including transitive consumers."""
import json
from pathlib import Path

def inventory(components):
    index = {c['id']: c for c in components}
    if len(index) != len(components):
        raise ValueError('Duplicate component ID')
    result = {}
    def visit(cid, trail):
        if cid in trail:
            raise ValueError('Dependency cycle: ' + cid)
        for dep, minimum in index[cid].get('requires', {}).items():
            if dep not in index:
                raise ValueError('Missing dependency: ' + dep)
            item = result.setdefault(dep, {'version': index[dep]['version'],
                'artifact': index[dep].get('artifact', {}), 'consumers': {},
                'transitive_consumers': []})
            if len(trail) == 0:
                item['consumers'][cid] = minimum
            root = trail[0] if trail else cid
            if root not in item['transitive_consumers']:
                item['transitive_consumers'].append(root)
            visit(dep, trail + [cid])
    for cid in sorted(index):
        visit(cid, [])
    return result

if __name__ == '__main__':
    catalog = json.loads(Path('catalog.json').read_text())
    print(json.dumps(inventory(catalog['components']), indent=2, sort_keys=True))
