import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from dependency_discovery import discover, collect_feeds
from unittest.mock import patch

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

    @patch('dependency_discovery.retained_components')
    @patch('dependency_discovery.load_source')
    def test_retained_tag_and_deferred_sources(self, load, retained):
        retained.return_value = [{'id':'runtime'}]
        load.return_value = []
        conf = {'sources': [
            {'repo':'owner/frozen','retainedComponents':[],'required':True},
            {'repo':'owner/tagged','catalogTag':'v1.2.3'},
            {'repo':'owner/app'}],
            'experimentalPinnedAppSources':{'app':'owner/app'}}
        feeds, errors = collect_feeds(conf)
        self.assertEqual(errors, {})
        self.assertEqual(feeds, [('owner/frozen',[{'id':'runtime'}]),('owner/tagged',[])])
        retained.assert_called_once_with(conf['sources'][0])
        load.assert_called_once_with('owner/tagged','v1.2.3')

    @patch('dependency_discovery.load_source', return_value=None)
    def test_required_missing_is_error(self, load):
        feeds, errors = collect_feeds({'sources':[{'repo':'owner/required','required':True}]})
        self.assertEqual(feeds, [])
        self.assertIn('owner/required@catalog', errors)

    @patch('dependency_discovery.retained_components', side_effect=ValueError('bad digest'))
    def test_retained_verification_failure_blocks(self, retained):
        feeds, errors = collect_feeds({'sources':[{'repo':'owner/frozen','retainedComponents':[]}]})
        self.assertEqual(feeds, [])
        self.assertEqual(errors, {'owner/frozen@catalog':'bad digest'})
