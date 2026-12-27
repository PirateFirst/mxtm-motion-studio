import unittest,tempfile,pathlib,json,hashlib
from verify_release import verify,safe_path
class ReleaseTests(unittest.TestCase):
 def fixture(self,root):
    (root/'phase2').mkdir();a=root/'phase2/a.bin';a.write_bytes(b'approved')
    h=hashlib.sha256(a.read_bytes()).hexdigest()
    (root/'original').write_bytes(b'original')
    (root/'SHA256SUMS.json').write_text(json.dumps({'original':hashlib.sha256(b'original').hexdigest()}))
    d={'id':'a','version':'v1','sha256':h,'path':'phase2/a.bin'}
    reg={'assets':[dict(d,status='approved-for-demo',lifecycle='current',approval={'authority':'owner'},visibility='public-demo',bytes=8,usedBy=['demo'])],
         'productions':[{'id':'demo','dependencies':[d]}],'release_files':{d['path']:h}}
    return reg
 def write(self,root,r): (root/'phase2/phase2-registry.json').write_text(json.dumps(r))
 def exercise(self,mutate=None,passes=False):
    with tempfile.TemporaryDirectory() as t:
      root=pathlib.Path(t);r=self.fixture(root)
      if mutate:mutate(root,r)
      self.write(root,r)
      if passes:self.assertEqual(verify(root)['assets'],1)
      else:
        with self.assertRaises(ValueError):verify(root)
 def test_valid(self):self.exercise(passes=True)
 def test_changed_bytes(self):self.exercise(lambda r,_:(r/'phase2/a.bin').write_bytes(b'changed!'))
 def test_phase1_immutable(self):self.exercise(lambda r,_:(r/'original').write_bytes(b'change'))
 def test_pending_not_public(self):self.exercise(lambda _,r:r['assets'][0].update(status='pending'))
 def test_mismatched_binding(self):self.exercise(lambda _,r:r['productions'][0]['dependencies'][0].update(version='v2'))
 def test_duplicate_version(self):self.exercise(lambda _,r:r['assets'].append(r['assets'][0].copy()))
 def test_no_reverse_link(self):self.exercise(lambda _,r:r['assets'][0].update(usedBy=[]))
 def test_traversal(self):
    with tempfile.TemporaryDirectory() as t:
      with self.assertRaises(ValueError):safe_path(pathlib.Path(t),'../private')
if __name__=='__main__':unittest.main()
