"""Verify target-runtime evidence against immutable GitHub Actions provenance.

No target runner is approved yet. Host tests and discovery artifacts cannot
qualify a candidate. Add a policy only after review of the actual target harness.
"""
import hashlib
import io
import json
import re
import subprocess
import zipfile

from dependency_inventory import inventory
from dependency_qualification_plan import closure, digest, identity
from include_experimental import validate_dependencies
from sync_catalog import api, version_tuple

TRUSTED_TARGET_WORKFLOWS = ()
MAX_EVIDENCE_BYTES = 2 * 1024 * 1024
REQUIRED_TESTS = {'exact_artifact_integrity', 'target_runtime_regression'}

def positive_id(value):
    if type(value) is not int or value <= 0:
        raise ValueError('Invalid GitHub object ID')
    return value

def expected_report(current, repo, candidate):
    graph = inventory(current)
    cid = candidate['id']
    index = {x['id']:x for x in current}
    if cid not in graph or index[cid]['kind'] != 'tool' or candidate['kind'] != 'tool':
        raise ValueError('Unknown dependency candidate')
    if version_tuple(candidate['version']) <= version_tuple(index[cid]['version']):
        raise ValueError('Candidate is not newer')
    if candidate.get('requires', {}) != index[cid].get('requires', {}):
        raise ValueError('Runtime dependency contract changed')
    if set(candidate.get('mguHmi', [])) != set(index[cid].get('mguHmi', [])):
        raise ValueError('Target platform contract changed')
    target = dict(index, **{cid:candidate})
    validate_dependencies(list(target.values()))
    consumers = sorted(graph[cid]['transitive_consumers'])
    return {'schema':1, 'source':repo, 'dependency':cid,
            'candidate':identity(candidate),
            'baseline_graph_sha256':digest({k:identity(v) for k,v in sorted(index.items())}),
            'target_graph_sha256':digest({k:identity(v) for k,v in sorted(target.items())}),
            'consumers':{consumer:closure(target, consumer) for consumer in consumers}}

def verify_report(report, expected, run_id, head_sha):
    if report.get('qualification') != expected or report.get('run_id') != run_id or report.get('head_sha') != head_sha:
        raise ValueError('Evidence does not bind to exact run and target graph')
    if report.get('scope') != 'target_runtime' or report.get('target') != 'MGU-ID7':
        raise ValueError('No target-runtime evidence')
    results = report.get('results')
    if not isinstance(results,dict) or set(results) != set(expected['consumers']):
        raise ValueError('Incomplete or unexpected consumer coverage')
    for consumer, environment in expected['consumers'].items():
        result = results[consumer]
        if result.get('observed_environment') != environment:
            raise ValueError('Wrong observed environment: '+consumer)
        tests = result.get('tests')
        if not isinstance(tests,dict) or not REQUIRED_TESTS.issubset(tests) or any(v != 'success' for v in tests.values()):
            raise ValueError('Missing or unsuccessful target tests: '+consumer)

def download_zip(repo, artifact_id):
    # gh handles the GitHub-hosted artifact redirect with its standard auth.
    return subprocess.run(['gh','api',f'repos/{repo}/actions/artifacts/{artifact_id}/zip'],
                          check=True, stdout=subprocess.PIPE, timeout=60).stdout

def decode_artifact(data, meta):
    size = meta.get('size_in_bytes')
    if type(size) is not int or not 0 < size <= MAX_EVIDENCE_BYTES or len(data) != size:
        raise ValueError('Invalid evidence archive size')
    if meta.get('digest') != 'sha256:'+hashlib.sha256(data).hexdigest():
        raise ValueError('Evidence artifact digest mismatch')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        if len(members) != 1 or members[0].filename != 'target-evidence.json' or members[0].file_size > MAX_EVIDENCE_BYTES:
            raise ValueError('Unexpected evidence archive contents')
        return json.loads(archive.read(members[0]))

def approve(current, repo, candidate, record, *, get=api, download=download_zip,
            policies=TRUSTED_TARGET_WORKFLOWS):
    expected = expected_report(current,repo,candidate)
    qrepo = record.get('qualification_repo')
    run_id = positive_id(record.get('run_id'))
    artifact_id = positive_id(record.get('artifact_id'))
    trusted = [p for p in policies if p['repo'] == qrepo]
    if not trusted:
        raise ValueError('No approved target qualification workflow')
    run = get(f'{qrepo}/actions/runs/{run_id}')
    sha = run.get('head_sha','')
    matches = [p for p in trusted if p['head_sha']==sha and p['workflow_id']==run.get('workflow_id')
               and p['path']==run.get('path') and p['branch']==run.get('head_branch')]
    if len(matches) != 1 or not re.fullmatch('[a-f0-9]{40}',sha):
        raise ValueError('Untrusted qualification workflow revision')
    policy = matches[0]
    if (run.get('id')!=run_id or run.get('run_attempt')!=1 or run.get('status')!='completed'
            or run.get('conclusion')!='success' or run.get('event')!='workflow_dispatch'
            or run.get('repository',{}).get('full_name')!=qrepo
            or run.get('head_repository',{}).get('full_name')!=qrepo):
        raise ValueError('Qualification run not successful or not trusted')
    jobs = get(f'{qrepo}/actions/runs/{run_id}/attempts/1/jobs?per_page=100')
    if jobs.get('total_count') != len(jobs.get('jobs',[])):
        raise ValueError('Incomplete qualification jobs')
    matching_jobs = [j for j in jobs['jobs'] if j.get('name')==policy['job']]
    if len(matching_jobs)!=1:
        raise ValueError('Target qualification job missing or ambiguous')
    job = matching_jobs[0]
    if (job.get('run_id')!=run_id or job.get('conclusion')!='success'
            or not set(policy['runner_labels']).issubset(job.get('labels',[]))
            or not {'self-hosted','mgu-id7'}.issubset(job.get('labels',[]))):
        raise ValueError('Approved MGU target runner did not pass')
    steps = {step.get('name'):step.get('conclusion') for step in job.get('steps',[])}
    if not policy['required_steps'] or any(steps.get(s)!='success' for s in policy['required_steps']):
        raise ValueError('Required target qualification steps not successful')
    meta = get(f'{qrepo}/actions/artifacts/{artifact_id}')
    link = meta.get('workflow_run',{})
    if (meta.get('id')!=artifact_id or meta.get('name')!='dependency-target-evidence'
            or meta.get('expired') is not False or link.get('id')!=run_id
            or link.get('head_sha')!=sha or link.get('head_branch')!=policy['branch']
            or type(meta.get('size_in_bytes')) is not int
            or not 0 < meta['size_in_bytes'] <= MAX_EVIDENCE_BYTES):
        raise ValueError('Artifact not bound to approved qualification run')
    report = decode_artifact(download(qrepo,artifact_id),meta)
    verify_report(report,expected,run_id,sha)
    return {'repo':repo,'id':candidate['id'],'version':candidate['version'],
            'sha256':candidate['artifact']['sha256'],'qualification_repo':qrepo,
            'run_id':run_id,'head_sha':sha,'artifact_id':artifact_id,
            'evidence_digest':meta['digest'],'target_graph_sha256':expected['target_graph_sha256']}
