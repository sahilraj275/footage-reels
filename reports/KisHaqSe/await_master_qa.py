from pathlib import Path
import subprocess,sys,json
pid=int(sys.argv[1])
subprocess.run(['powershell','-NoProfile','-Command',f'Wait-Process -Id {pid} -ErrorAction SilentlyContinue'],timeout=3600)
log=Path('input/KisHaqSe/footage/reports/render.log').read_text(encoding='utf-8')
assert 'frames 1472' in log, 'Render completion marker missing; inspect renderer before QA'
subprocess.run([sys.executable,'engine/footage_fetch.py','resume','KisHaqSe'],check=True)
subprocess.run([sys.executable,'engine/qa_kishaqse.py'],check=True)
print('MASTER_QA_EVIDENCE_READY',flush=True)
