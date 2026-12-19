from pathlib import Path
import sys,cv2,numpy as np,ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
import looks
from footage.config import read_json,write_json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000);cv2.setNumThreads(2)
audit=read_json(P/'candidate_audit.json')['items'];rows=[]
for title,src in [('Small bonfire overlooking distant city lights',0),('Night rain seen beneath a balcony roof',1)]:
 item=next(x for x in audit if x['title']==title);cap=cv2.VideoCapture(item['path']);cap.set(cv2.CAP_PROP_POS_MSEC,src*1000);ok,fr=cap.read();cap.release();assert ok
 rgb=cv2.cvtColor(cv2.resize(fr,(1080,1920),interpolation=cv2.INTER_LANCZOS4),cv2.COLOR_BGR2RGB).astype(np.float32)/255
 for gamma in [1.,.8,.65]:
  x=looks.grade(rgb**gamma,'moody_cinema',np.random.default_rng(7));f=cv2.resize((np.clip(x,0,1)*255).astype(np.uint8),(216,384)).astype(float)
  l=f[:,:,0]*.2126+f[:,:,1]*.7152+f[:,:,2]*.0722;rg=f[:,:,0]-f[:,:,1];yb=.5*(f[:,:,0]+f[:,:,1])-f[:,:,2];col=(rg.std()**2+yb.std()**2)**.5+.3*(rg.mean()**2+yb.mean()**2)**.5
  row=dict(title=title,source_in=src,gamma=gamma,brightness=float(l.mean()),contrast=float(l.std()),colourfulness=float(col));rows.append(row);print(row,flush=True)
write_json(P/'opening_feasibility.json',dict(rows=rows,scope='First graded native source frame only; no lyrics/motion/final hook pass claimed. Existing per-shot controls and unchanged house grade.'))
