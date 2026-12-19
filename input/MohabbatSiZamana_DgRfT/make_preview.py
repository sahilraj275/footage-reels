"""Review-only: numbered shot sheet + full-song ungraded shot montage. No production render."""
from pathlib import Path
import sys, json, subprocess, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/'engine'))
from footage.config import read_json, write_json, file_hash
P = Path(__file__).resolve().parent; OUT = ROOT/'output'/P.name
cat = read_json(ROOT/'library/pinterest/catalog.json')['entries']
REVEAL = 92/30; END = 531/30
# (title, song start, song end, source in, lyric, reason)
D = [
 ('Pinterest afternoon clip ac73fdc8', REVEAL, 6.067, 0.3, 'Ye dil tera deewana si',
  'Opener: river ghat at golden dusk, painted boats in front and birds already crossing the sky from frame 0; warm, intimate and Indian-looking (location unverified).'),
 ('Pinterest afternoon clip 00636540', 6.067, 9.1, 2.0, 'Mera ye haal hona si',
  'First-person boat-prow POV drifting toward the sunset: being carried where fate leads; open grey sky holds the lyric.'),
 ('Pinterest afternoon clip 6734d24d', 9.1, 11.6, 2.4, 'Tera milna bahana si',
  'A huge flock gathering across a purple and fire sky: the meeting that changed everything; trim starts after the clip\'s black fade-in.'),
 ('Pinterest afternoon clip 1c9ea96d', 11.6, 14.9, 2.0, 'Mohabbat si, zamana si',
  'Old lakeside palace at dusk with circling birds: an earlier era (zamana); very clean grey sky for the lyric.'),
 ('Pinterest afternoon clip 43229221', 14.9, END, 1.0, 'Ye dil tera deewana si',
  'Soft drifting pink sky with a lone tree: a gentle romantic close on the repeated line.'),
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
               ['-i', str(P/'song.mp3'), '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '6:a:0',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', str(mont)], check=True)
write_json(P/'shot_selection.json', dict(review_version='v1', status='PENDING_USER_APPROVAL', shots=shots,
    reveal_frame=92, reveal_seconds=round(REVEAL, 4), cuts_song_seconds=[6.067, 9.1, 11.6, 14.9],
    song_sha256=file_hash(P/'song.mp3'), montage=str(mont), montage_sha256=file_hash(mont),
    sheet=str(OUT/'review_v1_shots.jpg'),
    limitations=['All five native 720x1280; final 1080 upload needs upscale authorization.',
                 'Country/creator/licence UNVERIFIED (Pinterest); not established as India.',
                 'All five clips were ARCHIVED_UNREVIEWED afternoon-intake Pinterest downloads; reviewed here from actual frames only.','Shot 3 has a black fade at its source start; trim begins at 2.4 s.','Shot 1 source switches to a temple view near 10 s; only 0.3-3.3 s is used.','Ghat/palace scenes look Indian (Varanasi/Udaipur-like) but location is UNVERIFIED.',
                 'Montage is 540x960 ungraded source preview without lyric overlay.']))
print('PREVIEW COMPLETE')
