"""A reused Pinterest archive must retain its existing nested catalog path."""
import csv,hashlib,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build_library

class NestedArchiveTests(unittest.TestCase):
 def test_rebuild_preserves_nested_archive_and_does_not_create_flat_alias(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);library=root/'library';inputs=root/'input';pick=inputs/'Song/picks/library_01.mp4';pick.parent.mkdir(parents=True);pick.write_bytes(b'Fixture, not a real video')
   archived=library/'pinterest/clips/birds.mp4';archived.parent.mkdir(parents=True);archived.write_bytes(pick.read_bytes());before=archived.stat()
   row=dict(theme='pinterest',file='pinterest/clips/birds.mp4',what='birds',status='candidate',used_in='',size='720x1280',seconds=6,source='',author='',licence='',search='',tags='',from_song='Archive',md5=hashlib.md5(pick.read_bytes()).hexdigest())
   with (library/'catalog.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=list(row));writer.writeheader();writer.writerow(row)
   with patch.multiple(build_library,ROOT=str(root),INP=str(inputs),LIB=str(library)),patch.object(build_library,'probe',return_value=(720,1280,6)),patch.object(build_library,'sheets'):
    build_library.main()
   with (library/'catalog.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
   self.assertEqual([r['file'] for r in rows],['pinterest/clips/birds.mp4'])
   self.assertFalse((library/'pinterest/birds.mp4').exists())
   self.assertEqual(archived.stat().st_mtime_ns,before.st_mtime_ns)
   self.assertEqual(archived.read_bytes(),pick.read_bytes())

if __name__=='__main__':unittest.main()
