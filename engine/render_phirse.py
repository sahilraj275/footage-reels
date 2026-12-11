"""FOOTAGE REELS #4 - Phir Se Jaane Wala Hai (working title). Path A pitch, no reference: dusk -> night, "the evening
he leaves again". Word pairs for lines 1-4, phrase mode for lines 5-8. Made from render_aashiq.py (#3): house look moody_cinema, per-shot gamma.
Audio untouched.

python engine/render_phirse.py [--stills 0,3,...] [--look moody_cinema]
"""
import argparse, math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import html_text
import looks
import watermark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "input", "PhirSeJaaneWala")
FONTS = os.path.join(ROOT, "input", "fonts")
OUT = os.path.join(ROOT, "output", "PhirSeJaaneWala")
W, H, FPS = 1080, 1920, 30
AUDIO = os.path.join(P, "song.mp3")
T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO],
                         capture_output=True, text=True).stdout)
N = math.ceil(T * FPS)

# shots: (start s in reel, clip, source in-point s, speed, crop centre x, gamma (<1 lifts a dark clip, >1 darkens))
SHOTS = [   # cuts on the sung lines (whisper onsets snapped to vocal-band dips / rises)
    (0.00,  "1_aansu_rain street lamp.mp4",      1.0, 1.0, 0.50, 1.0),
    (4.50,  "2_tadpaane_dark curtain.mp4",      1.0, 1.0, 0.50, 1.4),    # darker: light text over the curtain
    (9.72,  "3_dard_dried flowers window.mp4",  1.0, 1.0, 0.50, 1.0),
    (14.52, "4_mujrim_lamp room.mp4",           1.0, 1.0, 0.50, 0.85),
    (18.48, "5_fitrat_moon tree.mp4",           1.0, 1.0, 0.50, 0.75),   # very dark phone night
    (23.70, "6_jaane_train_window.mp4",         2.0, 1.0, 0.50, 1.0),
    (27.88, "7_bebas_car rain.mp4",             3.0, 1.0, 0.50, 0.85),
    (33.28, "8_jaane_night windshield.mp4",     5.0, 1.0, 0.50, 1.0),
]
PUSH = 0.07                          # slow push-in per shot (1.00 -> 1.07)
SAT = {}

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


def line(start, end, ur, cy, words, ghost=None):
    """one sung line in phrase mode: Urdu phrase fixed at cy, big grey words just under it.
    ghost = "dark" / "light" forces the grey word's shade (default: from the background)."""
    big = seq(cy + .025, 250, words)
    for e in big:
        e["force"] = ghost
    return (start, end, [E("urp", ur, .50, cy, 82, start)] + big)


GROUPS = [
    # --- lines 1-4: WORD PAIRS (big grey word + its Urdu word overlapping a corner) ---
    (0.00, 2.39, [E("en", "PHIR SE", .60, .17, 230, 0.0), E("ur", "پھر سے", .34, .225, 140, 0.0),
                  E("en", "AANSU", .40, .34, 260, 0.60), E("ur", "آنسو", .66, .395, 160, 0.60)]),
    (2.39, 4.50, [E("en", "AANKH", .58, .19, 260, 2.39), E("ur", "آنکھ میں", .34, .245, 140, 2.39),
                  E("en", "AAYE", .42, .35, 270, 3.70), E("ur", "آئے", .66, .405, 160, 3.70)]),
    (4.50, 6.50, [E("en", "WOH", .66, .26, 270, 4.49), E("ur", "وہ مجھے", .44, .31, 130, 4.49),
                  E("en", "PHIR SE", .58, .40, 230, 5.72), E("ur", "پھر سے", .78, .455, 140, 5.72)]),
    (6.50, 9.72, [E("en", "TADPAANE", .58, .26, 230, 6.50), E("ur", "تڑپانے", .76, .315, 150, 6.50),
                  E("en", "WALA HAI", .60, .40, 230, 7.51), E("ur", "والا ہے", .42, .455, 130, 7.51)]),
    (9.72, 14.52, [E("en", "APNA", .60, .20, 270, 9.72), E("ur", "اپنا", .36, .255, 150, 9.72),
                   E("en", "DARD", .42, .36, 290, 10.51), E("ur", "درد", .66, .415, 170, 10.51)]),
    (14.52, 18.48, [E("en", "GHAR KA", .58, .13, 230, 14.52), E("ur", "گھر کا", .34, .185, 140, 14.52),
                    E("en", "MUJRIM", .44, .28, 260, 15.32), E("ur", "مجرم", .68, .335, 170, 15.32)]),
    # --- lines 5-8: PHRASE MODE (small fixed Urdu line, big grey word changing under it) ---
    line(18.48, 23.70, "اپنی فطرت پھر دکھانے والا ہے", .55,            # dark middle under the moon
         [("APNI", 18.52, .48), ("FITRAT", 19.43, .53), ("PHIR", 20.53, .46), ("DIKHAANE", 21.01, .50),
          ("WALA HAI", 21.91, .52)]),
    line(23.70, 27.88, "لگتا ہے پھر سے وہ جانے والا ہے", .20,          # dusk sky over the rails
         [("LAGTA HAI", 23.71, .50), ("PHIR SE", 25.03, .46), ("WOH", 25.84, .54), ("JAANE", 26.22, .47),
          ("WALA HAI", 26.92, .52)]),
    line(27.88, 30.30, "بے بس ہے دل", .74,                              # dark dashboard
         [("BEBAS", 27.88, .48), ("HAI DIL", 29.42, .53)]),
    line(30.30, 33.28, "بے چین ہیں سانسیں", .74,
         [("BECHAIN", 30.30, .47), ("SAANSEIN", 31.80, .52)]),
    line(33.28, None, "لگتا ہے پھر سے وہ جانے والا ہے", .71,           # dark road / bonnet
         [("LAGTA HAI", 33.28, .50), ("PHIR SE", 34.61, .46), ("JAANE", 35.69, .53), ("WALA HAI", 36.44, .48)]),
]
for _gi in (7,):                     # dusk sky over the rails: force the dark grey word
    for _e in GROUPS[_gi][2]:
        if _e["kind"] == "en":
            _e["force"] = "dark"
LOOP_OUT, LOOP_IN = 0.36, 0.20       # the last 0.36 s: current words out, frame 0's PHIR SE pair back in (seamless loop)
GHOST_LIGHT, GHOST_DARK = ((168, 158, 144), 0.66), ((28, 26, 26), 0.72)   # warm mid grey on dark, as the reference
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
        y0 += 38                      # the reference: the phrase runs through the middle of the big word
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
            dark = {"dark": True, "light": False}.get(e.get("force"), lum > 0.60)
            e["rgb"], e["a"] = GHOST_DARK if dark else GHOST_LIGHT
        else:
            e["rgb"], e["a"] = (UR_BLACK, 1.0) if (e["kind"] == "ur" and lum > 0.50) else (UR_WHITE, 1.0)
    if e["kind"] != "en" and e["rgb"] == UR_WHITE:                    # a whisper of shadow under white Urdu
        sh = np.minimum(1, cv2.GaussianBlur(al, (0, 0), 6) * 1.6) * (0.85 if e["kind"] == "urp" else 0.35) * a
        reg *= (1 - sh[..., None])
    k = (al * a * e["a"])[..., None]
    reg[:] = reg * (1 - k) + np.array(e["rgb"], np.float32) / 255 * k


def text_at(x, t, els):
    gi = max(i for i, g in enumerate(GROUPS) if g[0] <= t + 1e-6)
    g_end = GROUPS[gi][1] or T
    out = 1.0
    if t > T - LOOP_OUT:
        out = max(0.0, 1 - (t - (T - LOOP_OUT)) / (LOOP_OUT - LOOP_IN))
    for e in sorted(GROUPS[gi][2], key=lambda e: e["kind"] != "en"):    # grey word first, Urdu on top
        end = e["end"] or g_end
        if not (e["on"] <= t + 1e-6 < end):
            continue
        u = 1.0 if e["on"] == 0 else min(1.0, 0.4 + (t - e["on"]) / 0.12)   # pop in, as the reference
        paste(x, e, u * out, scale=1.08 - 0.08 * ease(u))
    if t > T - LOOP_IN:                                                       # frame-0 words return for the loop
        b = min(1.0, (t - (T - LOOP_IN)) / (LOOP_IN - 1 / FPS))
        for e in sorted(GROUPS[0][2], key=lambda e: e["kind"] != "en"):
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
    ap.add_argument("--out", default=os.path.join(OUT, "PhirSe_render.mp4"))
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
            if i in SAT:                                             # give a drained shot its colour back
                g = x.mean(2, keepdims=True); x = g + (x - g) * SAT[i]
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
