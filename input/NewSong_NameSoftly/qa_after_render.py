"""Wait off-screen for the bound render, then run encoded QA once."""
from pathlib import Path
import ctypes,ctypes.wintypes,subprocess,sys,json,time
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'))
pid=state['render']['pid'];video=Path(state['render']['output'])
api=ctypes.WinDLL('kernel32',use_last_error=True)
api.OpenProcess.argtypes=[ctypes.wintypes.DWORD,ctypes.wintypes.BOOL,ctypes.wintypes.DWORD]
api.OpenProcess.restype=ctypes.wintypes.HANDLE
api.WaitForSingleObject.argtypes=[ctypes.wintypes.HANDLE,ctypes.wintypes.DWORD]
api.CloseHandle.argtypes=[ctypes.wintypes.HANDLE]
handle=api.OpenProcess(0x00100000,False,pid)
print('Waiting for existing background renderer PID',pid,flush=True)
if handle:
    try:
        while api.WaitForSingleObject(handle,5000)==258:pass
    finally:api.CloseHandle(handle)
assert video.exists(), 'Renderer did not leave an output file'
probe=subprocess.run(['ffprobe','-v','error',str(video)],capture_output=True,text=True)
assert probe.returncode==0,probe.stderr
print('Renderer exited; starting encoded QA',flush=True)
result=subprocess.run([sys.executable,str(ROOT/'engine/qa_namesoftly.py'),str(video)],cwd=ROOT)
assert result.returncode==0,'QA execution failed'
report=json.loads((ROOT/'output/NewSong_NameSoftly/qa_master/report.json').read_text(encoding='utf-8'))
assert report['technical_status']=='PASSED','Technical QA failed; inspect report'
print('Encoded technical QA PASSED; actual encoded visual review remains pending',flush=True)
