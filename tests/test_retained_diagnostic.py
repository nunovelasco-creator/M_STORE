import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

class RetainedDiagnosticTests(unittest.TestCase):
    def test_exact_retained_diagnostic_only(self):
        import copy
        import json
        from sync_catalog import verify_retained_entry, artifact_index
        conf = json.loads((Path(__file__).resolve().parents[1] / 'sources.json').read_text())
        entry = next(rule['entry'] for src in conf['sources']
                     for rule in src.get('retainedComponents', [])
                     if rule['id'] == 'redline' and rule['version'] == '2.1.38')
        art = entry['artifact']
        release = {'draft': False, 'prerelease': True, 'tag_name': 'm-rline-diag-2.1.38',
                   'assets': [{'name': art['name'], 'state': 'uploaded',
                               'digest': 'sha256:' + art['sha256'], 'size': art['size']},
                              {'name': 'redline.png', 'state': 'uploaded',
                               'digest': 'sha256:' + entry['iconSha256']}]}
        with patch('sync_catalog.api', return_value=release):
            self.assertEqual(verify_retained_entry(entry), entry)
            with self.assertRaises(ValueError):
                artifact_index('nunovelasco-creator/M_STORE', release['tag_name'])
            changed = copy.deepcopy(entry)
            changed['artifact']['sha256'] = '0' * 64
            with self.assertRaises(ValueError):
                verify_retained_entry(changed)
            release['assets'][0]['digest'] = 'sha256:' + '0' * 64
            with self.assertRaises(ValueError):
                verify_retained_entry(entry)
            release['assets'][0]['digest'] = 'sha256:' + art['sha256']
            release['draft'] = True
            with self.assertRaises(ValueError):
                verify_retained_entry(entry)
