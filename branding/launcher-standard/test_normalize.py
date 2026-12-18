import gzip, io, json, tarfile, unittest
from pathlib import Path
from PIL import Image
from normalize import normalize, repack, members, ROOT

class LauncherTests(unittest.TestCase):
    def test_all_approved_artwork(self):
        for p in (ROOT/'branding/hd-352').glob('*.png'):
            with self.subTest(p=p.name):
                data=normalize(p.read_bytes())
                im=Image.open(io.BytesIO(data))
                self.assertEqual(im.size,(140,140))
                self.assertEqual(im.mode,'RGBA')
                x,y,r,b=im.getchannel('A').getbbox()
                self.assertEqual(max(r-x,b-y),124)
                self.assertGreaterEqual(min(x,y,140-r,140-b),8)
                self.assertLess(len(data),128*1024)
    def test_repack_preserves_every_other_byte(self):
        cid='dyno'
        def j(x):return json.dumps(x).encode()
        files={
            'package/package.json': j({'name':cid,'version':'1.7.5'}),
            'package/javascript/kit/app-spec.json':j({'id':cid,'version':'1.7.5','title':'M_Dyno','requires':{'x':'1.0.0'}}),
            'package/rhmiData/application.json':j({'application':{'name':cid,'version':'1.7.4','entryPoints':[{'icon':'dyno_icon.png','uuid':'existing'}]}}),
            'package/rhmiData/variantGroups/Common/images/dyno_icon.png':(ROOT/'branding/hd-352/M_Dyno.png').read_bytes(),
            'package/javascript/app.js':b'original runtime',
            'package/rhmiData/variantGroups/Common/images/other.png':b'untouched',
        }
        stream=io.BytesIO()
        with tarfile.open(fileobj=stream,mode='w:gz') as t:
            for n,data in files.items():
                m=tarfile.TarInfo(n);m.size=len(data);m.mode=0o644;t.addfile(m,io.BytesIO(data))
        icon=normalize(files['package/rhmiData/variantGroups/Common/images/dyno_icon.png'])
        output,changed=repack(stream.getvalue(),cid,'1.7.5','1.7.6',icon)
        m=members(output)
        self.assertEqual(len(changed),4)
        self.assertEqual(m['package/javascript/app.js'][1],files['package/javascript/app.js'])
        self.assertEqual(m['package/rhmiData/variantGroups/Common/images/other.png'][1],b'untouched')
        self.assertEqual(m['package/rhmiData/variantGroups/Common/images/dyno_icon.png'][1],icon)
        self.assertEqual(json.loads(m['package/rhmiData/application.json'][1])['application']['version'],'1.7.6')

if __name__=='__main__':unittest.main()
