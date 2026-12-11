"""FOOTAGE REELS #1 - Ishq Mohabbat Tumse Hui. Stock clips cut on the sung lines + reference-style text:
a big semi-transparent Bebas Neue word per sung onset, the Urdu Nastaliq phrase of the line on top in white.
Audio untouched (T = ffprobe, N = ceil(T*30)). Text laid out like the reference: word pairs placed round the frame, later a fixed Urdu phrase.

python engine/render_footage_ishq.py [--stills 0.2,3,7,...] [--out path]
"""
import argparse, math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import html_text
import looks
import watermark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "input", "IshqMohabbat")
FONTS = os.path.join(ROOT, "input", "fonts")
OUT = os.path.join(ROOT, "output", "IshqMohabbat")
W, H, FPS = 1080, 1920, 30
AUDIO = os.path.join(P, "song.mp3")
T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO],
                         capture_output=True, text=True).stdout)
N = math.ceil(T * FPS)

# shots: (start s in reel, clip file, source in-point s, speed, crop centre x as fraction of source width)
SHOTS = [
    (0.00, "1_Kis tarah_sunset sea.mp4",              6.0, 1.0, 0.45),
    (3.90, "2_ishq mohabbat_sun through leaves.mp4",  9.0, 1.0, 0.42),
    (6.10, "3_dil ka khasaara_sun sinking.mp4",       5.4, 2.0, 0.58),
    (8.40, "4_ek tarfa pyaar_moon behind fence.mp4",  4.0, 1.0, 0.52),
    (11.70, "5_socha na tha_raindrops.mp4",           3.0, 1.0, 0.50),
    (16.40, "6_tootega dil_night highway.mp4",        1.0, 1.0, 0.50),
]
PUSH = 0.07                          # slow push-in per shot (1.00 -> 1.07)

# --- text layer, laid out like the reference reel ---------------------------------------------------------------
# Element: (kind, text, cx, cy, size, onset, end)   cx/cy = fraction of the frame; end None = the group's end.
#   "en"  big Bebas Neue ghost word, size = cap height px (fitted to 66 % of the width)
#   "ur"  big Urdu word (Nastaliq), size = font px, overlapping a corner of its English word
#   "urp" small fixed Urdu phrase (the second half of the song), size = font px
# Colour adapts to the background under it (dark ghost / black Urdu on bright sky, light on dark), as in the reference.
def E(kind, text, cx, cy, size, onset, end=None):
    return dict(kind=kind, text=text, cx=cx, cy=cy, size=size, on=onset, end=end)


GROUPS = [   # (start, end, elements)
    (0.00, 3.90, [E("en", "KIS", .68, .20, 250, 0.0), E("ur", "کس", .40, .255, 150, 0.0),
                  E("en", "TARAH", .38, .36, 230, 1.5), E("ur", "طرح", .66, .41, 150, 1.5)]),
    (3.90, 4.40, [E("en", "ISHQ", .45, .27, 260, 3.9), E("ur", "عشق", .52, .29, 140, 3.9)]),
    (4.40, 5.10, [E("en", "MOHABBAT", .50, .27, 200, 4.4), E("ur", "محبت", .46, .29, 130, 4.4)]),
    (5.10, 5.45, [E("en", "TUMSE", .55, .27, 240, 5.1), E("ur", "تم سے", .52, .29, 130, 5.1)]),
    (5.45, 6.10, [E("en", "HUI", .40, .27, 260, 5.45), E("ur", "ہوئی", .42, .29, 140, 5.45)]),
    (6.10, 6.40, [E("en", "DIL", .40, .24, 260, 6.1), E("ur", "دل", .62, .30, 160, 6.1)]),
    (6.40, 6.60, [E("en", "KA", .36, .24, 260, 6.4), E("ur", "کا", .60, .30, 170, 6.4)]),
    (6.60, 7.32, [E("en", "KHASARA", .50, .24, 220, 6.6), E("ur", "خسارہ", .52, .29, 140, 6.6)]),
    (7.32, 7.70, [E("en", "MERA", .42, .24, 250, 7.32), E("ur", "میرا", .62, .30, 140, 7.32)]),
    (7.70, 8.40, [E("en", "HUA", .44, .24, 260, 7.7), E("ur", "ہوا", .62, .30, 150, 7.7)]),
    (8.40, 9.20, [E("ur", "ایک", .60, .745, 160, 8.4), E("en", "TARFA", .46, .67, 250, 8.7)]),
    (9.20, 10.65, [E("urp", "تھا پیار میرا یہ", .50, .655, 82, 9.2),
                   E("en", "THA", .50, .675, 260, 9.2, 9.5), E("en", "PYAAR", .45, .675, 250, 9.5, 9.9),
                   E("en", "MERA", .55, .675, 250, 9.9, 10.3), E("en", "YE", .47, .675, 260, 10.3)]),
    (10.65, 11.70, [E("ur", "بتا", .30, .68, 180, 10.65)]),
    (11.70, 16.40, [E("urp", "میں نے کبھی سوچا نہ تھا", .50, .695, 82, 11.7),
                    E("en", "MAINE", .50, .715, 250, 11.7, 12.7), E("en", "KABHI", .44, .715, 250, 12.7, 14.3),
                    E("en", "SOCHA", .55, .715, 250, 14.3, 14.8), E("en", "NA", .40, .715, 260, 14.8, 15.55),
                    E("en", "THA", .52, .715, 260, 15.55)]),
    (16.40, None, [E("urp", "ٹوٹے گا دل ہر دفعہ", .50, .215, 82, 16.4),
                   E("en", "TOOTEGA", .50, .235, 240, 16.4, 17.5), E("en", "DIL", .42, .235, 260, 17.5, 18.8),
                   E("en", "HAR", .56, .235, 260, 18.8, 19.5), E("en", "DAFA", .50, .235, 260, 19.5)]),
]
LOOP_OUT, LOOP_IN = 0.36, 0.20       # the last 0.36 s: current words out, then KIS + کس back in = frame 0 (seamless loop)
GHOST_LIGHT, GHOST_DARK = ((212, 210, 206), 0.62), ((28, 26, 26), 0.72)
UR_WHITE, UR_BLACK = (250, 248, 244), (14, 12, 12)


def sprites():
    """one alpha sprite per element (keyed by id)."""
    from PIL import Image, ImageDraw, ImageFont                      # Latin ghost words: Pillow is fine
    bebas = os.path.join(FONTS, "BebasNeue-Regular.ttf")
    nast = os.path.join(FONTS, "NotoNastaliqUrdu.ttf")
    els = [e for _, _, g in GROUPS for e in g]
    ur = [e for e in els if e["kind"] != "en"]
    imgs = html_text.render([dict(text=e["text"], font=nast, size=e["size"], color=(255, 255, 255), weight=500)
                             for e in ur], os.path.join(OUT, "_text"))
    for e, im in zip(ur, imgs):
        a = np.asarray(im.convert("RGBA")).astype(np.float32)[..., 3] / 255
        e["alpha"] = fit(a, 0.62 if e["kind"] == "urp" else 0.50)
    for e in els:
        if e["kind"] == "en":
            fnt = ImageFont.truetype(bebas, int(e["size"] / 0.7))
            l, t, r, b = fnt.getbbox(e["text"])
            im = Image.new("L", (r - l + 8, b - t + 8), 0)
            ImageDraw.Draw(im).text((4 - l, 4 - t), e["text"], font=fnt, fill=255)
            e["alpha"] = fit(np.asarray(im).astype(np.float32) / 255, 0.66)
    return els


def fit(a, frac):
    mw = int(W * frac)
    if a.shape[1] > mw:
        a = cv2.resize(a, (mw, int(a.shape[0] * mw / a.shape[1])), interpolation=cv2.INTER_AREA)
    return a


def ease(u):
    return u * u * (3 - 2 * u)


def place(e, scale=1.0):
    al = e["alpha"] if scale == 1.0 else cv2.resize(e["alpha"], None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = al.shape
    x0 = int(min(max(e["cx"] * W - w / 2, 24), W - 24 - w)); y0 = int(e["cy"] * H - h / 2)
    return al, x0, y0


def paste(x, e, a, scale=1.0):
    al, x0, y0 = place(e, scale)
    h, w = al.shape
    ys, xs = slice(max(y0, 0), min(y0 + h, H)), slice(max(x0, 0), min(x0 + w, W))
    al = al[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    reg = x[ys, xs]
    if "rgb" not in e:                                                # colour from the background at first sight
        m = al > 0.3
        lum = float((reg[..., 0] * .2126 + reg[..., 1] * .7152 + reg[..., 2] * .0722)[m].mean()) if m.any() else 0
        if e["kind"] == "en":
            e["rgb"], e["a"] = GHOST_DARK if lum > 0.60 else GHOST_LIGHT
        else:
            e["rgb"], e["a"] = (UR_BLACK, 1.0) if lum > 0.50 else (UR_WHITE, 1.0)
    if e["kind"] != "en" and e["rgb"] == UR_WHITE:                    # a whisper of shadow under white Urdu
        sh = np.minimum(1, cv2.GaussianBlur(al, (0, 0), 5) * 1.3) * (0.6 if e["kind"] == "urp" else 0.35) * a
        reg *= (1 - sh[..., None])
    k = (al * a * e["a"])[..., None]
    reg[:] = reg * (1 - k) + np.array(e["rgb"], np.float32) / 255 * k


def text_at(x, t, els):
    gi = max(i for i, g in enumerate(GROUPS) if g[0] <= t + 1e-6)
    g_end = GROUPS[gi][1] or T
    out = 1.0
    if t > T - LOOP_OUT:
        out = max(0.0, 1 - (t - (T - LOOP_OUT)) / (LOOP_OUT - LOOP_IN))
    for e in GROUPS[gi][2]:
        end = e["end"] or g_end
        if not (e["on"] <= t + 1e-6 < end):
            continue
        u = 1.0 if e["on"] == 0 else min(1.0, 0.4 + (t - e["on"]) / 0.12)   # pop in, as the reference
        paste(x, e, u * out, scale=1.08 - 0.08 * ease(u))
    if t > T - LOOP_IN:                                                       # frame-0 words return for the loop
        b = min(1.0, (t - (T - LOOP_IN)) / (LOOP_IN - 1 / FPS))
        for e in GROUPS[0][2]:
            if e["on"] == 0:
                paste(x, e, b)



def read_shot(i):
    start, clip, src_in, speed, cx = SHOTS[i]
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T
    nfr = math.ceil(end * FPS) - math.ceil(start * FPS)
    f = os.path.join(P, "picks", clip)
    sw, sh = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height", "-of", "csv=p=0", f], capture_output=True,
                                     text=True).stdout.strip().split(",")[:2])
    cw = min(sw, round(sh * 9 / 16)); x0 = int(min(max(cx * sw - cw / 2, 0), sw - cw))
    vf = (f"setpts=PTS/{speed},fps={FPS},crop={cw}:{min(sh, round(cw * 16 / 9))}:{x0}:0,"
          f"scale={W}:{H}:flags=lanczos")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{src_in}", "-i", f, "-t", f"{(nfr + 2) / FPS * speed}",
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    assert len(fr) >= nfr, (clip, len(fr), nfr)
    return fr[:nfr]


def grade(img, rng):
    x = img.astype(np.float32) / 255
    g = x.mean(2, keepdims=True)
    x = g + (x - g) * 0.88                                           # a touch less saturated, one film
    x = np.clip(x, 0, 1); x = x * x * (3 - 2 * x) * 0.35 + x * 0.65  # gentle S-curve
    x = x * VIG[..., None] + rng.normal(0, 0.018, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return x


yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.28 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--look", default="moody_cinema", choices=list(looks.LOOKS))
    ap.add_argument("--out", default=os.path.join(OUT, "IshqMohabbat_render.mp4"))
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    S = sprites()
    watermark_placement = watermark.plan(GROUPS, SHOTS, T, W, H)
    rng = np.random.default_rng(7)
    want = sorted({min(N - 1, int(round(float(s) * FPS))) for s in a.stills.split(",") if s})
    enc = None
    if not want:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-i", AUDIO, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                                "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                                "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k",
                                "-frames:v", str(N), a.out], stdin=subprocess.PIPE)
    n = 0
    for i in range(len(SHOTS)):
        f0 = math.ceil(SHOTS[i][0] * FPS)
        f1 = math.ceil(SHOTS[i + 1][0] * FPS) if i + 1 < len(SHOTS) else N
        if want and not any(f0 <= k < f1 for k in want):
            n = f1; continue
        frames = read_shot(i)[: f1 - f0]
        for j, src in enumerate(frames):
            k = f0 + j
            if want and k not in want:
                continue
            z = 1 + PUSH * ease(j / max(1, len(frames) - 1))
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
            img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            x = looks.grade(img.astype(np.float32) / 255, a.look, rng)
            text_at(x, k / FPS, S)
            out = (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
            watermark.apply(out, k / FPS, watermark_placement)
            if want:
                cv2.imwrite(os.path.join(OUT, f"still_{k / FPS:05.2f}.jpg"), cv2.cvtColor(out, cv2.COLOR_RGB2BGR),
                            [cv2.IMWRITE_JPEG_QUALITY, 92])
            else:
                enc.stdin.write(out.tobytes())
        n = f1
        print(f"shot {i + 1}/{len(SHOTS)} done", flush=True)
    if enc:
        enc.stdin.close(); enc.wait()
        print("->", a.out, "frames", N)


if __name__ == "__main__":
    main()
