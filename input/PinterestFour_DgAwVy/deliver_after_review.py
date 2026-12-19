"""Standing automatic delivery after encoded review passes."""
from pathlib import Path
import sys,ctypes,subprocess
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from footage.approved_library import ApprovedFootageLibrary
if __name__=='__main__':
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 out=ROOT/'output'/P.name;r=read_json(out/'qa_upload/report.json')
 assert r['technical_status']==r['manual_status']=='PASSED'
 if r['hook_exit_code']!=0:
  waiver=read_json(P/'hook_delivery_authorization.json')
  assert waiver.get('approved') is True and waiver['video_sha256']==r['sha256']
  assert waiver['hook_output']==r['hook_output'], 'Exact current hook result must be explicitly accepted'
 assert file_hash(r['video'])==r['sha256']
 for command in ['prepare','sync']:subprocess.run([sys.executable,str(ROOT/'engine/deliver_yaadein_pagal.py'),command],cwd=ROOT,check=True)
 selected={s['sha256'] for s in read_json(P/'source_library_preservation.json')['files']}
 ApprovedFootageLibrary().record_use(P.name,'delivery:YaadeinPagal_LonelyNights:2026-12-13',selected)
 # All four sources already exist in the Pinterest/main catalogs. Scoped refresh
 # records approved usage there; a full unrelated input/library scan is unnecessary.
 subprocess.run([sys.executable,str(ROOT/'engine/pinterest_library.py'),'refresh','--contact-sheet'],cwd=ROOT,check=True)
 subprocess.run([sys.executable,str(P/'verify_and_plan_cleanup.py')],cwd=ROOT,check=True)
 subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(P/'recycle_verified.ps1')],cwd=ROOT,check=True)
 write_json(P/'delivery_complete.json',dict(status='DELIVERED_LIBRARY_RECORDED_SCOPED_CLEANUP_COMPLETE',video_sha256=r['sha256'],cloud_upload_confirmed=False))
 print('DELIVERY_LIBRARY_AND_SCOPED_CLEANUP_COMPLETE',flush=True)
