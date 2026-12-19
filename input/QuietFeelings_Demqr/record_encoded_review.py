"""Bind actual encoded review notes to exact finished bytes; no automatic visual verdict."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
OUT=ROOT/'output'/P.name;qa=OUT/'qa_upload';r=read_json(qa/'report.json')
assert r['technical_status']=='PASSED' and all(r['checks'].values()) and r['hook_exit_code']==0
assert file_hash(r['video'])==r['sha256']
timing=read_json(P/'word_timing_validation.json')
assert timing['status']=='PASSED' and timing['renderer_sha256']==file_hash(ROOT/'engine/render_quiet_feelings.py')
notes=read_json(P/'encoded_review_notes.json')
assert notes['status']=='PASSED' and notes['video_sha256']==r['sha256']
images=[*sorted(qa.glob('encoded_phone_sheet_*.jpg')),qa/'encoded_motion_sheet.jpg',qa/f'{P.name}_UPLOAD_hook.jpg',
 OUT/'SunaHai_cover1_flowers.jpg',OUT/'SunaHai_cover2_rain.jpg']
assert len(list(qa.glob('frame_*.jpg')))==notes['encoded_phone_samples']==len(r['sampled_encoded_frame_indices'])
review=dict(**notes,files={str(f.relative_to(ROOT)):file_hash(f) for f in images},
 limits='Actual sampled encoded vision; no uninterrupted playback or direct audio-listening claim. Source country, creator, licence and recording reciter/version remain unknown; poet verified separately as Ahmad Faraz.')
write_json(P/'encoded_review.json',review)
r.update(manual_status='PASSED',manual_review_file=str(P/'encoded_review.json'));write_json(qa/'report.json',r)
state=read_json(P/'footage/progress.json');state['render'].update(status='QA_PASSED',output=r['video'],sha256=r['sha256']);write_json(P/'footage/progress.json',state)
print('Actual encoded phone, motion, hook and two-cover review recorded PASS.',flush=True)
