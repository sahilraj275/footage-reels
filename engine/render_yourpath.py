"""Approved one-shot rain quote; footage streaming/grade/export contract.

User approval 2026-12-07: "great make the final video" for image review02.
Quote-only layout/static camera are this reel's explicit approved exceptions.
The approved PNG supplies the exact lettering; no font substitution or re-layout.
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import looks
import watermark

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'input' / 'YourPath_AlreadyPlanned_LampReview'
OUT = ROOT / 'output' / 'YourPath_AlreadyPlanned_LampReview'
W, H, FPS = 1080, 1920, 30
SHOTS = [(0.0, 'shot_01.mp4', 0.0, 0.85, 0.5, 1.0)]
PUSH = 0.0
SAT = {}
AUDIO = P / 'song.mp3'
T = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration',
                         '-of','csv=p=0',str(AUDIO)],capture_output=True,text=True,check=True).stdout)
N = math.ceil(T * FPS)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def approved_overlay():
    approval=json.loads((P/'approved_assets.json').read_text(encoding='utf-8'))
    if approval['user_approval'] != 'make the final video and sync to the drive':
        raise RuntimeError('Explicit final approval is missing')
    for name,digest in approval['files'].items():
        path=Path(name) if Path(name).is_absolute() else P/name
        if sha(path)!=digest:raise RuntimeError('Approved asset changed: '+name)
    if sha(P/'picks'/SHOTS[0][1]) != approval['source_sha256']:
        raise RuntimeError('Staged source changed')
    im=Image.open(P/'font_review_v2/quote_overlay.png').convert('RGBA')
    box=im.getbbox()
    return box,np.asarray(im.crop(box)).astype(np.float32)


def paste_quote(rgb,box,rgba):
    left,top,right,bottom=box
    region=rgb[top:bottom,left:right]
    alpha=rgba[...,3:4]/255
    region[:]=np.uint8(np.clip(region*(1-alpha)+rgba[...,:3]*alpha+.5,0,255))


def decoder():
    _start,clip,src_in,speed,cx,_gamma=SHOTS[0]
    source=P/'picks'/clip
    info=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height','-of','json',str(source)],
        capture_output=True,text=True,check=True).stdout)['streams'][0]
    sw,sh=info['width'],info['height']
    cw=min(sw,round(sh*9/16));ch=min(sh,round(cw*16/9))
    left=int(min(max(cx*sw-cw/2,0),sw-cw))
    if [left,0,cw,ch] != [0,0,1080,1920]:
        raise RuntimeError('Source/crop differs from the approved1080p view')
    vf=f'crop={cw}:{ch}:{left}:0,setpts=(PTS-STARTPTS)/{speed},fps={FPS}'
    return subprocess.Popen(['ffmpeg','-v','error','-threads','2','-filter_threads','1',
        '-ss',str(src_in),'-i',str(source),'-map','0:v:0','-an','-vf',vf,
        '-frames:v',str(N),'-pix_fmt','rgb24','-f','rawvideo','-'],
        stdout=subprocess.PIPE,stderr=subprocess.PIPE)


def frame_bytes(pipe):
    needed=W*H*3
    raw=bytearray()
    while len(raw)<needed:
        chunk=pipe.read(needed-len(raw))
        if not chunk:
            raise RuntimeError(f'Incomplete stock frame: {len(raw)}/{needed} bytes')
        raw.extend(chunk)
    return np.frombuffer(raw,np.uint8).reshape(H,W,3)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',default=str(OUT/'YourPath_AlreadyPlanned_LampReview_render.mp4'))
    ap.add_argument('--look',default='moody_cinema',choices=list(looks.LOOKS))
    ap.add_argument('--stills',default='')
    args=ap.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    box,overlay=approved_overlay()
    cv2.setNumThreads(2)
    rng=np.random.default_rng(7)
    wanted={min(N-1,int(round(float(t)*FPS))) for t in args.stills.split(',') if t}
    enc=None
    if not wanted:
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1',
            '-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-i',str(AUDIO),'-map','0:v:0','-map','1:a:0',
            '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
            '-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
            '-c:a','aac','-b:a','256k','-threads:v','2','-frames:v',str(N),str(args.out)],
            stdin=subprocess.PIPE)
    dec=decoder()
    try:
        for k in range(N):
            raw=frame_bytes(dec.stdout)
            if wanted and k not in wanted:
                # Advance the same grade RNG so stills exactly follow render grain.
                # Stills are a verification mode, so retain the normal frame chain.
                pass
            x=looks.grade(raw.astype(np.float32)/255,args.look,rng)
            rgb=np.uint8(np.clip(x,0,1)*255)
            del x
            paste_quote(rgb,box,overlay)
            watermark.apply(rgb,k/FPS)
            if wanted:
                if k in wanted:
                    Image.fromarray(rgb).save(OUT/f'still_{k/FPS:.2f}.jpg',quality=96,subsampling=0)
            else:
                enc.stdin.write(rgb.tobytes())
            if (k+1)%30==0 or k+1==N:
                print(f'frame {k+1}/{N} | {(k+1)/FPS:.2f}s',flush=True)
        dec.stdout.close()
        error=dec.stderr.read()
        if dec.wait():raise RuntimeError('Stock decode failed: '+error.decode(errors='replace'))
        if enc:
            enc.stdin.close()
            if enc.wait():raise RuntimeError('Final video encoder failed')
            print(f'COMPLETE {args.out} | {N}frames | full audio {T:.6f}s',flush=True)
    finally:
        if dec.poll() is None:dec.kill()
        if enc and enc.poll() is None:enc.kill()


if __name__=='__main__':main()
