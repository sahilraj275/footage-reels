from pathlib import Path
import sys,ctypes,subprocess
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.shared_project import validate_repository
from footage.render_handoff import heavy_render_running
from footage.ranking import sequence_check
import layout_adapter
if __name__=='__main__':
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 assert not validate_repository()['errors'] and not heavy_render_running()
 layout_adapter.install();plan=read_json(P/'shot_plan.json');state=read_json(P/'footage/progress.json');contract=read_json(P/'footage/render.json')
 for name,digest in read_json(P/'validation_baseline.json')['files'].items():assert file_hash(ROOT/name)==digest
 result=sequence_check(plan,[state['shots'][s['id']]['selected'] for s in plan['shots']],load_profile(),read_json(P/'footage/sequence_review.json'));assert not result['errors'],result
 assert read_json(P/'layout_validation.json')['status']=='PASSED'
 layout_adapter.inspect_renderer(P,plan,contract['renderer'])
 for i,shot in enumerate(plan['shots']):
  evidence=state['shots'][shot['id']]['selected']['evidence'];assert layout_adapter.source_options(contract,i,evidence['source_info'])['crop']==evidence['crop']
 layout_adapter.render_inputs(P,plan,state,contract)
 if Path(contract['output']).exists():raise RuntimeError('Existing sole upload retained; inspect QA rather than duplicate rendering')
 state['render'].update(status='RUNNING',output=contract['output']);write_json(P/'footage/progress.json',state)
 subprocess.run([sys.executable,contract['renderer'],'--out',contract['output']],cwd=ROOT,check=True)
 state['render']['status']='FINISHED_QA_REQUIRED';write_json(P/'footage/progress.json',state)
 subprocess.run([sys.executable,str(ROOT/'engine/qa_wo_bhi_apne.py')],cwd=ROOT,check=True)
