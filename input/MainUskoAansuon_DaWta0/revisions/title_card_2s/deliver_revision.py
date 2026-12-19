"""Copy the checked card revision; preserve both earlier delivered versions."""
from pathlib import Path
import sys,subprocess,shutil
ROOT=Path(__file__).resolve().parents[4]
R=Path(__file__).resolve().parent
P=ROOT/'input/MainUskoAansuon_DaWta0'
OUT=ROOT/'output'/P.name/'title_card_2s'
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash

def main():
    qa=read_json(OUT/'qa_upload/report.json')
    assert qa['technical_status']==qa['manual_status']=='PASSED'
    assert file_hash(Path(qa['video']))==qa['sha256']
    old=[read_json(ROOT/'output'/P.name/'delivery_manifest.json'),read_json(ROOT/'output'/P.name/'title_2s/delivery_manifest.json')]
    stage=OUT/'package';stage.mkdir(exist_ok=True)
    names=['MainUskoAansuon_RainMemories_CARD_UPLOAD.mp4','MainUsko_CARD_cover1.jpg','MainUsko_CARD_cover2.jpg']
    for src,name in zip([Path(qa['video']),OUT/'MainUsko_CARD_cover1.jpg',OUT/'MainUsko_CARD_cover2.jpg'],names):shutil.copy2(src,stage/name)
    (stage/'Captions').mkdir(exist_ok=True)
    for name in ['Instagram_Reels.txt','YouTube_Shorts.txt']:
        shutil.copy2(P/'Captions'/name,stage/'Captions'/name);names.append('Captions/'+name)
    files=[dict(file=n,bytes=(stage/n).stat().st_size,sha256=file_hash(stage/n)) for n in names]
    for where in ['desktop','drive']:
        dest=Path(old[0][where]);assert dest.exists(),'Delivery mount unavailable; retain local package'
        for manifest in old:
            for row in manifest['files']:assert file_hash(dest/row['file'])==row['sha256']
        result=subprocess.run(['robocopy',str(stage),str(dest),'/E','/R:2','/W:2','/NP','/NFL','/NDL'],capture_output=True,text=True)
        assert result.returncode<8,result.stdout+result.stderr
        for row in files:assert file_hash(dest/row['file'])==row['sha256']
        for manifest in old:
            for row in manifest['files']:assert file_hash(dest/row['file'])==row['sha256']
    write_json(OUT/'delivery_manifest.json',dict(status='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED',desktop=old[0]['desktop'],drive=old[0]['drive'],files=files,prior_two_versions_preserved=True,cloud_upload_confirmed=False))
    # Recycle only this completed revision's unused pass statistics.
    stats=[f for f in [OUT/'upload_2pass-0.log',OUT/'upload_2pass-0.log.mbtree'] if f.exists()]
    write_json(R/'cleanup_plan.json',dict(files=[dict(path=str(f.resolve()),sha256=file_hash(f)) for f in stats]))
    if stats:
        script=R/'recycle_pass.ps1'
        script.write_text("$ErrorActionPreference='Stop'\nAdd-Type -AssemblyName Microsoft.VisualBasic\n$root=[IO.Path]::GetFullPath('"+str(OUT.resolve())+"')\n$plan=Get-Content -LiteralPath '"+str((R/'cleanup_plan.json').resolve())+"' -Raw | ConvertFrom-Json\nforeach($item in $plan.files){$target=[IO.Path]::GetFullPath($item.path);if([IO.Path]::GetDirectoryName($target) -ne $root){throw 'Outside revision output'};if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.sha256){throw 'Hash mismatch'};[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($target,[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin);if(Test-Path -LiteralPath $target){throw 'Recycle failed'}}\n",encoding='utf-8')
        subprocess.run(['powershell','-NoProfile','-File',str(script)],check=True)
    write_json(R/'completion.json',dict(status='DELIVERED_AND_COMPLETE',video_sha256=qa['sha256'],files_sha256_verified=5,prior_two_versions_preserved=True,recycled_pass_files=len(stats),library_untouched=True,cloud_upload_confirmed=False))
    print('COMPLETE: card revision Desktop/Drive-folder verified, prior versions preserved.',flush=True)

if __name__=='__main__':main()
