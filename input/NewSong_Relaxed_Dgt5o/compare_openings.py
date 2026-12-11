import sys,json
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;sys.path.insert(0,str(ROOT/'engine'))
import render_kya_yeh_mumkin as r
import looks,watermark
cv2.setNumThreads(2);els=r.sprites();place=watermark.plan(r.GROUPS,r.SHOTS,r.T,r.W,r.H)
options=[('birds',0,t) for t in [.2,1.4,3,4.6,7,10,12,14]]+[('railing',1,.2),('waves',2,.2),('sea',3,.2)]
orig=r.SHOTS.copy();rows=[];sheet=Image.new('RGB',(6*216,2*410),'#111111');draw=ImageDraw.Draw(sheet)
for k,(name,i,t) in enumerate(options):
    shot=list(orig[i]);shot[0]=0;shot[2]=t;r.SHOTS[0]=tuple(shot)
    x=r.read_frame(0).astype(np.float32)/255;x=looks.grade(x**shot[5],'moody_cinema',np.random.default_rng(7));r.text_at(x,0,els)
    out=(np.clip(x,0,1)*255+.5).astype(np.uint8);watermark.apply(out,0,place);im=Image.fromarray(out);im.save(P/'review'/f'opening_{name}_{t}.jpg')
    f=cv2.resize(out,(216,384)).astype(float);L=.2126*f[:,:,0]+.7152*f[:,:,1]+.0722*f[:,:,2];rg=f[:,:,0]-f[:,:,1];yb=.5*(f[:,:,0]+f[:,:,1])-f[:,:,2];c=float(np.sqrt(rg.std()**2+yb.std()**2)+.3*np.sqrt(rg.mean()**2+yb.mean()**2))
    rows.append(dict(source=name,in_point=t,brightness=float(L.mean()),contrast=float(L.std()),colourfulness=c,duration_available=[21.933333,30.763333,12.266667,11.526667][i]-t))
    a=k%6*216;b=k//6*410;sheet.paste(im.resize((216,384)),(a,b));draw.text((a+2,b+386),f'{name} {t}s C{L.std():.1f}',fill='white')
sheet.save(P/'review/opening_comparison.jpg');(P/'review/opening_comparison.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');print(json.dumps(rows),flush=True)
