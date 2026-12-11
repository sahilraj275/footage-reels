import sys,json
from pathlib import Path
import numpy as np,cv2
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
import render_kya_yeh_mumkin as r
import looks,watermark
cv2.setNumThreads(2)
els=r.sprites();placement=watermark.plan(r.GROUPS,r.SHOTS,r.T,r.W,r.H);rng=np.random.default_rng(7)
dec=r.decode_shot(0);fr=[]
for j in range(31):
    src=r.frame_bytes(dec.stdout);nfr=225
    M=cv2.getRotationMatrix2D((r.W/2,r.H/2),0,1+r.PUSH*r.ease(j/(nfr-1)))
    x=cv2.warpAffine(src,M,(r.W,r.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
    x=looks.grade(x**r.SHOTS[0][5],'moody_cinema',rng);r.text_at(x,j/r.FPS,els)
    out=(np.clip(x,0,1)*255+.5).astype(np.uint8);watermark.apply(out,j/r.FPS,placement)
    fr.append(cv2.resize(out,(216,384)).astype(float))
dec.terminate();dec.stdout.close();dec.wait()
f=fr[0];L=np.array([.2126*x[:,:,0]+.7152*x[:,:,1]+.0722*x[:,:,2] for x in fr]);rg=f[:,:,0]-f[:,:,1];yb=.5*(f[:,:,0]+f[:,:,1])-f[:,:,2]
colour=float(np.sqrt(rg.std()**2+yb.std()**2)+.3*np.sqrt(rg.mean()**2+yb.mean()**2));motion=float((abs(np.diff(L,axis=0))>6).mean()*100)
result=dict(method='31 actual full-resolution composed first-second frames, reduced to hook analysis size; no video export',brightness=float(L[0].mean()),contrast=float(L[0].std()),colourfulness=colour,motion_first_second=motion)
result['preflight_pass']=result['brightness']>=18 and result['contrast']>=30 and colour>=25 and motion>=3
out=Path(__file__).parent/'review/opening_preflight.json';out.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
