"""Read-only discovery; candidates are not publication approvals."""
import json
from pathlib import Path
from dependency_inventory import inventory
from sync_catalog import load_source, version_tuple

def discover(current, feeds):
    deps = inventory(current)
    candidates = []
    for repo, entries in feeds:
        for entry in entries or []:
            cid = entry['id']
            if cid not in deps or entry['kind'] != 'tool':
                continue
            old = deps[cid]
            if version_tuple(entry['version']) > version_tuple(old['version']):
                candidates.append({'source': repo, 'id': cid,
                    'current': old['version'], 'candidate': entry['version'],
                    'consumers': old['transitive_consumers'],
                    'artifact': entry['artifact'], 'requires': entry.get('requires', {}),
                    'status': 'qualification_required'})
    return sorted(candidates, key=lambda x: (x['id'], version_tuple(x['candidate']), x['source']))

def main():
    conf = json.loads(Path('sources.json').read_text())
    current = json.loads(Path('catalog.json').read_text())['components']
    repos = sorted({s['repo'] for s in conf['sources']} |
                   {s['preferredRepo'] for s in conf['sources'] if s.get('preferredRepo')} |
                   set(conf.get('experimentalAppSources', {}).values()))
    feeds = []
    errors = {}
    for repo in repos:
        try:
            feeds.append((repo, load_source(repo)))
        except Exception as exc:
            errors[repo] = str(exc)
    report = {'inventory': inventory(current), 'candidates': discover(current, feeds),
              'errors': errors}
    Path('dependency-report.json').write_text(json.dumps(report, indent=2) + '\n')
    if errors:
        raise SystemExit('One or more catalog feeds could not be verified')

if __name__ == '__main__':
    main()
