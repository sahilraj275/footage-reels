"""Compare stills only; leave frozen renderer, source bindings and video intact."""
import importlib.util,json,sys
from pathlib import Path
import numpy as np,cv2
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[3];P=ROOT/'input/TumSeHi_Dgpj';out=P/'review/brighter_openings';out.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'engine'));spec=importlib.util.spec_from_file_location('current_compositor',ROOT/'engine/render_tum_se_hi.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.OUT=str(out);cv2.setNumThreads(2)
els=m.sprites();results=[];images=[]
for inpoint in [.2,1.4,3.,5.,6.,6.8,7.,7.2]:
    m.SHOTS[0]=(0,'shot_01.mp4',inpoint,1.,.5,1.)
    src=m.read_frame(0,0);x=m.looks.grade(src.astype(np.float32)/255,'moody_cinema',np.random.default_rng(7))
    for e in els:e.pop('rgb',None);e.pop('a',None)
    m.text_at(x,0,els);rgb=(np.clip(x,0,1)*255+.5).astype(np.uint8)
    m.watermark.apply(rgb,0,m.watermark.plan(m.GROUPS,m.SHOTS,m.T,m.W,m.H))
    small=cv2.resize(rgb,(216,384)).astype(float);l=.2126*small[:,:,0]+.7152*small[:,:,1]+.0722*small[:,:,2]
    r,g,b=small[:,:,0],small[:,:,1],small[:,:,2];rg=r-g;yb=.5*(r+g)-b;c=float(np.sqrt(rg.std()**2+yb.std()**2)+.3*np.sqrt(rg.mean()**2+yb.mean()**2))
    row=dict(source_in=inpoint,brightness=float(l.mean()),contrast=float(l.std()),colourfulness=c);results.append(row)
    im=Image.fromarray(rgb);im.save(out/f'street_{inpoint:.2f}.jpg',quality=94);images.append(im);print(row,flush=True)
sheet=Image.new('RGB',(1080,1000),'#111');d=ImageDraw.Draw(sheet)
for i,(row,im) in enumerate(zip(results,images)):
    x=i%4*270;y=i//4*500;sheet.paste(im.resize((260,462)),(x,y+30));d.text((x+4,y+4),f"in {row['source_in']:.2f} contrast {row['contrast']:.1f}",fill='white')
sheet.save(out/'comparison.jpg',quality=94);(out/'metrics.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
