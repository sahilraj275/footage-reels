"""Selection review only: grids of actual source frames for candidate Pinterest clips."""
import json,sys,cv2
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
cat=json.load(open(ROOT/'library/pinterest/catalog.json',encoding='utf-8'))['entries']
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',15)
NAMED=['Pink clouds and small birds in an open blue sky','Crescent and birds in pink clouds','Peach cloud above a city framed by bare branches',
'Hanging branches through an open window at blue hour','Crescent through a window and branches','Pink flowering tree above parked cars at night',
'Moon above a flower-trimmed illuminated building corner','Twin warm lamps against a deep blue night sky','String lights above a courtyard at dusk',
'Quiet sunset sky beside a tree silhouette','Orange sunset behind tree silhouettes and layered clouds','Bird above tree silhouettes in a pale evening sky',
'Low sunset through a vehicle window beneath textured clouds','Magenta flowers framing bright sky','Pale flowers beneath a dark balcony roof',
'Small crescent through leaf silhouettes in purple dusk','Warmly lit entrance and trees beneath an evening sky','Fireworks above a roof at blue hour',
'Moon above trees and a tiled roof','Moon above a dark roof framed by hanging branches','Curved landscaped road beneath dramatic dusk clouds',
'Red dusk clouds above a road lined with street lamps','Crescent above clouds and a fading sunset','Warm lamp behind pink flowers above an archway']
def grid(entries,name,cols=8,cw=150,ch=267):
    rows=(len(entries)+cols-1)//cols; im=Image.new('RGB',(cols*(cw+4),rows*(ch+4)),'#111');d=ImageDraw.Draw(im)
    for i,(label,e) in enumerate(entries):
        cap=cv2.VideoCapture(str(ROOT/'library/pinterest'/e['file']));cap.set(cv2.CAP_PROP_POS_MSEC,e['duration']*400)
        ok,fr=cap.read();cap.release()
        x,y=(i%cols)*(cw+4),(i//cols)*(ch+4)
        if ok: im.paste(Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)).resize((cw,ch)),(x,y))
        d.rectangle((x,y,x+cw,y+20),fill='#000');d.text((x+3,y+2),label,font=font,fill='#ffdf16')
    im.save(P/'review'/name,quality=85)
aft=sorted([e for e in cat.values() if e['title'].startswith('Pinterest afternoon')],key=lambda e:e['title'])
grid([(f"A{i+1} {e['title'][-8:]}",e) for i,e in enumerate(aft)],'afternoon_grid.jpg')
named=[next(e for e in cat.values() if e['title']==t) for t in NAMED]
grid([(f"N{i+1} u{len(e.get('usage_history') or [])}",e) for i,e in enumerate(named)],'named_grid.jpg')
print('ok')
