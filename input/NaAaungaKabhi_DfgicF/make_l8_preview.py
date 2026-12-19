"""Review-only L8 'Cascade word-by-word' preview for NaAaungaKabhi_DfgicF (NOT the final render).

Frames 0..reveal-1 come from the approved-candidate transition preview (Intezaar title + burns).
From the reveal, each shot is read from its library clip at the proposed in-point, scaled to 1080x1920,
graded with engine/looks.py moody_cinema (seed 7), watermarked with engine/watermark.py and overlaid with
L8 words (Edge-shaped via engine/html_text.py) on their measured sung onsets. Song plays untouched from 0.

python input/NaAaungaKabhi_DfgicF/make_l8_preview.py [--stills]
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
import html_text, looks, watermark  # noqa: E402

P = ROOT / 'input/NaAaungaKabhi_DfgicF'
OUT = ROOT / 'output/NaAaungaKabhi_DfgicF'
W, H, FPS = 1080, 1920, 30
FONT = 'C:/Windows/Fonts/times.ttf'
SIZE = 72
WHITE, YELLOW = (251, 253, 254), (242, 209, 22)
STEP_Y = 82
spec = json.loads((P / 'l8_layout.json').read_text(encoding='utf-8'))
job = json.loads((P / 'signature.json').read_text(encoding='utf-8'))
TRANSITION = OUT / 'review_v1_transition_hd.mp4'
REVEAL = spec['reveal_frame']
SONG = P / 'song.mp3'
NFR = int(np.ceil(spec['song_seconds'] * FPS))


def sprites():
    items, keys = [], []
    for shot in spec['shots']:
        for st in shot['stacks']:
            for w in st['words']:
                k = (w['text'], w['color'])
                if k not in keys:
                    keys.append(k)
                    items.append(dict(text=w['text'], font=FONT, size=SIZE, pad=6,
                                      color=YELLOW if w['color'] == 'yellow' else WHITE))
    ims = html_text.render(items)
    return {k: np.asarray(im.convert('RGBA')).astype(np.float32) for k, im in zip(keys, ims)}


def layout(stack, spr):
    """Staircase: each word one step down, starting near the right part of the word above."""
    x, y = stack['x'], stack['y']
    pos = []
    for w in stack['words']:
        s = spr[(w['text'], w['color'])]
        pos.append((x, y))
        x = x + int(s.shape[1] * stack.get('x_frac', 0.55))
        x = min(x, W - 60 - 1)
        y += STEP_Y
    return pos


def composite(rgb, s, x, y):
    h, w = s.shape[:2]
    x2, y2 = min(x + w, W), min(y + h, H)
    a = s[:y2 - y, :x2 - x, 3:4] / 255
    reg = rgb[y:y2, x:x2].astype(np.float32)
    rgb[y:y2, x:x2] = (reg * (1 - a) + s[:y2 - y, :x2 - x, :3] * a + 0.5).astype(np.uint8)


def read_clip(path, start, n):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{start:.3f}', '-i', str(ROOT / path), '-vf',
           f'fps={FPS},scale={W}:{H}:flags=lanczos', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(fr) < n:
        fr = np.concatenate([fr, np.repeat(fr[-1:], n - len(fr), 0)])
    return fr


def frames_for_shot(i, shot, spr, rng):
    a, b = shot['start_frame'], shot['end_frame']
    clip = job['clips'][i]
    src = read_clip(clip['file'], clip['in'], b - a)
    pos = [layout(st, spr) for st in shot['stacks']]
    for k in range(b - a):
        t = (a + k) / FPS
        x = looks.grade(src[k].astype(np.float32) / 255, 'moody_cinema', rng)
        rgb = (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
        rgb = np.ascontiguousarray(rgb)
        watermark.apply(rgb, t)
        for st, ps in zip(shot['stacks'], pos):
            if not (st.get('from', 0) <= t < st.get('until', 1e9)):
                continue
            for w, (x0, y0) in zip(st['words'], ps):
                if t + 1e-6 >= w['on']:
                    composite(rgb, spr[(w['text'], w['color'])], x0, y0)
        yield rgb


def title_frames():
    cmd = ['ffmpeg', '-v', 'error', '-i', str(TRANSITION), '-frames:v', str(REVEAL), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def main():
    stills = '--stills' in sys.argv
    spr = sprites()
    rng = np.random.default_rng(7)
    OUT.mkdir(parents=True, exist_ok=True)
    if stills:
        from PIL import Image
        for i, shot in enumerate(spec['shots']):
            last = None
            for last in frames_for_shot(i, shot, spr, rng):
                pass
            Image.fromarray(last).save(OUT / f'review_v1_l8_shot{i + 1}.png')
        return
    out = OUT / 'review_v1_l8_preview.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', str(SONG), '-map', '0:v', '-map', '1:a',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '192k', '-t', f"{NFR / FPS:.6f}", '-movflags', '+faststart', str(out)],
                           stdin=subprocess.PIPE)
    n = 0
    for f in title_frames():
        enc.stdin.write(f.tobytes()); n += 1
    for i, shot in enumerate(spec['shots']):
        for f in frames_for_shot(i, shot, spr, rng):
            enc.stdin.write(f.tobytes()); n += 1
    enc.stdin.close(); enc.wait()
    print('frames', n, 'expected', NFR, '->', out)


if __name__ == '__main__':
    main()
