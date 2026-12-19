"""Drive sync: scoped robocopy of the verified Desktop package, SHA256 check. Never re-encodes."""
from pathlib import Path
import json, hashlib, subprocess
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/'output/MohabbatSiZamana_DgRfT'
m = json.loads((OUT/'delivery_manifest.json').read_text(encoding='utf-8'))
DEST = Path(m['desktop']); DRIVE_ROOT = Path('H:/My Drive/Footage Reels'); DRIVE = DRIVE_ROOT/DEST.name
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for row in m['files']: assert sha(DEST/row['file']) == row['sha256'], row['file']
if not DRIVE_ROOT.exists(): raise SystemExit('Drive mount unavailable; Desktop package retained.')
assert not DRIVE.exists() or not any(DRIVE.iterdir()), 'Drive folder already has content; refusing to overwrite'
r = subprocess.run(['robocopy', str(DEST), str(DRIVE), '/E', '/R:2', '/W:2', '/NP', '/NFL', '/NDL'], capture_output=True, text=True)
assert r.returncode < 8, r.stdout
for row in m['files']: assert sha(DRIVE/row['file']) == row['sha256'], row['file']
assert len(list(DRIVE.rglob('*.mp4'))) == 1
m.update(status='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED', drive=str(DRIVE), robocopy_exit_code=r.returncode, cloud_upload_confirmed=False,
         cloud_note='Mounted Drive folder copies SHA256 verified; independent cloud completion not confirmed.')
m.pop('note', None)
(OUT/'delivery_manifest.json').write_text(json.dumps(m, indent=2)+'\n', encoding='utf-8')
print('All 5 files Desktop/Drive-folder SHA256 verified; cloud completion unconfirmed.')
