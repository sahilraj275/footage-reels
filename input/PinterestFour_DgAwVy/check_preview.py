from pathlib import Path
import cv2,json,subprocess,hashlib
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
preview=P/'Four_Shots_SOURCE_PREVIEW.mp4'
cap=cv2.VideoCapture(str(preview)); assert cap.isOpened()
fps=cap.get(cv2.CAP_PROP_FPS);n=cap.get(cv2.CAP_PROP_FRAME_COUNT)
assert fps==15 and n>=278
times=[0,3,6.3,8,10.6,12,13.6,16,18.3]
canvas=Image.new('RGB',(540,1040),'#151515');draw=ImageDraw.Draw(canvas)
for i,t in enumerate(times):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read();assert ok,t
    im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((176,313))
    x=i%3*180;y=i//3*346;canvas.paste(im,(x,y+25));draw.text((x+3,y+3),f'{t:.1f}s',fill='white')
cap.release();canvas.save(P/'encoded_preview_review.jpg')
probe=json.loads(subprocess.check_output(['ffprobe','-v','quiet','-show_streams','-show_format','-of','json',str(preview)]))
assert any(s['codec_type']=='audio' for s in probe['streams'])
source=P/'song.mp3'
original=Path.home()/'Downloads/islamabad-rainy-nightthese-word-islamabadbeauty--DgAwVyORc6r.mp3'
assert hashlib.sha256(source.read_bytes()).digest()==hashlib.sha256(original.read_bytes()).digest()
(P/'preview_check.json').write_text(json.dumps(dict(status='PASS',fps=fps,frames=n,
    audio_stream_present=True,source_audio_hash_matches_original=True,
    encoded_sample_times=times,probe=probe),indent=2),encoding='utf-8')
print('Preview media checks PASS',flush=True)
