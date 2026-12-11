"""Background post-render tagging and technical QA for the colour-only revision."""
from pathlib import Path
import ctypes,ctypes.wintypes,subprocess,sys,json,importlib.util
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output/NewSong_NameSoftly'
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'));pid=state['render']['pid'];video=Path(state['render']['output'])
assert video.name=='NewSong_NameSoftly_dark_roman_render.mp4'
api=ctypes.WinDLL('kernel32',use_last_error=True);api.OpenProcess.argtypes=[ctypes.wintypes.DWORD,ctypes.wintypes.BOOL,ctypes.wintypes.DWORD];api.OpenProcess.restype=ctypes.wintypes.HANDLE;api.WaitForSingleObject.argtypes=[ctypes.wintypes.HANDLE,ctypes.wintypes.DWORD];api.CloseHandle.argtypes=[ctypes.wintypes.HANDLE]
handle=api.OpenProcess(0x00100000,False,pid);print('Waiting for dark Roman renderer PID',pid,flush=True)
if handle:
    try:
        while api.WaitForSingleObject(handle,5000)==258:pass
    finally:api.CloseHandle(handle)
assert video.exists()
# Use the established lossless H264 VUI correction with revision-scoped paths.
text=(ROOT/'engine/fix_namesoftly_colour_tags.py').read_text(encoding='utf-8').replace("MASTER=ROOT/'output/NewSong_NameSoftly/NewSong_NameSoftly_render.mp4'","MASTER=ROOT/'output/NewSong_NameSoftly/NewSong_NameSoftly_dark_roman_render.mp4'").replace("'metadata_correction.json'","'metadata_correction_dark_roman.json'")
script=ROOT/'engine/fix_namesoftly_dark_colour_tags.py';script.write_text(text,encoding='utf-8')
scope={'__name__':'namesoftly_revision_metadata','__file__':str(script)};exec(compile(text,str(script),'exec'),scope);scope['main']()
print('Render complete; tags checked, starting encoded revision QA',flush=True)
subprocess.run([sys.executable,str(ROOT/'engine/qa_namesoftly.py'),str(video),'--label','dark_roman'],cwd=ROOT,check=True)
report=json.loads((OUT/'qa_dark_roman/report.json').read_text(encoding='utf-8'))
assert report['technical_status']=='PASSED',report['checks']
assert report['hook_exit_code']==0,report['hook_output']
print('Technical revision QA and hook PASSED. Actual encoded contrast inspection pending.',flush=True)
