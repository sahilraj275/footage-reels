from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
if (P/'wine_v2_render_stopped.json').exists():
    raise RuntimeError('Wine revision stopped and rejected by user; use latest selected red/small-Urdu preview.')
for command in [[sys.executable,str(ROOT/'engine/footage_fetch.py'),'resume',P.name]]:
    subprocess.run(command,cwd=ROOT,check=True)
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'))
print(json.dumps(dict(shots={k:v['status'] for k,v in state['shots'].items()},render=state['render']),indent=2),flush=True)
if state['render']['status']=='RUNNING':
    import ctypes
    kernel=ctypes.windll.kernel32;handle=kernel.OpenProcess(0x00100000,False,state['render']['pid'])
    if handle:
        while kernel.WaitForSingleObject(handle,5000)==258:pass
        kernel.CloseHandle(handle)
    subprocess.run([sys.executable,str(ROOT/'engine/qa_kya_yeh_mumkin_wine_v2.py')],cwd=ROOT,check=True)
    print('UPLOAD_QA_READY_FOR_ENCODED_VISUAL_REVIEW',flush=True)
