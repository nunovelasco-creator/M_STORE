"""Read-only, exact-artifact qualification matrix. No compatibility approvals."""
import hashlib
import base64
import io
import tarfile
import json
import os
import re
from pathlib import Path
from urllib.parse import quote

from dependency_inventory import inventory
from sync_catalog import api, read_url, verify_asset, version_tuple, VER

# Direct release providers whose existing artifact identity was independently
# checked against the production catalog; distribution mirrors are not upstreams.
PROVIDERS = {
    'mgu-deploy': ('robertnisipeanu/mgu-store', '{id}@{version}', 'official'),
    'mgu-python': ('robertnisipeanu/mgu-store', '{id}@{version}', 'official'),
    'm-tube-player': ('nunovelasco-creator/M_Tube', 'catalog', 'project-owned'),
    'm-tube-sabr-player': ('nunovelasco-creator/M_Tube', 'catalog', 'project-owned'),
    'cluster-render': ('nunovelasco-creator/M_Cockpit-Plus', 'v1.4.3', 'distribution-only'),
    'waze-on-cluster': ('nunovelasco-creator/M_Cockpit-Plus', 'v1.4.3', 'distribution-only'),
}

# These tools are distributed from upstream source trees, not a versioned
# release feed. Detect versions without falsely treating source bytes as packages.
SOURCE_PROVIDERS = {
    'idrive7-renderd': ('cauliflowermossgrape/idrive7-apps','kit/renderd/prebuilt/component.json'),
    'mgu-inputgate': ('cauliflowermossgrape/idrive7-apps','kit/renderd/inputgate/tool/component.json'),
}
def discover_source_tools(index, get=api):
    heads={}
    result={}
    for cid,(repo,path) in SOURCE_PROVIDERS.items():
        if cid not in index:
            continue
        if repo not in heads:
            heads[repo]=get(repo+'/commits/main')['sha']
        commit=heads[repo]
        if not re.fullmatch('[a-f0-9]{40}',commit):
            raise ValueError('Invalid upstream source SHA: '+repo)
        file=get(repo+'/contents/'+path+'?ref='+commit)
        if file.get('encoding')!='base64':
            raise ValueError('Unexpected source manifest encoding: '+cid)
        spec=json.loads(base64.b64decode(file['content']))
        if spec.get('id')!=cid or spec.get('kind')!='tool' or not VER.fullmatch(spec.get('version','')):
            raise ValueError('Invalid upstream tool manifest: '+cid)
        result[cid]={'status':'source_candidate_requires_packaging_and_qualification' if version_tuple(spec['version'])>version_tuple(index[cid]['version']) else 'source_version_not_newer',
                     'repo':repo,'commit':commit,'path':path,'sourceVersion':spec['version'],
                     'catalogVersion':index[cid]['version'],'requires':spec.get('requires',{}),
                     'publishable':False}
    return result

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def identity(entry):
    a = entry['artifact']
    if not re.fullmatch('[a-f0-9]{64}', a['sha256']) or type(a['size']) is not int or a['size'] <= 0:
        raise ValueError('Invalid artifact identity: ' + entry['id'])
    return {'version': entry['version'], 'sha256': a['sha256'], 'size': a['size'],
            'requires': entry.get('requires', {}), 'mguHmi': entry.get('mguHmi', [])}

def closure(index, root):
    ids = set()
    def visit(cid):
        if cid not in ids:
            ids.add(cid)
            for dep in index[cid].get('requires', {}):
                visit(dep)
    visit(root)
    return {cid: identity(index[cid]) for cid in sorted(ids)}

def matrix(components, candidate):
    index = {x['id']: x for x in components}
    graph = inventory(components)
    cid = candidate['id']
    if cid not in graph or index[cid]['kind'] != 'tool':
        raise ValueError('Candidate is not a used tool')
    if version_tuple(candidate['version']) <= version_tuple(index[cid]['version']):
        raise ValueError('Candidate is not newer')
    # Candidate contract may be unknown until its native package is inspected.
    # Record every baseline consumer and its complete runtime closure.
    return {'candidate': candidate, 'baseline': identity(index[cid]),
            'baseline_graph_sha256': digest({k: identity(v) for k,v in sorted(index.items())}),
            'consumers': {consumer: {'baseline_environment': closure(index, consumer),
                                      'required_tests': ['exact_artifact_integrity', 'target_runtime_regression'],
                                      'status': 'not_run'}
                          for consumer in sorted(graph[cid]['transitive_consumers'])},
            'approved': False}

def release_asset(release, name):
    if release.get('draft') or release.get('prerelease'):
        raise ValueError('Release not stable')
    matches = [a for a in release.get('assets', []) if a.get('name') == name and a.get('state') == 'uploaded']
    if len(matches) != 1:
        raise ValueError('Missing or ambiguous release asset: ' + name)
    return matches[0]

def prove(entry, provider, get=api):
    repo, tag_pattern, scope = provider
    tag = tag_pattern.format(id=entry['id'], version=entry['version'])
    release = get(repo+'/releases/tags/'+quote(tag, safe=''))
    asset = release_asset(release, entry['artifact']['name'])
    verify_asset(asset, entry['artifact']['sha256'], entry['artifact']['size'])
    return {'repo': repo, 'scope': scope, 'tag': tag, 'release_id': release['id'],
            'asset_id': asset['id'], 'sha256': entry['artifact']['sha256'],
            'size': entry['artifact']['size'], 'status': 'release_asset_verified'}

def discover_official(components, get=api):
    index = {x['id']:x for x in components}
    result = []
    # GitHub orders releases by creation time. Explicitly bound recent-release
    # discovery; this is not a claim that the complete release history was scanned.
    for repo in sorted({p[0] for p in PROVIDERS.values() if p[2]=='official'}):
        for release in get(repo+'/releases?per_page=100'):
            if release.get('draft') or release.get('prerelease'):
                continue
            for cid, provider in PROVIDERS.items():
                if cid not in index or provider[0] != repo or provider[2] != 'official':
                    continue
                tag = release.get('tag_name','')
                if not tag.startswith(cid+'@'):
                    continue
                version = tag[len(cid)+1:]
                if not VER.fullmatch(version) or version_tuple(version) <= version_tuple(index[cid]['version']):
                    continue
                a = release_asset(release, cid+'@'+version+'.tgz')
                sha = a.get('digest','').removeprefix('sha256:')
                if type(a.get('size')) is not int or a['size'] <= 0:
                    raise ValueError('Missing candidate asset size')
                verify_asset(a, sha, a['size'])
                result.append({'id':cid, 'version':version, 'source':repo, 'tag':tag,
                               'release_id':release['id'], 'asset_id':a['id'],
                               'artifact':{'name':a['name'], 'sha256':sha, 'size':a['size'],
                                           'url':a['browser_download_url']},
                               'requires_status':'unverified_native_manifest'})
    return sorted(result, key=lambda x:(x['id'],version_tuple(x['version'])))

def verify_bytes(artifact, fetch=read_url):
    size = artifact['size']
    if type(size) is not int or not 0 < size <= 128 * 1024 * 1024:
        raise ValueError('Unsupported artifact size')
    data = fetch(artifact['url'], size)
    if len(data) != size or hashlib.sha256(data).hexdigest() != artifact['sha256']:
        raise ValueError('Exact package bytes differ: ' + artifact['name'])
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        if not any(member.isfile() for member in archive):
            raise ValueError('Empty package: ' + artifact['name'])
    return {'sha256':artifact['sha256'], 'size':size, 'result':'integrity_only'}

def main():
    catalog = json.loads(Path('catalog.json').read_text())
    components = catalog['components']
    deps = inventory(components)
    index = {x['id']:x for x in components}
    report = {'source_commit': os.environ.get('GITHUB_SHA'), 'source_run':os.environ.get('GITHUB_RUN_ID'),
              'scope':'release metadata, exact candidate and consumer package integrity when candidates exist; no native execution',
              'provenance':{}, 'plans':[], 'errors':{}, 'publishable':False,
              'official_discovery_scope':'100 most recent releases per verified official provider'}
    try:
        report['sourceTools']=discover_source_tools(index)
    except Exception as exc:
        report['errors']['sourceTools']=str(exc)
    for cid in sorted(deps):
        if cid in SOURCE_PROVIDERS:
            report['provenance'][cid]={'status':'source_provider_registered_package_provenance_requires_qualification','provider':SOURCE_PROVIDERS[cid][0],'baseline':identity(index[cid])}
            continue
        if cid not in PROVIDERS:
            report['provenance'][cid] = {'status':'official_provider_unresolved', 'baseline':identity(index[cid])}
            continue
        try:
            report['provenance'][cid] = prove(index[cid], PROVIDERS[cid])
        except Exception as exc:
            report['errors'][cid] = str(exc)
    candidates = []
    try:
        candidates += discover_official(components)
    except Exception as exc:
        report['errors']['official_discovery'] = str(exc)
    feed = json.loads(Path('dependency-report.json').read_text())
    for item in feed['candidates']:
        candidates.append({'id':item['id'],'version':item['candidate'],'source':item['source'],
                           'artifact':item['artifact'],'requires':item['requires'],
                           'requires_status':'declared_catalog_only'})
    checked = {}
    def check(artifact):
        key = (artifact['url'],artifact['sha256'],artifact['size'])
        if key not in checked:
            checked[key] = verify_bytes(artifact)
        return checked[key]
    for item in candidates:
        plan = matrix(components,item)
        report['plans'].append(plan)
        try:
            plan['candidate_integrity'] = check(item['artifact'])
            for consumer, test in plan['consumers'].items():
                test['baseline_integrity'] = {cid:check(index[cid]['artifact'])
                                               for cid in test['baseline_environment']}
        except Exception as exc:
            report['errors'][item['source']+':'+item['id']+':'+item['version']] = str(exc)
    # Baseline inventory remains useful even when there are no new candidates.
    report['baseline_consumers'] = {cid: {c:closure(index,c) for c in sorted(x['transitive_consumers'])}
                                    for cid,x in sorted(deps.items())}
    Path('dependency-qualification-plan.json').write_text(json.dumps(report,indent=2)+'\n')
    if report['errors']:
        raise SystemExit('One or more provenance checks failed; inspect qualification plan')

if __name__ == '__main__':
    main()
