"""Exact-byte delivery after actual encoded QA; recycle only completed/aborted pass statistics."""
from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;OUT=ROOT/'output'/P.name/'typography_red_small_urdu_final'
def run(args):subprocess.run(args,cwd=ROOT,check=True)
r=json.loads((OUT/'qa_upload/report.json').read_text())
assert r['manual_status']==r['technical_status']=='PASSED' and r['hook_exit_code']==0 and all(r['checks'].values())
run([sys.executable,str(ROOT/'engine/footage_fetch.py'),'resume',P.name])
if not (OUT/'package_prepared.json').exists():
    run([sys.executable,str(ROOT/'engine/deliver_kya_yeh_mumkin_red_small_urdu_final.py'),'prepare'])
run([sys.executable,str(ROOT/'engine/deliver_kya_yeh_mumkin_red_small_urdu_final.py'),'sync'])
run([sys.executable,str(ROOT/'engine/footage_fetch.py'),'record-use',P.name,'--publication-id','delivery:Desktop+Drive-folder:KyaYehMumkinHai_SunsetHope_SmallUrdu:2026-12-10'])
run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(P/'recycle_small_urdu_pass_stats.ps1')])
print('SMALL_URDU_DELIVERY_AND_PASS_CLEANUP_COMPLETE',flush=True)
