import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from dependency_discovery import discover

class DiscoveryTests(unittest.TestCase):
    def test_only_newer_used_tools(self):
        current = [{'id':'app','version':'1.0.0','requires':{'runtime':'1.0.0'}},
                   {'id':'runtime','version':'1.9.0'}]
        def entry(cid, version, kind='tool'):
            return {'id':cid,'version':version,'kind':kind,'artifact':{}}
        result = discover(current, [('approved/repo', [
            entry('runtime','1.10.0'), entry('runtime','1.8.0'),
            entry('runtime','1.9.0'), entry('unused','9.0.0'),
            entry('runtime','2.0.0','app')])])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['candidate'], '1.10.0')
        self.assertEqual(result[0]['consumers'], ['app'])
        self.assertEqual(result[0]['status'], 'qualification_required')
