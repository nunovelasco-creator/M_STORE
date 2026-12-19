#!/usr/bin/env python3
"""Build private, versioned foreground-only candidates from exact catalog archives.
No publishing, no changes to main, no forced process exit, no shared runtime changes.
Physical MainApp shutdown verification is a separate mandatory gate.
"""
import argparse, copy, gzip, hashlib, io, json, re, subprocess, tarfile, tempfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / 'tools/foreground_policy'
CAP = 20
TARGETS = {'cluster_themes','edrive','service','warmup','car_vitals','dtc_scanner',
           'dyno','live_data','zf8hp','live_adjustments','sys_monitor'}
EXCLUDED = {'redline','ambient_config','m_tube_v2','m_tube','m_tube_g','m_tube_pcm','m_tube_v2_g'}
ALREADY_LOW = {'m_oem_visibility_lab'}
EXTERNAL = {'robertn_waze_cluster'}
DEFERRED = {'id7_cockpit_plus','m_vision'}
PKG='package/package.json'
SPEC='package/javascript/kit/app-spec.json'
RUNTIME='package/javascript/kit/mgu.js'
LIFECYCLE='package/javascript/kit/foreground-lifecycle.js'
LOCK='package/npm-shrinkwrap.json'
RHMI='package/rhmiData/application.json'
WIDGET='package/rhmiDataStartWidget'
STACK="    ui.rhmi.on('applicationStackChanged', (stack) => {"
STATUS="""        Promise.resolve().then(() => (shown ? app.registerHmiVisible() : app.unregisterHmiVisible()))
            .catch((e) => log.warn('hmi visible: ' + e));"""
START="""    await app.start();
    active();"""
NO_SCREEN="""    await app.start();
    await active();
    // Foreground-only candidate: do not initialise any app work for a screenless start.
    if (!app.rhmiApplication) {
        try {
            if (typeof app.registerInactive !== 'function') throw new Error('SDK registerInactive unavailable');
            await app.registerInactive();
        } catch (e) { log.warn('foreground-only screenless start: ' + e); }
        return;
    }"""
def require(condition, msg):
    if not condition: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def js(v): return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
def bump(s):
    m=re.fullmatch(r'(\d+)\.(\d+)\.(\d+)',s)
    require(m is not None, 'Unsupported baseline version: '+s)
    a,b,c=map(int,m.groups())
    return f'{a}.{b}.{c+1}'
def members(data, allow_source=False):
    out={}
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as t:
        for m in t:
            p=PurePosixPath(m.name)
            require(not p.is_absolute() and '..' not in p.parts and p.parts and
                    (p.parts[0]=='package' or (allow_source and p.parts[0] in ('src','mgu-app.json'))),
                    'Unsafe member '+m.name)
            require(m.name not in out and (m.isfile() or m.isdir()),'Unsafe/duplicate member '+m.name)
            out[m.name]=(copy.copy(m),t.extractfile(m).read() if m.isfile() else None)
    return out
def patch_runtime(raw):
    s=raw.decode()
    for anchor in (STACK,STATUS,START):
        require(s.count(anchor)==1,'Unrecognized lifecycle anchor: '+anchor[:80])
    require("app.on('shutdown'" in s,'Missing MainApp shutdown handler')
    s=s.replace(START,NO_SCREEN,1)
    s=s.replace(STACK,
        "    const foregroundLifecycle = require('./foreground-lifecycle')(app, log);\n"
        "    app.on('shutdown', () => foregroundLifecycle.close());\n"+STACK,1)
    s=s.replace(STATUS,"        foregroundLifecycle.change(shown);",1)
    return s.encode()
def patch_json(entry, n, fn):
    require(n in entry and entry[n][1] is not None,'Missing '+n)
    m,b=entry[n]; obj=json.loads(b); fn(obj); entry[n]=(m,js(obj))
def replace_version(j, key, cid, old, new, stale=False):
    found=j.get('version')
    require(j.get(key)==cid,f'Identity mismatch: {cid}: {j.get(key)!r}')
    if stale:
        # Some immutable branded releases increment package and runtime metadata without
        # incrementing the generated lock or RHMI metadata. Never change identity, and
        # only repair an older numeric version of the same major/minor.
        numeric=lambda x: isinstance(x,str) and re.fullmatch(r'\d+\.\d+\.\d+',x)
        require(numeric(found) and numeric(old),f'Invalid generated version: {cid}: {found!r}')
        parts=lambda x:tuple(map(int,x.split('.')))
        require(parts(found)[:2]==parts(old)[:2] and parts(found)<=parts(old),
                f'Unexpected generated version: {cid}: {found} vs {old}')
    else: require(found==old,f'Identity/version mismatch: {cid}: {found!r} vs {old}')
    j['version']=new
def repack(entry, data, lifecycle=None):
    cid, old=entry['id'],entry['version']
    require(cid in TARGETS,'Protected/unrecognized application: '+cid)
    require(len(data)==entry['artifact']['size'] and sha(data)==entry['artifact']['sha256'],'Baseline digest mismatch')
    new=bump(old)
    before=members(data)
    after=copy.deepcopy(before)
    def package(j):
        replace_version(j,'name',cid,old,new)
        limits=j.get('oapAppSettings')
        require(isinstance(limits,dict),'Missing OAP limits')
        previous=limits.get('cpuLimit',CAP)
        require(type(previous) is int and previous>0,'Invalid previous CPU limit')
        limits['cpuLimit']=min(previous,CAP)  # never increase a lower existing cap
        j.pop('mguAppStartType',None)
    patch_json(after,PKG,package)
    def spec(j):
        replace_version(j,'id',cid,old,new)
        if 'autostart' in j: j['autostart']=False
        if 'cpuLimit' in j: j['cpuLimit']=min(j['cpuLimit'],CAP)
        if 'startWidget' in j: j['startWidget']=None
    patch_json(after,SPEC,spec)
    patch_json(after,LOCK,lambda j:replace_version(j,'name',cid,old,new,stale=True))
    def rhmi(j): replace_version(j['application'],'name',cid,old,new,stale=True)
    patch_json(after,RHMI,rhmi)
    require(RUNTIME in after,'No recognized kit runtime')
    m,b=after[RUNTIME]; after[RUNTIME]=(m,patch_runtime(b))
    require(LIFECYCLE not in before,'Lifecycle already injected; audit required')
    li=tarfile.TarInfo(LIFECYCLE); li.mode=0o644; li.mtime=0
    after[LIFECYCLE]=(li,lifecycle if lifecycle is not None else (POLICY/'lifecycle.js').read_bytes())
    # Widgets can independently start an application, so remove their descriptors/resources.
    removed={n for n in after if n==WIDGET or n.startswith(WIDGET+'/')}
    for n in removed: del after[n]
    original_versions={'package':json.loads(before[PKG][1])['version'], 'runtime':json.loads(before[SPEC][1])['version'], 'lock':json.loads(before[LOCK][1])['version'], 'rhmi':json.loads(before[RHMI][1])['application']['version']}
    changed={PKG,SPEC,LOCK,RHMI,RUNTIME}
    require(set(before)-set(after)==removed and set(after)-set(before)=={LIFECYCLE},'Unexpected archive member delta')
    for n in set(before)&set(after)-changed: require(before[n][1]==after[n][1],'Unexpected payload change '+n)
    raw=io.BytesIO()
    with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,filename='') as g:
        with tarfile.open(fileobj=g,mode='w',format=tarfile.PAX_FORMAT) as t:
            for n,(m,b) in after.items():
                m=copy.copy(m)
                if b is None: t.addfile(m)
                else: m.size=len(b); t.addfile(m,io.BytesIO(b))
    result=raw.getvalue()
    verified=members(result)
    require(set(verified)==set(after),'Roundtrip members')
    for n,(m,b) in verified.items():
        require(b==after[n][1],'Roundtrip payload '+n)
        expected=after[n][0]
        require((m.mode,m.type,m.uid,m.gid)==(expected.mode,expected.type,expected.uid,expected.gid),'Roundtrip metadata '+n)
    return result,{'id':cid,'inputVersion':old,'candidateVersion':new,'inputSha256':sha(data),
                   'sha256':sha(result),'size':len(result),'originalVersions':original_versions,'cpuLimit':json.loads(verified[PKG][1])['oapAppSettings']['cpuLimit'],
                   'autostart':False,'widgetsRemoved':sorted(removed),'changedMembers':sorted(changed|{LIFECYCLE}),
                   'physicalValidation':'PENDING — confirm MainApp shutdown and CPU/process inactivity before publication'}
def download(entry, directory):
    u=urlparse(entry['artifact']['url']); path=u.path.split('/')
    require(u.scheme=='https' and u.netloc=='github.com' and len(path)==7 and
            path[1:5]==['nunovelasco-creator','M_STORE','releases','download'],'Unexpected asset origin')
    tag,name=map(unquote,path[5:])
    require(re.fullmatch(r'[A-Za-z0-9._+@-]+',tag) and name==entry['artifact']['name'] and '/' not in name,'Unsafe asset name')
    subprocess.run(['gh','release','download',tag,'--repo','nunovelasco-creator/M_STORE','--pattern',name,'--dir',str(directory)],check=True)
    data=(directory/name).read_bytes()
    require(len(data)==entry['artifact']['size'] and sha(data)==entry['artifact']['sha256'],'Asset integrity failure')
    return data
def validate_low(entry, data):
    archive=members(data,True)
    p=json.loads(archive[PKG][1])
    require(p.get('name')==entry['id'] and p.get('version')==entry['version'],'OEM identity mismatch')
    require(0<p['oapAppSettings']['cpuLimit']<=CAP and not p.get('mguAppStartType'),'OEM needs metadata update')
    source=archive.get('src/main.js',(None,b''))[1]
    require(b'registerInactive' in source and b'unregisterHmiVisible' in source,'OEM lifecycle not verified')
    return {'id':entry['id'],'version':entry['version'],'cpuLimit':p['oapAppSettings']['cpuLimit'],
            'autostart':False,'status':'unchanged: already lower cap and inactive reporting; physical validation pending'}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--catalog',type=Path,default=ROOT/'catalog.json')
    parser.add_argument('--out',type=Path,default=ROOT/'foreground-cpu20-dist')
    a=parser.parse_args()
    catalog=json.loads(a.catalog.read_text())
    apps={e['id']:e for e in catalog['components'] if e['kind']=='app'}
    require(TARGETS<=apps.keys(),'Catalog missing required apps')
    require(not (apps.keys()-TARGETS-EXCLUDED-ALREADY_LOW-EXTERNAL),'Unclassified catalog app: explicit review required')
    a.out.mkdir(parents=True,exist_ok=True)
    report={'scope':'candidate only, not a catalog','excluded':sorted(EXCLUDED & apps.keys()),
            'externalNeedsReview':sorted(EXTERNAL & apps.keys()),'futureUnpublished':sorted(DEFERRED),'apps':[]}
    with tempfile.TemporaryDirectory() as td:
        errors=[]
        for cid in sorted(TARGETS|ALREADY_LOW):
            print('Checking '+cid,flush=True)
            try:
                entry=apps[cid]; folder=Path(td)/cid;folder.mkdir()
                baseline=download(entry,folder)
                if cid in ALREADY_LOW:
                    report['apps'].append(validate_low(entry,baseline));continue
                candidate,ev=repack(entry,baseline)
                out=a.out/f"{cid}@{ev['candidateVersion']}.tgz";out.write_bytes(candidate)
                # syntax-check the exact modified files from the staged archive
                files=members(candidate)
                for name in (LIFECYCLE,RUNTIME):
                    f=folder/Path(name).name;f.write_bytes(files[name][1])
                    subprocess.run(['node','--check',str(f)],check=True)
                report['apps'].append(ev);print(cid,ev['candidateVersion'],ev['sha256'],flush=True)
            except Exception as exc:
                errors.append({'id':cid,'error':str(exc)})
                print(cid,'FAILED',str(exc),flush=True)
    report['errors']=errors
    (a.out/'qualification.json').write_bytes(js(report))
    require(not errors,'One or more exact packages failed qualification; see qualification.json')
if __name__=='__main__':main()
