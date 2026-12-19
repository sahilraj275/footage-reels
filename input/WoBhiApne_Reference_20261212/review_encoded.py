from pathlib import Path
import sys,math,subprocess
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from qa_rainquote import frame
from footage.config import read_json,write_json,file_hash
out=ROOT/'output'/P.name;video=out/(P.name+'_UPLOAD.mp4');qa=out/'qa_upload';cfg=read_json(P/'composition.json');font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
onsets=[w['on'] for g in cfg['groups'] for w in g['words']];records=[]
for j in range(0,len(onsets),3):
 sheet=Image.new('RGB',(1170,1466),(12,15,16));d=ImageDraw.Draw(sheet)
 for col,on in enumerate(onsets[j:j+3]):
  for row,n in enumerate([math.ceil(on*30-1e-8)-1,math.floor(on*30+1e-8)+1]):
   t=n/30;im=frame(video,t);name=f'word_{on:.2f}_{row}_{t:.3f}.jpg';im.save(qa/name,quality=95);sheet.paste(im.resize((390,693)),(col*390,row*733+30));d.text((col*390+5,row*733+5),f'{on:.2f} onset | {t:.3f}s',font=font,fill='white');records.append(dict(onset=on,before=row==0,time=t,file=name))
 sheet.save(qa/f'word_boundary_sheet_{j//3+1}.jpg',quality=95)
for t,name in [(7.8,'WoBhiApne_cover1_fire.jpg'),(12.5,'WoBhiApne_cover2_rain.jpg')]:subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(video),'-frames:v','1','-q:v','1',str(out/name)],check=True)
write_json(qa/'word_boundary_manifest.json',dict(video_sha256=file_hash(video),frames=records,manual_status='PENDING actual visual inspection'))
print('20 encoded word-boundary samples and2cover frames ready.')
