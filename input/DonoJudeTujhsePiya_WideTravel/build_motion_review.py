"""Silent real-motion source review, not a final reel or shortened song export."""
from pathlib import Path
import subprocess,json,math,sys,hashlib,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path.insert(0,str(ROOT/'engine'));import looks
OUT=P/'motion_review';OUT.mkdir(exist_ok=True)
SHOTS=[('S01','pixabay_370552','Clouds over green mountains'),('S02','pixabay_375838','A traveller\'s valley view'),('S03','pexels_15232112','From a passenger boat'),('S06','pixabay_153976','Distant ridges and open sky')]
W,H,FPS=540,960,30

def main():
    target=OUT/'Wide_Travel_Motion_Review.mp4'
    encoder=subprocess.Popen(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','30','-i','-','-an','-c:v','libx264','-crf','19','-preset','medium','-threads:v','2','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    manifest=[];rng=np.random.default_rng(7)
    title_font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17)
    try:
        for i,(sid,cid,title) in enumerate(SHOTS):
            folder=P/'footage/reviews'/sid/cid;ev=json.loads((folder/'evidence.json').read_text(encoding='utf-8'));c=json.loads((folder/'candidate.json').read_text(encoding='utf-8'))
            source=Path(ev['clip_path']);l,t,r,b=ev['crop'];sw,sh=ev['source_info']['width'],ev['source_info']['height']
            vf=f'crop={round((r-l)*sw)}:{round((b-t)*sh)}:{round(l*sw)}:{round(t*sh)},scale={W}:{H}:flags=lanczos,fps={FPS}'
            decoder=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(ev['in_point']),'-i',str(source),'-map','0:v:0','-an','-vf',vf,'-frames:v','90','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
            try:
                for k in range(90):
                    raw=bytearray()
                    while len(raw)<W*H*3:
                        chunk=decoder.stdout.read(W*H*3-len(raw))
                        if not chunk:raise RuntimeError('Incomplete source review frame: '+sid)
                        raw.extend(chunk)
                    a=np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(np.float32)/255
                    grade=looks.grade(a,'moody_cinema',rng);im=Image.fromarray(np.uint8(np.clip(grade,0,1)*255));d=ImageDraw.Draw(im)
                    d.text((24,30),f'FOOTAGE REVIEW  {i+1}/{len(SHOTS)}',font=small,fill=(238,228,202),stroke_width=1,stroke_fill=(8,16,18))
                    d.text((24,887),title,font=title_font,fill=(245,226,190),stroke_width=2,stroke_fill=(8,16,18))
                    if k==30:im.save(OUT/f'{sid}_review.jpg',quality=96)
                    encoder.stdin.write(np.asarray(im).tobytes())
                decoder.stdout.close();assert decoder.wait()==0
            finally:
                if decoder.poll() is None:decoder.kill()
            manifest.append({'shot_id':sid,'source_id':c['source_id'],'source_url':c.get('source_url'),'creator':c.get('author'),'source':str(source),'source_sha256':ev['clip_sha256'],'in_point':ev['in_point'],'review_seconds':3.,'speed':1.,'crop':ev['crop'],'evidence_id':ev['evidence_id'],'review_title':title})
            print('Rendered actual motion',sid,flush=True)
        encoder.stdin.close();assert encoder.wait()==0
    finally:
        if encoder.poll() is None:encoder.kill()
    data={'status':'PENDING_USER_FOOTAGE_APPROVAL','purpose':'12-second silent four-source direction review, not final song video','original_audio_unchanged':True,'audio_in_preview':False,'dimensions':[540,960],'fps':30,'frames':360,'sources':manifest,'location_note':'Kashmir-like visual direction; not all sources filmed in Kashmir. Geographical claims are not made.','sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
    (OUT/'review_manifest.json').write_text(json.dumps(data,indent=2),encoding='utf-8');print(target,flush=True)

if __name__=='__main__':main()
