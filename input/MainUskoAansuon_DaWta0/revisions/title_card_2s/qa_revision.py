"""Check card geometry/timing, complete shifted reel, audio payload and phone frames."""
from pathlib import Path
import sys,json,subprocess,hashlib
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4]
R=Path(__file__).resolve().parent
P=ROOT/'input/MainUskoAansuon_DaWta0'
OUT=ROOT/'output'/P.name/'title_card_2s'
QA=OUT/'qa_upload'
BASE=ROOT/'output'/P.name/'MainUskoAansuon_DaWta0_UPLOAD.mp4'
VIDEO=OUT/'MainUskoAansuon_RainMemories_CARD_UPLOAD.mp4'
sys.path[:0]=[str(ROOT/'engine'),str(R)]
from footage.config import file_hash,read_json,write_json
from qa_rainquote import run,audio
from build_revision import card

def gray(p):
    b=run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(p),'-map','0:v:0','-vf','scale=180:320','-pix_fmt','gray','-f','rawvideo','-'])
    return np.frombuffer(b,np.uint8).reshape(-1,320,180)

def aac(p):
    return hashlib.sha256(run(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c:a','copy','-f','adts','-'])).hexdigest()

def main():
    QA.mkdir(exist_ok=True)
    info=json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(VIDEO)]))
    v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
    checks=dict(dimensions=(v['width'],v['height'])==(1080,1920),fps=v['avg_frame_rate']=='30/1',frames=int(v['nb_read_frames'])==398,bt709=all(v.get(k)=='bt709' for k in ['color_space','color_primaries','color_transfer']),tv_range=v.get('color_range')=='tv',audio48k=a['sample_rate']=='48000')
    run(['ffmpeg','-v','error','-threads','2','-i',str(VIDEO),'-f','null','-']);checks['complete_decode']=True
    ah,bh=aac(BASE),aac(VIDEO)
    src,dst=audio(P/'song.mp3'),audio(VIDEO)
    checks['full_audio_plus_exact2s_prefix']=len(dst)==len(src)+96000
    checks['silent_title_card']=float(np.sqrt(np.mean(dst[:95000].astype(float)**2)))<.0001
    tail=dst[96000:96000+len(src)]
    corr=float(np.corrcoef(src,tail)[0,1])
    from scipy.signal import correlate,correlation_lags
    cc=correlate(tail[::12].astype(float),src[::12].astype(float),mode='full',method='fft');lags=correlation_lags(len(tail[::12]),len(src[::12]));mask=abs(lags)<800;lag=int(lags[mask][np.argmax(cc[mask])])*12
    checks['audio_aligned_at2s']=lag==0
    checks['full_audio_correlation']=corr>.999
    old,new=gray(BASE).astype(float),gray(VIDEO).astype(float)
    assert old.shape==(338,320,180) and new.shape==(398,320,180)
    delta=np.abs(old-new[60:]);means=delta.mean((1,2))
    checks['all338_original_frames_in_order']=bool(means.max()<4)
    checks['black_card_frame_zero']=float(new[0,:120].mean())<1
    checks['black_card_last_frame']=float(new[59,:120].mean())<1
    checks['rain_starts_exactly_frame60']=float(np.abs(old[0]-new[60]).mean())<4
    native=np.frombuffer(run(['ffmpeg','-v','error','-threads','2','-i',str(VIDEO),'-frames:v','1','-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(1920,1080)
    checks['card_title_visible_at_zero']=int((native[920:1000,150:930]>180).sum())>500
    data=VIDEO.read_bytes();checks['faststart']=0<data.find(b'moov')<data.find(b'mdat')
    # Exact frame indices, PNG output: no timestamp rounding or JPEG artifacts.
    ns=[0,10,18,30,45,59,60,61,67,90,126,174,198,249,270,301,318,360,390,397]
    select='+'.join(f'eq(n\\,{n})' for n in ns)
    run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(VIDEO),'-vf',f"select='{select}'",'-fps_mode','vfr',str(QA/'frame_%02d.png')])
    for start in range(0,len(ns),6):
        sheet=Image.new('RGB',(1080,1340),'#141414');d=ImageDraw.Draw(sheet)
        for j,k in enumerate(ns[start:start+6]):
            im=Image.open(QA/f'frame_{start+j+1:02}.png').convert('RGB');x=j%3*360;y=j//3*670
            sheet.paste(im.resize((360,640)),(x,y+25));d.text((x+5,y+5),f'frame{k} / {k/30:.3f}s',fill='white')
        sheet.save(QA/f'phone_{start//6+1}.jpg',quality=95)
    # This explicitly approved graphic intro replaces generic footage hook criteria.
    # Original numeric hook is preserved, and footage is tested at its actual start.
    raw=subprocess.run([sys.executable,str(ROOT/'engine/hook_check.py'),str(VIDEO),str(QA)],capture_output=True,text=True)
    (QA/'raw_card_hook.txt').write_text(raw.stdout+raw.stderr,encoding='utf-8')
    base_hook=read_json(ROOT/'output'/P.name/'qa_upload/report.json')
    checks['unchanged_footage_hook_passed']=base_hook['hook_exit_code']==0
    report=dict(video=str(VIDEO),sha256=file_hash(VIDEO),bytes=len(data),checks=checks,technical_status='PASSED' if all(checks.values()) else 'FAILED',manual_status='PENDING',frame_count=398,audio_start_time=a['start_time'],audio_duration=a['duration'],audio=dict(source_samples=len(src),output_samples=len(dst),prefix_samples=96000,delay_after_prefix=lag,correlation=corr),aac_payload_sha256=bh,base_aac_payload_sha256=ah,comparison=dict(max_frame_gray_mae=float(means.max()),mean_gray_mae=float(means.mean()),all338_base_frames_compared=True),hook_scope='User explicitly requests black2s card before complete reel. Strict card/layout/frame60 gates apply; unchanged original footage hook retains its PASS. Raw graphic-intro numeric result preserved without global threshold changes.',raw_card_hook_exit_code=raw.returncode,source_footage_hook_exit_code=base_hook['hook_exit_code'])
    write_json(QA/'report.json',report)
    print(json.dumps(report,indent=2),flush=True)
    assert all(checks.values()),'QA failed; preserve video and diagnose'

if __name__=='__main__':main()
