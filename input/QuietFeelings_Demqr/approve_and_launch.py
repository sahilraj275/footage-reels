from pathlib import Path
import subprocess,sys
p=Path(__file__).resolve().parent;root=p.parents[1];sys.path.insert(0,str(root/"engine"))
from footage.config import read_json,write_json,file_hash
subprocess.run([sys.executable,str(p/"record_final_review.py")],cwd=root,check=True)
b=read_json(p/"validation_baseline.json")
for key,name in [("opening_preflight_sha256","opening_preflight.json"),("word_timing_sha256","word_timing_validation.json"),("native_interval_audit_sha256","native_interval_audit.json"),("order_refinement_sha256","order_refinement_receipt.json")]:b[key]=file_hash(p/name)
write_json(p/"validation_baseline.json",b)
subprocess.run([sys.executable,str(root/"engine/check_project.py")],cwd=root,check=True)
subprocess.run([sys.executable,str(p/"launch_final.py")],cwd=root,check=True)
