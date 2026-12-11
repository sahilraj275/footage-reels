import ctypes,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'));pid=state['render']['pid']
kernel=ctypes.windll.kernel32;handle=kernel.OpenProcess(0x00100000,False,pid)
if handle:
    while kernel.WaitForSingleObject(handle,5000)==258:pass
    kernel.CloseHandle(handle)
subprocess.run([sys.executable,str(ROOT/'engine/qa_tum_se_hi.py')],cwd=ROOT,check=True)
print('UPLOAD_QA_READY_FOR_ENCODED_VISUAL_REVIEW',flush=True)
