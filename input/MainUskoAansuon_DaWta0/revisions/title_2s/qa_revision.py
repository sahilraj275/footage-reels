"""Verify the complete revision and exactly sixty title frames against frozen v1."""
from pathlib import Path
import sys,json,subprocess,hashlib,math
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4];P=ROOT/'input/MainUskoAansuon_DaWta0';R=Path(__file__).resolve().parent;OUT=ROOT/'output'/P.name/'title_2s';QA=OUT/'qa_upload';QA.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from qa_rainquote import audio,frame,run
from scipy.signal import correlate,correlation_lags

def gray(path):
 return np.frombuffer(run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(path),'-map','0:v:0','-vf','scale=180:320','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(-1,320,180)
def aac_hash(path):
 return hashlib.sha256(run(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c:a','copy','-f','adts','-'])).hexdigest()
def main():
 auth=read_json(R/'authorization.json');base=Path(auth['base_video']);video=OUT/'MainUskoAansuon_DaWta0_TITLE_UPLOAD.mp4';assert file_hash(base)==auth['base_video_sha256']
 info=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(video)]));v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
 checks=dict(dimensions=(v['width'],v['height'])==(1080,1920),fps=v['avg_frame_rate']=='30/1',frames=int(v['nb_read_frames'])==338,bt709=all(v.get(k)=='bt709' for k in ['color_space','color_primaries','color_transfer']),range=v.get('color_range')=='tv',audio_codec=a['codec_name']=='aac' and a['sample_rate']=='48000')
 run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-']);checks['complete_decode']=True
 s,o=audio(P/'song.mp3'),audio(video);old_audio_hash=aac_hash(base);new_audio_hash=aac_hash(video)
 lagcorr=correlate(o[::12].astype(float),s[::12].astype(float),mode='full',method='fft');lags=correlation_lags(len(o[::12]),len(s[::12]));mask=abs(lags)<800;lag=int(lags[mask][np.argmax(lagcorr[mask])])*12;n=min(len(s),len(o));corr=float(np.corrcoef(s[:n],o[:n])[0,1])
 checks.update(full_audio=len(o)==len(s)==540629,zero_delay=lag==0,audio_corr=corr>.999,previous_aac_payload_identical=old_audio_hash==new_audio_hash)
 x,y=gray(base).astype(float),gray(video).astype(float);assert x.shape==y.shape==(338,320,180)
 alpha=np.asarray(Image.open(R/'title.png').getchannel('A').resize((180,320),Image.Resampling.BOX));titlemask=alpha>65
 difference=np.abs(x-y);title_delta=difference[:,titlemask].mean(1);tail_delta=difference[60:].mean(axis=(1,2));outside=difference[:,~titlemask].mean(axis=1)
 checks.update(title_visible_all_first60_frames=bool(np.min(title_delta[:60])>20),title_absent_all_remaining278_frames=bool(np.max(title_delta[60:])<10),unmodified_composition_within_encode_tolerance=bool(np.max(outside)<4 and np.max(tail_delta)<4))
 data=video.read_bytes();checks['faststart']=0<data.find(b'moov')<data.find(b'mdat')
 ns=[0,15,30,45,59,60,61,68,114,138,189,210,241,258,300,330,337]
 for start in range(0,len(ns),6):
  sheet=Image.new('RGB',(1170,1450),'#141414');draw=ImageDraw.Draw(sheet)
  for j,index in enumerate(ns[start:start+6]):
   image=frame(video,index/30);image.save(QA/f'frame_{index:03}.jpg',quality=95);xx=j%3*390;yy=j//3*725;sheet.paste(image.resize((390,693)),(xx,yy+28));draw.text((xx+5,yy+4),f'f{index} / {index/30:.3f}s',fill='white')
  sheet.save(QA/f'phone_{start//6+1}.jpg',quality=95)
 hook=subprocess.run([sys.executable,str(ROOT/'engine/hook_check.py'),str(video),str(QA)],capture_output=True,text=True);(QA/'hook.txt').write_text(hook.stdout+hook.stderr,encoding='utf-8')
 result=dict(video=str(video),sha256=file_hash(video),bytes=len(data),checks=checks,technical_status='PASSED' if all(checks.values()) else 'FAILED',manual_status='PENDING',audio=dict(samples=len(o),delay=lag,correlation=corr,aac_payload_sha256=new_audio_hash,previous_aac_payload_sha256=old_audio_hash),comparison=dict(title_delta_min_first60=float(title_delta[:60].min()),title_delta_max_after60=float(title_delta[60:].max()),outside_title_mae_max=float(outside.max()),tail_mae_max=float(tail_delta.max()),note='Encodedbase reused; ordinarysecond-generation encoding differences measured. No newgrade, crop, timing, source or lyric changes.'),hook_exit_code=hook.returncode,hook_output=hook.stdout)
 write_json(QA/'report.json',result);print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
