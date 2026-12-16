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
    if release.get('draft') or release.get('prerelease'):
        raise ValueError('Not a published stable catalog release: '+repo+'/'+tag)
    return {a['name']:a for a in release.get('assets',[]) if a.get('state')=='uploaded'}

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
                   and rule.get('mode') in (None, 'upgrade-runtime')
                   and set(rule.get('existing',[]))==left[k] and set(rule.get('incoming',[]))==right[k]
                   and any(c['id']==k and c['kind']=='tool' and c['version']==max(right[k],key=version_tuple) for c in entries)
                   for rule in reviewed):
                allowed.append(k)
        # Explicitly reviewed lower minima may reuse an already selected runtime.
        # Never accept a second runtime artifact or an incoming higher minimum here.
        for k in conflicts:
            if k in allowed:
                continue
            if any(rule.get('source')==repo and rule.get('runtime')==k
                   and rule.get('mode')=='reuse-higher-minimum'
                   and set(rule.get('existing',[]))==left[k]
                   and set(rule.get('incoming',[]))==right[k]
                   and max(right[k],key=version_tuple) < max(left[k],key=version_tuple)
                   and not any(c['id']==k for c in entries)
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
                if entry['id']=='id7_cockpit_plus':
                    entry['description']=entry.get('description','')+' | Shared renderer 2.9.11: test parked; simultaneous M_Tube overlays unverified.'
    return {'schema':2,'components':sorted(result.values(),key=lambda c:(c['kind']!='tool',c['id']))},statuses,owners

def dependency_audit(components):
    """Report unresolved transitive requirements and cycles without assuming installed tools."""
    index={c['id']:c for c in components}
    issues={}
    def visit(cid, trail, found):
        if cid in trail:
            found.add('cycle: '+' -> '.join(trail+[cid]))
            return
        for dep,minimum in index[cid].get('requires',{}).items():
            if dep not in index:
                found.add(dep+' >= '+minimum+' (missing)')
            elif version_tuple(index[dep]['version']) < version_tuple(minimum):
                found.add(dep+' >= '+minimum+' (insufficient version)')
            else:
                visit(dep,trail+[cid],found)
    for cid in sorted(index):
        found=set()
        visit(cid,[],found)
        if found:
            issues[cid]=sorted(found)
    return issues

def official_release_candidates():
    """Verify pinned official release bytes; candidate catalog only."""
    registry=json.loads((ROOT/'official-dependencies.json').read_text())
    entries=[]
    for cid, spec in registry['dependencies'].items():
        if spec.get('distribution')!='release':
            continue
        repo=spec['repo']
        if repo!='robertnisipeanu/mgu-store' or cid not in ('mgu-python','mgu-deploy'):
            raise ValueError('Unapproved official dependency: '+cid)
        tag=spec['candidateTag']
        version=tag.removeprefix(cid+'@')
        if not VER.fullmatch(version) or spec['candidateAsset']!=tag+'.tgz':
            raise ValueError('Invalid official identity: '+cid)
        asset=resolve_asset(repo,spec['url'],spec['candidateAsset'],{})
        verify_asset(asset,spec['sha256'],spec['size'])
        data=read_url(asset['browser_download_url'],spec['size'])
        if len(data)!=spec['size'] or hashlib.sha256(data).hexdigest()!=spec['sha256']:
            raise ValueError('Official package bytes differ: '+cid)
        entries.append({'id':cid,'kind':'tool','version':version,'title':cid,
            'artifact':{'name':asset['name'],'url':asset['browser_download_url'],
                        'sha256':spec['sha256'],'size':spec['size']},
            'mguHmi':['ID7'],'description':'Official dependency; candidate qualification only'})
    return entries

def main():
    conf=json.loads((ROOT/'sources.json').read_text())
    loaded=[]
    for src in conf['sources']:
        repo=src['repo']
        entries=load_source(repo,src['catalogTag']) if src.get('catalogTag') else load_source(repo)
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
    if os.environ.get('M_STORE_OFFICIAL_CANDIDATE')=='1':
        for entry in official_release_candidates():
            if any(c['id']==entry['id'] for c in catalog['components']):
                raise ValueError('Duplicate official dependency: '+entry['id'])
            catalog['components'].append(entry)
            owners[entry['id']]='robertnisipeanu/mgu-store'
    # Pending apps are visible without an installable artifact; no license or payment implied.
    ids={c['id'] for c in catalog['components']}
    catalog['offers']=[]
    for app in conf.get('pendingApps',[]):
        if app['id'] not in ids:
            state=status.get(app['repo'],{}).get('status','pending release catalog')
            catalog['offers'].append({'id':app['id'],'kind':'app','title':app['title'],
                'description':app['description'],'mguHmi':['ID7'],
                'status':'Renderer compatibility review' if state.startswith('blocked:') else 'Preparing release package'})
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
    if prev.exists():
        old=json.loads(prev.read_text())
        for repo,st in old.get('sources',{}).items():
            if st.get('status')=='included' and status.get(repo,{}).get('status')!='included':
                raise ValueError('Previously included source no longer eligible: '+repo)
    for name,obj in [('catalog.json',catalog),('status.json',{'sources':status,'component_sources':owners,'dependency_audit':dependency_audit(catalog['components'])})]:
        p=ROOT/name; tmp=p.with_suffix('.tmp')
        tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        tmp.replace(p)
    print(json.dumps(status,indent=2))

if __name__=='__main__':
    main()
