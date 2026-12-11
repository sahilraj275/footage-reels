"""Kya Yeh Mumkin Hai: user-requested muted-wine Roman and smaller thinner Urdu revision, direct two-pass upload only.
Composition copied from render_jab_chali_sard_hawa; new song/shot/lyric inputs.
No separate video master or intermediate. Each pass resets seed7 and text caches.
"""
import argparse, math, os, subprocess, sys, json, hashlib
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import html_text
import looks
import watermark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "input", "NewSong_Relaxed_Dgt5o")
FONTS = os.path.join(ROOT, "input", "fonts")
OUT = os.path.join(ROOT, "output", "NewSong_Relaxed_Dgt5o", "typography_red_small_urdu_preview")
W, H, FPS = 1080, 1920, 30
AUDIO = os.path.join(P, "song.mp3")
T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO],
                         capture_output=True, text=True).stdout)
N = math.ceil(T * FPS)

# shots: (start s in reel, clip, source in-point s, speed, crop centre x, gamma (<1 lifts a dark clip, >1 darkens))
SHOTS = [(0, 'shot_02.mp4', 0.2, 1.0, 0.5, 1.7), (7.5, 'shot_01.mp4', 4.6, 1.0, 0.5, 1.7), (15.08, 'shot_03.mp4', 0.2, 1.0, 0.5, 1.7), (22.64, 'shot_04.mp4', 0.2, 1.0, 0.5, 1.7)]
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


GROUPS = json.loads(open(os.path.join(P, 'lyrics_layout_small_urdu_preview.json'), encoding='utf-8').read())
TYPO = json.loads(open(os.path.join(P, "typography_override_red_small_urdu_preview.json"), encoding="utf-8").read())
LOOP_OUT, LOOP_IN = 0.36, 0.20       # the last 0.36 s: current words out, frame 0's TU MERA hook back in (seamless loop)
GHOST_LIGHT, GHOST_DARK = ((168, 158, 144), 0.66), ((28, 26, 26), 0.72)   # warm mid grey on dark, as the reference
UR_WHITE, UR_BLACK = (250, 248, 244), (14, 12, 12)


def sprites():
    """one alpha sprite per element (keyed by id)."""
    from PIL import Image, ImageDraw, ImageFont                      # Latin ghost words: Pillow is fine
    bebas = os.path.join(FONTS, "BebasNeue-Regular.ttf")
    nast = os.path.join(FONTS, "NotoNastaliqUrdu.ttf")
    els = [e for _, _, g in GROUPS for e in g]
    ur = [e for e in els if e["kind"] != "en"]
    imgs = html_text.render([dict(text=e["text"], font=nast, size=e["size"], color=(255, 255, 255), weight=400)
                             for e in ur], os.path.join(OUT, "_text"))
    for e, im in zip(ur, imgs):
        a = np.asarray(im.convert("RGBA")).astype(np.float32)[..., 3] / 255
        # User reference: fine Urdu strokes. Fractional thinning preserves joins
        # and dots while reducing the broad edge of the existing Nastaliq face.
        a = TYPO["urdu"]["thinning_base"] * a + TYPO["urdu"]["thinning_eroded"] * cv2.erode(a, np.ones((3, 3), np.uint8))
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
            e["rgb"], e["a"] = (tuple(TYPO["roman"]["rgb"]), TYPO["roman"]["opacity"]) if e.get("force") == "red" else (GHOST_DARK if dark else GHOST_LIGHT)
        else:
            e["rgb"], e["a"] = (UR_WHITE, 1.0) if e.get("force") == "white" else ((UR_BLACK, 1.0) if (e["kind"] == "ur" and lum > 0.50) else (UR_WHITE, 1.0))
    if e["kind"] != "en" and e["rgb"] == UR_WHITE:                    # a whisper of shadow under white Urdu
        sh = np.minimum(1, cv2.GaussianBlur(al, (0, 0), 6) * 1.6) * (0.25 if e["kind"] == "urp" else 0.35) * a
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
        # Accurate -ss can leave a fractional first PTS (25fps source -> 30fps output).
        # Start the reviewed source interval at zero before fps/duration processing.
        vf = f"setpts=(PTS-STARTPTS)/{speed},fps={FPS}," + vf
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
    if os.path.exists(os.path.join(P, 'render_cancelled_by_user.json')):
        raise RuntimeError('User cancelled this render and sync; a new explicit request is required.')
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--look", default="moody_cinema", choices=list(looks.LOOKS))
    ap.add_argument("--out", default=os.path.join(OUT, "OriginalRed_SmallUrdu_PREVIEW_ONLY_UPLOAD.mp4"))
    a = ap.parse_args()
    if not a.stills:
        raise RuntimeError("Preview-only renderer; full video requires a new explicit instruction.")
    os.makedirs(OUT, exist_ok=True)
    cv2.setNumThreads(2)
    approval = json.loads(open(os.path.join(P, "approved_assets_red_small_urdu_preview.json"), encoding="utf-8").read())
    for name, digest in approval["files"].items():
        target = name if os.path.isabs(name) else os.path.join(P, name)
        assert hashlib.sha256(open(target, "rb").read()).hexdigest() == digest, "Approved asset changed: " + name
    S = sprites()
    watermark_placement = watermark.plan(GROUPS, SHOTS, T, W, H)
    want = sorted({min(N - 1, int(round(float(s) * FPS))) for s in a.stills.split(",") if s})
    for pass_number in ([0] if want else [1, 2]):
        rng = np.random.default_rng(7)
        for element in S:
            element.pop("rgb", None); element.pop("a", None)
        enc = None
        if not want:
            command = ["ffmpeg", "-v", "error", "-y", "-threads", "2", "-filter_threads", "1",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", AUDIO,
                "-map", "0:v:0", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
                "-c:v", "libx264", "-preset", "slow", "-tune", "film", "-profile:v", "high", "-level", "4.2",
                "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
                "-b:v", "9M", "-maxrate", "12M", "-bufsize", "18M", "-g", "60", "-threads:v", "2", "-frames:v", str(N)]
            if pass_number == 1:
                command += ["-an", "-pass", "1", "-passlogfile", os.path.join(OUT, "upload_2pass"), "-f", "null", "-"]
            else:
                command += ["-map", "1:a:0", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-pass", "2",
                    "-passlogfile", os.path.join(OUT, "upload_2pass"), "-movflags", "+faststart", a.out]
            print(f"Direct upload pass {pass_number}/2", flush=True)
            enc = subprocess.Popen(command, stdin=subprocess.PIPE)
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
                raise RuntimeError("upload encoder failed")
    if not want:
        print("->", a.out, "frames", N, flush=True)


if __name__ == "__main__":
    main()
