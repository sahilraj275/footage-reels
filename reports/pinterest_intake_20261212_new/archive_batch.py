"""Archive only the current user-requested Pinterest batch; preserve earlier state."""
from pathlib import Path
import csv, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from pinterest_library import archive_download,contact_sheet
P=Path(__file__).resolve().parent
before=read_json(P/'before.json')
items=read_json(P/'intake.json')['files']
labels=[
 ('String lights above a courtyard at dusk',['string lights','courtyard','dusk','wires']),
 ('Hanging branches through an open window at blue hour',['window','branches','blue hour','quiet']),
 ('Night rain beside illuminated green leaves',['rain','night','leaves']),
 ('Small crescent through leaf silhouettes in purple dusk',['crescent','leaves','purple dusk']),
 ('Traffic along a divided road beneath cloudy skies',['road','traffic','clouds','elevated viewpoint']),
 ('Quiet night road beneath an overpass with trucks',['night','road','overpass','trucks','street light']),
 ('Moon above trees and a tiled roof',['moon','trees','tiled roof','clouds']),
 ('Passenger view of roadside trees under a dusk sky',['passenger view','trees','dusk','wires']),
 ('Rain falling beside a warmly lit tree at night',['rain','tree','warm light','night','wires'])]
receipts=[]
for item,(title,tags) in zip(items,labels,strict=True):
 source=Path(item['path'])
 assert source.resolve().parent==(Path.home()/'Downloads').resolve()
 assert file_hash(source)==item['sha256'] and file_hash(source,'md5')==item['md5']
 if not item['already_archived']:
  collection=archive_download(source,title,tags,[
   'Archive only: three actual context samples inspected for descriptive tags; full production review pending.',
   'Native resolution below usual1080source requirement; no production upscale authorization granted.',
   'Pin URL, original creator, country, licence and capture device unverified.',
   'Check possible alternate scene encodings against existing footage before selecting; byte uniqueness does not prove scene uniqueness.'
  ],ROOT/'library')
 else: collection=read_json(ROOT/'library/pinterest/catalog.json')
 entry=collection['entries'][item['sha256']]
 archive=(ROOT/'library/pinterest'/entry['file']).resolve()
 assert file_hash(archive)==item['sha256'] and file_hash(archive,'md5')==item['md5']
 receipts.append(dict(path=str(source.resolve()),archive=str(archive),sha256=item['sha256'],md5=item['md5'],bytes=item['bytes'],new=not item['already_archived'],title=entry['title']))
 print('Verified:',entry['title'],flush=True)
assert file_hash(ROOT/'library/approved/index.json')==before['approved_index_sha256']
for sha,old in before['collection']['entries'].items():
 assert collection['entries'][sha]==old,sha
rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
now={r['file']:r for r in rows}
for old in before['catalog']:
 assert now[old['file']]==old,old['file']
 stat=(ROOT/'library'/old['file']).stat()
 assert dict(bytes=stat.st_size,mtime_ns=stat.st_mtime_ns)==before['library_files'][old['file']]
contact_sheet(collection,ROOT/'library/pinterest')
write_json(P/'audit.json',dict(files=receipts,added=sum(r['new'] for r in receipts),collection_count=len(collection['entries']),old_entries_preserved=len(before['collection']['entries']),old_catalog_rows_preserved=len(before['catalog']),approved_index_unchanged=True,production_approval_granted=False))
print('ARCHIVE COMPLETE; ready for scoped recycling.',flush=True)
