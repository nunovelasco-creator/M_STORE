#!/usr/bin/env python3
"""Aggregate explicitly allowed public GitHub release catalogs; no code or packages republished."""
import copy
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VER = re.compile(r'^\d+\.\d+\.\d+$')
ID = re.compile(r'^[a-z0-9][a-z0-9_-]*$')
HEX = re.compile(r'^[0-9a-f]{64}$')
OWNER = 'nunovelasco-creator'
MAX_CATALOG = 2 * 1024 * 1024
TOKEN = os.environ.get('GITHUB_TOKEN', '')

# Owner-approved, independently built experimental release; no general prerelease bypass.
REDLINE_EXPERIMENT = (OWNER+'/M_STORE', 'm-redline-2.1.33')
REDLINE_EXPERIMENT_ASSETS = {
    'catalog.json': ('09aa727833b7815c3d915c92bc5f8b4c145f6e0b1328eb26b35aebafea0ad147',1480),
    'redline.png': ('ba0cdeeea562bd9718de0ac2b69b69a88207be6f7d605ca54ab807323403a0ec',6187),
    'redline@2.1.33.tgz': ('704547586aa501d7f422b630a471e94f5a395714245f4ba7dfaae05dd37467d6',1546624),
}

def read_url(url, limit, api=False):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != 'https' or parsed.hostname not in ('github.com','api.github.com','raw.githubusercontent.com'):
        raise ValueError('Unapproved URL')
    headers = {'User-Agent':'M-STORE-catalog-sync'}
    if api:
        headers['Accept'] = 'application/vnd.github+json'
        if TOKEN:
            headers['Authorization'] = 'Bearer ' + TOKEN
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=45) as response:
        data = response.read(limit+1)
        if len(data) > limit:
            raise ValueError('Response too large')
        return data

def api(path):
    return json.loads(read_url('https://api.github.com/repos/'+path, 8*1024*1024, True))

def artifact_index(repo, tag, initial=None):
    release = initial if initial is not None else api(repo+'/releases/tags/'+urllib.parse.quote(tag,safe=''))
    if release.get('draft') or (release.get('prerelease') and (repo,tag)!=REDLINE_EXPERIMENT):
        raise ValueError('Not a published stable catalog release: '+repo+'/'+tag)
    indexed={a['name']:a for a in release.get('assets',[]) if a.get('state')=='uploaded'}
    if (repo,tag)==REDLINE_EXPERIMENT:
        if not release.get('prerelease') or set(indexed)!=set(REDLINE_EXPERIMENT_ASSETS):
            raise ValueError('Unexpected Redline experimental release metadata')
        for name,(sha,size) in REDLINE_EXPERIMENT_ASSETS.items():
            verify_asset(indexed[name],sha,size)
    return indexed

def resolve_asset(repo, url, name, indices):
    p = urllib.parse.urlparse(url)
    parts = urllib.parse.unquote(p.path).split('/')
    prefix = ['']+repo.split('/')+['releases','download']
    if p.scheme != 'https' or p.netloc != 'github.com' or p.query or p.fragment or parts[:5] != prefix or len(parts)<7 or parts[-1]!=name:
        raise ValueError('Artifact outside its public release repository: '+url)
    tag = '/'.join(parts[5:-1])
    if tag not in indices:
        indices[tag] = artifact_index(repo,tag)
    asset = indices[tag].get(name)
    if not asset:
        raise ValueError('Missing published asset: '+name)
    return asset

def verify_asset(asset, sha, size=None):
    if not isinstance(sha,str) or not HEX.fullmatch(sha):
        raise ValueError('Missing/invalid SHA256: '+asset['name'])
    if asset.get('digest') != 'sha256:'+sha:
        raise ValueError('SHA256 differs from GitHub release metadata: '+asset['name'])
    if size is not None and (type(size) is not int or size<=0 or size!=asset.get('size')):
        raise ValueError('Size differs: '+asset['name'])

def load_source(repo, tag='catalog'):
    if not repo.startswith(OWNER+'/') or repo.count('/')!=1:
        raise ValueError('Source not in owner allowlist')
    try:
        release=api(repo+'/releases/tags/'+urllib.parse.quote(tag,safe=''))
    except urllib.error.HTTPError as e:
        if e.code==404:
            return None
        raise
    indices={'catalog':artifact_index(repo,tag,release),tag:artifact_index(repo,tag,release)}
    a=indices['catalog'].get('catalog.json')
    if not a:
        raise ValueError('Catalog release exists but catalog.json missing: '+repo)
    data=read_url(a['browser_download_url'],MAX_CATALOG)
    verify_asset(a,hashlib.sha256(data).hexdigest(),len(data))
    obj=json.loads(data)
    if obj.get('schema') not in (1,2) or not isinstance(obj.get('components'),list) or not obj['components']:
        raise ValueError('Invalid or empty release catalog: '+repo)
    result=[]
    seen=set()
    for raw in obj['components']:
        c=copy.deepcopy(raw)
        cid,ver=c.get('id'),c.get('version')
        if not isinstance(cid,str) or not ID.fullmatch(cid) or cid in seen or not isinstance(ver,str) or not VER.fullmatch(ver) or c.get('kind') not in ('app','tool'):
            raise ValueError('Invalid component identity: '+str(cid))
        seen.add(cid)
        if 'highest' in c and (not isinstance(c['highest'],str) or not VER.fullmatch(c['highest']) or version_tuple(c['highest'])<version_tuple(ver)):
            raise ValueError('Invalid highest version: '+cid)
        art=c['artifact']
        if art.get('name')!=cid+'@'+ver+'.tgz':
            raise ValueError('Invalid artifact name: '+cid)
        asset=resolve_asset(repo,art['url'],art['name'],indices)
        verify_asset(asset,art.get('sha256'),art.get('size'))
        art['url']=asset['browser_download_url']
        requires=c.get('requires',{})
        if not isinstance(requires,dict) or any(not ID.fullmatch(k) or not isinstance(v,str) or not VER.fullmatch(v) for k,v in requires.items()):
            raise ValueError('Invalid requires: '+cid)
        icon=c.get('icon')
        if icon:
            name=urllib.parse.unquote(urllib.parse.urlparse(icon).path.split('/')[-1])
            try:
                ia=resolve_asset(repo,icon,name,indices) if icon.startswith('https://') else indices['catalog'].get(icon)
                if not ia or ia.get('size',0)>128*1024:
                    raise ValueError('Icon absent/oversized')
                if c.get('iconSha256'):
                    verify_asset(ia,c['iconSha256'])
                c['icon']=ia['browser_download_url']
            except (ValueError, KeyError):
                c.pop('icon',None);c.pop('iconSha256',None)
        result.append(c)
    if (repo,tag)==REDLINE_EXPERIMENT:
        if (len(result)!=1 or result[0]['id']!='redline' or result[0]['version']!='2.1.33'
                or result[0]['kind']!='app' or result[0].get('requires')!={'idrive7-renderd':'2.1.19'}
                or set(result[0].get('mguHmi',[]))!={'ID7','ID8'}
                or 'Experimental' not in result[0].get('description','')):
            raise ValueError('Unexpected Redline experimental app contract')
    return result

def version_tuple(v):
    return tuple(map(int,v.split('.')))

def runtime_versions(components, shared):
    versions={}
    for c in components:
        if c['id'] in shared:
            versions.setdefault(c['id'],set()).add(c['version'])
        for k,v in c.get('requires',{}).items():
            if k in shared:
                versions.setdefault(k,set()).add(v)
    return versions

def merge_sources(sources, shared, reviewed=()):
    result={}; owners={}; statuses={}
    for repo, entries in sources:
        if entries is None:
            statuses[repo]={'status':'pending release catalog'}
            continue
        overlap=[c['id'] for c in entries if c['id'] in result and c!=result[c['id']]]
        left=runtime_versions(list(result.values()),shared)
        right=runtime_versions(entries,shared)
        conflicts=[k for k in sorted(left.keys() & right.keys()) if left[k]!=right[k]]
        allowed=[]
        for k in conflicts:
            if any(rule.get('source')==repo and rule.get('runtime')==k
                   and set(rule.get('existing',[]))==left[k] and set(rule.get('incoming',[]))==right[k]
                   and (any(c['id']==k and c['kind']=='tool' and c['version']==max(right[k],key=version_tuple) for c in entries)
                        or (rule.get('reuseExistingTool') is True
                            and all(c['id']!=k for c in entries)
                            and k in result and result[k]['kind']=='tool'
                            and right[k]=={result[k]['version']}))
                   for rule in reviewed):
                allowed.append(k)
        conflicts=[k for k in conflicts if k not in allowed]
        if overlap or conflicts:
            statuses[repo]={'status':'blocked: shared runtime review required','duplicate_ids':overlap,'runtime_conflicts':conflicts}
            continue
        for c in entries:
            result[c['id']]=c
            owners[c['id']]=repo
        statuses[repo]={'status':'included','components':len(entries)}
        if allowed:
            statuses[repo]['reviewed_minimum_version_exceptions']=allowed
            statuses[repo]['warning']='Physical runtime coexistence unverified; installing the higher minimum may upgrade a shared renderer.'
            for entry in entries:
                if entry['id']=='cluster_themes':
                    entry['description']=entry.get('description','')+' | Reuses existing cluster-render 2.9.11. Physical coexistence unverified; use Off to restore BMW cluster; test parked.'
                if entry['id']=='id7_cockpit_plus':
                    entry['description']=entry.get('description','')+' | Shared renderer 2.9.11: test parked; simultaneous M_Tube overlays unverified.'
    return {'schema':2,'components':sorted(result.values(),key=lambda c:(c['kind']!='tool',c['id']))},statuses,owners

def verify_retained_entry(c):
    # Reuse an already verified release asset; recheck current GitHub metadata.
    art=c['artifact']
    url=urllib.parse.urlparse(art['url'])
    parts=url.path.split('/')
    repo='/'.join(parts[1:3])
    if repo not in (OWNER+'/M_STORE', OWNER+'/M_Healt', OWNER+'/M_FaultScanner'):
        raise ValueError('Unapproved retained package source: '+repo)
    indices={}
    # This diagnostic app is retained, not a dependency candidate. Permit only
    # its exact owner-approved package and icon in this retained-entry path.
    diag_tag = 'm-rline-diag-2.1.38'
    if repo == OWNER+'/M_STORE' and parts[5:-1] == [diag_tag]:
        if (c.get('id'), c.get('kind'), c.get('version'), art.get('name'),
                art.get('sha256'), art.get('size'), c.get('iconSha256')) != (
                'redline', 'app', '2.1.38', 'redline@2.1.38.tgz',
                '0e556fcbf42b48e69d1285291923ef3f0d5b13184ea9f1e1ff4c597592c03746',
                1568754, '4007fdf88e5b609804fc6680426ba8633b4dadd9e4755eb6187f3c25aeaab5f2'):
            raise ValueError('Unexpected retained diagnostic pin')
        if c.get('icon') != 'https://github.com/'+repo+'/releases/download/'+diag_tag+'/redline.png':
            raise ValueError('Unexpected retained diagnostic icon URL')
        release = api(repo+'/releases/tags/'+diag_tag)
        if release.get('draft') or release.get('prerelease') is not True or release.get('tag_name') != diag_tag:
            raise ValueError('Unexpected retained diagnostic release metadata')
        assets = [a for a in release.get('assets', []) if a.get('state') == 'uploaded']
        for name in (art['name'], 'redline.png'):
            if sum(a.get('name') == name for a in assets) != 1:
                raise ValueError('Missing or duplicate retained diagnostic asset: '+name)
        indices[diag_tag] = {a['name']: a for a in assets if a['name'] in (art['name'], 'redline.png')}
    asset=resolve_asset(repo,art['url'],art['name'],indices)
    verify_asset(asset,art['sha256'],art['size'])
    if c.get('icon') and c.get('iconSha256'):
        name=urllib.parse.unquote(urllib.parse.urlparse(c['icon']).path.split('/')[-1])
        ia=resolve_asset(repo,c['icon'],name,indices)
        verify_asset(ia,c['iconSha256'])
    return copy.deepcopy(c)

def retained_components(src):
    result=[]
    for rule in src['retainedComponents']:
        c=rule['entry']
        if (c['id'],c['version'],c['artifact']['sha256']) != (rule['id'],rule['version'],rule['sha256']):
            raise ValueError('Retained component pin mismatch')
        if c['id'] in src.get('withdrawnIds',[]):
            raise ValueError('Cannot retain a withdrawn application')
        result.append(verify_retained_entry(c))
    return result

def check_previous_sources(old, status, conf):
    # Stage one intentionally defers exact-pinned app sources. Their packages are
    # verified and added by include_experimental, which enforces final dependency
    # validation and validate_no_downgrade against the complete previous catalog.
    deferred=set(conf.get('experimentalAppSources',{}).values())
    deferred.update(conf.get('experimentalPinnedAppSources',{}).values())
    deferred.update(r['repo'] for r in conf.get('experimentalAdditionalAppPins',{}).values())
    for repo,st in old.get('sources',{}).items():
        if st.get('status')=='included' and repo not in deferred and status.get(repo,{}).get('status')!='included':
            raise ValueError('Previously included source no longer eligible: '+repo)

def main():
    conf=json.loads((ROOT/'sources.json').read_text())
    loaded=[]
    for src in conf['sources']:
        repo=src['repo']
        # Experimental app-only pins are resolved after the existing runtime set.
        if (repo in conf.get('experimentalPinnedAppSources', {}).values()
                or repo in {r['repo'] for r in conf.get('experimentalAdditionalAppPins',{}).values()}):
            loaded.append((repo, None))
            continue
        entries=retained_components(src) if 'retainedComponents' in src else (load_source(repo,src['catalogTag']) if src.get('catalogTag') else load_source(repo))
        # M_Redline used to be built by this repository from a fixed SHA.
        # Keep the verified legacy package as a fallback until the independent
        # fork publishes a newer, fully verified release catalog.
        if src.get('preferredRepo'):
            newer=load_source(src['preferredRepo'])
            if newer is not None:
                if len(newer)!=1 or newer[0]['id']!='redline' or newer[0]['kind']!='app':
                    raise ValueError('Unexpected independent Redline catalog')
                legacy=next((x for x in (entries or []) if x['id']=='redline'),None)
                if legacy is None or version_tuple(newer[0]['version'])>version_tuple(legacy['version']):
                    entries=newer
        if entries is None and src.get('required'):
            raise ValueError('Required catalog missing: '+repo)
        loaded.append((repo,entries))
    catalog,status,owners=merge_sources(loaded,set(conf['sharedRuntimeIds']),conf.get('reviewedMinimumVersionExceptions',[]))
    for src in conf['sources']:
        if src.get('withdrawnIds'):
            status[src['repo']]['withdrawn_ids']=src['withdrawnIds']
            status[src['repo']]['retained_components_only']=True
    # Pending apps are visible without an installable artifact; no license or payment implied.
    ids={c['id'] for c in catalog['components']}
    catalog['offers']=[]
    for app in conf.get('pendingApps',[]):
        if app['id'] not in ids:
            state=status.get(app['repo'],{}).get('status','pending release catalog')
            catalog['offers'].append({'id':app['id'],'kind':'app','title':app['title'],
                'description':app['description'],'mguHmi':['ID7'],
                'status':app.get('status') or ('Renderer compatibility review' if state.startswith('blocked:') else 'Preparing release package')})
    # Do not silently downgrade an installed app when an upstream feed disappears.
    previous_catalog=ROOT/'catalog.json'
    if previous_catalog.exists():
        previous=json.loads(previous_catalog.read_text())
        old_redline=next((x for x in previous.get('components',[]) if x['id']=='redline'),None)
        new_redline=next((x for x in catalog['components'] if x['id']=='redline'),None)
        if old_redline and (not new_redline or version_tuple(new_redline['version'])<version_tuple(old_redline['version'])):
            raise ValueError('Refusing to downgrade or drop verified Redline release')
    if not catalog['components']:
        raise ValueError('Refusing to publish empty catalog')
    # Preserve previously published sources on an accidental disappearance.
    prev=ROOT/'status.json'
    previous_foreground_status = None
    if prev.exists():
        old=json.loads(prev.read_text())
        check_previous_sources(old, status, conf)
        previous_foreground_status = old.get('foreground_cpu20')
    new_status={'sources':status,'component_sources':owners}
    if previous_foreground_status is not None:
        new_status['foreground_cpu20']=previous_foreground_status
    for name,obj in [('catalog.json',catalog),('status.json',new_status)]:
        p=ROOT/name; tmp=p.with_suffix('.tmp')
        tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        tmp.replace(p)
    print(json.dumps(status,indent=2))

if __name__=='__main__':
    main()
