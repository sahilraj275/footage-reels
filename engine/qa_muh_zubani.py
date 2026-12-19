"""Encoded technical, full-audio and opening QA on the sole Muh Zabani UPLOAD; no media mutation."""
from pathlib import Path
import json,math,hashlib,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate,correlation_lags
from qa_rainquote import frame,audio,run
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'input/MuhZubani_Da5z8';OUT=ROOT/'output'/P.name

def main():
    video=OUT/'MuhZubani_Da5z8_UPLOAD.mp4';qa=OUT/'qa_upload';qa.mkdir(exist_ok=True)
    duration=24.730658;expected=math.ceil(duration*30)
    info=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(video)]));s=next(x for x in info['streams'] if x['codec_type']=='video');a=next(x for x in info['streams'] if x['codec_type']=='audio')
    checks=dict(native_1080x1920=(s['width'],s['height'])==(1080,1920),fps30=s['avg_frame_rate']=='30/1',ceil_frames=int(s['nb_read_frames'])==expected,bt709=all(s.get(k)=='bt709' for k in ['color_space','color_primaries','color_transfer']),tv_range=s.get('color_range')=='tv',aac48k=a['codec_name']=='aac' and a['sample_rate']=='48000')
    run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-']);checks['complete_decode']=True
    src,dst=audio(P/'song.mp3'),audio(video);x,y=src[::12].astype(float),dst[::12].astype(float);cc=correlate(y,x,mode='full',method='fft');lags=correlation_lags(len(y),len(x),mode='full');mask=abs(lags)<=800;lag=int(lags[mask][np.argmax(cc[mask])])*12;n=min(len(src),len(dst)-max(lag,0));aa=src[:n].astype(float);bb=dst[max(lag,0):max(lag,0)+n].astype(float);corr=float(np.corrcoef(aa,bb)[0,1]);gain=float(20*np.log10(np.sqrt(np.mean(bb**2))/np.sqrt(np.mean(aa**2))))
    checks.update(full_audio_not_truncated=len(dst)>=len(src),zero_delay=abs(lag)<=12,audio_correlation=corr>.999,audio_gain_unchanged=abs(gain)<.1)
    times=json.loads((P/'encoded_review_times.json').read_text(encoding='utf-8'));times[-1]=(expected-1)/30;frames=[]
    # Decode exact encoded frame indices once; timestamp seeks may round to a neighbouring frame.
    ns_exact=[min(expected-1,max(0,round(t*30))) for t in times];unique=sorted(set(ns_exact))
    sampledir=qa/'exact_frames';sampledir.mkdir(exist_ok=True)
    select='+'.join(f'eq(n\\,{n})' for n in unique)
    run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(video),'-vf',f"select='{select}'",'-fps_mode','passthrough','-start_number','0',str(sampledir/'%04d.png')])
    decoded=sorted(sampledir.glob('*.png'));assert len(decoded)==len(unique)
    actual={n:Image.open(f).convert('RGB') for n,f in zip(unique,decoded)}
    for i,(t,n) in enumerate(zip(times,ns_exact)):
        im=actual[n];im.save(qa/f'frame_{i:02d}_{t:.3f}.jpg',quality=95);frames.append(im)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    for j in range(0,len(frames),6):
        sheet=Image.new('RGB',(1170,1466),(12,15,16));d=ImageDraw.Draw(sheet)
        for i,(t,im) in enumerate(zip(times[j:j+6],frames[j:j+6])):
            x=i%3*390;y=i//3*733;sheet.paste(im.resize((390,693),Image.Resampling.LANCZOS),(x,y+30));d.text((x+8,y+5),f'{t:.3f}s',font=font,fill=(235,225,203))
        sheet.save(qa/f'encoded_phone_sheet_{j//6+1}.jpg',quality=95)
    ns=[base+k for base in [0,269,441,567] for k in [0,6,12,18,24,30] if base+k<expected];sel='+'.join(f'eq(n\\,{n})' for n in ns)
    run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(video),'-vf',f"select='{sel}',scale=180:320,tile=6x4",'-frames:v','1',str(qa/'encoded_motion_sheet.jpg')])
    first=np.asarray(frames[0]).astype(float);approved=np.asarray(Image.open(OUT/'still_00.00.jpg').convert('RGB')).astype(float);delta=float(np.abs(first-approved).mean());checks['matches_checked_first_frame']=delta<5
    ending=np.asarray(Image.open(OUT/'still_24.70.jpg').convert('RGB')).astype(float);last=np.asarray(frames[-1]).astype(float);end_diff=float(np.abs(last[1050:1400]-ending[1050:1400]).mean());checks['ending_matches_checked_scene']=end_diff<8
    lumas=[float(np.asarray(im).mean()) for im in frames];checks['no_black_cut_or_loop_samples']=min(lumas)>8
    data=video.read_bytes();checks['faststart']=0<data.find(b'moov')<data.find(b'mdat')
    hook=subprocess.run([str(__import__('sys').executable),str(ROOT/'engine/hook_check.py'),str(video),str(qa)],capture_output=True,text=True);(qa/'hook_check.txt').write_text(hook.stdout+hook.stderr,encoding='utf-8')
    result=dict(video=str(video),sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),checks=checks,technical_status='PASSED' if all(checks.values()) else 'FAILED',audio=dict(source_samples_48k=len(src),output_samples_48k=len(dst),delay_samples=lag,correlation=corr,gain_db=gain),frame_count=int(s['nb_read_frames']),sampled_encoded_frame_indices=ns_exact,first_frame_mean_rgb_difference=delta,ending_background_mean_rgb_difference=end_diff,loop_note='Four selectedsources/cuts8.95/14.7/18.9; opening words return during final.20s, full source audio uninterrupted.',hook_exit_code=hook.returncode,hook_output=hook.stdout,manual_status='PENDING actual encoded phone and motion review')
    (qa/'report.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
