"""Concrete alternative stills + first-second metrics, no video export/state mutation."""
import importlib.util,json,sys
from pathlib import Path
import numpy as np,cv2
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[3];P=ROOT/'input/TumSeHi_Dgpj';out=P/'review/bright_first_option';out.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'engine'));spec=importlib.util.spec_from_file_location('preview_compositor',ROOT/'engine/render_tum_se_hi.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.OUT=str(out);cv2.setNumThreads(2)
m.SHOTS[0]=(0,'shot_02.mp4',.2,1.,.5,1.)
for e in m.GROUPS[0][2]:e.update(cx=.42,cy=.655+(.025 if e['kind']=='en' else 0))
els=m.sprites();placement=m.watermark.plan(m.GROUPS,m.SHOTS,m.T,m.W,m.H);rng=np.random.default_rng(7);frames=[];images=[]
for j in range(31):
    src=m.read_frame(0,j);z=1+m.PUSH*m.ease(j/117);M=cv2.getRotationMatrix2D((m.W/2,m.H/2),0,z);src=cv2.warpAffine(src,M,(m.W,m.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    x=m.looks.grade(src.astype(np.float32)/255,'moody_cinema',rng);m.text_at(x,j/30,els);rgb=(np.clip(x,0,1)*255+.5).astype(np.uint8);m.watermark.apply(rgb,j/30,placement);frames.append(cv2.resize(rgb,(216,384)).astype(float))
    if j in [0,15,30]:
        im=Image.fromarray(rgb);im.save(out/f'preview_{j/30:.2f}.jpg',quality=94);images.append(im)
    if j%10==0:print('preview frame',j,flush=True)
fr=np.stack(frames);l=.2126*fr[:,:,:,0]+.7152*fr[:,:,:,1]+.0722*fr[:,:,:,2];r,g,b=fr[0,:,:,0],fr[0,:,:,1],fr[0,:,:,2];rg=r-g;yb=.5*(r+g)-b
result=dict(proposed_change='Swap existing approved Kolkata light street to opening and existing tree-lined street to second shot; source bytes/fonts/grade/remaining sea shots unchanged. New sequence review and upload render required.',brightness=float(l[0].mean()),contrast=float(l[0].std()),colourfulness=float(np.sqrt(rg.std()**2+yb.std()**2)+.3*np.sqrt(rg.mean()**2+yb.mean()**2)),motion_first_second_percent=float((abs(np.diff(l,axis=0))>6).mean()*100),status='PREVIEW_ONLY_NOT_APPROVED_OR_RENDERED')
sheet=Image.new('RGB',(810,510),'#111');d=ImageDraw.Draw(sheet)
for i,im in enumerate(images):sheet.paste(im.resize((260,462)),(i*270,28));d.text((i*270+5,5),f'{i*.5:.1f}s bright-first option',fill='white')
sheet.save(out/'comparison.jpg',quality=94);(out/'metrics.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2),flush=True)
