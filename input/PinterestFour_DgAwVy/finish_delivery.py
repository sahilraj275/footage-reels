from pathlib import Path
import sys,subprocess,ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
for name in ['record_encoded_review.py','deliver_after_review.py']:
 subprocess.run([sys.executable,str(P/name)],cwd=ROOT,check=True)
