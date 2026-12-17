#!/usr/bin/env python3
"""Verify the approved Store artwork and compare source archives exactly."""
import hashlib, json, pathlib, shutil, struct, subprocess, sys, tarfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
P=json.loads((ROOT/'branding/store-app/plan.json').read_text())
def sha(b): return hashlib.sha256(b).hexdigest()
def git(repo,*args): return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
def overlay(repo):
    assert git(repo,'rev-parse','HEAD')==P['commit']
    # Upstream's own build regenerates the renderer client at this pinned SHA.
    generated='apps/robertn_store/lib/mgu_render_client.js'
    changed=git(repo,'diff','--name-only').splitlines()
    assert set(changed)<= {generated},changed
    if generated in changed:
        assert (repo/generated).read_bytes()==(repo/'native/mgu-render/js/mgu_render_client.js').read_bytes()
    icon=(ROOT/P['iconSource']).read_bytes()
    assert sha(icon)==P['iconSha256']
    assert len(icon)<=128*1024 and icon[:8]==b'\x89PNG\r\n\x1a\n'
    assert struct.unpack('>II',icon[16:24])==tuple(P['resolution']) and icon[25]==6
    target=repo/P['iconTarget']
    assert target.is_file() and target.read_bytes()!=icon
    app=json.loads((repo/'apps/robertn_store/mgu-app.json').read_text())
    assert (app['id'],app['version'])==(P['technicalId'],P['version'])
    shutil.copyfile(ROOT/P['iconSource'],target)
    generated='apps/robertn_store/lib/mgu_render_client.js'
    changed=set(git(repo,'diff','--name-only').splitlines())
    assert P['iconTarget'] in changed and changed<={P['iconTarget'],generated},changed
    if generated in changed:
        assert (repo/generated).read_bytes()==(repo/'native/mgu-render/js/mgu_render_client.js').read_bytes()
def inventory(path):
    result={}
    with tarfile.open(path,'r:gz') as t:
        for m in t:
            assert m.name not in result and m.isfile(),m.name
            result[m.name]=(m.mode,sha(t.extractfile(m).read()))
    return result
def compare(before,after,repo,out):
    a,b=inventory(before),inventory(after)
    rel=P['iconTarget'].removeprefix('apps/robertn_store/')
    assert set(a)==set(b)
    assert [k for k in sorted(a) if a[k]!=b[k]]==[rel]
    assert b[rel][1]==P['iconSha256'] and a[rel][0]==b[rel][0]
    generated='apps/robertn_store/lib/mgu_render_client.js'
    changed=set(git(repo,'diff','--name-only').splitlines())
    assert P['iconTarget'] in changed and changed<={P['iconTarget'],generated},changed
    if generated in changed:
        assert (repo/generated).read_bytes()==(repo/'native/mgu-render/js/mgu_render_client.js').read_bytes()
    out.write_text(json.dumps({'upstream':P['commit'],'version':P['version'],'id':P['technicalId'],'changedArchiveMembers':[rel],'unchangedArchiveMembers':len(a)-1,'iconSha256':P['iconSha256'],'sourceArchiveSha256':sha(after.read_bytes()),'physicalMguValidated':False,'publicationApproved':False},indent=2)+'\n')
    print('PASS: all source archive members except the approved launcher PNG are byte-identical.')
if __name__=='__main__':
    if sys.argv[1]=='overlay': overlay(pathlib.Path(sys.argv[2]))
    elif sys.argv[1]=='compare': compare(*map(pathlib.Path,sys.argv[2:]))
    else: raise SystemExit('Unknown command')
