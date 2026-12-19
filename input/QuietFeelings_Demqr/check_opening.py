"""Measure the actual composed firstsecond before committing the fulltwo-pass build."""
from pathlib import Path
import sys,importlib.util,ctypes,math
import numpy as np,cv2
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json,file_hash
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
spec=importlib.util.spec_from_file_location('opening',ROOT/'engine/render_quiet_feelings.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
cv2.setNumThreads(2);S=m.sprites();rng=np.random.default_rng(7);wm=m.watermark.plan(m.GROUPS,m.SHOTS,m.T,m.W,m.H)
dec=m.decode_shot(0);nfr=math.ceil(m.SHOTS[1][0]*30);frames=[]
try:
 for j in range(31):
  src=m.frame_bytes(dec.stdout);assert src is not None
  z=1+m.PUSH*m.ease(j/max(1,nfr-1));M=cv2.getRotationMatrix2D((m.W/2,m.H/2),0,z)
  img=cv2.warpAffine(src,M,(m.W,m.H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
  x=img.astype(np.float32)/255;x=x**m.SHOTS[0][5];x=m.looks.grade(x,'moody_cinema',rng)
  m.text_at(x,j/30,S);out=(np.clip(x,0,1)*255+.5).astype(np.uint8);m.watermark.apply(out,j/30,wm)
  frames.append(cv2.resize(out,(216,384),interpolation=cv2.INTER_AREA).astype(float))
finally:
 dec.terminate();dec.communicate()
f=np.stack(frames);l=f[:,:,:,0]*.2126+f[:,:,:,1]*.7152+f[:,:,:,2]*.0722
rg=f[0,:,:,0]-f[0,:,:,1];yb=.5*(f[0,:,:,0]+f[0,:,:,1])-f[0,:,:,2]
colour=(rg.std()**2+yb.std()**2)**.5+.3*(rg.mean()**2+yb.mean()**2)**.5
motion=float((np.abs(np.diff(l,axis=0))>6).mean()*100)
values=dict(brightness=float(l[0].mean()),contrast=float(l[0].std()),colourfulness=float(colour),first_second_motion_percent=motion)
checks=dict(brightness=values['brightness']>=18,contrast=values['contrast']>=30,colourfulness=bool(colour>=25),motion=motion>=3)
write_json(P/'opening_preflight.json',dict(renderer_sha256=file_hash(ROOT/'engine/render_quiet_feelings.py'),values=values,checks=checks,status='PASS' if all(checks.values()) else 'FAIL',limitation='Actualcomposedunencodedframes, finalencodedhookstillrequired; no thresholds changed.'))
print(values,checks,flush=True)
