import copy
import hashlib
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from dependency_evidence import approve, expected_report, verify_report
from stage_dependencies import stage_catalog
from dependency_rollback import snapshot, restore

def component(cid,version='1.0.0',kind='tool',requires=None,sha='a'):
    return {'id':cid,'kind':kind,'version':version,'requires':requires or {},'mguHmi':['ID7'],
            'artifact':{'name':cid+'@'+version+'.tgz','sha256':sha*64,'size':42,'url':'https://github.com/x/y'}}

class EvidenceTests(unittest.TestCase):
    """Synthetic API fixtures verify rejection logic; they are not target evidence."""
    def setUp(self):
        self.base=component('m-tube-player')
        self.tool=component('bridge',requires={'m-tube-player':'1.0.0'})
        self.app=component('app',kind='app',requires={'bridge':'1.0.0'})
        self.current=[self.base,self.tool,self.app]
        self.new=component('m-tube-player','1.1.0',sha='b')
        self.source='nunovelasco-creator/M_Tube'
        self.qrepo='owner/fixture'
        self.sha='c'*40
        self.record={'repo':self.source,'id':self.new['id'],'version':self.new['version'],
                     'sha256':self.new['artifact']['sha256'],'qualification_repo':self.qrepo,'run_id':11,'artifact_id':22}
        self.policy={'repo':self.qrepo,'head_sha':self.sha,'workflow_id':1,'path':'.github/workflows/mgu.yml',
                     'branch':'approved','job':'target','runner_labels':['self-hosted','mgu-id7'],
                     'required_steps':['Run native tests']}
        self.run={'id':11,'head_sha':self.sha,'workflow_id':1,'path':self.policy['path'],'head_branch':'approved',
                  'run_attempt':1,'status':'completed','conclusion':'success','event':'workflow_dispatch',
                  'repository':{'full_name':self.qrepo},'head_repository':{'full_name':self.qrepo}}
        self.jobs={'total_count':1,'jobs':[{'name':'target','run_id':11,'conclusion':'success',
                   'labels':['self-hosted','mgu-id7'],'steps':[{'name':'Run native tests','conclusion':'success'}]}]}
        expected=expected_report(self.current,self.source,self.new)
        self.report={'qualification':expected,'run_id':11,'head_sha':self.sha,'scope':'target_runtime','target':'MGU-ID7',
                     'results':{cid:{'observed_environment':env,'tests':{'exact_artifact_integrity':'success',
                                         'target_runtime_regression':'success'}} for cid,env in expected['consumers'].items()}}
    def fixtures(self,bad_digest=False):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as archive:
            archive.writestr('target-evidence.json',json.dumps(self.report))
        data=buf.getvalue()
        meta={'id':22,'name':'dependency-target-evidence','expired':False,'size_in_bytes':len(data),
              'digest':'sha256:'+('0'*64 if bad_digest else hashlib.sha256(data).hexdigest()),
              'workflow_run':{'id':11,'head_sha':self.sha,'head_branch':'approved'}}
        def get(path):
            return {'owner/fixture/actions/runs/11':self.run,
                    'owner/fixture/actions/runs/11/attempts/1/jobs?per_page=100':self.jobs,
                    'owner/fixture/actions/artifacts/22':meta}[path]
        return get,lambda *_:data
    def check(self,bad_digest=False):
        get,download=self.fixtures(bad_digest)
        return approve(self.current,self.source,self.new,self.record,get=get,download=download,policies=[self.policy])
    def test_pinned_workflow_fixture_and_full_environment(self):
        self.assertEqual(self.check()['head_sha'],self.sha)
        self.assertEqual(set(self.report['qualification']['consumers']),{'app','bridge'})
    def test_no_production_trust_configured(self):
        with self.assertRaisesRegex(ValueError,'No approved target'):
            approve(self.current,self.source,self.new,self.record)
    def test_reject_changed_workflow(self):
        self.run['head_sha']='d'*40
        with self.assertRaisesRegex(ValueError,'Untrusted'):
            self.check()
    def test_reject_rerun(self):
        self.run['run_attempt']=2
        with self.assertRaisesRegex(ValueError,'run not successful'):
            self.check()
    def test_reject_host_runner(self):
        self.jobs['jobs'][0]['labels']=['ubuntu-latest']
        with self.assertRaisesRegex(ValueError,'target runner'):
            self.check()
    def test_reject_skipped_step(self):
        self.jobs['jobs'][0]['steps'][0]['conclusion']='skipped'
        with self.assertRaisesRegex(ValueError,'steps not successful'):
            self.check()
    def test_reject_tampered_zip(self):
        with self.assertRaisesRegex(ValueError,'digest mismatch'):
            self.check(True)
    def test_reject_missing_transitive_consumer(self):
        self.report['results'].pop('app')
        with self.assertRaisesRegex(ValueError,'consumer coverage'):
            self.check()
    def test_reject_old_runtime_observation(self):
        self.report['results']['app']['observed_environment']=copy.deepcopy(self.report['results']['app']['observed_environment'])
        self.report['results']['app']['observed_environment']['m-tube-player']['sha256']='a'*64
        with self.assertRaisesRegex(ValueError,'Wrong observed environment'):
            self.check()
    def test_reject_host_scope(self):
        self.report['scope']='host'
        with self.assertRaisesRegex(ValueError,'No target-runtime evidence'):
            self.check()
    def test_reject_concurrent_consumer_change(self):
        self.current[-1]['artifact']['sha256']='d'*64
        with self.assertRaisesRegex(ValueError,'bind to exact run'):
            self.check()
    def test_stage_integration_and_rollback(self):
        catalog={'schema':2,'components':self.current,'offers':[]}
        get,download=self.fixtures()
        qualifier=lambda current,repo,candidate,record:approve(current,repo,candidate,record,get=get,download=download,policies=[self.policy])
        result,evidence,rollback=stage_catalog(catalog,[self.record],load=lambda _:[self.new],
                                              verify=lambda _:None,qualify=qualifier)
        self.assertEqual(result['components'][0],self.new)
        self.assertEqual(result['components'][1:],catalog['components'][1:])
        self.assertEqual(restore(result,rollback,verify=lambda _:None),catalog)
        self.assertEqual(evidence['run_id'],11)
    def test_stage_no_record_unchanged(self):
        catalog={'schema':2,'components':self.current}
        self.assertEqual(stage_catalog(catalog,[]),(catalog,None,None))
    def test_stage_refuses_multiple_independent_approvals(self):
        with self.assertRaisesRegex(ValueError,'one dependency'):
            stage_catalog({'components':self.current},[self.record,self.record])
    def test_stage_refuses_untrusted_distribution(self):
        record=dict(self.record,repo='owner/untrusted')
        with self.assertRaisesRegex(ValueError,'provider is not approved'):
            stage_catalog({'components':self.current},[record])
    def test_rollback_rejects_concurrent_changes(self):
        before={'components':self.current}
        after={'components':[self.new,self.tool,self.app]}
        rollback=snapshot(before,after)
        changed=copy.deepcopy(after)
        changed['components'][2]['version']='1.0.1'
        with self.assertRaisesRegex(ValueError,'does not match'):
            restore(changed,rollback,verify=lambda _:None)
    def test_rollback_rejects_application_replacement(self):
        before={'components':self.current}
        after=copy.deepcopy(before)
        after['components'][2]['version']='1.0.1'
        with self.assertRaisesRegex(ValueError,'Not an isolated'):
            snapshot(before,after)
    def test_rollback_checks_previous_bytes(self):
        before={'components':self.current}
        after={'components':[self.new,self.tool,self.app]}
        def bad(_):
            raise ValueError('Previous bytes unavailable')
        with self.assertRaisesRegex(ValueError,'Previous bytes unavailable'):
            restore(after,snapshot(before,after),verify=bad)
