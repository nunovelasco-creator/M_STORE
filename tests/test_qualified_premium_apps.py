import copy
import pathlib
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from include_qualified_apps import APPROVED,APPROVED_CPU_LOG,include_additional_apps
from qualify_shared_renderer_apps import RUNTIMES

def component(cid,kind,v,h,req):
    return {'id':cid,'kind':kind,'version':v,'artifact':{'sha256':h},'requires':req,'mguHmi':['ID7']}

class AdditionalPremiumAppsTests(unittest.TestCase):
    def setUp(self):
        self.base={'schema':2,'components':[component(cid,'tool',v,h,{}) for cid,(v,h) in RUNTIMES.items()]}
        self.base['components'].append(component('m_tube_v2','app','2.0.3','a'*64,{'idrive7-renderd':'2.1.19'}))
        self.base['offers']=[{'id':cid} for cid in APPROVED]
        self.conf={'experimentalAdditionalAppPins':copy.deepcopy(APPROVED)}
        self.sources={}
        for cid,r in APPROVED.items():
            e=component(cid,'app',r['version'],r['sha256'],r['requires'])
            e['iconSha256']=r['iconSha256']
            self.sources[r['repo']]=[e]
    def invoke(self,previous=None,loader=None):
        status={'sources':{},'component_sources':{}}
        staged=include_additional_apps(self.base,status,previous or {},self.conf,loader or self.sources.get,lambda _:123,lambda e,d:None)
        return staged,status
    def test_exact_three_preserve_runtime_and_alpha(self):
        original=copy.deepcopy(self.base)
        staged,status=self.invoke()
        self.assertEqual(self.base,original)
        self.assertEqual(staged['components'][:len(original['components'])],original['components'])
        self.assertEqual(staged['offers'],[])
        self.assertEqual(len(staged['components']),len(original['components'])+3)
        idx={c['id']:c for c in staged['components']}
        for cid,r in APPROVED.items():
            self.assertEqual(idx[cid]['artifact']['sha256'],r['sha256'])
            self.assertEqual(status['sources'][r['repo']]['qualification_run'],50083414973)
        again,_=self.invoke(idx,lambda _:None)
        self.assertEqual(staged,again)
    def test_unqualified_change_blocks(self):
        self.conf['experimentalAdditionalAppPins']['sys_monitor']['sha256']='0'*64
        with self.assertRaises(ValueError): self.invoke()
    def test_icon_mismatch_blocks(self):
        self.sources[APPROVED['sys_monitor']['repo']][0]['iconSha256']='0'*64
        with self.assertRaises(ValueError): self.invoke()
    def test_runtime_mismatch_blocks(self):
        self.base['components'][0]['artifact']['sha256']='0'*64
        with self.assertRaises(ValueError): self.invoke()
    def test_withdrawn_app_blocks(self):
        self.conf['withdrawnIds']=['zf8hp']
        with self.assertRaises(ValueError): self.invoke()
    def test_missing_source_blocks(self):
        del self.sources[APPROVED['sys_monitor']['repo']]
        with self.assertRaises(ValueError): self.invoke()

    def test_exact_cpu_log_update_preserves_other_pins(self):
        self.conf['experimentalAdditionalAppPins']=copy.deepcopy(APPROVED_CPU_LOG)
        for cid,r in APPROVED_CPU_LOG.items():
            e=component(cid,'app',r['version'],r['sha256'],r['requires'])
            e['iconSha256']=r['iconSha256']
            self.sources[r['repo']]=[e]
        staged,status=self.invoke()
        idx={c['id']:c for c in staged['components']}
        self.assertEqual(idx['sys_monitor']['version'],'1.0.13')
        self.assertEqual(idx['sys_monitor']['artifact']['sha256'],APPROVED_CPU_LOG['sys_monitor']['sha256'])
        self.assertEqual(status['sources']['nunovelasco-creator/M_System']['qualification_run'],50350646122)
        self.conf['experimentalAdditionalAppPins']['sys_monitor']['sha256']='0'*64
        with self.assertRaises(ValueError): self.invoke()
