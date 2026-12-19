"""Archive the selected reference and measure its visible format without changing defaults."""
from pathlib import Path
import sys,shutil,subprocess,io,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
P=ROOT/'references/qawwali_square_20261212';P.mkdir(parents=True,exist_ok=True)
I=ROOT/'input/WoBhiApne_Reference_20261212';I.mkdir(parents=True,exist_ok=True)
source=max((f for f in (Path.home()/'Downloads').iterdir() if f.suffix.lower() in ['.mp4','.mov','.mkv','.webm']),key=lambda f:f.stat().st_mtime)
assert source.name.startswith('SnapReels.Net_AQN_1FTaUy1gH_')
target=P/'reference.mp4';shutil.copy2(source,target);assert file_hash(source)==file_hash(target)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(target)]))
write_json(P/'probe.json',info)
times=[0,.3,.7,1.4,2.4,2.75,2.9,3.1,3.6,4.4,5.7,7.9,8.1,8.3,9.8,11.,12.5,14.1]
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
for k in range(0,len(times),6):
 sheet=Image.new('RGB',(3*300,2*570),(15,18,22));d=ImageDraw.Draw(sheet)
 for j,t in enumerate(times[k:k+6]):
  data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(target),'-frames:v','1','-vf','scale=288:512','-f','image2pipe','-c:v','png','-'])
  im=Image.open(io.BytesIO(data));x=j%3*300;y=j//3*570;sheet.paste(im,(x+6,y+40));d.text((x+8,y+8),f'{t:.2f}s',font=font,fill='white')
 sheet.save(P/f'overview_{k//6+1:02}.jpg',quality=94)
# Read every frame at a small analysis size; report abrupt changes, not an authenticity score.
data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-i',str(target),'-vf','scale=180:320','-f','rawvideo','-pix_fmt','rgb24','-'])
frames=np.frombuffer(data,np.uint8).reshape(-1,320,180,3).astype(np.float32)
delta=np.abs(np.diff(frames,axis=0)).mean((1,2,3));rank=np.argsort(delta)[::-1][:18]
changes=sorted([dict(frame=int(i+1),time=round((int(i)+1)/30,6),mean_rgb_change=float(delta[i])) for i in rank],key=lambda x:x['frame'])
write_json(P/'frame_change_candidates.json',dict(decoded_frames=len(frames),frame_rate=30,top_changes=changes))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(target),'-map','0:a:0','-vn','-c:a','copy',str(I/'song.m4a')],check=True)
audio=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(I/'song.m4a')]))
write_json(I/'audio_intake_receipt.json',dict(user_answer='Use the reference’s audio',source=str(target),source_sha256=file_hash(target),staged=str(I/'song.m4a'),sha256=file_hash(I/'song.m4a'),method='AAC stream copy, no re-encode, trim or fade',probe=audio))
write_json(P/'source_receipt.json',dict(original=str(source),archived=str(target),sha256=file_hash(target),bytes=target.stat().st_size,scope='User-selected reference for one new reel; analysis only, never production footage. Audio extraction explicitly authorized. No global style/configuration change. Original Download retained.'))
print('Reference archived/hash verified; full AAC copied unchanged; actual overview and frame-change evidence saved.')
print(json.dumps(changes))
