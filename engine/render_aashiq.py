"""FOOTAGE REELS #3 - Aashiq Dil Tera Purana Hai Yeh. Shots copied from the user's reference (input/AashiqDil/
reference.mp4): phone footage LOOKING UP at a neighbourhood, dusk -> night; user-picked Pexels clips cut on the sung
lines, house look moody_cinema, PHRASE MODE all through like the reference (small fixed Urdu line + big grey Bebas word
changing on each onset). Audio untouched.

python engine/render_aashiq.py [--stills 0,3,...] [--look moody_cinema]
"""
import argparse, math, os, subprocess, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import html_text
import looks
import watermark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "input", "AashiqDil")
FONTS = os.path.join(ROOT, "input", "fonts")
OUT = os.path.join(ROOT, "output", "AashiqDil")
W, H, FPS = 1080, 1920, 30
AUDIO = os.path.join(P, "song.mp3")
T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO],
                         capture_output=True, text=True).stdout)
N = math.ceil(T * FPS)

# shots: (start s in reel, clip, source in-point s, speed, crop centre x, gamma (<1 lifts a dark clip))
SHOTS = [   # cuts on the sung lines (whisper onsets, checked against vocal-band rises)
    (0.00,  "1_jaan_moon tree.mp4",         1.0, 1.0, 0.50, 1.0),
    (4.02,  "2_barsaat_rain road.mp4",     10.0, 1.0, 0.50, 1.0),
    (7.48,  "3_kahani_jasmine.mp4",         1.0, 0.6, 0.50, 1.0),
    (10.08, "4_bayaan_pigeons light.mp4",   2.0, 1.0, 0.50, 1.0),
    (13.82, "5_aashiq_moth lamp.mp4",       4.0, 1.0, 0.50, 1.0),
    (19.48, "6_deewana_night street.mp4",   7.5, 1.0, 0.50, 1.0),
    (20.70, "7_deewana_bulbs.mp4",          5.0, 1.0, 0.50, 1.0),
    (21.66, "8_samjhe na_arches.mp4",       0.5, 1.0, 0.50, 1.0),
]
PUSH = 0.07                          # slow push-in per shot (1.00 -> 1.07)
# per-shot saturation after the grade: the moody grade pulls the moon clip's lavender dusk to grey (hook_check
# colourfulness 14 < 25); x2.0 = blue hour + gold moon (27.8)
SAT = {0: 2.0}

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


GROUPS = [   # PHRASE MODE all through, as the reference; cy = the empty / darkest part of each clip
    line(0.00, 4.02, "مجھ میں وہ ایسے جیسے جاں", .17,                       # dusk sky above the moon
         [("MUJH MEIN", 0.00, .50), ("WOH", 0.68, .46), ("AISE", 1.00, .54), ("JAISE", 1.64, .47), ("JAAN", 2.27, .52)]),
    line(4.02, 7.48, "گرے برسات میں پانی جیسے", .20,                        # grey rain sky over the road
         [("GIRE", 4.02, .46), ("BARSAAT", 4.45, .52), ("PAANI", 5.98, .47), ("JAISE", 6.62, .53)]),
    line(7.48, 10.08, "کوئی کہانی جیسے", .46,                               # over the jasmine, as the reference
         [("KOI", 7.48, .46), ("KAHANI", 8.18, .52), ("JAISE", 9.11, .48)], ghost="dark"),
    line(10.08, 13.82, "دل سے ہو دل تک جو بیاں", .30,                       # open sky with the pigeons
         [("DIL SE", 10.08, .48), ("DIL TAK", 10.99, .53), ("BAYAAN", 11.95, .49)]),
    line(13.82, 19.48, "عاشق دل تیرا پرانا ہے یہ", .28,                      # dark sky above the lamp + moths
         [("AASHIQ", 13.84, .48), ("DIL", 14.78, .53), ("TERA", 15.69, .46), ("PURANA", 16.97, .52), ("HAI YEH", 18.19, .49)]),
    line(19.48, 20.70, "دیوانہ", .20, [("DEEWANA", 19.47, .50)]),            # night sky over the street
    line(20.70, 21.66, "دیوانہ", .40, [("DEEWANA", 20.70, .52)]),            # among the hanging bulbs
    line(21.66, None, "سمجھے نہ", .19, [("SAMJHE", 21.64, .48), ("NAA", 22.25, .53)]),   # dark sky over the arches
]
LOOP_OUT, LOOP_IN = 0.36, 0.20       # the last 0.36 s: current words out, frame 0's line + MUJH MEIN back in (seamless loop)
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
            e["rgb"], e["a"] = UR_WHITE, 1.0          # the reference: Urdu always white, the grey word backs it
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
    ap.add_argument("--out", default=os.path.join(OUT, "AashiqDil_render.mp4"))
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
