"""Guarded background soleUPLOAD build followed by encodedtechnical QA."""
from pathlib import Path
import sys,ctypes,subprocess
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.render_handoff import heavy_render_running
from footage.ranking import sequence_check
from footage.shared_project import validate_repository,render_input_manifest
import authorized_review
if __name__=='__main__':
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 assert not (P/'revisions/four_shot_selection/migration_required.json').exists(),'Four-shot selection requires plan/evidence/binding migration before final'
 assert not heavy_render_running(),'Another render active'
 assert not validate_repository()['errors']
 authorized_review.install();plan=read_json(P/'shot_plan.json');state=read_json(P/'footage/progress.json');binding=read_json(P/'footage/render.json');base=read_json(P/'validation_baseline.json')
 assert read_json(P/'source_authorization.json')['approved'] is True
 assert read_json(P/'opening_preflight.json')['status']=='PASS'
 assert read_json(P/'word_timing_validation.json')['status']=='PASSED'
 assert len(plan['shots'])==4 and len(state['shots'])==4
 assert all(s['status']=='APPROVED' for s in state['shots'].values())
 result=sequence_check(plan,[state['shots'][s['id']]['selected'] for s in plan['shots']],load_profile(),read_json(P/'footage/sequence_review.json'));assert not result['errors'],result
 for key,path in [('renderer_sha256',ROOT/'engine/render_muh_zubani.py'),('typography_sha256',P/'typography_override.json'),('composition_sha256',P/'composition.json'),('source_authorization_sha256',P/'source_authorization.json')]:assert base[key]==file_hash(path)
 assert binding['renderer_sha256']==base['renderer_sha256']
 render_input_manifest(P,plan,state,binding)
 if not Path(binding['output']).exists():
  state['render'].update(status='RUNNING',output=binding['output']);write_json(P/'footage/progress.json',state)
  subprocess.run([sys.executable,binding['renderer'],'--out',binding['output']],cwd=ROOT,check=True)
 state['render']['status']='FINISHED_QA_REQUIRED';write_json(P/'footage/progress.json',state)
 subprocess.run([sys.executable,str(ROOT/'engine/qa_muh_zubani.py')],cwd=ROOT,check=True)
