from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json
out=ROOT/'output'/P.name;files=sorted(out.glob('still_*.jpg'))
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
for j in range(0,len(files),6):
 sheet=Image.new('RGB',(1170,1466),(12,15,16));d=ImageDraw.Draw(sheet)
 for i,f in enumerate(files[j:j+6]):
  x=i%3*390;y=i//3*733;sheet.paste(Image.open(f).resize((390,693),Image.Resampling.LANCZOS),(x,y+30));d.text((x+8,y+5),f.stem,font=font,fill='white')
 sheet.save(out/f'phone_sheet_{j//6+1:02}.jpg',quality=94)
im=np.asarray(Image.open(out/'still_00.00.jpg').resize((216,384))).astype(float)
l=im@np.array([.2126,.7152,.0722]);r,g,b=im.transpose(2,0,1);rg=r-g;yb=.5*(r+g)-b
metrics=dict(brightness=float(l.mean()),contrast=float(l.std()),colourfulness=float(np.hypot(rg.std(),yb.std())+.3*np.hypot(rg.mean(),yb.mean())))
write_json(P/'composed_first_frame_metrics.json',metrics);print(len(files),'phone stills;',metrics)
