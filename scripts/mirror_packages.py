#!/usr/bin/env python3
"""Mirror verified release binaries into an immutable-by-convention M_STORE snapshot."""
import hashlib
import json
import os
import subprocess
import tempfile
import urllib.parse
from pathlib import Path
from sync_catalog import read_url, verify_asset, HEX

ROOT=Path(__file__).resolve().parents[1]
REPO='nunovelasco-creator/M_STORE'
LIMIT=200*1024*1024

def gh(*args):
    return subprocess.check_output(['gh',*args],text=True).strip()

def asset_url(tag,name):
    return 'https://github.com/'+REPO+'/releases/download/'+tag+'/'+urllib.parse.quote(name,safe='')

def main():
    if os.environ.get('GITHUB_REPOSITORY')!=REPO:
        raise ValueError('Refusing to mirror to another repository')
    path=ROOT/'catalog.json'
    data=json.loads(path.read_text())
    # Pending entries do not change the binary snapshot.
    payload=json.dumps(data['components'],sort_keys=True,separators=(',',':')).encode()
    tag='packages-'+hashlib.sha256(payload).hexdigest()[:20]
    wanted={}
    for c in data['components']:
        art=c['artifact']
        wanted[art['name']]=(art['url'],art['sha256'],art['size'])
        if c.get('icon') and c.get('iconSha256'):
            name='icon-'+c['iconSha256']+'.png'
            wanted[name]=(c['icon'],c['iconSha256'],None)
    releases=gh('api','repos/'+REPO+'/releases?per_page=100','--paginate','--slurp')
    found=next((x for page in json.loads(releases) for x in page if x.get('tag_name')==tag),None)
    if found is None:
        gh('release','create',tag,'--repo',REPO,'--target','main','--title','M_STORE package snapshot '+tag[9:],
            '--notes','Verified unmodified public release artifacts. Original source projects and licenses: '+', '.join(sorted({urllib.parse.urlparse(v[0]).path.split('/releases/')[0] for v in wanted.values()}))+'.',
            '--latest=false')
    existing=json.loads(gh('api','repos/'+REPO+'/releases/tags/'+tag))
    indexed={a['name']:a for a in existing['assets']}
    with tempfile.TemporaryDirectory() as td:
        for name,(url,sha,size) in sorted(wanted.items()):
            if Path(name).name!=name or not HEX.fullmatch(sha):
                raise ValueError('Invalid mirror name or digest')
            if name in indexed:
                verify_asset(indexed[name],sha,size)
                continue
            cap=128*1024 if name.endswith('.png') else LIMIT
            if size is not None and size>cap:
                raise ValueError('Package exceeds mirror cap')
            blob=read_url(url,cap)
            if hashlib.sha256(blob).hexdigest()!=sha or (size is not None and len(blob)!=size):
                raise ValueError('Downloaded bytes do not match verified upstream metadata: '+name)
            file=Path(td)/name
            file.write_bytes(blob)
            gh('release','upload',tag,str(file),'--repo',REPO)
    release=json.loads(gh('api','repos/'+REPO+'/releases/tags/'+tag))
    indexed={a['name']:a for a in release['assets']}
    for name,(url,sha,size) in wanted.items():
        verify_asset(indexed[name],sha,size)
    for c in data['components']:
        art=c['artifact']
        art['url']=indexed[art['name']]['browser_download_url']
        if c.get('icon') and c.get('iconSha256'):
            c['icon']=indexed['icon-'+c['iconSha256']+'.png']['browser_download_url']
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    tmp.replace(path)
    print('Verified mirror snapshot: '+tag)

if __name__=='__main__':
    main()
