"""FOOTAGE REELS #2 - Tere Layi Gulab Ve (Punjabi). Hand-picked phone-look clips (Pexels + 1 Pixabay) cut on the sung
lines, house look moody_cinema, reference-style text (big grey Bebas word + Shahmukhi Nastaliq). Audio untouched.

python engine/render_gulab.py [--stills 0,3,...] [--look moody_cinema]
"""
import argparse, math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import html_text
import looks
import watermark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "input", "TereLayiGulab")
FONTS = os.path.join(ROOT, "input", "fonts")
OUT = os.path.join(ROOT, "output", "TereLayiGulab")
W, H, FPS = 1080, 1920, 30
AUDIO = os.path.join(P, "song.mp3")
T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO],
                         capture_output=True, text=True).stdout)
N = math.ceil(T * FPS)

# shots: (start s in reel, clip, source in-point s, speed, crop centre x, gamma (<1 lifts a dark clip))
SHOTS = [
    (0.00,  "1_baagan_rose bush.mp4",          2.0, 1.0, 0.50, 1.0),
    (6.02,  "2_aap janaab_hand rose.mp4",      1.5, 1.0, 0.50, 1.0),
    (11.64, "3_taareyan_star rooftops.mp4",    5.5, 1.0, 0.50, 1.0),
    (14.80, "4_koi na hona_moon cart.mp4",     1.0, 1.0, 0.50, 1.0),
    (20.62, "5_koi na hona 2_crescent city.mp4", 3.0, 1.0, 0.50, 1.0),
    (23.42, "6_pyaar_lamp rain.mp4",           0.7, 0.8, 0.50, 0.55),
    (29.62, "7_raahvan_night road.mp4",        2.0, 1.0, 0.50, 1.0),
    (37.10, "8_hor koi nahi_palms storm.mp4",  0.8, 1.0, 0.50, 1.0),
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


def seq(cy, size, words):
    """phrase mode: big grey words one after another under a fixed Urdu phrase; words = [(text, onset, cx)]"""
    out = []
    for i, (w, on, cx) in enumerate(words):
        end = words[i + 1][1] if i + 1 < len(words) else None
        out.append(E("en", w, cx, cy, size, on, end))
    return out


GROUPS = [   # (start, end, elements)
    # --- first half: WORD PAIRS round the frame (clips 1-2: text in the dark foliage, top) ---
    (0.00, 1.90, [E("en", "BAAGAN", .64, .19, 230, 0.0), E("ur", "باغاں", .36, .245, 140, 0.0),
                  E("en", "VICHON", .38, .345, 230, 1.08), E("ur", "وچوں", .66, .40, 140, 1.08)]),
    (1.90, 3.38, [E("ur", "میں تے توڑے", .50, .29, 120, 1.9), E("en", "TODE", .48, .25, 260, 2.4)]),
    (3.38, 4.18, [E("en", "TERE", .40, .24, 260, 3.38, 3.9), E("en", "LAYI", .46, .24, 260, 3.9),
                  E("ur", "تیرے لئی", .58, .29, 130, 3.38)]),
    (4.18, 6.02, [E("en", "GULAAB", .50, .24, 250, 4.18), E("ur", "گلاب", .56, .295, 160, 4.18)]),
    (6.02, 7.74, [E("ur", "میں تے بس", .50, .29, 120, 6.02), E("en", "BAS", .46, .25, 260, 6.88)]),
    (7.74, 9.44, [E("en", "KEHNDA", .62, .19, 230, 7.74), E("ur", "کہندا", .34, .232, 140, 7.74),
                  E("en", "REHNDA", .40, .345, 230, 8.52), E("ur", "رہندا", .66, .40, 140, 8.52)]),
    (9.44, 11.64, [E("en", "AAP", .66, .19, 260, 9.44), E("ur", "آپ", .40, .245, 150, 9.44),
                   E("en", "JANAAB", .40, .33, 230, 10.2), E("ur", "جناب", .66, .385, 150, 10.2)]),
    # --- second half: a small fixed Shahmukhi phrase, the big grey word changing under it ---
    (11.64, 14.80, [E("urp", "تُو تے تاریاں توں وی سوہنا اے", .50, .36, 82, 11.64)] +
                   seq(.385, 250, [("TU", 11.64, .46), ("TAAREYAN", 12.02, .50), ("TON VI", 12.94, .45), ("SOHNA", 13.5, .54)])),
    (14.80, 20.62, [E("urp", "تیرے ورگا کوئی نہ ہونا اے", .50, .22, 82, 14.80)] +
                   seq(.245, 250, [("TERE", 14.8, .46), ("WARGA", 15.1, .54), ("KOI", 15.9, .44), ("NA HONA", 16.22, .50)])),
    (20.62, 23.42, [E("urp", "تیرے ورگا کوئی نہ ہونا اے", .50, .66, 82, 20.62)] +
                   seq(.685, 250, [("TERE", 20.62, .46), ("WARGA", 21.06, .54), ("KOI", 21.66, .44), ("NA HONA", 22.32, .50)])),
    (23.42, 26.96, [E("urp", "جنّاں دسّی مینوں پیار کرنا جی", .50, .72, 82, 23.42)] +
                   seq(.745, 250, [("JINNA", 23.42, .46), ("DASSI", 24.36, .54), ("MAINU", 24.92, .45), ("PYAAR", 25.52, .52),
                                   ("KARNA", 25.98, .48)])),
    (26.96, 29.62, [E("urp", "میں تے تیرے نال کر لیا اے", .50, .72, 82, 26.96)] +
                   seq(.745, 250, [("MAIN TE", 26.96, .50), ("TERE", 27.62, .46), ("NAAL", 28.18, .54), ("KAR LEYA", 28.48, .50)])),
    (29.62, 32.56, [E("urp", "میں تے چم لواں اوہناں راہواں نوں", .50, .24, 82, 29.62)] +
                   seq(.265, 250, [("MAIN TE", 29.62, .50), ("CHUMM", 30.02, .46), ("LAWAN", 30.42, .54), ("OHNA", 31.16, .45),
                                   ("RAAHVAN", 31.48, .52)])),
    (32.56, 37.10, [E("urp", "جتھوں اک واری کدی لنگھے", .50, .24, 82, 32.56)] +
                   seq(.265, 250, [("JITHON", 32.68, .48), ("IKK VAARI", 33.18, .52), ("KADI", 34.08, .45), ("LANGHE", 34.46, .53)])),
    (37.10, 38.62, [E("urp", "ہور کوئی وی نہیں", .50, .71, 86, 37.10)] +
                   seq(.735, 250, [("HOR", 37.22, .46), ("KOI", 37.52, .54), ("VI NAHI", 37.9, .50)])),
    (38.62, None, [E("urp", "یا تے تُو اے، یا تے کوئی نہیں", .50, .71, 82, 38.62)] +
                  seq(.735, 250, [("YA TE", 38.62, .48), ("TU", 39.04, .52), ("YA TE", 39.94, .46), ("KOI NAHI", 40.68, .50)])),
]
LOOP_OUT, LOOP_IN = 0.36, 0.20       # the last 0.36 s: current words out, then BAAGAN + باغاں back in = frame 0 (seamless loop)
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
    if e["kind"] == "urp":
        y0 -= 34                      # phrase sits just above the big word, touching its top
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
    start, clip, src_in, speed, cx, _g = SHOTS[i]
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T
    nfr = math.ceil(end * FPS) - math.ceil(start * FPS)
    f = os.path.join(P, "picks", clip)
    sw, sh = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height", "-of", "csv=p=0", f], capture_output=True,
                                     text=True).stdout.strip().splitlines()[0].split(",")[:2])
    cw = min(sw, round(sh * 9 / 16)); x0 = int(min(max(cx * sw - cw / 2, 0), sw - cw))
    vf = (f"setpts=PTS/{speed},fps={FPS},crop={cw}:{min(sh, round(cw * 16 / 9))}:{x0}:0,"
          f"scale={W}:{H}:flags=lanczos")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{src_in}", "-i", f, "-t", f"{(nfr + 2) / FPS * max(1.0, speed)}",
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
    ap.add_argument("--out", default=os.path.join(OUT, "TereLayiGulab_render.mp4"))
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
            x = img.astype(np.float32) / 255
            if SHOTS[i][5] != 1.0:
                x = x ** SHOTS[i][5]
            x = looks.grade(x, a.look, rng)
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
