"""Background closeout after the already verified sync; no UI or further delivery."""
from pathlib import Path
import sys,time,subprocess,ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
deadline=time.monotonic()+1800
while not (P/'delivery_complete.json').exists():
 if time.monotonic()>deadline:
  write_json(P/'closeout_worker_status.json',dict(status='WAIT_TIMEOUT',next_action='Inspect delivery_stdout/stderr and resume preservation/cleanup before finalizing. Exact5fileDesktopDrive sync alreadyverified.'));sys.exit(1)
 error=(P/'delivery_stderr.log').read_text(encoding='utf-8',errors='replace')
 if 'Traceback (most recent call last)' in error:
  write_json(P/'closeout_worker_status.json',dict(status='DELIVERY_MAINTENANCE_ERROR',next_action='Inspect delivery_stderr; sync alreadyverified; preservecompletedvideo.'));sys.exit(1)
 time.sleep(5)
subprocess.run([sys.executable,str(P/'finalize_delivery.py')],cwd=ROOT,check=True)
s=read_json(P/'completion_verification.json')
entry=('**TUJHE SOCHEN FINAL DELIVERED / MAINTENANCE COMPLETE, 2026-12-12:** User **sync** accepts exactcompletedvideo after disclosedopeningmotion1.1percent<3target; narrowhashboundauthorization retained with originalnumericfailure, no globalthreshold change. SoleUPLOAD23,968,875bytes SHA256 `'+s['video_sha256']+'`,627frames1080x1920/30,full20.876145s/1,002,055audiosamples/zero delay. All15technical/audio and actual28phone+24temporal+14wordboundary+hook+2cover reviewsPASS. ExactUPLOAD+2covers+Captions/2files Desktop/HDrive-folderSHA256verified at `Footage Reels/TujheSochen_SleeplessNights`; cloudcompletionunconfirmed. Libraryrefresh/preservation complete: all'+str(s['old_paths_preserved'])+' priorpaths/sizes/mtimes/catalogMD5 retained,3selectedarchivesMD5/SHA256verified, catalog'+str(s['library_catalog_entries'])+',Pinterest'+str(s['pinterest_clips'])+'. '+str(s['recycled_files'])+' verifiedredundantaudio/passfiles recycled; no permanentdeletion orbinemptying. Currentrecipe/RESUME/completion_verification/delivery/preservation/cleanupreceipts saved. No pendingrender, sync, librarywork orcleanup; earlierpending/runningentries superseded. Future requestedresync uses existingdeliverer sync only, no rerender/reselection/repeatedcleanup.')
for name,anchor in [('IMPLEMENTATION_STATUS.md','## Current work and next action\n\n'),('PROJECT_HISTORY.md','# Project history and reel-specific lessons\n\n')]:
 path=ROOT/'docs'/name;text=path.read_text(encoding='utf-8')
 if 'TUJHE SOCHEN FINAL DELIVERED / MAINTENANCE COMPLETE' not in text:
  assert anchor in text;text=text.replace(anchor,anchor+'- '+entry+'\n\n',1);path.write_text(text,encoding='utf-8')
write_json(P/'closeout_worker_status.json',dict(status='COMPLETE',verification=s,shared_documents_updated=True))
print('Background closeout complete; shared docs current and no pending work.',flush=True)
