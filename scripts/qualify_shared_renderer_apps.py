"""Stage exact app-only candidates against the existing runtime; never publish."""
import copy
import hashlib
import io
import json
import tarfile
from pathlib import Path
from sync_catalog import load_source, read_url
from include_experimental import validate_dependencies, validate_no_downgrade

RUNTIMES = {
    'idrive7-renderd': ('2.1.19', 'df45c615bd171bb11c6645219da8ab4d279f0a325f1b97f271dc31a59cd80aa6'),
    'mgu-inputgate': ('1.2.2', '9a0d04a90740ee5b57a8082920c26c6a3be99b2f593db5fd8b391f4d192dcc89'),
}
CANDIDATES = {
    'dyno': ('M_Dyno', '1.7.1', 'd3550d7e57819a820d2a7ad4baba62a36388aee813fd0b25e588aaa0eaf3d498', {'idrive7-renderd': '2.1.15'}),
    'ambient_config': ('M_Led', '2.8.17', 'f325d4d7378a5a5d17ee0c7a47d3eeaa37651ab8ea75e35879f02d4d88f31b2f', {'idrive7-renderd': '2.1.18', 'mgu-inputgate': '1.1.0'}),
    'live_data': ('M_signals', '1.2.21', 'f4f39c291dca55715dd4c149c5b012d96d564450061c3f3cf799d2023a0b4d97', {'idrive7-renderd': '2.1.18', 'mgu-inputgate': '1.1.0'}),
}

def identity(entry):
    return entry['version'], entry['artifact']['sha256']

def verify_bytes(entry):
    art = entry['artifact']
    data = read_url(art['url'], art['size'] + 1)
    if len(data) != art['size'] or hashlib.sha256(data).hexdigest() != art['sha256']:
        raise ValueError('Artifact bytes mismatch: ' + entry['id'])
    # Read the actual archive; never extract or execute untrusted files on the runner.
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        if not any(member.isfile() for member in archive):
            raise ValueError('Empty package: ' + entry['id'])
    return len(data)

def stage(base, source_loader=load_source, verify=verify_bytes, candidates=None):
    candidates = CANDIDATES if candidates is None else candidates
    result = copy.deepcopy(base)
    index = {x['id']: x for x in result['components']}
    if len(index) != len(result['components']):
        raise ValueError('Duplicate baseline component')
    evidence = {'scope': 'exact artifact integrity and declared minimum dependencies only',
                'runtime_functional_validation': 'pending', 'publishable': False, 'runtimes': {}, 'apps': {}}
    for cid, pin in RUNTIMES.items():
        tool = index[cid]
        if tool['kind'] != 'tool' or identity(tool) != pin:
            raise ValueError('Pinned runtime changed: ' + cid)
        evidence['runtimes'][cid] = {'version': pin[0], 'sha256': pin[1], 'bytes_verified': verify(tool)}
    for cid, (repo, version, digest, requirements) in candidates.items():
        if cid in index:
            raise ValueError('Candidate already in baseline: ' + cid)
        entries = source_loader('nunovelasco-creator/' + repo)
        if not entries or len(entries) != 1:
            raise ValueError('Expected app-only source: ' + repo)
        entry = entries[0]
        if (entry['id'] != cid or entry['kind'] != 'app' or identity(entry) != (version, digest)
            or entry.get('requires') != requirements or 'ID7' not in entry.get('mguHmi', [])):
            raise ValueError('Candidate identity or runtime contract changed: ' + cid)
        evidence['apps'][cid] = {'repo': repo, 'version': version, 'sha256': digest,
                                 'requires': requirements, 'bytes_verified': verify(entry)}
        app = copy.deepcopy(entry)
        app['description'] = app.get('description', '') + ' | Candidate only: functional MGU runtime validation pending.'
        result['components'].append(app)
        index[cid] = app
    validate_dependencies(result['components'])
    validate_no_downgrade(result['components'], base['components'], set())
    result['offers'] = [x for x in result.get('offers', []) if x['id'] not in candidates]
    return result, evidence

def main():
    base = json.loads(Path('catalog.json').read_text())
    candidate, evidence = stage(base)
    Path('shared-renderer-candidate.json').write_text(json.dumps(candidate, indent=2) + '\n')
    Path('shared-renderer-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence, indent=2))

if __name__ == '__main__':
    main()
