import importlib.util
import unittest
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'scripts'/'sync_catalog.py'
spec=importlib.util.spec_from_file_location('sync',p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def c(id,version='1.0.0',requires=None,kind='app'):
    return {'id':id,'version':version,'kind':kind,'requires':requires or {}}

class MergeTest(unittest.TestCase):
    def test_merge_and_pending(self):
        catalog,status,_=m.merge_sources([('a',[c('alpha')]),('b',None),('c',[c('beta')])],set())
        self.assertEqual([x['id'] for x in catalog['components']],['alpha','beta'])
        self.assertEqual(status['b']['status'],'pending release catalog')
    def test_runtime_conflict(self):
        catalog,status,_=m.merge_sources([('a',[c('alpha',requires={'cluster-render':'0.8.24'})]),('b',[c('beta',requires={'cluster-render':'2.9.11'})])],{'cluster-render'})
        self.assertEqual(len(catalog['components']),1)
        self.assertEqual(status['b']['runtime_conflicts'],['cluster-render'])
    def test_explicit_minimum_exception(self):
        left=[c('alpha',requires={'cluster-render':'0.8.24'})]
        right=[c('cluster-render','2.9.11',kind='tool'),c('id7_cockpit_plus',requires={'cluster-render':'2.9.11'})]
        rule={'source':'b','runtime':'cluster-render','existing':['0.8.24'],'incoming':['2.9.11']}
        catalog,status,_=m.merge_sources([('a',left),('b',right)],{'cluster-render'},[rule])
        self.assertEqual(len(catalog['components']),3)
        self.assertEqual(status['b']['reviewed_minimum_version_exceptions'],['cluster-render'])
        right[0]['version']='3.0.0'
        catalog,status,_=m.merge_sources([('a',left),('b',right)],{'cluster-render'},[rule])
        self.assertEqual(len(catalog['components']),1)
    def test_duplicate(self):
        catalog,status,_=m.merge_sources([('a',[c('alpha')]),('b',[c('alpha','2.0.0')])],set())
        self.assertEqual(status['b']['duplicate_ids'],['alpha'])
        self.assertEqual(catalog['components'][0]['version'],'1.0.0')
    def test_previous_sources_deferred_until_final_qualification(self):
        old={'sources':{r:{'status':'included'} for r in ('signal','engine','stable')}}
        conf={'experimentalPinnedAppSources':{'live_data':'signal'},
              'experimentalAdditionalAppPins':{'live_adjustments':{'repo':'engine'}}}
        m.check_previous_sources(old,{'stable':{'status':'included'}},conf)
        with self.assertRaisesRegex(ValueError,'stable'):
            m.check_previous_sources(old,{},conf)
    def test_digest(self):
        sha='a'*64
        m.verify_asset({'name':'test','size':10,'digest':'sha256:'+sha},sha,10)
        with self.assertRaises(ValueError):
            m.verify_asset({'name':'test','size':10,'digest':'sha256:'+sha},sha,11)
    def test_exact_redline_experimental_prerelease(self):
        repo,tag=m.REDLINE_EXPERIMENT
        assets=[{'name':name,'digest':'sha256:'+sha,'size':size,'state':'uploaded'}
                for name,(sha,size) in m.REDLINE_EXPERIMENT_ASSETS.items()]
        release={'prerelease':True,'draft':False,'assets':assets}
        self.assertEqual(set(m.artifact_index(repo,tag,release)),set(m.REDLINE_EXPERIMENT_ASSETS))
        with self.assertRaises(ValueError):
            m.artifact_index(repo,'another-tag',release)
        with self.assertRaises(ValueError):
            m.artifact_index(m.OWNER+'/M_Redline',tag,release)
        with self.assertRaises(ValueError):
            m.artifact_index(repo,tag,dict(release,draft=True))
        with self.assertRaises(ValueError):
            m.artifact_index(repo,tag,dict(release,assets=assets[:-1]))
        assets[0]['digest']='sha256:'+'f'*64
        with self.assertRaises(ValueError):
            m.artifact_index(repo,tag,release)
    def test_external_url(self):
        with self.assertRaises(ValueError):
            m.resolve_asset('nunovelasco-creator/M_Tube','https://example.com/a.tgz','a.tgz',{})
# Import the experimental resolver using the same module path as production.
import sys
sys.path.insert(0,str(p.parent))
import include_experimental as e
class ExperimentalTest(unittest.TestCase):
    def app(self,version='2.28.10',requires=None,sha='a'*64):
        x=c('car_vitals',version,requires or {'idrive7-renderd':'2.1.18','mgu-inputgate':'1.1.0'})
        x.update(mguHmi=['ID7','ID8'],artifact={'sha256':sha})
        return x
    def test_minimum_versions(self):
        e.validate_dependencies([self.app(),c('idrive7-renderd','2.1.19',kind='tool'),c('mgu-inputgate','1.2.2',kind='tool')])
        with self.assertRaises(ValueError):
            e.validate_dependencies([self.app(),c('idrive7-renderd','2.1.17',kind='tool'),c('mgu-inputgate','1.2.2',kind='tool')])
    def test_app_only_update_and_fallback(self):
        old=self.app()
        newer=self.app('2.28.16',sha='b'*64)
        self.assertEqual(e.select_app(old,[newer],old,verify=lambda x:x)['version'],'2.28.16')
        self.assertEqual(e.select_app(old,[],newer,verify=lambda x:x)['version'],'2.28.16')
        incompatible=self.app('2.28.17',{'idrive7-renderd':'3.0.0'},'c'*64)
        self.assertEqual(e.select_app(old,[incompatible],newer,verify=lambda x:x)['version'],'2.28.16')
        with self.assertRaises(ValueError):
            e.select_app(old,[self.app(sha='d'*64)],old,verify=lambda x:x)
    def test_g31_upgrade_preserves_runtime_contract(self):
        # The G31 artwork release is an app-only update; a rejected candidate
        # must retain the previously distributed M_HEALT release.
        old=self.app('2.28.19',sha='a'*64)
        candidate=self.app('2.28.20',sha='b'*64)
        selected=e.select_app(old,[candidate],old,verify=lambda x:x)
        self.assertEqual(selected,candidate)
        e.validate_no_downgrade([selected],[old],set())
        e.validate_dependencies([selected,c('idrive7-renderd','2.1.19',kind='tool'),c('mgu-inputgate','1.2.2',kind='tool')])
        incompatible=self.app('2.28.20',{'idrive7-renderd':'3.0.0'},'c'*64)
        self.assertEqual(e.select_app(old,[incompatible],old,verify=lambda x:x),old)
    def test_g31_hd_supersedes_low_resolution_release(self):
        # Published package identities; this tests catalog selection, not vehicle rendering.
        old=self.app('2.28.20',sha='a2a8eef8fe9e4740acd6238441e0c2ae33c4bb9a9f1d9f4ccef3776059ce322d')
        hd=self.app('2.28.21',sha='68ee3c323aa1852c316dc4601dd7f1165a0125911c61ed979d5e5b8dc8ccce6c')
        self.assertEqual(e.select_app(old,[old,hd],old,verify=lambda x:x),hd)
        self.assertEqual(e.select_app(old,[old],hd,verify=lambda x:x),hd)
        e.validate_no_downgrade([hd],[old],set())
    def test_no_downgrade_and_explicit_withdrawal(self):
        old=self.app()
        cockpit=c('id7_cockpit_plus')
        cockpit['artifact']={'sha256':'e'*64}
        e.validate_no_downgrade([old],[old,cockpit],{'id7_cockpit_plus'})
        with self.assertRaises(ValueError):
            e.validate_no_downgrade([old,cockpit],[old,cockpit],{'id7_cockpit_plus'})
        with self.assertRaises(ValueError):
            e.validate_no_downgrade([self.app('2.28.9')],[old],set())
if __name__=='__main__':
    unittest.main()
