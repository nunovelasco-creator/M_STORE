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
    def test_reviewed_lower_minimum(self):
        left=[c('alpha',requires={'idrive7-renderd':'2.1.19'})]
        right=[c('beta',requires={'idrive7-renderd':'2.1.18'})]
        rule={'source':'b','runtime':'idrive7-renderd','existing':['2.1.19'],'incoming':['2.1.18'],'mode':'reuse-higher-minimum'}
        catalog,status,_=m.merge_sources([('a',left),('b',right)],{'idrive7-renderd'},[rule])
        self.assertEqual(len(catalog['components']),2)
        self.assertEqual(status['b']['reviewed_minimum_version_exceptions'],['idrive7-renderd'])
        right.append(c('idrive7-renderd','2.1.18',kind='tool'))
        catalog,status,_=m.merge_sources([('a',left),('b',right)],{'idrive7-renderd'},[rule])
        self.assertEqual(len(catalog['components']),1)
        right=[c('beta',requires={'idrive7-renderd':'2.1.20'})]
        catalog,status,_=m.merge_sources([('a',left),('b',right)],{'idrive7-renderd'},[rule])
        self.assertEqual(len(catalog['components']),1)
    def test_duplicate(self):
        catalog,status,_=m.merge_sources([('a',[c('alpha')]),('b',[c('alpha','2.0.0')])],set())
        self.assertEqual(status['b']['duplicate_ids'],['alpha'])
        self.assertEqual(catalog['components'][0]['version'],'1.0.0')
    def test_dependency_audit(self):
        app=c('alpha',requires={'runtime':'2.0.0'})
        runtime=c('runtime','2.1.0',requires={'helper':'1.0.0'},kind='tool')
        self.assertIn('helper >= 1.0.0 (missing)',m.dependency_audit([app,runtime])['alpha'])
        self.assertEqual(m.dependency_audit([app,runtime,c('helper',kind='tool')]),{})
        self.assertIn('runtime >= 2.0.0 (insufficient version)',m.dependency_audit([app,c('runtime',kind='tool')])['alpha'])
        self.assertTrue(any(x.startswith('cycle:') for x in m.dependency_audit([app,runtime,c('helper',requires={'alpha':'1.0.0'},kind='tool')])['alpha']))
    def test_digest(self):
        sha='a'*64
        m.verify_asset({'name':'test','size':10,'digest':'sha256:'+sha},sha,10)
        with self.assertRaises(ValueError):
            m.verify_asset({'name':'test','size':10,'digest':'sha256:'+sha},sha,11)
    def test_external_url(self):
        with self.assertRaises(ValueError):
            m.resolve_asset('nunovelasco-creator/M_Tube','https://example.com/a.tgz','a.tgz',{})
if __name__=='__main__':
    unittest.main()
