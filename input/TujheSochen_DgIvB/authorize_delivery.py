"""Record the user's sync acceptance after the disclosed current-video warning."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
r=read_json(ROOT/'output'/P.name/'qa_upload/report.json')
assert r['technical_status']==r['manual_status']=='PASSED' and all(r['checks'].values())
assert file_hash(r['video'])==r['sha256']=='6d0592ef4f964db8edfd17cd79f307527f884bb877bb6907f91f94e88236f1ed'
assert r['hook_exit_code']==1 and r['hook_output'].count('FAIL:')==1 and '1.1%' in r['hook_output']
write_json(P/'hook_delivery_authorization.json',dict(approved=True,version='1.0.0',date='2026-12-12',user_answer='sync',context='After completed video was shown with 1.1percent first-second motion versus3percent target and explicit keep-opening-and-sync vs revise choice, user replied sync.',video_sha256=r['sha256'],hook_output=r['hook_output'],scope='Accept only the disclosed first-second motion warning for this exact completed video. Keep exact bytes/composition. No global threshold or future-project waiver. All technical/manual/source/sequence gates remain mandatory.'))
pending=read_json(P/'hook_choice_pending.json');pending.update(status='ACCEPTED_KEEP_EXACT_VIDEO_AND_SYNC',no_approval_yet=False,user_answer='sync');write_json(P/'hook_choice_pending.json',pending)
recipe=read_json(P/'recipe_memory.json');recipe.update(status='EXACT_VIDEO_SYNC_AUTHORIZED',next_action='Run existing deliver_after_review.py hidden; currentvideo motion waiver hashbound to actual report/user sync instruction. Verify5fileDesktopDrive/library preservation/scoped recycling. Do not rerender.',qa=recipe['qa'].replace('Hook onlyfirstsecondmotion1.1<3failed; no waiver.','Hook firstsecondmotion1.1<3 warning retained; user explicitly accepts exactvideo and requests sync. Narrow exact-byte waiver recorded.'))
write_json(P/'recipe_memory.json',recipe)
print('Exact-video sync acceptance recorded; warning retained and global thresholds unchanged.')
