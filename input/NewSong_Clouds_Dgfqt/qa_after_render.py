from pathlib import Path
import ctypes,ctypes.wintypes,subprocess,sys,json
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output/NewSong_Clouds_Dgfqt'
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'));pid=state['render']['pid'];video=Path(state['render']['output'])
api=ctypes.WinDLL('kernel32',use_last_error=True);api.OpenProcess.argtypes=[ctypes.wintypes.DWORD,ctypes.wintypes.BOOL,ctypes.wintypes.DWORD];api.OpenProcess.restype=ctypes.wintypes.HANDLE;api.WaitForSingleObject.argtypes=[ctypes.wintypes.HANDLE,ctypes.wintypes.DWORD];api.CloseHandle.argtypes=[ctypes.wintypes.HANDLE]
handle=api.OpenProcess(0x00100000,False,pid);print('Waiting for renderer PID',pid,flush=True)
if handle:
    try:
        while api.WaitForSingleObject(handle,5000)==258:pass
    finally:api.CloseHandle(handle)
assert video.exists()
text=(ROOT/'engine/fix_namesoftly_colour_tags.py').read_text(encoding='utf-8').replace('NewSong_NameSoftly','NewSong_Clouds_Dgfqt');script=ROOT/'engine/fix_terarishta_colour_tags.py';script.write_text(text,encoding='utf-8');scope={'__name__':'terarishta_metadata','__file__':str(script)};exec(compile(text,str(script),'exec'),scope);scope['main']()
print('Render finished, tags checked; encoded QA starting',flush=True)
subprocess.run([sys.executable,str(ROOT/'engine/qa_terarishta.py'),str(video)],cwd=ROOT,check=True)
report=json.loads((OUT/'qa_master/report.json').read_text(encoding='utf-8'));assert report['technical_status']=='PASSED',report['checks'];print('Encoded technical QA PASSED; hook and actual visual review must be checked.',flush=True)
