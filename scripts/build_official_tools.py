"""Build official source-tree tool candidates without publishing them."""
import hashlib
import io
import json
import tarfile
import gzip
from pathlib import Path, PurePosixPath
from sync_catalog import read_url

UPSTREAM='cauliflowermossgrape/idrive7-apps'
COMMIT='f4390c44b0ef2a6fd48a4ea2f3a2002b9f58ab80'
TOOLS={'idrive7-renderd':('kit/renderd/prebuilt','2.1.19'),
       'mgu-inputgate':('kit/renderd/inputgate/tool','1.2.2')}

def safe(name):
    p=PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name:
        raise ValueError('Unsafe path: '+name)
    return name

def build(cid, folder, version, output):
    def get(name):
        return read_url('https://raw.githubusercontent.com/'+UPSTREAM+'/'+COMMIT+'/'+folder+'/'+safe(name),64*1024*1024)
    manifest=json.loads(get('component.json'))
    if (manifest['id'],manifest['version'],manifest['kind'])!=(cid,version,'tool') or manifest.get('build'):
        raise ValueError('Unexpected official manifest')
    entries={}
    def put(name,data,mode):
        if name in entries: raise ValueError('Duplicate '+name)
        entries[safe(name)]=(data,mode)
    for f in manifest.get('files',[]):
        data=get(f.pop('from',f['path']))
        put('files/'+f['path'],data,int(f['mode'],8))
        f['sha256']=hashlib.sha256(data).hexdigest()
    for u in manifest.get('units',[]):
        put('units/'+u['name'],get(u.pop('from',u['name'])),0o644)
    for d in manifest.get('dropins',[]):
        put('dropins/'+d['unit']+'.d/'+d['name'],get(d.pop('from',d['name'])),0o644)
    put('component.json',(json.dumps(manifest,indent=2)+'\n').encode(),0o644)
    target=output/(cid+'@'+version+'.tgz')
    with target.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as gz:
            with tarfile.open(fileobj=gz,mode='w') as tar:
                for name,(data,mode) in sorted(entries.items()):
                    info=tarfile.TarInfo(name); info.size=len(data); info.mode=mode
                    tar.addfile(info,io.BytesIO(data))
    with tarfile.open(target,'r:gz') as tar:
        for f in manifest.get('files',[]):
            assert hashlib.sha256(tar.extractfile('files/'+f['path']).read()).hexdigest()==f['sha256']
    return {'id':cid,'version':version,'source':UPSTREAM,'commit':COMMIT,'requires':manifest.get('requires',{}),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'size':target.stat().st_size}

if __name__=='__main__':
    output=Path('official-candidates'); output.mkdir(exist_ok=True)
    records=[build(cid,folder,version,output) for cid,(folder,version) in TOOLS.items()]
    (output/'provenance.json').write_text(json.dumps(records,indent=2)+'\n')
    print(json.dumps(records,indent=2))
