"""Package the verified sole UPLOAD + 2 covers + Captions to Desktop and Drive; SHA256 verified. Never re-encodes."""
from pathlib import Path
import json, hashlib, shutil, subprocess
ROOT = Path(__file__).resolve().parents[2]; P = Path(__file__).resolve().parent; OUT = ROOT/'output'/P.name
NAME = 'NaAaungaKabhi_NeverComingBack'
DESK = Path('C:/Users/shahi/OneDrive/Desktop/Footage Reels')/NAME; DRIVE_ROOT = Path('H:/My Drive/Footage Reels'); DRIVE = DRIVE_ROOT/NAME
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
qa = json.loads((OUT/'qa_upload/report.json').read_text(encoding='utf-8'))
video = OUT/'NaAaungaKabhi_UPLOAD.mp4'
assert qa['technical_status'] == 'PASSED' and qa['sha256'] == sha(video)
assert not DESK.exists() or not any(DESK.iterdir()), 'Desktop folder exists; refuse to overwrite'
(DESK/'Captions').mkdir(parents=True, exist_ok=True)
shutil.copy2(video, DESK/f'{NAME}_UPLOAD.mp4')
for name, t in [('cover1_dusk_road_tu_na_mila', 5.9), ('cover2_boat_laut_kar', 18.5)]:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', str(video), '-frames:v', '1', '-q:v', '2', str(DESK/f'NaAaungaKabhi_{name}.jpg')], check=True)
for f in ['Instagram_Reels.txt', 'YouTube_Shorts.txt']:
    shutil.copy2(P/'Captions'/f, DESK/'Captions'/f)
files = [dict(file=str(p.relative_to(DESK)).replace('\\', '/'), bytes=p.stat().st_size, sha256=sha(p)) for p in sorted(DESK.rglob('*')) if p.is_file()]
assert len(files) == 5 and next(r for r in files if r['file'].endswith('.mp4'))['sha256'] == qa['sha256']
m = dict(status='DESKTOP_SHA256_VERIFIED', date='2026-12-19', desktop=str(DESK), files=files, cloud_upload_confirmed=False)
if DRIVE_ROOT.exists():
    r = subprocess.run(['robocopy', str(DESK), str(DRIVE), '/E', '/R:2', '/W:2', '/NP', '/NFL', '/NDL'], capture_output=True, text=True)
    assert r.returncode < 8, r.stdout
    for row in files: assert sha(DRIVE/row['file']) == row['sha256'], row['file']
    m.update(status='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED', drive=str(DRIVE), robocopy_exit_code=r.returncode,
             cloud_note='Mounted Drive folder copies SHA256 verified; independent cloud completion not confirmed.')
else:
    m['note'] = 'H: Drive mount unavailable; Desktop package retained for retry.'
(OUT/'delivery_manifest.json').write_text(json.dumps(m, indent=2)+'\n', encoding='utf-8')
print(m['status'])
