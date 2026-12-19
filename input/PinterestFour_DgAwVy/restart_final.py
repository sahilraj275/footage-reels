from pathlib import Path
import sys,subprocess,ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
for name in ['freeze_exposure.py','verify_word_timing.py','launch_final.py']:
 subprocess.run([sys.executable,str(P/name)],cwd=ROOT,check=True)
