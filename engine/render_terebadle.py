"""FOOTAGE REELS #5 - Tere Badle Main Ro Leta. Approved six-shot Pixabay set.
Rain and warm light; word pairs before 24.03 s, phrase mode afterwards.
Copied from render_phirse.py. Streamed decoding keeps the 12-second window shot within memory.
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
P = os.path.join(ROOT, "input", "TereBadleMainRoLeta")
FONTS = os.path.join(ROOT, "input", "fonts")
OUT = os.path.join(ROOT, "output", "TereBadleMainRoLeta")
W, H, FPS = 1080, 1920, 30
AUDIO = os.path.join(P, "song.mp3")
T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO],
                         capture_output=True, text=True).stdout)
N = math.ceil(T * FPS)

# shots: (start s in reel, clip, source in-point s, speed, crop centre x, gamma (<1 lifts a dark clip, >1 darkens))
SHOTS = [   # refined against vocal-band dips/rises, with approved source crops
    (0.00,  "1_khushi_roof rain.mp4",     2.0, 0.90, 0.84, 0.90),
    (6.70,  "2_ashkon_hands rain.mp4",    1.0, 0.90, 0.55, 1.08),
    (12.27, "3_roleta_rain window.mp4",   1.0, 0.90, 0.58, 1.00),
    (24.03, "4_hansleti_hanging lamp.mp4",1.5, 0.90, 0.53, 1.12),
    (30.40, "5_dard_wet lane.mp4",        2.0, 0.90, 0.50, 1.00),
    (36.57, "6_saara_rain puddle.mp4",    3.0, 0.90, 0.60, 1.00),
]
PUSH = 0.045
SAT = {0: 1.18, 3: 1.10}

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
    # Complete Urdu hook on frame zero; word pairs occupy the dark wall below the light.
    (0.00, 2.40, [E("urp", "خوشی سے اپنی آنکھوں کو", .50, .44, 78, 0.0),
                  E("en", "KHUSHI", .60, .58, 250, 0.0), E("ur", "خوشی", .35, .635, 150, 0.0),
                  E("en", "SE", .40, .74, 240, 1.69), E("ur", "سے", .63, .785, 140, 1.69)]),
    (2.40, 5.33, [E("en", "APNI", .62, .56, 260, 2.40), E("ur", "اپنی", .38, .615, 145, 2.40),
                  E("en", "AANKHON", .40, .72, 250, 3.80), E("ur", "آنکھوں", .66, .775, 150, 3.80)]),
    (5.33, 6.70, [E("en", "KO", .57, .62, 260, 5.33), E("ur", "کو", .36, .68, 160, 5.33)]),
    # The preposition mein/se is uncertain in the recording and is left off-screen.
    (6.70, 9.35, [E("en", "MAIN", .64, .17, 245, 6.70), E("ur", "میں", .40, .23, 145, 6.70),
                  E("en", "ASHKON", .40, .34, 250, 7.39), E("ur", "اشکوں", .65, .40, 155, 7.39)]),
    (9.35, 12.27, [E("en", "BHIGO", .62, .17, 250, 9.35), E("ur", "بھگو", .36, .23, 150, 9.35),
                   E("en", "LETA", .40, .34, 250, 10.59), E("ur", "لیتا", .65, .40, 150, 10.59)]),
    (12.27, 14.62, [E("en", "TERE", .63, .16, 250, 12.27), E("ur", "تیرے", .39, .22, 150, 12.27),
                    E("en", "BADLE", .40, .33, 250, 13.02), E("ur", "بدلے", .65, .39, 155, 13.02)]),
    (14.62, 16.82, [E("en", "MAIN", .62, .16, 245, 14.62), E("ur", "میں", .39, .22, 145, 14.62),
                    E("en", "RO", .40, .33, 270, 15.57), E("ur", "رو", .62, .39, 165, 15.57)]),
    (16.82, 21.40, [E("en", "LETA", .57, .21, 270, 16.82), E("ur", "لیتا", .34, .27, 165, 16.82)]),
    (21.40, 24.03, [E("en", "RO LETA", .57, .21, 260, 21.40), E("ur", "رو لیتا", .33, .28, 150, 21.40)]),
    # Phrase mode: white Urdu crosses the grey word; positions follow empty background areas.
    line(24.03, 30.40, "میرے بدلے تو ہنس لیتی", .80,
         [("MERE", 24.03, .49), ("BADLE", 25.63, .53), ("TU", 27.30, .47),
          ("HANS", 27.55, .51), ("LETI", 28.35, .48)], ghost="dark"),
    line(30.40, 36.57, "مجھے اے کاش تیرا درد", .18,
         [("MUJHE", 30.40, .50), ("AE", 31.50, .46), ("KAASH", 32.20, .53),
          ("TERA", 33.16, .48), ("DARD", 34.98, .52)]),
    line(36.57, None, "سارا مل گیا ہوتا", .68,
         [("SAARA", 36.57, .50), ("MIL", 37.82, .46), ("GAYA", 38.76, .53), ("HOTA", 39.80, .48)]),
]
for _gs, _ge, _elements in GROUPS:
    if 6.70 <= _gs < 12.27:
        for _e in _elements:
            if _e["kind"] == "en":
                _e["force"] = "dark"
LOOP_OUT, LOOP_IN = 0.36, 0.20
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
            if e["on"] < 24.03 and e["alpha"].shape[1] < W * .40:
                ah, aw = e["alpha"].shape
                ratio = min(W * .40 / aw, H * .28 / ah)
                e["alpha"] = cv2.resize(e["alpha"], (round(aw * ratio), round(ah * ratio)),
                                         interpolation=cv2.INTER_CUBIC)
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



def decode_shot(i, one_frame=None):
    start, clip, src_in, speed, cx, _g = SHOTS[i]
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T
    nfr = math.ceil(end * FPS) - math.ceil(start * FPS)
    f = os.path.join(P, "picks", clip)
    sw, sh = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height", "-of", "csv=p=0", f], capture_output=True,
                                     text=True).stdout.strip().splitlines()[0].split(",")[:2])
    cw = min(sw, round(sh * 9 / 16)); x0 = int(min(max(cx * sw - cw / 2, 0), sw - cw))
    vf = f"crop={cw}:{min(sh, round(cw * 16 / 9))}:{x0}:0,scale={W}:{H}:flags=lanczos"
    if one_frame is None:
        vf = f"setpts=PTS/{speed},fps={FPS}," + vf
    else:
        src_in += one_frame / FPS * speed
    cmd = ["ffmpeg", "-v", "error", "-threads", "2", "-filter_threads", "1", "-ss", str(src_in),
           "-i", f, "-map", "0:v:0", "-an", "-sn", "-dn", "-vf", vf,
           "-t", str(nfr / FPS if one_frame is None else 1.0),
           "-frames:v", str(nfr if one_frame is None else 1),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def frame_bytes(pipe):
    size = W * H * 3
    chunks = bytearray()
    while len(chunks) < size:
        chunk = pipe.read(size - len(chunks))
        if not chunk:
            break
        chunks.extend(chunk)
    if not chunks:
        return None
    if len(chunks) != size:
        raise RuntimeError(f"incomplete decoded frame: {len(chunks)} / {size}")
    return np.frombuffer(chunks, np.uint8).reshape(H, W, 3)


def read_frame(i, j=0):
    dec = decode_shot(i, one_frame=j)
    raw, err = dec.communicate()
    if dec.returncode or len(raw) != W * H * 3:
        raise RuntimeError(f"still decode failed for shot {i + 1}: {err.decode(errors='replace')}")
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3)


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
    ap.add_argument("--out", default=os.path.join(OUT, "TereBadleMainRoLeta_render.mp4"))
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    S = sprites()
    watermark_placement = watermark.plan(GROUPS, SHOTS, T, W, H)
    rng = np.random.default_rng(7)
    want = sorted({min(N - 1, int(round(float(s) * FPS))) for s in a.stills.split(",") if s})
    enc = None
    if not want:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-i", AUDIO, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                                "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                                "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k",
                                "-threads:v", "2", "-frames:v", str(N), "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    n = 0
    for i in range(len(SHOTS)):
        f0 = math.ceil(SHOTS[i][0] * FPS)
        f1 = math.ceil(SHOTS[i + 1][0] * FPS) if i + 1 < len(SHOTS) else N
        if want and not any(f0 <= k < f1 for k in want):
            n = f1; continue
        nfr = f1 - f0
        if want:
            indices = [k - f0 for k in want if f0 <= k < f1]
            sources = ((j, read_frame(i, j)) for j in indices)
            dec = None
        else:
            dec = decode_shot(i)
            sources = ((j, frame_bytes(dec.stdout)) for j in range(nfr))
        for j, src in sources:
            k = f0 + j
            if src is None:
                raise RuntimeError(f"shot {i + 1} ended after {j} frames; expected {nfr}")
            z = 1 + PUSH * ease(j / max(1, nfr - 1))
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
                if (k + 1) % 30 == 0:
                    print(f"frame {k + 1}/{N} | {(k + 1) / FPS:.1f}s", flush=True)
        if dec:
            dec.stdout.close()
            err = dec.stderr.read()
            if dec.wait():
                raise RuntimeError(f"shot {i + 1} decode failed: {err.decode(errors='replace')}")
        n = f1
        print(f"shot {i + 1}/{len(SHOTS)} done", flush=True)
    if enc:
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("final encoder failed")
        print("->", a.out, "frames", N)


if __name__ == "__main__":
    main()
