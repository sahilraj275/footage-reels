"""Encoded QA for the approved one-shot rain quote; no media mutation."""
import argparse
import hashlib
import io
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate,correlation_lags

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'input/YourPath_AlreadyPlanned_LampReview'
OUT=ROOT/'output/YourPath_AlreadyPlanned_LampReview'


def run(args):
    return subprocess.run(args,capture_output=True,check=True).stdout


def frame(path,sec):
    return Image.open(io.BytesIO(run(['ffmpeg','-v','error','-threads','2','-filter_threads','1',
        '-ss',str(sec),'-i',str(path),'-map','0:v:0','-frames:v','1','-f','image2pipe','-c:v','png','-']))).convert('RGB')


def audio(path):
    return np.frombuffer(run(['ffmpeg','-v','error','-threads','2','-i',str(path),
        '-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-']),np.float32)


def motion_sheet(video,path):
    ns=[0,6,12,18,24,30,300,306,312,318,324,330,600,606,612,618,624,630]
    sel='+'.join(f'eq(n\\,{n})' for n in ns)
    run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1',
         '-i',str(video),'-vf',f"select='{sel}',scale=180:320,tile=6x3",
         '-frames:v','1',str(path)])


def main():
    ap=argparse.ArgumentParser();ap.add_argument('video');ap.add_argument('--label',default='master')
    a=ap.parse_args();video=Path(a.video);qa=OUT/('qa_'+a.label);qa.mkdir(parents=True,exist_ok=True)
    info=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(video)]))
    stream=next(s for s in info['streams'] if s['codec_type']=='video')
    duration=float(json.loads((P/'intake.json').read_text(encoding='utf-8'))['duration'])
    expected=math.ceil(duration*30)
    checks={'native_1080x1920':(stream['width'],stream['height'])==(1080,1920),
            'fps30':stream['avg_frame_rate']=='30/1',
            'ceil_frames':int(stream['nb_read_frames'])==expected,
            'bt709':all(stream.get(k)=='bt709' for k in ('color_space','color_primaries','color_transfer'))}
    run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(video),
         '-map','0:v:0','-map','0:a:0','-f','null','-'])
    checks['complete_decode']=True
    src,dst=audio(P/'song.mp3'),audio(video)
    # FFT search uses downsampled complete signals. Then calculate aligned audio
    # correlation/gain at full48k without discarding source-tail samples silently.
    step=12
    x,y=src[::step].astype(float),dst[::step].astype(float)
    cc=correlate(y,x,mode='full',method='fft')
    lags=correlation_lags(len(y),len(x),mode='full')
    allowed=np.abs(lags)<=800
    lag=int(lags[allowed][np.argmax(cc[allowed])])*step
    n=min(len(src),len(dst)-max(lag,0))
    first=max(lag,0);aa=src[:n].astype(float);bb=dst[first:first+n].astype(float)
    corr=float(np.corrcoef(aa,bb)[0,1])
    gain=float(20*np.log10(np.sqrt(np.mean(bb**2))/np.sqrt(np.mean(aa**2))))
    tail_extra=len(dst)-len(src)
    checks.update(audio_zero_delay=abs(lag)<=12,audio_correlation=corr>.999,
                  source_audio_not_truncated=len(dst)>=len(src),audio_gain=abs(gain)<.1)
    audio_result={'source_samples_48k':len(src),'output_samples_48k':len(dst),
                  'source_decoded_seconds':len(src)/48000,'output_decoded_seconds':len(dst)/48000,
                  'delay_samples':lag,'correlation':corr,'gain_db':gain,'extra_tail_samples':tail_extra}
    times=[0,4,8,12,16,(expected-1)/30]
    frames=[]
    for i,t in enumerate(times):
        im=frame(video,t);im.save(qa/f'frame_{i:02d}_{t:.3f}.jpg',quality=96,subsampling=0)
        frames.append(im)
    sheet=Image.new('RGB',(1170,1466),(12,13,15));draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    for i,(t,im) in enumerate(zip(times,frames)):
        x=(i%3)*390;y=(i//3)*733
        sheet.paste(im.resize((390,693),Image.Resampling.LANCZOS),(x,y+30))
        draw.text((x+8,y+5),f'{t:.3f}s',font=font,fill=(230,220,202))
    sheet.save(qa/'encoded_phone_sheet.jpg',quality=96,subsampling=0)
    motion_sheet(video,qa/'encoded_motion_sheet.jpg')
    approved=np.array(Image.open(P/'font_review_v2/shot_0.0.jpg').convert('RGB')).astype(float)
    initial=np.array(frames[0]).astype(float)
    # Exclude the standing page watermark, which is added only in the final video.
    region=np.ones((1920,1080),bool);region[1430:1510]=False
    match=float(np.mean(np.abs(initial-approved)[region]))
    checks['matches_approved_first_image']=match<5
    first_luma=np.array(frames[0]).astype(float)@np.array([.2126,.7152,.0722])
    last_luma=np.array(frames[-1]).astype(float)@np.array([.2126,.7152,.0722])
    loop_jump=float(abs(first_luma.mean()-last_luma.mean()))
    checks['loop_no_brightness_flash']=loop_jump<10
    hook=subprocess.run(['python',str(ROOT/'engine/hook_check.py'),str(video),str(qa)],capture_output=True,text=True)
    (qa/'hook_check.txt').write_text(hook.stdout+hook.stderr,encoding='utf-8')
    result={'video':str(video),'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),
            'label':a.label,'checks':checks,'technical_status':'PASSED' if all(checks.values()) else 'FAILED',
            'audio':audio_result,'video_frames':int(stream['nb_read_frames']),
            'approved_frame_rgb_mean_difference':match,'loop_mean_luma_jump':loop_jump,
            'hook_exit_code':hook.returncode,'hook_output':hook.stdout,
            'manual_status':'PENDING actual encoded phone-size and motion review',
            'user_approved_look':'User-approved vintage lamp, dark sky and readable Segoe Print gold quote, font review v2. Preserve this exact look.'}
    (qa/'report.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':main()
