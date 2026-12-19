from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output'/P.name
files=sorted(OUT.glob('still_*.jpg'));font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
for start in range(0,len(files),6):
 canvas=Image.new('RGB',(1080,1340),'#101010');draw=ImageDraw.Draw(canvas)
 for i,p in enumerate(files[start:start+6]):
  im=Image.open(p);im.thumbnail((360,640));x=i%3*360;y=i//3*670
  canvas.paste(im,(x,y+30));draw.text((x+5,y+5),p.stem,font=font,fill='white')
 canvas.save(P/f'phone_sheet_{start//6+1}.jpg',quality=94)
print(f'{len(files)} composed phone frames ready')
