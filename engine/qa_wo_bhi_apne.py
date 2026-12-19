"""Encoded technical QA plus the explicitly approved square/title-card composition contract."""
from pathlib import Path
import sys,math,subprocess,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import correlate,correlation_lags
from qa_rainquote import frame,audio,run
from footage.config import read_json,write_json,file_hash
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'input/WoBhiApne_Reference_20261212';OUT=ROOT/'output'/P.name

def main():
 cfg=read_json(P/'composition.json');video=OUT/(P.name+'_UPLOAD.mp4');qa=OUT/'qa_upload';qa.mkdir(exist_ok=True);expected=math.ceil(cfg['full_audio_duration']*30)
 info=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(video)]));v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
 checks=dict(native_1080x1920=(v['width'],v['height'])==(1080,1920),fps30=v['avg_frame_rate']=='30/1',ceil_frames=int(v['nb_read_frames'])==expected,bt709=all(v.get(k)=='bt709' for k in ['color_space','color_primaries','color_transfer']),tv_range=v.get('color_range')=='tv',aac48k=a['codec_name']=='aac' and a['sample_rate']=='48000')
 run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-']);checks['complete_decode']=True
 src,dst=audio(P/'song.mp3'),audio(video);x,y=src[::12].astype(float),dst[::12].astype(float);cc=correlate(y,x,mode='full',method='fft');lags=correlation_lags(len(y),len(x),mode='full');mask=abs(lags)<=800;lag=int(lags[mask][np.argmax(cc[mask])])*12;n=min(len(src),len(dst)-max(lag,0));aa=src[:n].astype(float);bb=dst[max(lag,0):max(lag,0)+n].astype(float);corr=float(np.corrcoef(aa,bb)[0,1]);gain=float(20*np.log10(np.sqrt(np.mean(bb**2))/np.sqrt(np.mean(aa**2))))
 checks.update(full_audio_not_truncated=len(dst)>=len(src),zero_delay=abs(lag)<=12,audio_correlation=corr>.999,audio_gain_unchanged=abs(gain)<.1)
 times=[0,.5,.7,1.4,2.7,3.267,3.333,3.533,4.1,4.7,5.5,7.8,8.35,8.45,8.7,9.1,9.6,10.7,10.9,11.3,12.5,14.,(expected-1)/30];images=[]
 for i,t in enumerate(times):
  im=frame(video,t);im.save(qa/f'frame_{i:02d}_{t:.3f}.jpg',quality=95);images.append(im)
 font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
 for j in range(0,len(images),6):
  sheet=Image.new('RGB',(1170,1466),(12,15,16));d=ImageDraw.Draw(sheet)
  for i,(t,im) in enumerate(zip(times[j:j+6],images[j:j+6])):
   xx=i%3*390;yy=i//3*733;sheet.paste(im.resize((390,693)),(xx,yy+30));d.text((xx+6,yy+5),f'{t:.3f}s',font=font,fill='white')
  sheet.save(qa/f'encoded_phone_sheet_{j//6+1}.jpg',quality=95)
 ns=[base+k for base in [0,99,252,330] for k in [0,6,12,18,24,30] if base+k<expected];sel='+'.join(f'eq(n\\,{n})' for n in ns)
 run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(video),'-vf',f"select='{sel}',scale=180:320,tile=6x4",'-frames:v','1',str(qa/'encoded_motion_sheet.jpg')])
 first=np.asarray(images[0]).astype(float);reference=np.asarray(Image.open(OUT/'still_00.00.jpg').convert('RGB')).astype(float);delta=float(np.abs(first-reference).mean());checks['matches_checked_first_frame']=delta<5
 last=np.asarray(images[-1]).astype(float);ending=np.asarray(Image.open(OUT/'still_14.13.jpg').convert('RGB')).astype(float);enddiff=float(np.abs(last[420:1500]-ending[420:1500]).mean());checks['ending_matches_checked_scene']=enddiff<8
 white=(first[920:1010,150:930].min(2)>200).sum();checks['approved_title_card_legible']=int(white)>500
 body=[np.asarray(im).astype(float) for t,im in zip(times,images) if t>=3.3];body_luma=[float(im[420:1500].mean()) for im in body];checks['no_unexpected_black_footage_panel']=min(body_luma)>8
 data=video.read_bytes();checks['faststart']=0<data.find(b'moov')<data.find(b'mdat')
 bars=all(float(np.vstack([np.asarray(im)[:416],np.asarray(im)[1504:]]).max())<=5 for im in images)
 raw=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss','3.3','-i',str(video),'-t','1.1','-vf','fps=30,crop=1080:1080:0:420,scale=216:216','-f','rawvideo','-pix_fmt','rgb24','-'])
 frames=np.frombuffer(raw,np.uint8).reshape(-1,216,216,3).astype(float);L=frames@np.array([.2126,.7152,.0722]);motion=float((np.abs(np.diff(L,axis=0))>6).mean()*100);r,g,b=frames[0].transpose(2,0,1);rg=r-g;yb=.5*(r+g)-b;color=float(np.hypot(rg.std(),yb.std())+.3*np.hypot(rg.mean(),yb.mean()));contrast=float(L[0].std());brightness=float(L[0].mean())
 layout_checks=dict(approved_square_geometry=bars,title_visible_frame_zero=int(white)>500,first_footage_brightness=brightness>=18,first_footage_contrast=contrast>=30,first_footage_colourfulness=color>=25,first_footage_motion=motion>=3,adapter_tests_passed=read_json(P/'layout_validation.json')['status']=='PASSED',authorization_matches=file_hash(P/'composition.json')==read_json(P/'layout_authorization.json')['composition_sha256'])
 hook=subprocess.run([sys.executable,str(ROOT/'engine/hook_check.py'),str(video),str(qa)],capture_output=True,text=True);(qa/'hook_check.txt').write_text(hook.stdout+hook.stderr,encoding='utf-8')
 result=dict(video=str(video),sha256=file_hash(video),bytes=len(data),checks=checks,technical_status='PASSED' if all(checks.values()) else 'FAILED',audio=dict(source_samples_48k=len(src),output_samples_48k=len(dst),delay_samples=lag,correlation=corr,gain_db=gain),frame_count=int(v['nb_read_frames']),first_frame_mean_rgb_difference=delta,ending_background_mean_rgb_difference=enddiff,hook_exit_code=hook.returncode,hook_output=hook.stdout,reference_layout_qa=dict(status='PASSED' if all(layout_checks.values()) else 'FAILED',checks=layout_checks,first_footage_panel_metrics=dict(brightness=brightness,contrast=contrast,colourfulness=color,motion_percent=motion),authorization_sha256=file_hash(P/'layout_authorization.json'),scope='Approved graphic black title-card and square black-bar layout; raw whole-frame hook failures retained. Unchanged thresholds18/30/25/3 applied to first actual footage panel. Title/panel/geometry/onset tests required; no global threshold change.'),manual_status='PENDING actual encoded visual review')
 write_json(qa/'report.json',result);print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
