import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from dependency_inventory import inventory

class InventoryTests(unittest.TestCase):
    def test_transitive(self):
        graph = [{'id':'app','version':'1.0.0','requires':{'runtime':'1.0.0'}},
                 {'id':'runtime','version':'1.1.0','requires':{'base':'1.0.0'}},
                 {'id':'base','version':'1.0.0'}]
        result = inventory(graph)
        self.assertEqual(result['base']['consumers'], {'runtime':'1.0.0'})
        self.assertEqual(set(result['base']['transitive_consumers']), {'app','runtime'})
    def test_missing(self):
        with self.assertRaisesRegex(ValueError, 'Missing dependency'):
            inventory([{'id':'app','version':'1.0.0','requires':{'missing':'1.0.0'}}])
    def test_cycle(self):
        with self.assertRaisesRegex(ValueError, 'Dependency cycle'):
            inventory([{'id':'a','version':'1.0.0','requires':{'a':'1.0.0'}}])
    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            inventory([{'id':'a'},{'id':'a'}])
