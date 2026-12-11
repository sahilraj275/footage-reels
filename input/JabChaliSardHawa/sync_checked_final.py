"""Sync the exact already-reviewed final, as explicitly requested; no re-encode."""
from pathlib import Path
import hashlib,json,shutil,subprocess,time

ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;OUT=ROOT/'output'/P.name
MASTER=OUT/'JabChaliSardHawa_render.mp4'
DESKTOP=Path('C:/Users/shahi/OneDrive/Desktop/Footage Reels/JabChaliSardHawa_NightMemories')
DRIVE_ROOT=Path('H:/My Drive/Footage Reels');DRIVE=DRIVE_ROOT/DESKTOP.name
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

qa=json.loads((OUT/'qa_master/report.json').read_text(encoding='utf-8'))
assert sha(MASTER)==qa['sha256']=='ed5ce5dc970642ea9b76682ad4b55635e92fb9cab84fcda1e336d6ca914752d3'
assert qa['technical_status']=='PASSED' and all(qa['checks'].values())
assert qa['manual_status']=='PASSED'
assert qa['hook_exit_code']==1
assert [line for line in qa['hook_output'].splitlines() if 'FAIL:' in line]==['  FAIL: almost nothing moves in the first second (2.5% of pixels/frame)']
exception=dict(date='2026-12-09',project=P.name,master_sha256=qa['sha256'],authorization='After being shown the rendered master and its 2.5percent vs3percent first-second motion warning, user explicitly instructed: sync it to the drive.',scope='Deliver this exact reviewed master unchanged, retaining the disclosed motion warning. No global threshold change, different failure, source or replacement master authorized.',hook_exit_code=1,technical_checks='PASSED',visual_review='PASSED')
write(P/'delivery_authorization.json',exception)
DESKTOP.mkdir(parents=True,exist_ok=True)
final=DESKTOP/'JabChaliSardHawa_FINAL.mp4'
if final.exists():assert sha(final)==qa['sha256'],'Existing different final; inspect before overwriting'
else:shutil.copy2(MASTER,final)
assert sha(final)==sha(MASTER)
for t,name in [(0,'JabChaliSardHawa_cover1_lamps.jpg'),(22.8,'JabChaliSardHawa_cover2_ganges.jpg')]:
    if not (DESKTOP/name).exists():
        subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(MASTER),'-map','0:v:0','-frames:v','1','-q:v','1',str(DESKTOP/name)],check=True)
(DESKTOP/'Captions').mkdir(exist_ok=True)
for name in ['Instagram_Reels.txt','YouTube_Shorts.txt']:
    src=P/'Captions'/name;dst=DESKTOP/'Captions'/name
    if dst.exists():assert sha(dst)==sha(src),'Existing different caption; inspect before overwriting'
    else:shutil.copy2(src,dst)
    assert sha(src)==sha(dst)
receipt=dict(date='2026-12-09',desktop=str(DESKTOP),drive=str(DRIVE),master_sha256=sha(MASTER),format='Exact checked CRF15 final master; no new upload re-encode',authorization=exception,cloud_upload_confirmed=False)
files=[f for f in DESKTOP.rglob('*') if f.is_file()]
receipt['files']=[dict(file=f.relative_to(DESKTOP).as_posix(),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(files)]
assert len(files)==5
write(OUT/'package_prepared.json',dict(**receipt,status='LOCAL_PACKAGE_SHA256_VERIFIED'))
print('Local final+2covers+2captions prepared and verified.',flush=True)
for attempt in range(24):
    if DRIVE_ROOT.parent.exists():break
    time.sleep(5)
if not DRIVE_ROOT.parent.exists():
    write(OUT/'delivery_manifest.json',dict(**receipt,status='LOCAL_READY_DRIVE_MOUNT_UNAVAILABLE'))
    raise RuntimeError('Drive mount unavailable; verified Desktop package retained')
DRIVE.mkdir(parents=True,exist_ok=True)
result=subprocess.run(['robocopy',str(DESKTOP),str(DRIVE),'/E','/R:2','/W:2','/NP','/NFL','/NDL'],capture_output=True,text=True)
(OUT/'robocopy.log').write_text(result.stdout+result.stderr,encoding='utf-8');assert result.returncode<8
for item in receipt['files']:
    target=DRIVE/item['file'];assert target.is_file() and sha(target)==item['sha256'],item['file']
write(OUT/'delivery_manifest.json',dict(**receipt,status='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED',robocopy_exit_code=result.returncode,cloud_note='Mounted Drive-folder copies verified; independent cloud upload completion not confirmed.'))
print('All5files SHA256 verified on Desktop and Drive folder. Cloud upload not independently confirmed.',flush=True)
