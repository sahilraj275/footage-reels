"""Approved L8 main edit for NaAaungaKabhi_DfgicF (review v1, approved 2026-12-19).

Same picture path as the approved make_l8_preview.py (moody_cinema seed 7, fixed watermark, Edge-shaped
L8 words from l8_layout.json), but footage runs from frame 0 so engine/render_intro.py can lay the approved
Intezaar title over frames 0..78 (main_reel mode). Shot 1 holds its approved first source frame (2.00 s)
under the title so the visible trim stays exactly 2.00-6.13 s from the reveal. Song untouched from 0.
Intermediate encode: house CRF15 slow BT.709 tv-range (consumed by the signature UPLOAD export).

python input/NaAaungaKabhi_DfgicF/render_main.py
"""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P))
import make_l8_preview as pv  # noqa: E402

ROOT = pv.ROOT
OUT = pv.OUT / 'NaAaungaKabhi_main.mp4'


def check_assets():
    approval = json.loads((P / 'approved_assets.json').read_text(encoding='utf-8'))
    for name, digest in approval['files'].items():
        path = Path(name) if ':' in name else P / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, 'Approved asset changed: ' + name


def shot_frames(i, shot, spr, rng, start_frame):
    a, b = start_frame, shot['end_frame']
    visible = shot['end_frame'] - shot['start_frame']
    clip = pv.job['clips'][i]
    src = pv.read_clip(clip['file'], clip['in'], visible)
    hold = shot['start_frame'] - a                      # frames under the title (shot 1 only)
    pos = [pv.layout(st, spr) for st in shot['stacks']]
    for k in range(b - a):
        t = (a + k) / pv.FPS
        f = src[max(0, k - hold)]
        x = pv.looks.grade(f.astype(np.float32) / 255, 'moody_cinema', rng)
        rgb = np.ascontiguousarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8))
        pv.watermark.apply(rgb, t)
        for st, ps in zip(shot['stacks'], pos):
            if not (st.get('from', 0) <= t < st.get('until', 1e9)):
                continue
            for w, (x0, y0) in zip(st['words'], ps):
                if t + 1e-6 >= w['on']:
                    pv.composite(rgb, spr[(w['text'], w['color'])], x0, y0)
        yield rgb


def main():
    check_assets()
    spr = pv.sprites()
    rng = np.random.default_rng(7)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{pv.W}x{pv.H}', '-r', str(pv.FPS), '-i', '-', '-i', str(pv.SONG), '-map', '0:v', '-map', '1:a',
                            '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
                            '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k',
                            '-frames:v', str(pv.NFR), str(OUT)], stdin=subprocess.PIPE)
    n = 0
    for i, shot in enumerate(pv.spec['shots']):
        for f in shot_frames(i, shot, spr, rng, 0 if i == 0 else shot['start_frame']):
            enc.stdin.write(f.tobytes()); n += 1
    enc.stdin.close(); enc.wait()
    assert enc.returncode == 0 and n == pv.NFR, (enc.returncode, n)
    print('main frames', n, '->', OUT)


if __name__ == '__main__':
    main()
