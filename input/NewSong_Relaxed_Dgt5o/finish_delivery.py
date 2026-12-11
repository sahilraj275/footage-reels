"""Run only after actual encoded visual QA; gates enforce verified delivery before cleanup."""
from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
def run(args):subprocess.run(args,cwd=ROOT,check=True)
report=json.loads((ROOT/'output'/P.name/'qa_upload/report.json').read_text())
assert report['manual_status']=='PASSED' and report['technical_status']=='PASSED' and report['hook_exit_code']==0
run([sys.executable,str(ROOT/'engine/footage_fetch.py'),'resume',P.name])
run([sys.executable,str(ROOT/'engine/deliver_kya_yeh_mumkin.py'),'prepare'])
run([sys.executable,str(ROOT/'engine/deliver_kya_yeh_mumkin.py'),'sync'])
if not (P/'library_preservation.json').exists():
    run([sys.executable,str(ROOT/'engine/build_library.py')])
run([sys.executable,str(P/'verify_library.py')])
run([sys.executable,str(ROOT/'engine/footage_fetch.py'),'record-use',P.name,'--publication-id','delivery:Desktop+Drive-folder:KyaYehMumkinHai_SunsetHope:2026-12-10'])
run([sys.executable,str(P/'audit_cleanup.py')])
run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(P/'recycle_verified.ps1')])
print('DELIVERY_LIBRARY_AND_SCOPED_RECYCLE_COMPLETE',flush=True)
