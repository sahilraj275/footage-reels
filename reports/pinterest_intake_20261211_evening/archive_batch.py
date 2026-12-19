"""Archive the inspected nine byte-unique downloads, preserving prior library state."""
from pathlib import Path
import sys,csv
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from pinterest_library import archive_download,contact_sheet
P=Path(__file__).resolve().parent

def main():
 intake=read_json(P/'intake.json');before=read_json(P/'before.json');items=intake['new']
 labels=[
  ('Bonfire beside a lake at blue hour - alternate download',['bonfire','lake','blue hour','chair','warm light','possible_same_scene_variant']),
  ('White birds above a warmly lit balcony at night',['birds','balcony','night','warm railing','dark water','personal viewpoint']),
  ('Rain on a car window beside roadside trees',['rain','car window','roadside trees','passenger view','overcast','melancholic']),
  ('Crescent above rooftop wires and flowering plants',['crescent','rooftop','wires','plants','dusk','warm horizon']),
  ('Crescent and hanging branches through an open window',['crescent','window frame','hanging branches','quiet','evening sky']),
  ('Warm street lamps and birds under a blue evening sky',['street lamps','birds','trees','blue hour','warm light','personal viewpoint']),
  ('Orange moon above a garden wall and roses',['moon','garden wall','flowers','night','wires','warm moon']),
  ('Passenger view of a lit road at night',['night drive','road','cars','street lamps','passenger view','dark sky']),
  ('Fireworks bursting against a dark night sky',['fireworks','night','bright bursts','celebration','flashing light'])]
 assert len(items)==len(labels)==9 and len({x['sha256'] for x in items})==9
 receipts=[]
 for i,(item,(title,tags)) in enumerate(zip(items,labels)):
  source=Path(item['path']);assert source.resolve().parent==Path('C:/Users/shahi/Downloads').resolve()
  assert file_hash(source)==item['sha256'] and file_hash(source,'md5')==item['md5']
  cautions=['Archive intake only: three context samples inspected for descriptive tagging; full interval/motion/authenticity/crop/lyric review required before production.','Native720x1280 below usual1080source requirement; no new production upscale permission granted.','Pin URL, creator, country, licence and capture device unknown.']
  if i==0:cautions.append('Visually matches existing Bonfire beside a lake at blue hour; likely alternate encode/download of the same scene. Both have450decoded frames but frame-hash sequences differ. Do not treat as a fresh distinct scene or bypass prior-reel reuse checks; compare with existing SHA256499a7d6886cccff987c56aac66fed1f768a5d95ee392f99516a57d66b85d50ce.')
  if i in [1,6,7]:cautions.append('Dark source: inspect exposure, noise, usable lyric contrast and actual movement before selection.')
  if i==8:cautions.append('Strong fireworks brightness changes/flashes; inspect full motion, highlight clipping and lyric readability. Not approved as a calm shot.')
  collection=archive_download(source,title,tags,cautions,ROOT/'library');entry=collection['entries'][item['sha256']]
  assert entry['review_status']=='ARCHIVED_UNREVIEWED' and not entry['approved_in'] and not entry['usage_history']
  receipts.append(dict(original=str(source),archive=entry['archived_path'],sha256=item['sha256'],md5=item['md5'],title=title,native_size=entry['native_size'],duration=entry['duration'],review_status=entry['review_status']))
  print(f'Archived {i+1}/9: {title}',flush=True)
 assert file_hash(ROOT/'library/approved/index.json')==before['approved_index_sha256']
 for digest,old in before['collection']['entries'].items():
  now=collection['entries'][digest]
  for key in ['file','sha256','md5','source_id','approved_in','usage_history']:assert now[key]==old[key],(digest,key)
 rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));by_path={r['file']:r for r in rows}
 for old in before['catalog']:
  assert by_path[old['file']]==old,old['file']
  st=(ROOT/'library'/old['file']).stat();saved=before['library_files'][old['file']];assert st.st_size==saved['bytes'] and st.st_mtime_ns==saved['mtime_ns']
 for r in receipts:
  assert file_hash(r['archive'])==r['sha256'] and file_hash(r['archive'],'md5')==r['md5'];assert file_hash(r['original'])==r['sha256']
 contact_sheet(collection,ROOT/'library/pinterest')
 receipt=dict(status='NINE_BYTE_UNIQUE_CANDIDATES_ARCHIVED_MD5_SHA256_VERIFIED',date='2026-12-11',added=9,collection_total=len(collection['entries']),main_catalog_total=len(rows),old_collection_entries_preserved=len(before['collection']['entries']),old_main_catalog_rows_paths_sizes_mtimes_preserved=len(before['catalog']),approved_index_unchanged=True,production_approval_granted=False,original_downloads_retained=True,cleanup_performed=False,unrelated_downloads_untouched=True,visual_review='27actual context samples inspected for descriptions only; production motion/authenticity not approved.',duplicate_note='One likely alternate encoding of existing bonfire scene, clearly tagged/cautioned; exact decoded frame hashes differ. Ten exact prior archives skipped.',files=receipts)
 write_json(P/'receipt.json',receipt)
 v=read_json(ROOT/'library/pinterest/verification.json');v.update(clips=len(collection['entries']),main_catalog_total=len(rows),latest_intake_receipt=str((P/'receipt.json').relative_to(ROOT)),latest_intake_added=9,latest_intake_unreviewed=9,latest_intake_old_collection_entries_preserved=26,latest_intake_old_main_catalog_rows_preserved=286,contact_sheet_pages=4,latest_intake_original_downloads_retained=True,latest_intake_approved_index_unchanged=True);write_json(ROOT/'library/pinterest/verification.json',v)
 print('COMPLETE:35Pinterestclips,295maincatalogentries;9newunreviewedbytevariants,includingoneflaggedbonfirescenevariant. Originals retained.',flush=True)
if __name__=='__main__':main()
