"""Qualify the published M_Dyno icon-only update without replacing shared runtimes."""
import hashlib,io,json,tarfile,tempfile
from pathlib import Path
from sync_catalog import load_source,read_url
from qualify_shared_renderer_apps import verify_bytes,identity,RUNTIMES
from test_shared_renderer_host import overlay,run
from include_experimental import validate_dependencies,validate_no_downgrade
OLD=('1.7.1','d3550d7e57819a820d2a7ad4baba62a36388aee813fd0b25e588aaa0eaf3d498')
NEW=('1.7.2','840c209ab33178660e3a1d554237933ea817376ff2fb53d89106d03f9b4cc494')
UPSTREAM='24afb6465027f4b4cb342251ae7ae306c8643086'
def archive_files(entry):
    a=entry['artifact']
    data=read_url(a['url'],a['size']+1)
    assert len(data)==a['size'] and hashlib.sha256(data).hexdigest()==a['sha256']
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
        files={m.name:t.extractfile(m).read() for m in t if m.isfile()}
    return files
def main():
    cat=json.loads(Path('catalog.json').read_text())
    idx={c['id']:c for c in cat['components']}
    old=idx['dyno']; assert identity(old)==OLD
    source=load_source('nunovelasco-creator/M_Dyno')
    assert len(source)==1
    new=source[0]
    assert new['id']=='dyno' and new['kind']=='app' and identity(new)==NEW
    assert old.get('requires')==new.get('requires') and old['mguHmi']==new['mguHmi']
    assert new['iconSha256']=='987a228acb8d973cef4fffda6b1a68babdb487855094b376df844135cb19ed73'
    runtimes={}
    for cid,pin in RUNTIMES.items():
        tool=idx[cid]; assert tool['kind']=='tool' and identity(tool)==pin
        runtimes[cid]={'version':pin[0],'sha256':pin[1],'bytes_verified':verify_bytes(tool)}
    prev,cur=archive_files(old),archive_files(new)
    assert set(prev)==set(cur)
    js=[n for n in prev if n.endswith('.js')]
    assert js and all(prev[n]==cur[n] for n in js), 'Executable JavaScript changed'
    icon='package/rhmiData/variantGroups/Common/images/dyno_icon.png'
    assert prev[icon]!=cur[icon] and hashlib.sha256(cur[icon]).hexdigest()==new['iconSha256']
    changes=[n for n in prev if prev[n]!=cur[n]]
    # Version fields and generated RHMI metadata may change, but no other executable or native binary.
    assert all(n==icon or n.endswith(('.json','.xml','.txt')) for n in changes),changes
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)/'upstream'
        run('git','clone','--quiet','--filter=blob:none','https://github.com/cauliflowermossgrape/idrive7-apps.git',str(work))
        run('git','-C',str(work),'checkout','--detach',UPSTREAM)
        count=overlay(new,work)
        run('node',str(work/'kit/tools/test_dyno.js'),cwd=work)
    idx['dyno']=new
    validate_dependencies(list(idx.values()))
    validate_no_downgrade(list(idx.values()),cat['components'],set())
    report={'id':'dyno','version':NEW[0],'sha256':NEW[1],'previous':OLD,'runtimes':runtimes,'unchanged_javascript_files':len(js),'host_test_files_checked':count,'changed_files':changes,'native_runtime_execution':'not tested','physical_MGU_validation':'pending','result':'success'}
    Path('dyno-upgrade-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
