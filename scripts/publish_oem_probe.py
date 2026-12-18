#!/usr/bin/env python3
"""Build and publish the owner-approved, read-only ID7 diagnostic tool."""
import copy
import gzip
import hashlib
import io
import json
import os
import subprocess
import tarfile
import tempfile
from pathlib import Path
from sync_catalog import api, verify_asset, read_url

ROOT=Path(__file__).resolve().parents[1]
REPO='nunovelasco-creator/M_STORE'
CID='m-oem-probe'
VERSION='0.3.0'
TAG='m-oem-probe-0.3.0'
SRC=ROOT/'tools/oem_app_manager'
NAME=CID+'@'+VERSION+'.tgz'
def digest(data):
    return hashlib.sha256(data).hexdigest()
def gh(*args):
    return subprocess.check_output(['gh',*args,'--repo',REPO],text=True).strip()
def pack():
    c=json.loads((SRC/'component.json').read_text())
    if (c['id'],c['kind'],c['version'],c['mguHmi'])!=(CID,'tool',VERSION,['ID7']):
        raise ValueError('Unapproved tool identity')
    if c['activate']!=['node','probe.js','scan'] or c['deactivate']!=['node','probe.js','clear'] or any(c[k] for k in ('units','enable','recmgr','restart')):
        raise ValueError('Unexpected tool hooks or services')
    if c['requires']!={'mgu-deploy':'0.7.0'}:
        raise ValueError('Unexpected dependency contract')
    if c['files']!=[{'path':'inventory.js','mode':'0644'},{'path':'probe.js','mode':'0644'}]:
        raise ValueError('Unexpected payload')
    entries={}
    for f in c['files']:
        data=(SRC/f['path']).read_bytes()
        f['sha256']=digest(data)
        entries['files/'+f['path']]=data
    entries['component.json']=(json.dumps(c,indent=2)+'\n').encode()
    raw=io.BytesIO()
    with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') as gz:
        with tarfile.open(fileobj=gz,mode='w',format=tarfile.USTAR_FORMAT) as tar:
            for name,data in sorted(entries.items()):
                info=tarfile.TarInfo(name)
                info.size=len(data); info.mode=0o644; info.mtime=0
                tar.addfile(info,io.BytesIO(data))
    payload=raw.getvalue()
    with tarfile.open(fileobj=io.BytesIO(payload),mode='r:gz') as tar:
        if sorted(tar.getnames())!=sorted(entries):
            raise ValueError('Package membership mismatch')
        for name,data in entries.items():
            if tar.extractfile(name).read()!=data:
                raise ValueError('Package content mismatch: '+name)
    return c,payload
def main():
    if os.environ.get('GITHUB_REPOSITORY')!=REPO or os.environ.get('GITHUB_REF')!='refs/heads/main':
        raise ValueError('Publication restricted to M_STORE main')
    for f in ('inventory.js','probe.js','test.js'):
        subprocess.run(['node','--check',str(SRC/f)],check=True)
    subprocess.run(['node',str(SRC/'test.js')],check=True)
    c,blob=pack()
    sha=digest(blob)
    path=ROOT/'catalog.json'; status_path=ROOT/'status.json'
    data=json.loads(path.read_text()); status=json.loads(status_path.read_text())
    if any(x['id']==CID for x in data['components']):
        raise ValueError('Unexpected existing probe from stable feed')
    prior=json.loads(Path(os.environ['M_STORE_PREVIOUS_CATALOG']).read_text())
    old=next((x for x in prior['components'] if x['id']==CID),None)
    if old and (old['version'] not in ('0.1.0','0.2.0',VERSION) or (old['version']==VERSION and old['artifact']['sha256']!=sha)):
        raise ValueError('Refusing to change an existing probe binary/version')
    with tempfile.TemporaryDirectory() as td:
        file=Path(td)/NAME; file.write_bytes(blob)
        check=subprocess.run(['gh','release','view',TAG,'--repo',REPO],capture_output=True)
        if check.returncode:
            gh('release','create',TAG,'--target',os.environ['GITHUB_SHA'],'--title','M_OEM Probe 0.3.0 (experimental read-only)','--notes','Owner-approved diagnostic only. Fixture tests passed; physical MGU validation pending. No OEM visibility changes. Source: '+os.environ['GITHUB_SHA'],'--latest=false')
        release=api(REPO+'/releases/tags/'+TAG)
        if release.get('draft') or release.get('prerelease'):
            raise ValueError('Release not published')
        a=next((a for a in release['assets'] if a['name']==NAME),None)
        if a is None:
            gh('release','upload',TAG,str(file))
            release=api(REPO+'/releases/tags/'+TAG)
            a=next(a for a in release['assets'] if a['name']==NAME)
        verify_asset(a,sha,len(blob))
        if read_url(a['browser_download_url'],1024*1024)!=blob:
            raise ValueError('Published bytes mismatch')
    entry={k:copy.deepcopy(c[k]) for k in ('id','kind','title','description','version','mguHmi','requires')}
    entry.update(optional=True,uninstallable=True,artifact={'name':NAME,'size':len(blob),'sha256':sha,'url':a['browser_download_url']})
    data['components'].append(entry)
    data['offers']=[x for x in data.get('offers',[]) if x['id']!=CID]
    status['component_sources'][CID]=REPO
    status['oem_probe']={'version':VERSION,'source_commit':os.environ['GITHUB_SHA'],'sha256':sha,'qualification_run':os.environ['GITHUB_RUN_ID'],'fixture_tests':'passed','physical_validation':'pending','mode':'read-only'}
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    status_path.write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n')
    print('Verified OEM probe: '+sha)
if __name__=='__main__':
    main()
