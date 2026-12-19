from pathlib import Path
import sys, csv, subprocess, io
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json, file_hash
from footage.visual import probe
P=Path(__file__).resolve().parent
ids=['40316687','35010963','33741230','12518558']
rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
sheet=Image.new('RGB',(4*300,3*580),(18,20,24));d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
sources=[]
for col,id in enumerate(ids):
 r=next(r for r in rows if id in r['file']);path=ROOT/'library'/r['file'];info=probe(path)
 for row,t in enumerate([.3,2.,4.5]):
  data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(path),'-frames:v','1','-vf','scale=288:512','-f','image2pipe','-c:v','png','-'])
  im=Image.open(io.BytesIO(data));sheet.paste(im,(col*300+6,row*580+50))
  d.text((col*300+8,row*580+5),f'{id} | {t}s',font=font,fill='white')
  d.text((col*300+8,row*580+27),f'{info["width"]}x{info["height"]}',font=font,fill='white')
 sources.append(dict(id=id,path=str(path),sha256=file_hash(path),info=info,catalog=r))
sheet.save(P/'candidate_comparison.jpg',quality=92)
write_json(P/'candidate_sources.json',sources)
print('Actual-source comparison saved')
