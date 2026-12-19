"""Extract actual encoded frames immediately before/after representative word reveals."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from qa_rainquote import frame
from footage.config import read_json,write_json,file_hash
out=ROOT/'output'/P.name;qa=out/'qa_upload';r=read_json(qa/'report.json');video=Path(r['video']);assert file_hash(video)==r['sha256']
pairs=[('hai',1.40,43/30),('mujh',49/30,50/30),('se',55/30,56/30),('kar',3.50,107/30),('duniya',12.60,380/30),('hai',562/30,564/30)]
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17);files=[]
for page in range(2):
 s=Image.new('RGB',(1170,1466),(12,15,16));d=ImageDraw.Draw(s)
 for j,(word,before,after) in enumerate(pairs[page*3:page*3+3]):
  for row,t in enumerate([before,after]):
   im=frame(video,t);name=f'word_boundary_{page*3+j}_{row}.jpg';im.save(qa/name,quality=95);files.append(dict(word=word,time=t,phase='before' if row==0 else 'after',file=name));x=j*390;y=row*733;s.paste(im.resize((390,693),Image.Resampling.LANCZOS),(x,y+30));d.text((x+5,y+5),f'{word} {"before" if row==0 else "after"} {t:.3f}s',font=font,fill=(235,225,203))
 s.save(qa/f'encoded_word_boundaries_{page+1}.jpg',quality=95)
write_json(qa/'word_boundary_samples.json',dict(video_sha256=r['sha256'],status='PENDING actual visual inspection',files=files))
print('Twelve encoded before/after word-boundary frames ready for actual visual review.',flush=True)
