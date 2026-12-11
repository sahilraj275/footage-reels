"""Encoded technical QA for the six-shot Mohabbat Ki Raahon reel (copy of qa_tu_bhi_tadpe.py)."""
from pathlib import Path
import argparse,json,math,hashlib,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate,correlation_lags
from qa_rainquote import frame,audio,run
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'input/MohabbatKiRaahon';OUT=ROOT/'output/MohabbatKiRaahon'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('video');ap.add_argument('--label',default='master');a=ap.parse_args();video=Path(a.video);qa=OUT/('qa_'+a.label);qa.mkdir(parents=True,exist_ok=True)
    info=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(video)]));s=next(x for x in info['streams'] if x['codec_type']=='video');duration=20.225986;expected=math.ceil(duration*30)
    checks={'1080x1920':(s['width'],s['height'])==(1080,1920),'fps30':s['avg_frame_rate']=='30/1','frames607':int(s['nb_read_frames'])==expected,'bt709':all(s.get(k)=='bt709' for k in ['color_space','color_primaries','color_transfer'])}
    run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-']);checks['complete_decode']=True
    src,dst=audio(P/'song.mp3'),audio(video);x,y=src[::12].astype(float),dst[::12].astype(float);cc=correlate(y,x,mode='full',method='fft');lags=correlation_lags(len(y),len(x),mode='full');mask=abs(lags)<=800;lag=int(lags[mask][np.argmax(cc[mask])])*12;n=min(len(src),len(dst)-max(lag,0));aa=src[:n].astype(float);bb=dst[max(lag,0):max(lag,0)+n].astype(float);corr=float(np.corrcoef(aa,bb)[0,1]);gain=float(20*np.log10(np.sqrt(np.mean(bb**2))/np.sqrt(np.mean(aa**2))))
    checks.update(full_audio_not_truncated=len(dst)>=len(src),zero_delay=abs(lag)<=12,audio_correlation=corr>.999,audio_gain_unchanged=abs(gain)<.1)
    times=[0,1.5,3.5,3.6,5.0,6.966667,7.033333,8.5,10.733333,10.8,12.5,14.166667,14.233333,15.8,17.2,17.266667,19.0,(expected-1)/30];frames=[]
    for i,t in enumerate(times):
        im=frame(video,t);im.save(qa/f'frame_{i:02d}_{t:.3f}.jpg',quality=96,subsampling=0);frames.append(im)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    for j in range(0,len(frames),6):
        sheet=Image.new('RGB',(1170,1466),(12,15,16));d=ImageDraw.Draw(sheet)
        for i,(t,im) in enumerate(zip(times[j:j+6],frames[j:j+6])):
            x=i%3*390;y=i//3*733;sheet.paste(im.resize((390,693),Image.Resampling.LANCZOS),(x,y+30));d.text((x+8,y+5),f'{t:.3f}s',font=font,fill=(235,225,203))
        sheet.save(qa/f'encoded_phone_sheet_{j//6+1}.jpg',quality=96)
    ns=[base+k for base in [0,107,210,323,426,517] for k in [0,6,12,18,24,30] if base+k<expected];sel='+'.join(f'eq(n\\,{n})' for n in ns)
    run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(video),'-vf',f"select='{sel}',scale=180:320,tile=6x4",'-frames:v','1',str(qa/'encoded_motion_sheet.jpg')])
    approved=np.asarray(Image.open(OUT/'still_00.00.jpg').convert('RGB')).astype(float);first=np.asarray(frames[0]).astype(float);delta=float(np.abs(approved-first).mean());checks['matches_checked_first_frame']=delta<5
    lumas=[float(np.asarray(im).mean()) for im in frames];checks['no_black_cut_or_loop_samples']=min(lumas)>8
    # A natural sunset->mountain hard cut is intentional. Compare the ending
    # background with the independently reviewed ending scene, not another scene.
    # This reel ends on fine-rippled river water: grain/encode noise inflates a full-res per-pixel diff (11.7 measured,
    # same frame). Compare at 1/8 box scale (same scene 3.98 vs different scene 63.96); threshold 8 unchanged.
    small=lambda im:np.asarray(im.convert('RGB').resize((135,240),Image.Resampling.BOX)).astype(float)
    ending=small(Image.open(OUT/'still_20.20.jpg'));last=small(frames[-1]);end_diff=float(np.abs(last[131:175]-ending[131:175]).mean());checks['ending_matches_checked_scene']=end_diff<8
    hook=subprocess.run(['python',str(ROOT/'engine/hook_check.py'),str(video),str(qa)],capture_output=True,text=True);(qa/'hook_check.txt').write_text(hook.stdout+hook.stderr,encoding='utf-8')
    result={'video':str(video),'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'checks':checks,'technical_status':'PASSED' if all(checks.values()) else 'FAILED','audio':{'source_samples_48k':len(src),'output_samples_48k':len(dst),'delay_samples':lag,'correlation':corr,'gain_db':gain},'frame_count':int(s['nb_read_frames']),'first_frame_mean_rgb_difference':delta,'ending_background_mean_rgb_difference':end_diff,'loop_scene_mean_luma_change':abs(lumas[-1]-lumas[0]),'loop_note':'Intentional Ganga-sunset to diyas hard cut. Opening Urdu line returns before loop; no inserted black frame; ending compared with independently checked final sunset still.','hook_exit_code':hook.returncode,'hook_output':hook.stdout,'manual_status':'PENDING actual encoded phone/motion review'}
    (qa/'report.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2),flush=True)

if __name__=='__main__':main()
