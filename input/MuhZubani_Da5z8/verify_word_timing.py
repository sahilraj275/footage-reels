"""Verify no future handwritten word pixels, exact onset gates and pass reset."""
from pathlib import Path
import sys,importlib.util,math
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json,file_hash
spec=importlib.util.spec_from_file_location('kitni_word_test',ROOT/'engine/render_muh_zubani.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
els=m.sprites();original_paste=m.paste;captured={}
def capture(x,e,*a,**kw):
 if e.get('reveal_spans'):captured[id(e)]=e['alpha'].copy()
 # Do not run full-resolution compositing for timing-only assertions.
m.paste=capture
checks=[]
for start,end,group in m.GROUPS:
 for e in group:
  if not e.get('reveal_spans'):continue
  for lo,hi,on in e['reveal_spans']:
   before=(math.ceil(on*30-1e-8)-1)/30;after=math.ceil(on*30-1e-8)/30
   for t,visible in [(before,False),(after,True)]:
    captured.clear();m.text_at(None,t,els);a=captured.get(id(e));mass=0 if a is None else float(a[:,lo:hi].sum())
    assert (mass>0)==visible,(e['text'],on,t,mass,visible)
   checks.append(dict(phrase=e['text'],word_onset=on,first_visible_frame=math.ceil(on*30-1e-8),future_word_zero_before_onset=True))
m.paste=original_paste
a=np.full((m.H,m.W,3),.4,np.float32);m.text_at(a,0,els)
for t in [1.,3.5,6.3,9.5,10.6,12.6,13.5,15.5,18.4,21.8,24.5,(m.N-1)/30]:
 x=np.full_like(a,.4);m.text_at(x,t,els)
b=np.full_like(a,.4);m.text_at(b,0,els);assert np.array_equal(a,b)
write_json(P/'word_timing_validation.json',dict(status='PASSED',renderer_sha256=file_hash(ROOT/'engine/render_muh_zubani.py'),handwritten_words_checked=len(checks),checks=checks,frame_zero_identical_after_loop_and_restart=True,scope='Masks/onsets/pass reset; actual audible alignment follows dualASR plus vocal-band analysis and requires encoded visual review.'))
print(f'PASSED: {len(checks)} handwritten words reveal only on/after onset; frame0 resets identically.',flush=True)
