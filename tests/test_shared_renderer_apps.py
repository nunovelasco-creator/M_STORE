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

    def approval(self):
        return {'experimentalPinnedAppSources':{cid:'nunovelasco-creator/'+record[0] for cid,record in CANDIDATES.items()},
                'experimentalPinnedAppApproval':{'qualificationRun':50040659406,'qualificationCommit':'95378d888b93b63bfbf3fbb03ada357ce546a314'}}
    def test_owner_experimental_distribution_and_pinned_fallback(self):
        from include_experimental import include_pinned_test_apps
        status={'sources':{},'component_sources':{}}
        staged=include_pinned_test_apps(self.base,status,{},self.approval(),self.sources.get,lambda _:123)
        self.assertEqual(len(staged['components']),len(self.base['components'])+3)
        self.assertEqual(staged['offers'],[])
        self.assertEqual(status['sources']['nunovelasco-creator/M_Led']['physical_validation'],'pending')
        previous={c['id']:c for c in staged['components']}
        again=include_pinned_test_apps(self.base,status,previous,self.approval(),lambda _:None,lambda _:123)
        self.assertEqual(staged,again)
    def test_no_owner_approval_leaves_baseline_unchanged(self):
        from include_experimental import include_pinned_test_apps
        self.assertEqual(include_pinned_test_apps(self.base,{}, {}, {}),self.base)
    def test_unmatched_approval_and_withdrawal_block(self):
        from include_experimental import include_pinned_test_apps
        conf=self.approval()
        conf['experimentalPinnedAppApproval']['qualificationRun']=1
        with self.assertRaises(ValueError):
            include_pinned_test_apps(self.base,{}, {},conf,self.sources.get,lambda _:123)
        conf=self.approval()
        conf['withdrawnIds']=['dyno']
        with self.assertRaises(ValueError):
            include_pinned_test_apps(self.base,{}, {},conf,self.sources.get,lambda _:123)

    def test_exact_dyno_upgrade_and_preservation(self):
        from include_experimental import include_pinned_test_apps
        conf=self.approval()
        old,status=self.run_stage()
        previous={c['id']:c for c in old['components']}
        upgrade={'version':'1.7.2','sha256':'840c209ab33178660e3a1d554237933ea817376ff2fb53d89106d03f9b4cc494','qualificationRun':50068022257,'qualificationCommit':'9d254a3fb51d5c3db36b5da8439801d75be7e2a0'}
        conf['experimentalPinnedAppUpgrades']={'dyno':upgrade}
        repo='nunovelasco-creator/M_Dyno'
        self.sources[repo]=[component('dyno','app',upgrade['version'],upgrade['sha256'],CANDIDATES['dyno'][3])]
        status={'sources':{},'component_sources':{}}
        staged=include_pinned_test_apps(self.base,status,previous,conf,self.sources.get,lambda _:123)
        idx={c['id']:c for c in staged['components']}
        self.assertEqual(idx['dyno']['version'],'1.7.2')
        self.assertEqual(idx['ambient_config']['artifact'],previous['ambient_config']['artifact'])
        self.assertEqual(idx['live_data']['artifact'],previous['live_data']['artifact'])
        self.assertEqual(status['sources'][repo]['qualification_run'],50068022257)
        again=include_pinned_test_apps(self.base,{'sources':{},'component_sources':{}},idx,conf,lambda _:None,lambda _:123)
        self.assertEqual(staged,again)
        conf['experimentalPinnedAppUpgrades']['dyno']['sha256']='0'*64
        with self.assertRaises(ValueError):
            include_pinned_test_apps(self.base,status,previous,conf,self.sources.get,lambda _:123)

    def test_exact_foreground_dyno_upgrade(self):
        from include_experimental import include_pinned_test_apps
        conf=self.approval()
        old,_=self.run_stage()
        previous={c['id']:c for c in old['components']}
        pin={'version':'1.7.3','sha256':'eeed4a896e3bf495a78ec5c6abe53ec574612b69f875794eaac678c9f3604f0a','qualificationRun':50071426312,'qualificationCommit':'c0284cb4a9c8f26a053094ce0e9287a0700f994b'}
        conf['experimentalPinnedAppUpgrades']={'dyno':pin}
        repo='nunovelasco-creator/M_Dyno'
        self.sources[repo]=[component('dyno','app',pin['version'],pin['sha256'],CANDIDATES['dyno'][3])]
        status={'sources':{},'component_sources':{}}
        staged=include_pinned_test_apps(self.base,status,previous,conf,self.sources.get,lambda _:123)
        idx={c['id']:c for c in staged['components']}
        self.assertEqual(idx['dyno']['version'],'1.7.3')
        self.assertEqual(status['sources'][repo]['qualification_run'],50071426312)
        self.assertEqual(idx['ambient_config']['artifact'],previous['ambient_config']['artifact'])
        self.assertEqual(idx['live_data']['artifact'],previous['live_data']['artifact'])

    def test_exact_premium_icon_upgrades(self):
        from include_experimental import include_pinned_test_apps
        conf=self.approval()
        old,_=self.run_stage()
        previous={c['id']:c for c in old['components']}
        pins={
            "dyno": {
                "version": "1.7.4",
                "sha256": "b413b3f1e5322126d8d8889b6d340e97fa26241a8b42fe39f47c3f627c7a7fa4",
                "qualificationRun": 50078947779,
                "qualificationCommit": "34fb06a25a3283d3125ff63cfbcd557f401e5be8"
            },
            "ambient_config": {
                "version": "2.8.18",
                "sha256": "27abcbe742f32fd78782f23fe6826b7e25c2ccd5b109a44a14382dd8b53aad85",
                "qualificationRun": 50078947779,
                "qualificationCommit": "34fb06a25a3283d3125ff63cfbcd557f401e5be8"
            },
            "live_data": {
                "version": "1.2.22",
                "sha256": "59590167792418a0b2d62a667964e7df111bf006821ae9f52eb53e1d7d147d5a",
                "qualificationRun": 50078947779,
                "qualificationCommit": "34fb06a25a3283d3125ff63cfbcd557f401e5be8"
            }
        }
        conf['experimentalPinnedAppUpgrades']=pins
        for cid,pin in pins.items():
            repo,_,_,req=CANDIDATES[cid]
            self.sources['nunovelasco-creator/'+repo]=[component(cid,'app',pin['version'],pin['sha256'],req)]
        status={'sources':{},'component_sources':{}}
        staged=include_pinned_test_apps(self.base,status,previous,conf,self.sources.get,lambda _:123)
        idx={c['id']:c for c in staged['components']}
        for cid,pin in pins.items():
            self.assertEqual(idx[cid]['version'],pin['version'])
            self.assertEqual(idx[cid]['artifact']['sha256'],pin['sha256'])
            self.assertEqual(status['sources']['nunovelasco-creator/'+CANDIDATES[cid][0]]['qualification_run'],50078947779)
        for cid in RUNTIMES:
            self.assertEqual(idx[cid],previous[cid])
        self.assertEqual(idx['m_tube_v2'],previous['m_tube_v2'])
        conf['experimentalPinnedAppUpgrades']['ambient_config']['sha256']='0'*64
        with self.assertRaises(ValueError):
            include_pinned_test_apps(self.base,status,previous,conf,self.sources.get,lambda _:123)
