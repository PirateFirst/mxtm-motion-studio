import copy,hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from registry import *
class RegistryTests(unittest.TestCase):
 def setUp(self):
  self.reg=read();self.man=json.loads((P/'manifest.json').read_text())
 def test_current(self):self.assertTrue(verify_manifest(self.reg,self.man))
 def test_pending_rejected_superseded(self):
  for status,lc in [('pending','current'),('rejected','current'),('approved','superseded')]:
   reg=copy.deepcopy(self.reg);ref=self.man['assetDependencies'][0];a=record(reg,ref['id'],ref['version']);a.update(status=status,lifecycle=lc)
   with self.assertRaises(ValueError):verify_manifest(reg,self.man,new=True)
 def test_modified_hash(self):
  m=copy.deepcopy(self.man);m['assetDependencies'][0]['sha256']='0'*64
  with self.assertRaises(ValueError):verify_manifest(self.reg,m)
 def test_register_requires_hash_never_auto_approves(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);f=p/'sample';f.write_bytes(b'new asset')
   with self.assertRaises(ValueError):register(self.reg,p,'test.asset',f,'0'*64,'original','private')
   a=register(self.reg,p,'test.asset',f,digest(f),'original','review')
   self.assertEqual(a['status'],'pending');self.assertIsNone(a['approval'])
   with self.assertRaises(ValueError):approve(self.reg,p,a['id'],a['version'],'0'*64,'owner','demo','public demo')
 def test_historical_baseline(self):
  baseline=next(x for x in self.reg['productions'] if x['id']=='m003-baseline-v1')
  archive=P/baseline['archive']
  self.assertEqual(digest(archive),baseline['archive_sha256'])
  with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(archive) as z:
   root=Path(tmp)
   # Only named, validated flat entries; never extract arbitrary paths.
   for name in ['manifest.json','narration.mp3','music.mp3','studio.js']:
    (root/name).write_bytes(z.read(name))
   self.assertEqual(digest(root/'manifest.json'),baseline['manifest_sha256'])
   m=json.loads((root/'manifest.json').read_text())
   self.assertTrue(verify_manifest(self.reg,m,root,new=False))
   with self.assertRaises(ValueError):verify_manifest(self.reg,m,root,new=True)
 def test_production_id_immutable(self):
  with self.assertRaises(ValueError):bind(self.reg,P,self.reg['productions'][0]['id'],'manifest.json')
if __name__=='__main__':unittest.main()
