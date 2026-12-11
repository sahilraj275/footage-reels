"""Save completed delivery facts after both actual encoded reviews and verified sync."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent;OUT=ROOT/'output'/P.name
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
 master=read(OUT/'qa_master/report.json');upload=read(OUT/'qa_upload/report.json');delivery=read(OUT/'delivery_manifest.json')
 for r in (master,upload):
  assert r['technical_status']=='PASSED' and r['manual_status']=='PASSED' and r['hook_exit_code']==0
  assert sha(Path(r['video']))==r['sha256']
 for row in delivery['files']:
  for target in (Path(delivery['desktop']),Path(delivery['drive'])):assert sha(target/row['file'])==row['sha256']
 recipe=dict(date='2026-12-09',title='Saiyaara - Yaadon Ke Taare - Everyday Indian Memories',status='COMPLETED_DESKTOP_AND_DRIVE_FOLDER_VERIFIED',authorization='User downloaded all four selected portrait clips and requested final with red reference typography. Standing automatic Drive delivery after QA.',master=master['video'],master_sha256=master['sha256'],upload=upload['video'],upload_sha256=upload['sha256'],audio=dict(file=str(P/'song.mp3'),sha256=sha(P/'song.mp3'),duration=23.151701,full_source_unchanged=True,qa=master['audio']),video=dict(width=1080,height=1920,fps=30,frames=695,cuts=[5.92,11.28,17.48],grade='moody_cinema',push=.07,watermark='© @scenebysahil',typography=read(P/'typography_override.json')),sources=read(P/'selected_sources.json'),source_qa='Each actual five source/crop pairs and eighteen ordered motion samples reviewed; native1080x1920downloads. No source-gate exceptions.',visual_qa='Actual phone lyric previews, revised river text position and encoded master/upload phone/motion/cut/loop samples inspected.',qa=dict(master=str(OUT/'qa_master/report.json'),upload=str(OUT/'qa_upload/report.json')),delivery=delivery,recording_artist_version='Unverified; captions credit original composition only.',resume='Use saved source hashes, shot plan, local red override and frozen configuration. Do not reselect/rerender completed video without request.',cleanup='Not authorized or performed.')
 write(P/'recipe_memory.json',recipe)
 state=read(P/'footage/progress.json');state['render']['qa']=dict(status='PASSED',report=str(OUT/'qa_master/report.json'),sha256=master['sha256'],encoded_visual_review_complete=True,hook_status='PASSED');state['render']['delivery']=dict(status=delivery['status'],manifest=str(OUT/'delivery_manifest.json'),upload=upload['video'],cloud_upload_confirmed=False);write(P/'footage/progress.json',state)
 status=ROOT/'docs/IMPLEMENTATION_STATUS.md';text=status.read_text(encoding='utf-8');start=text.index('- **RUNNING SAIYAARA FINAL BUILD 2026-12-09:**');end=text.index('\n- ',start+2)
 entry='''- **COMPLETED SAIYAARA FINAL AND DRIVE PACKAGE 2026-12-09:** input/NewSong_Everyday_DfTX4.
  Four user-selected native1080x1920sources28212369/37298724/33741230/40764758:
  Indian train, Varanasi boats/birds, Mumbai cafe rain and chai stall. Landscape
  Chennai withdrawn. Full23.151701s audio,695frames30fps,cuts5.92/11.28/17.48.
  Per-reel reference override: deep-red Roman RGB180/8/8 at.90, fine58px/400white
  Urdu; protected grade,7percentpush,watermark retained. Shared defaults unchanged.
  Actual source/motion, composed phone layouts and encoded master/upload cut/loop
  review passed. Complete decode/audio/BT709/framecount/hook QA PASSED. Upload,
  two covers and two Captions files in Desktop and mounted Drive folder
  Saiyaara_YaadonKeTaare; all5files SHA256-verified. Cloud upload completion not
  independently confirmed. Receipts in output/NewSong_Everyday_DfTX4 and
  recipe_memory.json. No final build/sync-copy work remains. No cleanup/publication.
'''
 status.write_text(text[:start]+entry+text[end:],encoding='utf-8')
 history=ROOT/'docs/PROJECT_HISTORY.md';text=history.read_text(encoding='utf-8')
 if 'SAIYAARA FINAL DELIVERED:' not in text:
  text+=f'\n- 2026-12-09 - SAIYAARA FINAL DELIVERED: four fresh India-supported nativeportrait sources28212369/37298724/33741230/40764758; full23.151701s audio,695frames1080x1920/30. User reference red Roman override local to reel, fine white Urdu; shared defaults unchanged. Actual source/crop/motion, phone layouts and encoded master/upload/cut/loop visual review plus complete decode/audio/BT709/hook QA PASSED. Upload SHA256 {upload["sha256"]}. Desktop and mounted Drive Saiyaara_YaadonKeTaare package5files SHA256-verified; independent cloud completion unconfirmed. Recipe, config/source manifests and receipts saved. No cleanup or social publication.\n'
  history.write_text(text,encoding='utf-8')
 print('Verified final recipe, shared history/handoff and delivery state saved.',flush=True)
if __name__=='__main__':main()
