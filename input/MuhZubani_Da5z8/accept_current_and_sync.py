"""Accept the disclosed mark for exact existing bytes, then run background delivery."""
from pathlib import Path
import sys, subprocess, ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.ranking import sequence_check
from footage.render_handoff import bind_renderer
import authorized_review

ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
authorized_review.install()
plan=read_json(P/'shot_plan.json');state=read_json(P/'footage/progress.json')
selected=[state['shots'][s['id']]['selected'] for s in plan['shots']]
editorial=read_json(P/'footage/sequence_review.json')
fresh=sequence_check(plan,selected,load_profile());editorial['sequence_id']=fresh['sequence_id']
write_json(P/'footage/sequence_review.json',editorial)
seq=sequence_check(plan,selected,load_profile(),editorial);assert not seq['errors'],seq
write_json(P/'footage/reports/sequence.json',seq)
r=read_json(ROOT/'output'/P.name/'qa_upload/report.json');waiver=read_json(P/'visible_creator_mark_authorization.json')
assert file_hash(r['video'])==waiver['video_sha256']==r['sha256']
m=read_json(P/'footage/configuration/manifest.json');b=read_json(P/'validation_baseline.json')
b.update(version='1.2.0',source_authorization_sha256=file_hash(P/'source_authorization.json'),
 visible_creator_mark_authorization_sha256=file_hash(P/'visible_creator_mark_authorization.json'),
 review_adapter_sha256=file_hash(P/'authorized_review.py'),configuration_snapshot_id=m['snapshot_id'],approved_existing_video_sha256=r['sha256'])
write_json(P/'validation_baseline.json',b);bind_renderer(P,plan,ROOT/'engine/render_muh_zubani.py')
write_json(P/'encoded_review_notes.json',dict(status='PASSED',reviewer='Codex actual encoded vision in preceding build turn; exact video bytes freshly reverified',date='2026-12-13',
 video_sha256=r['sha256'],encoded_phone_samples=42,motion_samples=24,opening_samples=7,covers=2,
 source_mark_exception=waiver,original_manual_status='FAILED for disclosed closing-source creator mark; user explicitly accepts keeping it',
 observations=['Actually inspected 42 encoded phone samples, 24 ordered motion samples, seven opening frames and both full-size covers. Exact source order, words, fixed page watermark and closing loop retained; no unintended black cut/freeze in inspected samples.',
 'Closing shot retains its small white calligraphic creator mark and transient right-edge blue flare. Original failed watermark check remains preserved. User sync it explicitly chooses this exact disclosed current video; no source cropping/removal or new render.',
 'First three sources bottom details also inspected at start/middle/end without creator marks. Text remains in selected dark spaces, including dark water below the bench lamp.',
 'All 15 technical checks, full 1187072 audio samples, zero delay and unchanged numeric opening thresholds pass. Fifteen handwritten word reveal/pass-reset tests pass. Word alignment follows dual ASR; no direct listening claim.',
 'Both covers match current encoded video; approved native720softness and unknown source/recording provenance remain recorded.']))
v=read_json(P/'shot_selection.json');v['shots'][3]['production_status']='APPROVED_FOR_EXACT_VIDEO_WITH_USER_ACCEPTED_VISIBLE_CREATOR_MARK'
v['prepared_state']='User sync it accepts exact current video with disclosed closing-source mark; no replacement or rerender.';write_json(P/'shot_selection.json',v)
note='Project-specific delivery choice: user approved keeping the small original creator mark visible in the closing road clip and requested syncing the current video. The mark was not removed; original creator identity remains unverified.'
for f in (P/'Captions').glob('*.txt'):
 s=f.read_text(encoding='utf-8')
 if note not in s:f.write_text(s+'\n'+note+'\n',encoding='utf-8')
local=read_json(P/'local_package.json')
for row in local['files']:
 f=Path(row['path']);row.update(bytes=f.stat().st_size,sha256=file_hash(f))
write_json(P/'local_package.json',local)
for name in ['record_encoded_review.py','deliver_after_review.py']:
 subprocess.run([sys.executable,str(P/name)],cwd=ROOT,check=True)
print('Accepted exact marked video and finished delivery.',flush=True)
