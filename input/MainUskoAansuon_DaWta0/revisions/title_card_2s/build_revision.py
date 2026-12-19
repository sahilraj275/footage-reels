"""Prepend the explicitly approved two-second card to the frozen complete reel."""
from pathlib import Path
import sys, subprocess, json, hashlib, ctypes
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[4]
P=ROOT/'input/MainUskoAansuon_DaWta0'
R=Path(__file__).resolve().parent
OUT=ROOT/'output'/P.name/'title_card_2s'
BASE=ROOT/'output'/P.name/'MainUskoAansuon_DaWta0_UPLOAD.mp4'
VIDEO=OUT/'MainUskoAansuon_RainMemories_CARD_UPLOAD.mp4'
sys.path.insert(0,str(ROOT/'engine'))
import watermark
from footage.config import file_hash,read_json,write_json

def card(k):
    t=k/30
    x=np.zeros((1920,1080,3),np.float32)
    if .32<=t<.92:
        u=(t-.32)/.6
        horizontal=np.clip(1-np.arange(1080)/1080+u*.2,0,1)**1.5
        x[420:1500]=np.array([1.,.55,.08])[None,None,:]*horizontal[None,:,None]*(.65*np.sin(np.pi*u))
    im=Image.fromarray(np.uint8(np.clip(x,0,1)*255)).convert('RGBA')
    im.alpha_composite(Image.open(R/'title.png').convert('RGBA'))
    rgb=np.asarray(im.convert('RGB')).copy()
    return watermark.apply(rgb,t)

def main():
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
    OUT.mkdir(exist_ok=True)
    auth=read_json(R/'authorization.json')
    assert file_hash(BASE)==auth['base_sha256']
    assert file_hash(R/'title.png')==auth['title_png_sha256']
    assert not VIDEO.exists(),'Preserve an existing completed revision'
    assert np.array_equal(card(0),card(0))
    for n in [1,2]:
        cmd=['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1',
            '-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',
            '-i',str(P/'song.mp3'),'-map','0:v:0',
            '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
            '-c:v','libx264','-preset','slow','-tune','film','-profile:v','high','-level','4.2',
            '-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
            '-b:v','9M','-maxrate','12M','-bufsize','18M','-g','60','-threads:v','2',
            '-frames:v','398','-pass',str(n),'-passlogfile',str(OUT/'upload_2pass')]
        if n==1:cmd+=['-an','-f','null','-']
        else:cmd+=['-map','1:a:0','-af','adelay=2000:all=1','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(VIDEO)]
        enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for k in range(60):enc.stdin.write(card(k).tobytes())
        dec=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(BASE),'-map','0:v:0','-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
        count=0;size=1080*1920*3
        while True:
            b=dec.stdout.read(size)
            if not b:break
            assert len(b)==size
            enc.stdin.write(b);count+=1
        assert dec.wait()==0 and count==338
        enc.stdin.close();assert enc.wait()==0
        print(f'Pass{n}/2 complete:60card+338unchanged-composition frames',flush=True)
    write_json(R/'build_complete.json',dict(status='FINISHED_QA_REQUIRED',video=str(VIDEO),sha256=file_hash(VIDEO),frames=398,card_frames=60,base_frames=338,audio_offset_seconds=2))
    print('BUILD_COMPLETE',flush=True)

if __name__=='__main__':main()
