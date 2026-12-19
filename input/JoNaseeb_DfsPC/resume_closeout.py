from pathlib import Path
import subprocess,sys
p=Path(__file__).resolve().parent
root=p.parents[1]
subprocess.run(["powershell","-NoProfile","-ExecutionPolicy","Bypass","-File",str(p/"recycle_verified.ps1")],check=True,cwd=root)
sys.path.insert(0,str(root/"engine"))
from footage.config import read_json,write_json
r=read_json(root/"output"/p.name/"qa_upload/report.json")
write_json(p/"delivery_complete.json",dict(status="DELIVERED_LIBRARY_RECORDED_SCOPED_CLEANUP_COMPLETE",video_sha256=r["sha256"],cloud_upload_confirmed=False))
for name in [p/"closeout.py",p/"finalize_handoff.py",root/"engine/check_project.py"]:
 subprocess.run([sys.executable,str(name)],cwd=root,check=True)
