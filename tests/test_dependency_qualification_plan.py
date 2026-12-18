import hashlib
import io
import tarfile
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from dependency_qualification_plan import matrix, prove, discover_official, verify_bytes

def entry(cid,version='1.0.0',requires=None,kind='tool'):
    return {'id':cid,'kind':kind,'version':version,'requires':requires or {},
            'artifact':{'name':cid+'@'+version+'.tgz','sha256':'a'*64,'size':42}}

class QualificationPlanTests(unittest.TestCase):
    def test_exact_transitive_closures_and_no_approval(self):
        graph=[entry('base'),entry('runtime',requires={'base':'1.0.0'}),
               entry('app',requires={'runtime':'1.0.0'},kind='app')]
        result=matrix(graph,{'id':'base','version':'1.1.0'})
        self.assertEqual(set(result['consumers']),{'app','runtime'})
        self.assertEqual(set(result['consumers']['app']['baseline_environment']),{'app','base','runtime'})
        self.assertEqual(result['consumers']['app']['status'],'not_run')
        self.assertFalse(result['approved'])
        self.assertEqual(len(result['baseline_graph_sha256']),64)
    def test_graph_digest_binds_other_consumer_artifacts(self):
        graph=[entry('base'),entry('app',requires={'base':'1.0.0'},kind='app')]
        first=matrix(graph,{'id':'base','version':'1.1.0'})
        graph[1]['artifact']['sha256']='b'*64
        self.assertNotEqual(first['baseline_graph_sha256'],matrix(graph,{'id':'base','version':'1.1.0'})['baseline_graph_sha256'])
    def test_release_identity_and_tamper(self):
        item=entry('base')
        asset={'name':item['artifact']['name'],'digest':'sha256:'+'a'*64,'size':42,'state':'uploaded','id':5}
        release={'id':6,'assets':[asset]}
        provider=('owner/repo','{id}@{version}','official')
        self.assertEqual(prove(item,provider,lambda _:release)['asset_id'],5)
        asset['digest']='sha256:'+'b'*64
        with self.assertRaisesRegex(ValueError,'SHA256 differs'):
            prove(item,provider,lambda _:release)
    def test_official_scan_excludes_prereleases(self):
        candidate={'id':6,'tag_name':'mgu-deploy@1.2.0','assets':[{'name':'mgu-deploy@1.2.0.tgz','digest':'sha256:'+'a'*64,'size':42,'id':5,'state':'uploaded','browser_download_url':'https://github.com/x/y'}]}
        current=[entry('mgu-deploy')]
        self.assertEqual(len(discover_official(current,lambda _:[candidate])),1)
        candidate['prerelease']=True
        self.assertEqual(discover_official(current,lambda _:[candidate]),[])

    def test_exact_bytes_and_no_runtime_claim(self):
        buf=io.BytesIO()
        with tarfile.open(fileobj=buf,mode='w:gz') as tar:
            info=tarfile.TarInfo('package/package.json')
            info.size=2
            tar.addfile(info,io.BytesIO(b'{}'))
        data=buf.getvalue()
        artifact={'name':'base.tgz','url':'unused','size':len(data),'sha256':hashlib.sha256(data).hexdigest()}
        self.assertEqual(verify_bytes(artifact,lambda *_:data)['result'],'integrity_only')
        with self.assertRaisesRegex(ValueError,'Exact package bytes differ'):
            verify_bytes(artifact,lambda *_:b'x'*len(data))
