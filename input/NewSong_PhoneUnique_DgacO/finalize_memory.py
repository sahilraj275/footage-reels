"""Record completed QA and verified Desktop/Drive copies for either agent."""
from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output'/P.name
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    delivery=read(OUT/'delivery_manifest.json');master=read(OUT/'qa_master/report.json');upload=read(OUT/'qa_upload/report.json')
    for r in [master,upload]:
        assert r['manual_status']=='PASSED' and r['technical_status']=='PASSED' and r['hook_exit_code']==0
        assert sha(Path(r['video']))==r['sha256']
    for row in delivery['files']:
        for target in [Path(delivery['desktop']),Path(delivery['drive'])]:assert sha(target/row['file'])==row['sha256']
    recipe=dict(date='2026-12-08',title='Ek Dil Ek Jaan - Ishq Bhi Tu - Everyday Phone Views',status='COMPLETED_DESKTOP_AND_DRIVE_FOLDER_VERIFIED',authorization='User requested final after six selected downloads and standing automatic Drive sync after every build.',master=master['video'],master_sha256=master['sha256'],upload=upload['video'],upload_sha256=upload['sha256'],audio=dict(file=str(P/'song.mp3'),sha256=sha(P/'song.mp3'),duration=26.123855,full_source_unchanged=True,qa=master['audio']),video=dict(width=1080,height=1920,fps=30,frames=784,cuts=[4.60,7.02,11.94,16.80,19.28],grade='moody_cinema',push=.07,watermark='© @scenebysahil',typography='Pinned dark Roman RGB28/26/26 at.72; fine58px/400white Urdu phrase through middle with fractional stroke thinning; unchanged protected fonts/grade/watermark.'),sources=read(P/'selected_sources.json'),source_qa='Actual5context/crop pairs and18motion samples per source; no hard-gate exceptions.',visual_qa='Actual21phone previews plus11revised placement stills, encoded master/upload phone/motion/cut/loop samples inspected.',qa=dict(master=str(OUT/'qa_master/report.json'),upload=str(OUT/'qa_upload/report.json')),delivery=delivery,recording_artist_version='Unverified; caption credits original composition only.',resume='Use saved state/configuration/source hashes; do not reselect or rerender completed work.',cleanup='Not authorized or performed.')
    write(P/'recipe_memory.json',recipe)
    state=read(P/'footage/progress.json');state['render']['qa']=dict(status='PASSED',report=str(OUT/'qa_master/report.json'),sha256=master['sha256'],encoded_visual_review_complete=True,hook_status='PASSED');state['render']['delivery']=dict(status=delivery['status'],manifest=str(OUT/'delivery_manifest.json'),upload=upload['video'],cloud_upload_confirmed=delivery['cloud_upload_confirmed']);write(P/'footage/progress.json',state)
    status=ROOT/'docs/IMPLEMENTATION_STATUS.md';text=status.read_text(encoding='utf-8')
    start=text.index('- RUNNING ISHQ BHI TU FINAL BUILD2026-12-08:');end=text.index('\n- ',start+2)
    entry='''- COMPLETED ISHQ BHI TU FINAL AND DRIVE PACKAGE2026-12-08: input/NewSong_PhoneUnique_DgacO.
  Six selected new everyday phone-view sources retained; rejected puddle omitted,
  porch chime34568268replaces6. All6native1080x1920, exact source hashes frozen.
  Full26.123855s audio,784frames30fps,cuts4.60/7.02/11.94/16.80/19.28.
  Dark Roman and fine58px/400white Urdu, protected grade/7percentpush/watermark.
  Actual source/motion, final phone layouts and encoded master/upload phone,
  motion, cuts and loop reviewed. Complete decode/audio/BT709/hook QA PASSED.
  Upload EkDilEkJaan_IshqBhiTu_UPLOAD.mp4,2covers,2caption files in matching
  Desktop/Footage Reels and H:/My Drive/Footage Reels/EkDilEkJaan_IshqBhiTu.
  All5files SHA256-verified against mounted Drive copy. Cloud upload completion
  not independently confirmed. Receipts in output/NewSong_PhoneUnique_DgacO,
  recipe_memory.json preserves all source/config/QA/delivery facts for either
  agent. Automatic Drive sync is now standing user authorization after QA.
  No render or sync-copy work remains. No social posting or cleanup performed.
'''
    status.write_text(text[:start]+entry+text[end:],encoding='utf-8')
    history=ROOT/'docs/PROJECT_HISTORY.md';text=history.read_text(encoding='utf-8');line=f"\n- 2026-12-08 - ISHQ BHI TU FINAL DELIVERED: six fresh nativeportrait sources14436328/40715869/34748154/36354856/37410234/34568268; original rejected puddle excluded. Full26.123855s audio,784frames1080x1920/30, dark Roman/fine white Urdu. Actual source/motion/phone and encoded master/upload/cut/loop review plus full decode/audio/BT709/hook QA PASSED. Upload SHA256 {upload['sha256']}. Desktop and mounted Drive EkDilEkJaan_IshqBhiTu package5files SHA256-verified; independent cloud completion unconfirmed. Automatic Drive authorization saved for both. Recipe/receipts preserved. No cleanup/social publication.\n"
    if 'ISHQ BHI TU FINAL DELIVERED:' not in text:history.write_text(text+line,encoding='utf-8')
    print('Completed recipe, shared history/handoff and verified delivery state saved.')

if __name__=='__main__':main()
