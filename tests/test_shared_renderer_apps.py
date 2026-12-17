import copy
import pathlib
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from qualify_shared_renderer_apps import CANDIDATES,RUNTIMES,stage

def component(cid,kind,ver,digest,requires):
    return {'id':cid,'kind':kind,'version':ver,'artifact':{'sha256':digest},'requires':copy.deepcopy(requires),'mguHmi':['ID7']}

class SharedRendererTests(unittest.TestCase):
    def setUp(self):
        self.base={'schema':2,'components':[component(cid,'tool',v,h,{}) for cid,(v,h) in RUNTIMES.items()],
                   'offers':[{'id':cid} for cid in CANDIDATES]}
        self.base['components'].append(component('m_tube_v2','app','2.0.3','a'*64,{'idrive7-renderd':'2.1.19'}))
        self.sources={'nunovelasco-creator/'+repo:[component(cid,'app',v,h,req)] for cid,(repo,v,h,req) in CANDIDATES.items()}
    def run_stage(self):
        return stage(self.base,self.sources.get,lambda _:123)
    def test_exact_candidates_preserve_base_and_are_not_publishable(self):
        original=copy.deepcopy(self.base)
        candidate,evidence=self.run_stage()
        self.assertEqual(self.base,original)
        self.assertEqual(candidate['components'][:len(original['components'])],original['components'])
        self.assertEqual(len(candidate['components']),len(original['components'])+3)
        self.assertFalse(evidence['publishable'])
        self.assertEqual(evidence['runtime_functional_validation'],'pending')
    def test_runtime_hash_change_blocks(self):
        self.base['components'][0]['artifact']['sha256']='b'*64
        with self.assertRaises(ValueError): self.run_stage()
    def test_app_hash_change_blocks(self):
        self.sources['nunovelasco-creator/M_Dyno'][0]['artifact']['sha256']='b'*64
        with self.assertRaises(ValueError): self.run_stage()
    def test_changed_contract_blocks(self):
        self.sources['nunovelasco-creator/M_Led'][0]['requires']['idrive7-renderd']='3.0.0'
        with self.assertRaises(ValueError): self.run_stage()
    def test_provider_in_app_source_blocks(self):
        self.sources['nunovelasco-creator/M_signals'].append(self.base['components'][0])
        with self.assertRaises(ValueError): self.run_stage()
    def test_missing_source_blocks(self):
        del self.sources['nunovelasco-creator/M_Dyno']
        with self.assertRaises(ValueError): self.run_stage()
