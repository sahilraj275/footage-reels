from pathlib import Path
import subprocess,sys,ctypes
p=Path(__file__).resolve().parent;root=p.parents[1]
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
for cmd in [[sys.executable,str(root/'engine/render_muh_zubani.py'),'--stills','0,.6,1.3,1.5,2.1,2.2,2.8,3.1,4.5,5,6.4,7.2,8.1,8.93'],[sys.executable,str(p/'phone_sheets.py')],[sys.executable,str(p/'verify_word_timing.py')],[sys.executable,str(p/'check_opening.py')]]:subprocess.run(cmd,cwd=root,check=True)