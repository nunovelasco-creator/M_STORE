import copy, gzip, io, json, tarfile, unittest
from scripts.build_foreground_cpu20 import *
def archive(cid='edrive', cpu=60):
    meta={'name':cid,'version':'1.2.3'}
    runtime=START+'\n'+STACK+'\n'+STATUS+"\n    });\n    app.on('shutdown', () => {});\n"
    data={PKG:js(dict(meta,mguAppStartType='autostart',oapAppSettings={'cpuLimit':cpu,'priority':'PRIO_LOW'})),
        SPEC:js({'id':cid,'version':'1.2.3','startWidget':{'enabled':True},'settings':[{'key':'user'}]}),
        LOCK:js(meta), RHMI:js({'application':meta}), RUNTIME:runtime.encode(),
        WIDGET+'/ui.json':b'widget','package/javascript/app.js':b'unchanged'}
    o=io.BytesIO()
    with tarfile.open(fileobj=o,mode='w:gz') as t:
        for n,b in data.items():
            i=tarfile.TarInfo(n);i.size=len(b);t.addfile(i,io.BytesIO(b))
    raw=o.getvalue()
    return {'id':cid,'version':'1.2.3','artifact':{'size':len(raw),'sha256':sha(raw)}},raw
class TestPolicy(unittest.TestCase):
    def test_exact_package(self):
        e,b=archive();out,report=repack(e,b)
        f=members(out)
        self.assertEqual(report['cpuLimit'],20)
        self.assertNotIn('mguAppStartType',json.loads(f[PKG][1]))
        self.assertEqual(json.loads(f[SPEC][1])['startWidget'],None)
        self.assertNotIn(WIDGET+'/ui.json',f)
        self.assertEqual(f['package/javascript/app.js'][1],b'unchanged')
        self.assertIn(b'foregroundLifecycle.change(shown)',f[RUNTIME][1])
        self.assertNotIn(b'process.exit',f[LIFECYCLE][1])
        self.assertEqual(report['candidateVersion'],'1.2.4')
    def test_protected(self):
        for cid in EXCLUDED:
            e,b=archive(cid)
            with self.assertRaises(ValueError):repack(e,b)
    def test_never_increase(self):
        e,b=archive(cpu=10);self.assertEqual(repack(e,b)[1]['cpuLimit'],10)
    def test_invalid_baseline(self):
        e,b=archive();e['artifact']['sha256']='bad'
        with self.assertRaises(ValueError):repack(e,b)
    def test_missing_anchor(self):
        with self.assertRaises(ValueError):patch_runtime(b'not supported')
if __name__=='__main__':unittest.main()
