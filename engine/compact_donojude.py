"""User-requested smaller-file derivative; retain complete approved timeline/audio."""
from pathlib import Path
import subprocess,json,hashlib,io
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/DonoJudeTujhsePiya_Final'
MASTER=OUT/'DonoJudeTujhsePiya_Final_render.mp4'
DEST=OUT/'DonoJudeTujhsePiya_WideTravel_SMALL.mp4'
QA=OUT/'qa_small';QA.mkdir(exist_ok=True)

def run(args):return subprocess.run(args,capture_output=True,check=True).stdout
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def probe(p):return json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(p)]))

def main():
    master_qa=json.loads((OUT/'qa_master/report.json').read_text(encoding='utf-8'))
    assert master_qa['technical_status']=='PASSED' and master_qa['manual_status']=='PASSED'
    assert sha(MASTER)==master_qa['sha256']
    flags=['-c:v','libx264','-preset','medium','-tune','film','-profile:v','high','-level','4.2',
           '-b:v','4M','-maxrate','6M','-bufsize','9M','-g','60','-pix_fmt','yuv420p',
           '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads:v','2']
    base=['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(MASTER)]
    log=str(OUT/'small_2pass')
    print('Smaller version pass1/2',flush=True)
    run(base+['-map','0:v:0',*flags,'-an','-pass','1','-passlogfile',log,'-f','null','-'])
    print('Smaller version pass2/2',flush=True)
    run(base+['-map','0:v:0','-map','0:a:0',*flags,'-c:a','copy','-pass','2','-passlogfile',log,'-movflags','+faststart',str(DEST)])
    info=probe(DEST);v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
    checks={'1080x1920':(v['width'],v['height'])==(1080,1920),'fps30':v['avg_frame_rate']=='30/1','frames829':int(v['nb_read_frames'])==829,'bt709':all(v.get(k)=='bt709' for k in ['color_space','color_primaries','color_transfer'])}
    run(['ffmpeg','-v','error','-threads','2','-i',str(DEST),'-map','0:v:0','-map','0:a:0','-f','null','-']);checks['complete_decode']=True
    for p,n in [(MASTER,'master'),(DEST,'small')]:run(['ffmpeg','-v','error','-y','-i',str(p),'-map','0:a:0','-c:a','copy','-f','adts',str(QA/(n+'.aac'))])
    checks['identical_complete_audio_packets']=sha(QA/'master.aac')==sha(QA/'small.aac')
    original=(OUT/'DonoJudeTujhsePiya_WideTravel_UPLOAD.mp4').stat().st_size;checks['smaller_than_original']=DEST.stat().st_size<original
    sheet=Image.new('RGB',(1170,1466),(12,13,15));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    for i,t in enumerate([0,5.8,10.4,14.8,21.8,27.6]):
        raw=run(['ffmpeg','-v','error','-threads','2','-ss',str(t),'-i',str(DEST),'-frames:v','1','-f','image2pipe','-c:v','png','-'])
        im=Image.open(io.BytesIO(raw)).convert('RGB');im.save(QA/f'frame_{i}.jpg',quality=96)
        x=i%3*390;y=i//3*733;sheet.paste(im.resize((390,693),Image.Resampling.LANCZOS),(x,y+30));d.text((x+8,y+5),f'{t:.1f}s',fill=(230,220,202),font=font)
    sheet.save(QA/'encoded_phone_sheet.jpg',quality=96)
    sel='+'.join(f'eq(n\\,{n})' for n in [0,6,12,18,24,30,282,288,294,300,306,312,798,804,810,816,822,828])
    run(['ffmpeg','-v','error','-y','-threads','2','-i',str(DEST),'-vf',f"select='{sel}',scale=180:320,tile=6x3",'-frames:v','1',str(QA/'encoded_motion_sheet.jpg')])
    report={'request':'Prior smaller-file preference; current final lyric video and Drive sync authorization','interpretation':'smaller file size, full duration retained','original_bytes':original,'small_bytes':DEST.stat().st_size,'reduction_percent':round(100*(1-DEST.stat().st_size/original),1),'file':str(DEST),'sha256':sha(DEST),'checks':checks,'technical_status':'PASSED' if all(checks.values()) else 'FAILED','manual_status':'PENDING actual encoded phone/motion review','video_duration':v['duration'],'audio_duration':a['duration'],'audio_start_time':a.get('start_time'),'encoding':'4Mbps two-pass x264 medium/film; copied checked AAC audio','scope':'Compact alternative honoring the prior smaller-file preference; original9Mbps upload and shared generation settings unchanged'}
    (QA/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':main()
