import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from dependency_replacement import stage

class ReplacementTests(unittest.TestCase):
    def setUp(self):
        self.old = {'id':'runtime','kind':'tool','version':'1.0.0','artifact':{'sha256':'old'}}
        self.app = {'id':'app','kind':'app','version':'1.0.0','artifact':{'sha256':'app'},'requires':{'runtime':'1.0.0'}}
        self.new = dict(self.old, version='1.1.0', artifact={'sha256':'new'})
        self.approvals = {('official/repo','runtime','1.1.0','new')}
    def test_approved(self):
        result = stage([self.old,self.app],[('official/repo',self.new)],self.approvals)
        self.assertEqual(result,[self.new,self.app])
        self.assertEqual(self.old['version'],'1.0.0')
    def test_unapproved(self):
        self.assertEqual(stage([self.old,self.app],[('other/repo',self.new)],self.approvals),[self.old,self.app])
    def test_wrong_digest(self):
        candidate = dict(self.new, artifact={'sha256':'different'})
        self.assertEqual(stage([self.old,self.app],[('official/repo',candidate)],self.approvals),[self.old,self.app])
    def test_changed_contract(self):
        candidate = dict(self.new, requires={'missing':'1.0.0'})
        with self.assertRaisesRegex(ValueError,'contract changed'):
            stage([self.old,self.app],[('official/repo',candidate)],self.approvals)
    def test_downgrade(self):
        candidate = dict(self.new, version='0.9.0')
        self.assertEqual(stage([self.old,self.app],[('official/repo',candidate)],{('official/repo','runtime','0.9.0','new')}),[self.old,self.app])
