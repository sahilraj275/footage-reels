from pathlib import Path
import subprocess,sys,json,ctypes
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
subprocess.run([sys.executable,str(ROOT/'engine/footage_fetch.py'),'resume',P.name],cwd=ROOT,check=True)
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'))
print(json.dumps(dict(shots={k:v['status'] for k,v in state['shots'].items()},render=state['render']),indent=2),flush=True)
if state['render']['status']=='RUNNING':
    kernel=ctypes.windll.kernel32
    priority_handle=kernel.OpenProcess(0x0200,False,state['render']['pid'])
    if priority_handle:kernel.SetPriorityClass(priority_handle,0x4000);kernel.CloseHandle(priority_handle)
    handle=kernel.OpenProcess(0x00100000,False,state['render']['pid'])
    if handle:
        while kernel.WaitForSingleObject(handle,5000)==258:pass
        kernel.CloseHandle(handle)
    subprocess.run([sys.executable,str(ROOT/'engine/qa_kya_yeh_mumkin_red_small_urdu_final.py')],cwd=ROOT,check=True)
    print('SMALL_URDU_UPLOAD_QA_READY_FOR_ENCODED_VISUAL_REVIEW',flush=True)
