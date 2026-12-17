"""Generate a candidate catalog without changing the production catalog."""
import hashlib
import json
from pathlib import Path
from dependency_replacement import stage
from sync_catalog import read_url, load_source

def main():
    catalog = json.loads(Path('catalog.json').read_text())
    conf = json.loads(Path('sources.json').read_text())
    records = conf.get('qualifiedDependencyArtifacts', [])
    # A configuration record is not proof of consumer compatibility.
    # Until trusted workflow artifacts are verified against the complete
    # consumer graph, refuse all dependency promotions rather than treating
    # manually supplied hashes or run IDs as qualification.
    if records:
        raise ValueError('Dependency promotion blocked: trusted consumer evidence verification not implemented')
    approvals = set()
    candidates = []
    for repo in sorted({r['repo'] for r in records}):
        for entry in load_source(repo) or []:
            key = (repo, entry['id'], entry['version'], entry['artifact']['sha256'])
            if key not in approvals:
                continue
            artifact = entry['artifact']
            data = read_url(artifact['url'], artifact['size'] + 1)
            if len(data) != artifact['size'] or hashlib.sha256(data).hexdigest() != artifact['sha256']:
                raise ValueError('Artifact verification failed: ' + entry['id'])
            candidates.append((repo, entry))
    catalog['components'] = stage(catalog['components'], candidates, approvals)
    Path('dependency-candidate.json').write_text(json.dumps(catalog, indent=2) + '\n')

if __name__ == '__main__':
    main()
