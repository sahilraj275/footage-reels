"""Review-only: numbered shot sheet + full-song ungraded shot montage. No production render."""
from pathlib import Path
import sys, json, subprocess, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/'engine'))
from footage.config import read_json, write_json, file_hash
P = Path(__file__).resolve().parent; OUT = ROOT/'output'/P.name
cat = read_json(ROOT/'library/pinterest/catalog.json')['entries']
REVEAL = 79/30; END = 1416/30
# (title, song start, song end, source in, lyric, reason)
D = [
 ('Moonlit clouds above red flowering vines and a gate', REVEAL, 8.9, 0.0, 'Woh bahaarein, woh chaandni raatein',
  'Opener: literal spring blossom + moonlight; clouds drift across the moon from frame 0; bench and petals add a personal place.'),
 ('Birds around a bright moon beside a roof', 8.9, 17.0, 1.0, 'Humne ki thi jo pyaar ki baatein',
  'Birds circling the moon together; clean open purple sky for readable lyrics.'),
 ('Large moon beside a palm at dusk', 17.0, 23.85, 1.0, 'Un nazaaron ki yaad aayegi',
  'A remembered view: warm dusk moon, palm silhouette and passing birds.'),
 ('Crescent moon and a flying silhouette', 23.85, 32.2, 0.6, 'Jab khayaalon mein mujhko laaoge',
  'A single bird crossing a crescent: one person in the other\'s thoughts; soft lavender lyric space.'),
 ('Sweeping dusk clouds above trees and wires', 32.2, END, 0.5, 'Tum mujhe yun bhula na paoge (x2)',
  'Everyday phone-feel sky over trees and wires; slow cloud drift holds the repeated closing line.'),
]
shots = []
for i, (t, a, b, sin, lyric, why) in enumerate(D):
    e = next(e for e in cat.values() if e['title'] == t)
    src = ROOT/'library/pinterest'/e['file']; assert file_hash(src) == e['sha256']
    assert sin + (b - a) <= e['duration'], t
    shots.append(dict(shot_id=f'S{i+1:02}', title=t, file=str(src.relative_to(ROOT)).replace('\\', '/'),
        sha256=e['sha256'], native_size=e['native_size'], orientation='portrait 9:16',
        source_duration=round(e['duration'], 3), source_in=sin, source_out=round(sin + b - a, 3), speed=1,
        reel_start=round(a, 3), reel_end=round(b, 3), lyric=lyric, reason=why,
        recorded_uses=len(e.get('usage_history') or []), country=e.get('country'), creator=e.get('creator')))
# numbered sheet
f = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 20); fs = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 16)
cw, ch = 300, 533; sheet = Image.new('RGB', (5*(cw+10)+10, ch+200), '#141414'); d = ImageDraw.Draw(sheet)
for i, s in enumerate(shots):
    cap = cv2.VideoCapture(str(ROOT/s['file'])); cap.set(cv2.CAP_PROP_POS_MSEC, (s['source_in']+.3)*1000)
    ok, fr = cap.read(); cap.release(); assert ok
    x = 10 + i*(cw+10)
    sheet.paste(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((cw, ch)), (x, 50))
    d.text((x, 12), f"{i+1}. {s['shot_id']}", font=f, fill='#ffdf16')
    d.multiline_text((x, ch+58), f"{s['native_size']} portrait\nsrc {s['source_in']:.1f}-{s['source_out']:.1f}s\nreel {s['reel_start']:.2f}-{s['reel_end']:.2f}s\n{s['lyric'][:34]}",
                     font=fs, fill='white', spacing=4)
sheet.save(OUT/'review_v1_shots.jpg', quality=92)
# montage: black under the title, then shots at their reel timing, full original audio
inputs = ['-f', 'lavfi', '-t', f'{REVEAL:.6f}', '-i', 'color=c=black:s=540x960:r=30']
fl = ['[0:v]setsar=1[v0]']
for i, s in enumerate(shots, 1):
    dur = s['reel_end'] - s['reel_start']
    inputs += ['-ss', str(s['source_in']), '-t', f'{dur:.4f}', '-i', str(ROOT/s['file'])]
    fl.append(f"[{i}:v:0]fps=30,scale=540:960:flags=lanczos,setsar=1,trim=duration={dur:.4f},setpts=PTS-STARTPTS,"
              f"drawtext=fontfile='C\\:/Windows/Fonts/segoeuib.ttf':text='{i}':x=18:y=18:fontsize=34:fontcolor=0xffdf16:box=1:boxcolor=black@0.5[v{i}]")
fl.append(''.join(f'[v{i}]' for i in range(6)) + 'concat=n=6:v=1:a=0[v]')
mont = OUT/'review_v1_shots_montage.mp4'
subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'warning', '-y', '-threads', '2'] + inputs +
               ['-i', str(P/'song.m4a'), '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '6:a:0',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', str(mont)], check=True)
write_json(P/'shot_selection.json', dict(review_version='v1', status='PENDING_USER_APPROVAL', shots=shots,
    reveal_frame=79, reveal_seconds=round(REVEAL, 4), cuts_song_seconds=[8.9, 17.0, 23.85, 32.2],
    song_sha256=file_hash(P/'song.m4a'), montage=str(mont), montage_sha256=file_hash(mont),
    sheet=str(OUT/'review_v1_shots.jpg'),
    limitations=['All five native 720x1280; final 1080 upload needs upscale authorization.',
                 'Country/creator/licence UNVERIFIED (Pinterest); not established as India.',
                 'Shots 1-3 look stylised/possibly edited (moon size, cloud speed); disclosed, not claimed as phone recordings.',
                 'Montage is 540x960 ungraded source preview without lyric overlay.']))
print('PREVIEW COMPLETE')
