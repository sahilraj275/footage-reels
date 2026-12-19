"""Generate actual encoded before/after onset pairs for manual inspection."""
from pathlib import Path
import sys,math
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from qa_rainquote import frame
from footage.config import write_json,file_hash
video=ROOT/'output'/P.name/f'{P.name}_UPLOAD.mp4';out=video.parent/'qa_upload'
onsets=[.68,1.32,3.14,7.72,12.62,15.16,16.96]
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18);rows=[]
for j in range(0,len(onsets),3):
 sheet=Image.new('RGB',(1170,1466),(12,15,16));d=ImageDraw.Draw(sheet)
 for col,on in enumerate(onsets[j:j+3]):
  for row,n in enumerate([math.ceil(on*30-1e-8)-1,math.ceil(on*30-1e-8)]):
   t=n/30;im=frame(video,t);name=f'word_{on:.2f}_{row}_{t:.3f}.jpg';im.save(out/name,quality=95)
   sheet.paste(im.resize((390,693)),(col*390,row*733+30));d.text((col*390+6,row*733+5),f'{on:.2f} onset | {t:.3f}s',font=font,fill='white');rows.append(dict(onset=on,before=row==0,frame=n,time=t,file=name))
 sheet.save(out/f'word_boundary_sheet_{j//3+1}.jpg',quality=95)
write_json(out/'word_boundary_manifest.json',dict(video_sha256=file_hash(video),manual_status='PENDING actual image inspection',frames=rows))
print('14 encoded before/after word-boundary frames ready.')
