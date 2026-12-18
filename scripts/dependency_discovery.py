"""Read-only discovery; candidates are not publication approvals."""
import json
from pathlib import Path
from dependency_inventory import inventory
from sync_catalog import load_source, retained_components, version_tuple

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

def collect_feeds(conf):
    """Respect retained and app-only pins; never treat a missing required feed as success."""
    feeds, errors = [], {}
    deferred = set(conf.get('experimentalPinnedAppSources', {}).values())
    deferred.update(r['repo'] for r in conf.get('experimentalAdditionalAppPins', {}).values())
    deferred.update(conf.get('experimentalAppSources', {}).values())
    for src in conf['sources']:
        repo = src['repo']
        if repo in deferred and 'retainedComponents' not in src:
            continue
        tag = src.get('catalogTag', 'catalog')
        label = repo + '@' + tag
        try:
            entries = retained_components(src) if 'retainedComponents' in src else load_source(repo, tag)
            if entries is None and src.get('required'):
                raise ValueError('Required catalog missing')
            feeds.append((repo, entries))
        except Exception as exc:
            errors[label] = str(exc)
        if src.get('preferredRepo'):
            preferred = src['preferredRepo']
            try:
                entries = load_source(preferred)
                if entries is not None and (len(entries) != 1 or entries[0]['id'] != 'redline' or entries[0]['kind'] != 'app'):
                    raise ValueError('Unexpected independent Redline catalog')
                feeds.append((preferred, entries))
            except Exception as exc:
                errors[preferred + '@catalog'] = str(exc)
    return feeds, errors

def main():
    conf = json.loads(Path('sources.json').read_text())
    current = json.loads(Path('catalog.json').read_text())['components']
    feeds, errors = collect_feeds(conf)
    report = {'inventory': inventory(current), 'candidates': discover(current, feeds),
              'errors': errors}
    Path('dependency-report.json').write_text(json.dumps(report, indent=2) + '\n')
    if errors:
        for source, error in sorted(errors.items()):
            print(f'{source}: {error}')
        raise SystemExit('One or more catalog feeds could not be verified')

if __name__ == '__main__':
    main()
