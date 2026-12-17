"""Exercise JavaScript from the exact published packages with pinned upstream host tests.

This does not execute the ARM renderer or BMW services and is not on-car evidence.
"""
import hashlib
import io
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path, PurePosixPath
from qualify_shared_renderer_apps import CANDIDATES, identity, read_url

UPSTREAM='24afb6465027f4b4cb342251ae7ae306c8643086'
TESTS={
    'dyno':['test_dyno.js'],
    'ambient_config':['test_ambient_config.js','test_ambient_lamps.js','test_ambient_lever.js',
                      'test_ambient_others.js','test_ambient_rgb.js','test_ambient_strobe.js','test_panic.js'],
    'live_data':['test_live_data.js'],
}

def run(*args, cwd=None):
    subprocess.run(args,cwd=cwd,check=True,timeout=240)

def overlay(entry, root):
    cid=entry['id']
    art=entry['artifact']
    data=read_url(art['url'],art['size']+1)
    if len(data)!=art['size'] or hashlib.sha256(data).hexdigest()!=art['sha256']:
        raise ValueError('Package bytes changed: '+cid)
    copied=[]
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as archive:
        manifest=json.load(archive.extractfile('package/package.json'))
        if (manifest['name'],manifest['version'])!=(cid,entry['version']):
            raise ValueError('Package manifest mismatch')
        for member in archive:
            p=PurePosixPath(member.name)
            if p.parts[:2]!=('package','javascript') or p.suffix!='.js':
                continue
            if not member.isfile() or '..' in p.parts:
                raise ValueError('Unsafe JavaScript archive member')
            rel=p.parts[2:]
            if not rel:
                continue
            if rel[0]=='kit':
                dest=root.joinpath('kit','runtime',*rel[1:])
            else:
                dest=root.joinpath('apps',cid,*(['main.js'] if rel==('app.js',) else rel))
            # All executable files must remain within the temporary worktree.
            if not dest.resolve().is_relative_to(root.resolve()) or dest.is_symlink():
                raise ValueError('Unsafe test destination')
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(archive.extractfile(member).read())
            copied.append(dest)
        if root/'apps'/cid/'main.js' not in copied or not any(root/'kit'/'runtime' in x.parents for x in copied):
            raise ValueError('Missing app entry or bundled runtime')
    for f in copied:
        run('node','--check',str(f))
    return len(copied)

def main():
    catalog=json.loads(Path('shared-renderer-candidate.json').read_text())
    index={c['id']:c for c in catalog['components']}
    report={'scope':'host regression against exact app JavaScript and bundled JS runtime',
            'native_renderer_execution':'not tested','physical_MGU_validation':'pending','publishable':False,
            'upstream_test_commit':UPSTREAM,'apps':{}}
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)/'upstream'
        run('git','clone','--quiet','--filter=blob:none','https://github.com/cauliflowermossgrape/idrive7-apps.git',str(base))
        run('git','-C',str(base),'checkout','--detach',UPSTREAM)
        for cid,(_,v,digest,_) in CANDIDATES.items():
            entry=index[cid]
            if identity(entry)!=(v,digest):
                raise ValueError('Candidate identity changed')
            work=Path(tmp)/cid
            run('git','-C',str(base),'worktree','add','--detach',str(work),UPSTREAM)
            count=overlay(entry,work)
            for test in TESTS[cid]:
                run('node',str(work/'kit'/'tools'/test),cwd=work)
            report['apps'][cid]={'version':v,'sha256':digest,'javascript_files_checked':count,'tests':TESTS[cid],'result':'success'}
    Path('shared-renderer-host-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    main()
