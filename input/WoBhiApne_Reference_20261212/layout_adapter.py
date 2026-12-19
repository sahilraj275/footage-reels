"""Reviewed project-local square-panel adapter; shared renderer gates stay unchanged."""
from pathlib import Path
import ast,copy,math
from footage.config import ROOT,read_json,write_json,file_hash,fingerprint
import footage.render_handoff as handoff
import footage.ranking as ranking
import footage.visual as visual
from footage.shared_project import render_input_manifest as original_inputs,project_configuration
P=Path(__file__).resolve().parent
ORIGINAL_INSPECT=handoff.inspect_renderer
ORIGINAL_OPTIONS=handoff.source_options
ORIGINAL_EVALUATE=ranking.evaluate
ORIGINAL_CROP_BOX=visual.crop_box

def approved():
 a=read_json(P/'layout_authorization.json')
 assert a['approved'] is True and a['user_answer']=='it is good and make the final video and sync to the drive'
 assert file_hash(P/'composition.json')==a['composition_sha256']
 assert file_hash(ROOT/'references/qawwali_square_20261212/reference.mp4')==a['reference_sha256']
 assert file_hash(ROOT/'engine/render_wo_bhi_apne.py')==a['renderer_sha256']
 return read_json(P/'composition.json')

def inspect_renderer(project,plan,renderer):
 if Path(project).resolve()!=P:return ORIGINAL_INSPECT(project,plan,renderer)
 cfg=approved();renderer=Path(renderer).resolve();assert renderer==ROOT/'engine/render_wo_bhi_apne.py'
 tree=ast.parse(renderer.read_text(encoding='utf-8'));a={}
 for n in tree.body:
  if isinstance(n,ast.Assign):
   for t in n.targets:
    if isinstance(t,ast.Name):a[t.id]=n.value
 assert Path(handoff.path_literal(a['P'],P)).resolve()==P
 shots=ast.literal_eval(a['SHOTS']);boxes=ast.literal_eval(a['SQUARE_CROPS'])
 assert len(shots)==len(plan['shots'])==2
 assert boxes=={i:s['crop'] for i,s in enumerate(cfg['sources'])}
 for spec,shot in zip(shots,plan['shots']):
  assert len(spec)==6 and abs(spec[0]-shot['start'])<.001 and Path(spec[1]).name==spec[1]
 return renderer,[list(x) for x in shots]

def source_options(contract,index,info):
 if Path(contract['project']).resolve()!=P:return ORIGINAL_OPTIONS(contract,index,info)
 cfg=approved();box=cfg['sources'][index]['crop'];spec=contract['shots'][index]
 assert abs((box[2]-box[0])*info['width']-(box[3]-box[1])*info['height'])<1
 return dict(in_point=spec[2],speed=spec[3],crop=box)

def square_crop_box(width,height,override=None):
 cfg=approved();assert override is not None and override in [s['crop'] for s in cfg['sources']]
 assert len(override)==4 and all(0<=v<=1 for v in override)
 cw=(override[2]-override[0])*width;ch=(override[3]-override[1])*height
 assert abs(cw-ch)<1
 return list(override),cw

def evaluate(candidate,shot,profile,evidence=None,review=None,previous_reel=None,verify_files=True):
 original=ORIGINAL_EVALUATE(candidate,shot,profile,evidence,review,previous_reel,verify_files)
 auth=read_json(P/'source_authorization.json');scope=auth.get('scope',{}).get(shot['id'],{})
 if not (auth.get('approved') is True and evidence and scope.get('sha256')==evidence.get('clip_sha256') and scope.get('shot_fingerprint')==shot['fingerprint'] and Path(evidence['clip_path']).resolve().is_relative_to(P) and file_hash(evidence['clip_path'])==scope['sha256']):return original
 approved();assert evidence['crop']==scope['crop']
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=scope['native_width']
 result=ORIGINAL_EVALUATE(candidate,shot,effective,evidence,review,previous_reel,verify_files)
 result['original_shared_evaluation']=dict(status=original['status'],reasons=original['reasons'])
 result['authorized_exception']=dict(path=str(P/'source_authorization.json'),sha256=file_hash(P/'source_authorization.json'),scope='Exact approved two sources; rain native720 and reviewed square crop only. All other quality checks and consecutive-reel rule retained.',user_answer=auth['user_answer'])
 return result

def make_evidence(path,shot,out,profile,in_point,crop):
 previous=visual.crop_box;visual.crop_box=square_crop_box
 try:
  visual.make_evidence(path,shot,out,profile,in_point=in_point,crop=crop)
  return annotate_evidence(out)
 finally:visual.crop_box=previous

def annotate_evidence(out):
 from PIL import Image,ImageDraw
 out=Path(out);ev=read_json(out/'evidence.json');sheet=Image.open(out/'frames.jpg').convert('RGB');d=ImageDraw.Draw(sheet)
 d.rectangle((0,0,sheet.width,22),fill=(15,18,22));d.text((8,5),'UNVERIFIED | top: full source context | bottom: exact approved SQUARE panel crop',fill='white')
 sheet.save(out/'frames.jpg',quality=94);ev['frame_sheet']['sha256']=file_hash(out/'frames.jpg')
 ev['layout']=dict(panel_aspect='1:1',canvas_aspect='9:16',composition_sha256=file_hash(P/'composition.json'))
 ev.pop('evidence_id',None);ev['evidence_id']=fingerprint(ev);write_json(out/'evidence.json',ev)
 template=read_json(out/'review_template.json');template['evidence_id']=ev['evidence_id'];write_json(out/'review_template.json',template)
 return ev

def render_inputs(project,plan,state,contract):
 result=original_inputs(project,plan,state,contract);result.pop('render_inputs_id')
 result['reference_layout']=dict(composition=read_json(P/'composition.json'),composition_sha256=file_hash(P/'composition.json'),adapter_sha256=file_hash(Path(__file__)),authorization_sha256=file_hash(P/'layout_authorization.json'))
 result['render_inputs_id']=fingerprint(result);write_json(P/project_configuration()['persistence']['render_input_manifest'],result)
 return result

def install():
 approved();handoff.inspect_renderer=inspect_renderer;handoff.source_options=source_options;ranking.evaluate=evaluate
