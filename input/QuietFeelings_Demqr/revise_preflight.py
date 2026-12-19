from pathlib import Path
import subprocess,sys,json
p=Path(__file__).resolve().parent
root=p.parents[1]
times=json.load(open(p/"review_times.json"))
subprocess.run([sys.executable,str(root/"engine/render_quiet_feelings.py"),"--stills",",".join(map(str,times))],check=True)
for name in ["phone_sheets.py","verify_word_timing.py","check_opening.py"]:
 subprocess.run([sys.executable,str(p/name)],check=True)
