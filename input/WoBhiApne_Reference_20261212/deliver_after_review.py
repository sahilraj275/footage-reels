"""Exact approved delivery, existing library refresh, scoped recycling and shared closeout."""
from pathlib import Path
import sys,subprocess,csv,ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from footage.approved_library import ApprovedFootageLibrary

def main():
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 out=ROOT/'output'/P.name;r=read_json(out/'qa_upload/report.json')
 assert r['technical_status']==r['manual_status']=='PASSED' and r['reference_layout_qa']['status']=='PASSED'
 assert file_hash(r['video'])==r['sha256']
 for command in ['prepare','sync']:subprocess.run([sys.executable,str(ROOT/'engine/deliver_wo_bhi_apne.py'),command],cwd=ROOT,check=True)
 archives=read_json(P/'source_library_preservation.json')['files'];ApprovedFootageLibrary().record_use(P.name,'delivery:WoBhiApne_OneLastQawwali:2026-12-12',{s['sha256'] for s in archives})
 subprocess.run([sys.executable,str(ROOT/'engine/build_library.py')],cwd=ROOT,check=True)
 subprocess.run([sys.executable,str(ROOT/'engine/pinterest_library.py'),'refresh','--contact-sheet'],cwd=ROOT,check=True)
 d=read_json(out/'delivery_manifest.json');assert len(d['files'])==5
 for row in d['files']:
  for root in ['desktop','drive']:assert file_hash(Path(d[root])/row['file'])==row['sha256']
 before=read_json(P/'library_inventory_before.json');rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));by_path={row['file']:row for row in rows}
 for name,saved in before.items():
  path=ROOT/'library'/name;assert path.stat().st_size==saved['bytes'] and path.stat().st_mtime_ns==saved['mtime_ns'] and by_path[name]['md5']==saved['md5']
 for source in archives:assert file_hash(source['library_path'])==source['sha256'] and file_hash(source['library_path'],'md5')==source['md5']
 write_json(P/'library_preservation_final.json',dict(old_paths_sizes_mtimes_md5_preserved=len(before),catalog_entries=len(rows),selected_archives=archives,delivery_files_verified=5))
 files=[]
 for name in ['upload_2pass-0.log','upload_2pass-0.log.mbtree']:
  path=out/name
  if path.exists():files.append(dict(path=str(path),sha256=file_hash(path),archive=None))
 write_json(P/'cleanup_plan.json',dict(authorization='Standing scoped cleanup after verified delivery and source preservation; only unused pass files. Reference Download and active sources retained.',files=files))
 subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(P/'recycle_verified.ps1')],cwd=ROOT,check=True)
 cleanup=read_json(P/'cleanup_receipt.json');assert cleanup['method']=='SendToRecycleBin' and cleanup['bin_emptied'] is False
 collection=read_json(ROOT/'library/pinterest/catalog.json');state=read_json(P/'footage/progress.json');state['render']['qa']=dict(status='PASSED',report=str(out/'qa_upload/report.json'),raw_standard_hook_exit=r['hook_exit_code'],reference_layout_status='PASSED',scope='Explicitly approved title/square format; standard report retained and first-footage numeric thresholds unchanged.');state['render']['delivery']=dict(status='DELIVERED_SYNC_VERIFIED',receipt=str(out/'delivery_manifest.json'),cloud_upload_confirmed=False);write_json(P/'footage/progress.json',state)
 result=dict(status='DELIVERED_LIBRARY_PRESERVED_SCOPED_CLEANUP_COMPLETE',video_sha256=r['sha256'],bytes=r['bytes'],frames=r['frame_count'],audio=r['audio'],files_verified=5,desktop=d['desktop'],drive=d['drive'],cloud_upload_confirmed=False,library_entries=len(rows),old_paths_preserved=len(before),pinterest_clips=len(collection['entries']),recycled_files=len(cleanup['files']),reference_download_retained=True)
 write_json(P/'delivery_complete.json',result)
 recipe=read_json(P/'recipe_memory.json');recipe.update(status=result['status'],delivery=result,next_action='No pending render, copy, library work or cleanup. Preserve this exact video and source/style approvals. Future requested resync uses engine/deliver_wo_bhi_apne.py sync only; do not rerender or repeat cleanup. Cloud upload completion remains unconfirmed.');write_json(P/'recipe_memory.json',recipe)
 with (P/'RESUME.md').open('a',encoding='utf-8') as f:f.write('\nCURRENT FINAL COMPLETION: All5 exact Desktop/Drive-folder files SHA256 verified at Footage Reels/WoBhiApne_OneLastQawwali. Library'+str(len(rows))+' prior paths preserved, both source archives MD5/SHA verified, Pinterest'+str(len(collection['entries']))+'. Recycled'+str(len(cleanup['files']))+' unused pass files only; reference Download/source/audit files retained. No pending work. Cloud completion unconfirmed. recipe_memory.json and delivery_complete.json supersede earlier notes.\n')
 entry=('**WO BHI APNE REFERENCE REEL DELIVERED, 2026-12-12:** User approved the shown firepit/Pinterest rain layout and requested final plus Drive sync. Exact2sources and full original679811audio samples retained;425frames1080x1920/30, sole direct9Mbps2passUPLOAD '+str(r['bytes'])+'bytes SHA256 `'+r['sha256']+'`. Approved central square/black titlecard, small serif/emoji/word reveal and warm film burns are scoped to this reel. Existing grade/push/watermark/export unchanged. All'+str(len(r['checks']))+'technical checks and strict reference-layout QA passed, as did actual encoded phone/motion/20word-boundary/2cover review. Raw whole-frame hook result retained for intentional graphic intro; unchanged numeric thresholds passed on first actual footage panel. All5 Desktop/HDrive-folder copies SHA256 verified at `Footage Reels/WoBhiApne_OneLastQawwali`; cloud completion unconfirmed. All'+str(len(before))+' prior catalog paths/sizes/mtimes/MD5 preserved, both archives verified, Pinterest'+str(len(collection['entries']))+'. '+str(len(cleanup['files']))+' unused pass files recycled; reference Download retained, no permanent deletion or bin emptying. Recipe/RESUME/receipts current; no pending work. Original container14.277415s metadata was inflated; complete extracted14.162721s PCM exactly matches original, with no trim/fade/padding. Performer/version and Pinterest provenance remain unverified.')
 for name,anchor in [('IMPLEMENTATION_STATUS.md','## Current work and next action\n\n'),('PROJECT_HISTORY.md','# Project history and reel-specific lessons\n\n')]:
  path=ROOT/'docs'/name;text=path.read_text(encoding='utf-8')
  if '**WO BHI APNE REFERENCE REEL DELIVERED, 2026-12-12:**' not in text:
   assert anchor in text;path.write_text(text.replace(anchor,anchor+'- '+entry+'\n\n',1),encoding='utf-8')
 print('DELIVERY_LIBRARY_AND_SCOPED_CLEANUP_COMPLETE',flush=True)
if __name__=='__main__':main()
