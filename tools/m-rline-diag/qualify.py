#!/usr/bin/env python3
"""Verify the exact M_Rline Diag package and write its immutable catalog entry."""
import hashlib
import json
import sys
import tarfile
from pathlib import Path
from PIL import Image

VERSION = '2.1.38'
TITLE = 'M_Rline Diag'
SOURCE = '72f9bf20bd9803c909d399a221d9d7dea19f099c'
ICON_SHA = '4007fdf88e5b609804fc6680426ba8633b4dadd9e4755eb6187f3c25aeaab5f2'
BASE = 'https://github.com/nunovelasco-creator/M_STORE/releases/download/m-rline-diag-2.1.38/'
root = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
app = root / 'apps/redline'
package = root / 'dist' / ('redline@'+VERSION+'.tgz')
icon = app / 'icon.png'
spec = json.loads((app / 'app.json').read_text())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
assert spec['id']=='redline' and spec['version']==VERSION and spec['title']==TITLE
assert all(x.get('title',TITLE)==TITLE for x in spec.get('texts',{}).values())
assert spec['autostart'] is True
assert (spec['cpuLimit'],spec['oapPriority'],spec['oapBackgroundPriority'])==(70,'PRIO_MEDIUM',150)
assert spec['mguHmi']==['ID7','ID8']
assert spec['requires']=={'idrive7-renderd':'2.1.15'}
assert sha(icon)==ICON_SHA and Image.open(icon).size==(140,140)
transport = next(s for s in spec['settings'] if s['key']=='mHudTransport')
assert transport['default']=='lossless' and [o[0] for o in transport['options']]==['classic','lossless']
with tarfile.open(package,'r:gz') as t:
    names=set(t.getnames())
    assert not any('/node_modules/oap-sdk' in n for n in names)
    assert 'package/LICENSE' in names and 'package/LICENSE-MPL-2.0.txt' in names
    for module in ('m-hud-diagnostics.js','m-pacing.js','m-lossless-delta.js','hud.js'):
        assert t.extractfile('package/javascript/'+module).read()==(app/module).read_bytes()
    main=(app/'main.js').read_bytes()
    installed=t.extractfile('package/javascript/app.js').read()
    assert installed.endswith(main)
    assert all(line.startswith(b'// ') for line in installed[:-len(main)].splitlines()), 'Only localization credits may prefix main.js'
    assert t.extractfile('package/rhmiData/variantGroups/Common/images/redline_icon.png').read()==icon.read_bytes()
    p=json.load(t.extractfile('package/package.json'))
    assert p['name']=='redline' and p['version']==VERSION and p['mguAppStartType']=='autostart'
    assert {k:p['oapAppSettings'][k] for k in ('cpuLimit','priority','backgroundPriority')}=={'cpuLimit':70,'priority':'PRIO_MEDIUM','backgroundPriority':150}
    runtime=json.load(t.extractfile('package/javascript/kit/app-spec.json'))
    assert runtime['id']=='redline' and runtime['title']==TITLE and runtime['version']==VERSION
    rhmi=json.load(t.extractfile('package/rhmiData/application.json'))['application']
    assert rhmi['name']=='redline' and rhmi['version']==VERSION
    text_id=rhmi['entryPoints'][0]['textId']
    assert json.load(t.extractfile('package/rhmiData/variantGroups/Common/texts/en_GB.json'))[text_id]==TITLE
# Qualify strictly against the exact served 2.1.37 build.
previous=Path(sys.argv[3])
assert sha(previous)=='19ab749de1db23834c6b4a2b2cee9604bbc00eb2efa36eb7c3fc60aabf369b29'
def files(path):
    with tarfile.open(path,'r:gz') as archive:
        return {m.name:archive.extractfile(m).read() for m in archive if m.isfile()}
before,after=files(previous),files(package)
assert set(before)==set(after)
metadata={'package/package.json','package/npm-shrinkwrap.json','package/javascript/kit/app-spec.json','package/rhmiData/application.json'}
modules={'package/javascript/'+m for m in ('app.js','hud.js','m-hud-diagnostics.js','m-lossless-delta.js')}
changed={name for name in before if before[name]!=after[name]}
assert changed==metadata|modules, (changed,metadata|modules)
for name in metadata:
    old,new=json.loads(before[name]),json.loads(after[name])
    obj=old['application'] if name.endswith('/application.json') else old
    assert obj['version']=='2.1.37', (name,obj['version'])
    obj['version']=VERSION
    assert old==new, name
print('Only approved HUD modules and version metadata changed.')
import shutil
shutil.copyfile(package,out/package.name)
shutil.copyfile(icon,out/'redline.png')
entry={'id':'redline','kind':'app','title':TITLE,'version':VERSION,
       'description':spec['description']+' | Experimental HUD performance test with bounded drawing-options cache and exact Lossless delta reuse. Resource settings unchanged. Physical validation pending; test stationary first.',
       'author':'cauliflowermossgrape and contributors; M_Redline adaptations by nunovelasco-creator',
       'requires':{'idrive7-renderd':'2.1.19'},'mguHmi':spec['mguHmi'],'uninstallable':True,'texts':spec.get('texts',{}),
       'artifact':{'name':package.name,'size':package.stat().st_size,'sha256':sha(package),'url':BASE+'redline%402.1.38.tgz'},
       'icon':BASE+'redline.png','iconSha256':sha(icon)}
(out/'catalog.json').write_text(json.dumps({'schema':2,'components':[entry]},indent=2,ensure_ascii=False)+'\n')
(out/'qualification.json').write_text(json.dumps({'sourceCommit':SOURCE,'version':VERSION,'title':TITLE,'artifactSha256':entry['artifact']['sha256'],'iconSha256':ICON_SHA,'physicalValidation':'pending','previousArtifactSha256':'19ab749de1db23834c6b4a2b2cee9604bbc00eb2efa36eb7c3fc60aabf369b29','resourceSettings':{'cpuLimit':70,'priority':'PRIO_MEDIUM','backgroundPriority':150},'modifiedArchiveMembers':sorted(changed)},indent=2)+'\n')
print('M_Rline Diag: archive, ID, title, version, native artwork, autostart, transport and diagnostics verified')
