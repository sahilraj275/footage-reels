from pathlib import Path
import subprocess,sys
p=Path(__file__).resolve().parent;root=p.parents[1]
assert not (p/"completion_verification.json").exists(), "Already complete; resync exactpackage with engine/deliver_quiet_feelings.py sync, without repeated cleanup"
for name in [p/"record_encoded_review.py",p/"deliver_after_review.py",p/"closeout.py",p/"finalize_handoff.py",root/"engine/check_project.py"]:
 subprocess.run([sys.executable,str(name)],cwd=root,check=True)
