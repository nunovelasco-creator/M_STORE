import pathlib
import sys
import unittest

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from sync_catalog import merge_sources

class ClusterRendererReuseTests(unittest.TestCase):
    def setUp(self):
        self.tool={'id':'cluster-render','kind':'tool','version':'2.9.11'}
        self.legacy={'id':'m_tube_v2','kind':'app','version':'2.0.3','requires':{'cluster-render':'0.8.24'}}
        self.app={'id':'cluster_themes','kind':'app','version':'0.19.12','requires':{'cluster-render':'2.9.11'}}
        self.rule={'source':'nunovelasco-creator/M_Cluster','runtime':'cluster-render','existing':['0.8.24','2.9.11'],'incoming':['2.9.11'],'reuseExistingTool':True}
    def merge(self, entries, rules, repo='nunovelasco-creator/M_Cluster'):
        return merge_sources([('base',[self.tool,self.legacy]),(repo,entries)],{'cluster-render'},rules)
    def test_exact_reuse_preserves_existing_renderer_and_m_tube(self):
        catalog,status,owners=self.merge([self.app],[self.rule])
        items={c['id']:c for c in catalog['components']}
        self.assertEqual(items['cluster-render'],self.tool)
        self.assertEqual(items['m_tube_v2'],self.legacy)
        self.assertIn('cluster_themes',items)
        self.assertEqual(owners['cluster-render'],'base')
        self.assertEqual(status['nunovelasco-creator/M_Cluster']['status'],'included')
    def test_no_exception_blocks(self):
        catalog,_,_=self.merge([self.app],[])
        self.assertNotIn('cluster_themes',[c['id'] for c in catalog['components']])
    def test_wrong_version_blocks(self):
        changed=dict(self.app,requires={'cluster-render':'2.9.12'})
        catalog,_,_=self.merge([changed],[self.rule])
        self.assertNotIn('cluster_themes',[c['id'] for c in catalog['components']])
    def test_wrong_source_blocks(self):
        catalog,_,_=self.merge([self.app],[self.rule],repo='other/repo')
        self.assertNotIn('cluster_themes',[c['id'] for c in catalog['components']])
    def test_duplicate_renderer_blocks(self):
        changed=dict(self.tool,description='different')
        catalog,_,_=self.merge([self.app,changed],[self.rule])
        self.assertNotIn('cluster_themes',[c['id'] for c in catalog['components']])
