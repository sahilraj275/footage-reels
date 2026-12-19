from pathlib import Path
import sys,importlib.util,math
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,load_profile,file_hash
import layout_adapter
plan=read_json(P/'shot_plan.json');renderer=ROOT/'engine/render_wo_bhi_apne.py';contract=read_json(P/'footage/render.json')
try:layout_adapter.ORIGINAL_INSPECT(P,plan,renderer)
except ValueError as e:assert 'custom crop' in str(e)
else:raise AssertionError('Generic handoff must reject unreviewed custom square maps')
layout_adapter.inspect_renderer(P,plan,renderer)
checks=[]
for i,shot in enumerate(plan['shots']):
 folder=P/'footage/reviews'/shot['id'];ev=read_json(folder/'evidence.json');opts=layout_adapter.source_options(contract,i,ev['source_info']);assert opts['crop']==ev['crop']
 cw=(ev['crop'][2]-ev['crop'][0])*ev['source_info']['width'];ch=(ev['crop'][3]-ev['crop'][1])*ev['source_info']['height'];assert abs(cw-ch)<1
 candidate=read_json(folder/'candidate.json');review=read_json(folder/'review.json');assert layout_adapter.evaluate(candidate,shot,load_profile(),ev,review,plan['previous_reel'])['status']=='eligible_for_selection'
 bad=dict(review,checks=dict(review['checks'],no_embedded_text_logos=False));assert layout_adapter.evaluate(candidate,shot,load_profile(),ev,bad,plan['previous_reel'])['status']!='eligible_for_selection'
 if i==1:assert layout_adapter.ORIGINAL_EVALUATE(candidate,shot,load_profile(),ev,review,plan['previous_reel'])['status']=='rejected'
 checks.append(dict(shot=shot['id'],exact_square_crop_matches_renderer=True,other_quality_gates_enforced=True))
spec=importlib.util.spec_from_file_location('reference_renderer',renderer);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);els=m.sprites();paste=m.paste_rgba;captured={}
def capture(x,e,opacity=1.,word_mask=None):
 if word_mask is not None:captured[id(e)]=word_mask.copy()
m.paste_rgba=capture;words=0
for e in els:
 if e['kind']!='line':continue
 for lo,hi,on in e['spans']:
  before=(math.ceil(on*30-1e-8)-1)/30;after=(math.floor(on*30+1e-8)+1)/30
  for t,want in [(before,False),(after,True)]:
   captured.clear();m.text_at(None,t,els);mask=captured.get(id(e));mass=0 if mask is None else float(mask[:,lo:hi].sum());assert (mass>0)==want,(on,t,mass)
  words+=1
m.paste_rgba=paste
a=np.zeros((m.H,m.W,3),np.float32);m.text_at(a,0,els);assert (a>.8).sum()>500
for t in [3.5,5.6,9.5,11.5,14.1]:m.text_at(np.zeros_like(a),t,els)
b=np.zeros_like(a);m.text_at(b,0,els);assert np.array_equal(a,b)
for name,digest in read_json(P/'validation_baseline.json')['files'].items():assert file_hash(ROOT/name)==digest
write_json(P/'layout_validation.json',dict(status='PASSED',generic_custom_crop_rejected=True,reviewed_adapter_checks=checks,word_onsets_checked=words,no_future_words=True,title_visible_frame_zero=True,pass_reset_identical=True,baseline_hashes_verified=True,global_settings_unchanged=True))
print('PASS: strict square adapter, native720 scope, other visual gates,10word onsets, framezero title and deterministic pass reset.')
