import ctypes,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
kernel=ctypes.windll.kernel32;handle=kernel.OpenProcess(0x00100000,False,2908)
if handle:
    while kernel.WaitForSingleObject(handle,5000)==258:pass
    kernel.CloseHandle(handle)
subprocess.run([sys.executable,str(P/'verify_library.py')],cwd=ROOT,check=True)
