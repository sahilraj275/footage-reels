from pathlib import Path
import sys,subprocess,ctypes
p=Path(__file__).resolve().parent;root=p.parents[1]
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
for name in [str(p/"record_encoded_review.py"),str(p/"deliver_after_review.py"),str(p/"closeout.py"),str(p/"finalize_handoff.py"),str(root/"engine/check_project.py")]:
 subprocess.run([sys.executable,name],cwd=root,check=True)
