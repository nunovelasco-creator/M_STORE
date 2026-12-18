import base64,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from dependency_qualification_plan import discover_source_tools
class SourceToolDiscoveryTests(unittest.TestCase):
    def test_source_discovery_binds_commit_and_never_approves(self):
        seen=[]
        def get(path):
            seen.append(path)
            if path.endswith('/commits/main'): return {'sha':'a'*40}
            cid='mgu-inputgate' if 'inputgate' in path else 'idrive7-renderd'
            version='1.3.0' if cid=='mgu-inputgate' else '2.1.20'
            return {'encoding':'base64','content':base64.b64encode(json.dumps({'id':cid,'kind':'tool','version':version}).encode()).decode()}
        r=discover_source_tools({'mgu-inputgate':{'version':'1.2.2'},'idrive7-renderd':{'version':'2.1.19'}},get)
        self.assertEqual(len(seen),3)
        self.assertEqual(r['mgu-inputgate']['sourceVersion'],'1.3.0')
        self.assertFalse(r['idrive7-renderd']['publishable'])
        self.assertEqual(r['idrive7-renderd']['commit'],'a'*40)
