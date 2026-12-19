"""Deliver only this checked revision to the existing reel folders; retain v1."""
from pathlib import Path
import sys,subprocess,shutil,ctypes
ROOT=Path(__file__).resolve().parents[4];P=ROOT/'input/MainUskoAansuon_DaWta0';R=Path(__file__).resolve().parent;OUT=ROOT/'output'/P.name/'title_2s'
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash

def main():
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 report=read_json(OUT/'qa_upload/report.json');assert report['technical_status']==report['manual_status']=='PASSED';assert report['hook_exit_code']==0
 video=Path(report['video']);assert file_hash(video)==report['sha256'];original=read_json(ROOT/'output'/P.name/'delivery_manifest.json')
 stage=OUT/'package';stage.mkdir(exist_ok=True);files=[]
 name='MainUskoAansuon_RainMemories_TITLE_UPLOAD.mp4';shutil.copy2(video,stage/name);files.append(name)
 for t,name in [(0,'MainUsko_TITLE_cover1_rain.jpg'),(8.63,'MainUsko_TITLE_cover2_lamplight.jpg')]:
  src=OUT/name
  if not src.exists():subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(video),'-frames:v','1','-q:v','1',str(src)],check=True)
  shutil.copy2(src,stage/name);files.append(name)
 for name in ['Instagram_Reels.txt','YouTube_Shorts.txt']:
  (stage/'Captions').mkdir(exist_ok=True);shutil.copy2(P/'Captions'/name,stage/'Captions'/name);files.append('Captions/'+name)
 rows=[dict(file=name,bytes=(stage/name).stat().st_size,sha256=file_hash(stage/name)) for name in files]
 desktop=Path(original['desktop']);drive=Path(original['drive'])
 for root in [desktop,drive]:
  if not root.parent.exists():raise RuntimeError('Delivery root unavailable; localrevisionpackage retained: '+str(root))
  for old in original['files']:assert file_hash(root/old['file'])==old['sha256'],'Originalpackage changed; do not overwrite'
  for row in rows:
   target=root/row['file']
   if target.exists():assert file_hash(target)==row['sha256'],'Existingrevision differs'
  copied=subprocess.run(['robocopy',str(stage),str(root),'/E','/R:2','/W:2','/NP','/NFL','/NDL'],capture_output=True,text=True)
  assert copied.returncode<8,copied.stdout+copied.stderr
  for row in rows:assert file_hash(root/row['file'])==row['sha256']
  for old in original['files']:assert file_hash(root/old['file'])==old['sha256']
 write_json(OUT/'delivery_manifest.json',dict(status='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED',desktop=str(desktop),drive=str(drive),files=rows,original_package_preserved=True,cloud_upload_confirmed=False,revision='Titletextonly0-2s; sameexistingreelfolder',original_video_sha256=read_json(R/'authorization.json')['base_video_sha256']))
 # Only newly generated pass statistics are redundant; sources and both finalversions stay.
 passfiles=[OUT/n for n in ['upload_2pass-0.log','upload_2pass-0.log.mbtree'] if (OUT/n).exists()]
 write_json(R/'cleanup_plan.json',dict(files=[dict(path=str(f.resolve()),sha256=file_hash(f)) for f in passfiles],scope='Onlycompletedtitle-revisionpassstats after5filedeliveryverification'))
 if passfiles:
  script=R/'recycle_pass.ps1'
  script.write_text("$ErrorActionPreference='Stop'\nAdd-Type -AssemblyName Microsoft.VisualBasic\n$root=[IO.Path]::GetFullPath('"+str(OUT.resolve())+"')\n$plan=Get-Content -LiteralPath '"+str((R/'cleanup_plan.json').resolve())+"' -Raw | ConvertFrom-Json\nforeach($item in $plan.files){$target=[IO.Path]::GetFullPath($item.path);if([IO.Path]::GetDirectoryName($target) -ne $root){throw 'Outside revision output'};if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.sha256){throw 'Hash mismatch'};[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($target,[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin);if(Test-Path -LiteralPath $target){throw 'Recycle failed'}}\n",encoding='utf-8')
  subprocess.run(['powershell','-NoProfile','-File',str(script)],check=True)
 write_json(R/'completion.json',dict(status='DELIVERED_AND_COMPLETE',video_sha256=report['sha256'],files_sha256_verified=5,original_v1_preserved=True,recycled_pass_files=len(passfiles),library_untouched=True,cloud_upload_confirmed=False))
 print('COMPLETE: revised5filepackage Desktop/Drive-folder verified;originalv1preserved;2passstats recycled.',flush=True)
if __name__=='__main__':main()
