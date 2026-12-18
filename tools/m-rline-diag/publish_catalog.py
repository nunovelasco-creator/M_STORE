#!/usr/bin/env python3
"""Advance only Redline's verified central catalog pin; leave all other entries intact."""
import hashlib
import json
import os
import sys
from pathlib import Path

SOURCE='72f9bf20bd9803c909d399a221d9d7dea19f099c'
VERSION='2.1.38'
TITLE='M_Rline Diag'
PREVIOUS='2.1.37'
PREVIOUS_SHA='19ab749de1db23834c6b4a2b2cee9604bbc00eb2efa36eb7c3fc60aabf369b29'
ICON_SHA='4007fdf88e5b609804fc6680426ba8633b4dadd9e4755eb6187f3c25aeaab5f2'
folder=Path(sys.argv[1])
def read(path): return json.loads(Path(path).read_text())
def write(path,obj): Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
data=read(folder/'catalog.json')
assert len(data['components'])==1
entry=data['components'][0]
proof=read(folder/'qualification.json')
assert entry['id']=='redline' and entry['version']==VERSION and entry['title']==TITLE
assert entry['artifact']['sha256']==sha(folder/entry['artifact']['name'])
assert entry['artifact']['size']==(folder/entry['artifact']['name']).stat().st_size
assert entry['iconSha256']==ICON_SHA==sha(folder/'redline.png')
assert proof['sourceCommit']==SOURCE and proof['artifactSha256']==entry['artifact']['sha256']
assert proof['previousArtifactSha256']==PREVIOUS_SHA and proof['resourceSettings']=={'cpuLimit':70,'priority':'PRIO_MEDIUM','backgroundPriority':150}
assert entry['requires']=={'idrive7-renderd':'2.1.19'}

catalog=read('catalog.json')
old=next(x for x in catalog['components'] if x['id']=='redline')
prepared={'name':'redline@2.1.38.tgz','size':1549021,'sha256':'0892b508274249f7bd27ec7de9b7614cb76d9f2a8f6a96c7b2874bfb2bab808e','url':'https://raw.githubusercontent.com/nunovelasco-creator/M_Redline/72f9bf20bd9803c909d399a221d9d7dea19f099c/test-builds/redline%402.1.38.tgz'}
assert old==entry or (old['version']==VERSION and old['artifact']==prepared) or (old['version']==PREVIOUS and old['artifact']['sha256']==PREVIOUS_SHA), 'Concurrent Redline update; refusing to replace'
for dep, minimum in entry['requires'].items():
    selected=next(x['version'] for x in catalog['components'] if x['id']==dep)
    assert tuple(map(int,selected.split('.'))) >= tuple(map(int,minimum.split('.')))
assert old['requires']==entry['requires'] and old['mguHmi']==entry['mguHmi']
def replace_component(obj):
    indices=[i for i,x in enumerate(obj['components']) if x['id']=='redline']
    assert len(indices)==1
    obj['components'][indices[0]]=entry
replace_component(catalog)
baseline=read('branding/launcher-standard/baseline.json')
replace_component(baseline)
evidence=read('branding/launcher-standard/evidence.json')
ev={'inputVersion':VERSION,'inputSha256':entry['artifact']['sha256'],'outputVersion':VERSION,'outputSha256':entry['artifact']['sha256'],'iconSha256':ICON_SHA,'modifiedArchiveMembers':[],'physicalValidation':'pending','note':'Built directly with the verified native 140px launcher'}
evidence['redline']=ev
sources=read('sources.json')
src=next(x for x in sources['sources'] if x.get('preferredRepo')=='nunovelasco-creator/M_Redline')
rules=src['retainedComponents']
assert len(rules)==1 and rules[0]['id']=='redline'
src.update(sourceCommit=SOURCE,retainedComponents=[{'id':'redline','version':VERSION,'sha256':entry['artifact']['sha256'],'entry':entry}],
           diagnosticQualificationRun=int(os.environ['GITHUB_RUN_ID']),diagnosticQualificationCommit=SOURCE)
for pending in sources.get('pendingApps',[]):
    if pending['id']=='redline':
        pending.update(title=TITLE,description='M_Rline Diag: experimental HUD performance test; physical validation pending.')
status=read('status.json')
status['launcher_normalization']['components']['redline']=ev
status['redline_diagnostics']={'status':'included_experimental','version':VERSION,'title':TITLE,'source_commit':SOURCE,
    'qualification_run':int(os.environ['GITHUB_RUN_ID']),'pinned_sha256':entry['artifact']['sha256'],'physical_validation':'pending','resource_settings':proof['resourceSettings'],'previous_artifact_sha256':PREVIOUS_SHA}
for p,obj in [('catalog.json',catalog),('branding/launcher-standard/baseline.json',baseline),('branding/launcher-standard/evidence.json',evidence),('sources.json',sources),('status.json',status)]:
    write(p,obj)
print('Verified catalog pin updated: '+TITLE+' '+VERSION+' — all other entries preserved')
