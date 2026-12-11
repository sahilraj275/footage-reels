import ctypes,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'));pid=state['render']['pid']
kernel=ctypes.windll.kernel32;handle=kernel.OpenProcess(0x00100000,False,pid)
if handle:
    while kernel.WaitForSingleObject(handle,5000)==258:pass
    kernel.CloseHandle(handle)
for script,args in [('fix_jab_chali_sard_hawa_colour_tags.py',[]),('qa_jab_chali_sard_hawa.py',['output/JabChaliSardHawa/JabChaliSardHawa_render.mp4'])]:
    subprocess.run([sys.executable,str(ROOT/'engine'/script),*args],cwd=ROOT,check=True)
print('MASTER_QA_COMPLETE',flush=True)
