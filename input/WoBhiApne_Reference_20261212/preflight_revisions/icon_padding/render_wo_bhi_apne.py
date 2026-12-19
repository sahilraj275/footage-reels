"""Wo Bhi Apne: approved square-panel reference composition, existing ArchivoBlack/Allison style.
Composition adapted from the latest accepted renderer; new audio, shots and timed lyrics.
No separate video master or intermediate. Each pass resets seed7 and text caches.
"""
import argparse, math, os, subprocess, sys, json, hashlib
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import html_text
import looks
import watermark

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "input", "WoBhiApne_Reference_20261212")
FONTS = os.path.join(ROOT, "input", "fonts")
OUT = os.path.join(ROOT, "output", "WoBhiApne_Reference_20261212")
W, H, FPS = 1080, 1920, 30
AUDIO = os.path.join(P, "song.mp3")
T = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", AUDIO],
                         capture_output=True, text=True).stdout)
N = math.ceil(T * FPS)

# shots: (start s in reel, clip, source in-point s, speed, crop centre x, gamma (<1 lifts a dark clip, >1 darkens))
SHOTS = [(0.0, 'library_01.mp4', 1.0, 1.0, 0.5, 1.0), (8.4, 'library_02.mp4', 0.2, 1.0, 0.5, 0.85)]
SQUARE_CROPS = {0: [0.0, 0.240625, 1.0, 0.803125], 1: [0.0, 0.240625, 1.0, 0.803125]}
INTRO = 3.3
PUSH = 0.07                          # slow push-in per shot (1.00 -> 1.07)
SAT = {}

# Reference-specific serif/emoji composition. Existing source grade and export stay intact.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CFG=json.loads(open(os.path.join(P,'composition.json'),encoding='utf-8').read())
GROUPS=CFG['groups']
LOOP_OUT, LOOP_IN = 0.0, 0.0

def ease(u):
    return u*u*(3-2*u)

def rgba_text(text,size):
    font=ImageFont.truetype(os.path.join(P,'fonts/times.ttf'),size)
    l,t,r,b=font.getbbox(text);im=Image.new('RGBA',(r-l+8,b-t+8))
    ImageDraw.Draw(im).text((4-l,4-t),text,font=font,fill=(255,255,255,255))
    return im,font,l,t

def sprites():
    result=[]
    for group in GROUPS:
        im,font,l,t=rgba_text(group['text'],40)
        spans=[];prefix=''
        for i,item in enumerate(group['words']):
            lo=0 if i==0 else round(4-l+font.getlength(prefix))
            prefix+=item['text']
            hi=im.width if i==len(group['words'])-1 else round(4-l+font.getlength(prefix+' '))
            spans.append((lo,hi,item['on']))
            prefix+=' '
        result.append(dict(kind='line',rgba=np.asarray(im).astype(np.float32)/255,x=round(W/2-im.width/2),y=round(969-im.height/2),spans=spans,start=group['start'],end=group['end']))
    title,_,_,_=rgba_text(':-One last qawwali before bed',36)
    speaker=Image.open(os.path.join(P,'assets/speaker.png')).convert('RGBA');speaker.thumbnail((42,42))
    combined=Image.new('RGBA',(speaker.width+6+title.width,max(speaker.height,title.height)))
    combined.alpha_composite(speaker,(0,(combined.height-speaker.height)//2));combined.alpha_composite(title,(speaker.width+6,(combined.height-title.height)//2))
    result.append(dict(kind='title',rgba=np.asarray(combined).astype(np.float32)/255,x=round(W/2-combined.width/2),y=round(960-combined.height/2)))
    heart=Image.open(os.path.join(P,'assets/heart.png')).convert('RGBA');heart.thumbnail((45,45))
    result.append(dict(kind='heart',rgba=np.asarray(heart).astype(np.float32)/255,x=round(W/2-heart.width/2),y=round(922.5-heart.height/2)))
    return result

def paste_rgba(x,e,opacity=1.,word_mask=None):
    rgba=e['rgba'];alpha=rgba[...,3]*opacity
    if word_mask is not None:alpha=alpha*word_mask
    h,w=alpha.shape;region=x[e['y']:e['y']+h,e['x']:e['x']+w]
    shadow=cv2.GaussianBlur(alpha,(0,0),1.2)*.25
    region*=1-shadow[...,None]
    region[:]=region*(1-alpha[...,None])+rgba[...,:3]*alpha[...,None]

def intro_effect(x,t):
    # Two restrained warm film-burn passes inside the approved square panel.
    for begin,end,color in [(.32,.92,(1.,.55,.08)),(2.43,2.98,(1.,.19,.025))]:
        if begin<=t<end:
            u=(t-begin)/(end-begin);amp=.65*np.sin(np.pi*u)
            horizontal=np.clip(1-np.arange(W)/W+u*.2,0,1)**1.5
            x[420:1500]=np.array(color,np.float32)[None,None,:]*horizontal[None,:,None]*amp

def text_at(x,t,els):
    if t<INTRO:
        paste_rgba(x,next(e for e in els if e['kind']=='title'));return
    paste_rgba(x,next(e for e in els if e['kind']=='heart'))
    for e in els:
        if e['kind']!='line' or not e['start']<=t<e['end']:continue
        mask=np.zeros(e['rgba'].shape[:2],np.float32)
        for lo,hi,on in e['spans']:
            if t+1e-6>=on:mask[:,lo:hi]=min(1.,(t-on)/.12)
        paste_rgba(x,e,word_mask=mask)

def decode_shot(i, one_frame=None):
    start, clip, src_in, speed, cx, _g = SHOTS[i]
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T
    nfr = math.ceil(end * FPS) - math.ceil(start * FPS)
    f = os.path.join(P, "picks", clip)
    sw, sh = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height", "-of", "csv=p=0", f], capture_output=True,
                                     text=True).stdout.strip().splitlines()[0].split(",")[:2])
    box=SQUARE_CROPS[i]
    x0=round(box[0]*sw);y0=round(box[1]*sh);cw=round((box[2]-box[0])*sw);ch=round((box[3]-box[1])*sh)
    vf=f"crop={cw}:{ch}:{x0}:{y0},hqdn3d=0.8:0.8:0:0,scale={W}:{W}:flags=lanczos"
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
    size = W * W * 3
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
    return np.frombuffer(chunks, np.uint8).reshape(W, W, 3)


def read_frame(i, j=0):
    dec = decode_shot(i, one_frame=j)
    raw, err = dec.communicate()
    if dec.returncode or len(raw) != W * W * 3:
        raise RuntimeError(f"still decode failed for shot {i + 1}: {err.decode(errors='replace')}")
    return np.frombuffer(raw, np.uint8).reshape(W, W, 3)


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
    ap.add_argument("--out", default=os.path.join(OUT, "WoBhiApne_Reference_20261212_UPLOAD.mp4"))
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    cv2.setNumThreads(2)
    approval = json.loads(open(os.path.join(P, "approved_assets.json"), encoding="utf-8").read())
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
                x=np.zeros((H,W,3),np.float32)
                if k/FPS < INTRO:
                    intro_effect(x,k/FPS)
                else:
                    z=1+PUSH*ease(j/max(1,nfr-1))
                    M=cv2.getRotationMatrix2D((W/2,W/2),0,z)
                    img=cv2.warpAffine(src,M,(W,W),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
                    panel=img.astype(np.float32)/255
                    if SHOTS[i][5]!=1.:panel=panel**SHOTS[i][5]
                    x[420:1500]=looks.grade(panel,a.look,rng)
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
