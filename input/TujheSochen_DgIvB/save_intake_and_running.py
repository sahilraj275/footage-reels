from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
origin=Path.home()/'Downloads/DgIvBUWz6xk.mp3'
assert file_hash(origin)==file_hash(P/'song.mp3')
write_json(P/'audio_intake_receipt.json',dict(original=str(origin),staged=str(P/'song.mp3'),sha256=file_hash(origin),md5=file_hash(origin,'md5'),duration=20.876145,bytes=origin.stat().st_size,copy_verified=True,recording_identity='UNVERIFIED'))
recipe=read_json(P/'recipe_memory.json');recipe.update(status='SOLE_UPLOAD_RENDER_RUNNING',build_pid=int((P/'build_pid.txt').read_text(encoding='utf-8')),next_action='Inspect build_stdout/stderr; guarded hidden two-pass render running. Do not launch duplicate. After completion inspect encodedQA and actualphone/motion/onset/cut/loop sheets. Hook failures stay unwaived until concrete-version user acceptance; only then exact5fileDesktopDrive delivery/library/scopedrecycle.')
write_json(P/'recipe_memory.json',recipe)
with (P/'RESUME.txt').open('a',encoding='utf-8') as f:f.write('\nCURRENT: guarded hidden/BelowNormal build running PID'+str(recipe['build_pid'])+'. Inspect logs; no duplicate render. recipe_memory.json current.\n')
print('Verified audio-intake and actual running handoff persisted.')
