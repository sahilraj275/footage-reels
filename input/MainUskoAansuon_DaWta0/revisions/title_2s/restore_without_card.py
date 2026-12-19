"""User requested rollback to the previous title-over-rain version and sync."""
from pathlib import Path
import sys,subprocess,json,hashlib
ROOT=Path(__file__).resolve().parents[4]
P=ROOT/'input/MainUskoAansuon_DaWta0'
R=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash

def main():
    out=ROOT/'output'/P.name
    original=read_json(out/'delivery_manifest.json')
    chosen=read_json(out/'title_2s/delivery_manifest.json')
    card=read_json(out/'title_card_2s/delivery_manifest.json')
    qa=read_json(out/'title_2s/qa_upload/report.json')
    assert qa['technical_status']==qa['manual_status']=='PASSED' and qa['hook_exit_code']==0
    stage=out/'title_2s/package'
    for row in chosen['files']:assert file_hash(stage/row['file'])==row['sha256']
    rows=[];recycle=[]
    for where in ['desktop','drive']:
        dest=Path(chosen[where]);assert dest.exists(),'Destination unavailable; keep local checked package'
        result=subprocess.run(['robocopy',str(stage),str(dest),'/E','/R:2','/W:2','/NP','/NFL','/NDL'],capture_output=True,text=True)
        assert result.returncode<8,result.stdout+result.stderr
        for row in chosen['files']:
            target=dest/row['file'];assert file_hash(target)==row['sha256'];rows.append(dict(path=str(target),sha256=row['sha256']))
        for row in original['files']:assert file_hash(dest/row['file'])==row['sha256']
        # User explicitly removes the card. Keep complete local card archive;
        # recycle only its uniquely named video/covers in the delivery folders.
        for row in card['files']:
            if row['file'].startswith('Captions/'):continue
            archived=out/'title_card_2s/package'/row['file']
            assert file_hash(archived)==row['sha256'],'Card archival copy must remain verified'
            target=dest/row['file']
            if target.exists():
                assert target.parent.resolve()==dest.resolve()
                assert file_hash(target)==row['sha256']
                recycle.append(dict(path=str(target.resolve()),parent=str(dest.resolve()),sha256=row['sha256']))
    write_json(R/'remove_delivered_card_plan.json',dict(files=recycle))
    script=R/'remove_delivered_card.ps1'
    script.write_text("$ErrorActionPreference='Stop'\nAdd-Type -AssemblyName Microsoft.VisualBasic\n$plan=Get-Content -LiteralPath '"+str((R/'remove_delivered_card_plan.json').resolve())+"' -Raw | ConvertFrom-Json\nforeach($item in $plan.files){$target=[IO.Path]::GetFullPath($item.path);$parent=[IO.Path]::GetFullPath($item.parent);if([IO.Path]::GetDirectoryName($target) -ne $parent){throw 'Outside scoped delivery folder'};if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.sha256){throw 'Hash mismatch'};[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($target,[Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs,[Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin);if(Test-Path -LiteralPath $target){throw 'Recycle failed'}}\n",encoding='utf-8')
    subprocess.run(['powershell','-NoProfile','-File',str(script)],check=True)
    for row in rows:assert file_hash(Path(row['path']))==row['sha256']
    write_json(R/'restored_without_card_sync.json',dict(status='PREVIOUS_VERSION_RESTORED_AND_SYNC_VERIFIED',date='2026-12-12',user_request='remove it previos was good without the card and sync it after removal',active_video=qa['video'],sha256=qa['sha256'],choice='Previous title-over-moving-rain version; no separate card or2s silence; audio starts immediately.',files=rows,recycled_card_delivery_files=len(recycle),card_local_archive_preserved=True,cloud_upload_confirmed=False))
    print('Previous no-card version synced:10file hashes verified;6card-onlydelivery files recycled;localcardarchive preserved.',flush=True)

if __name__=='__main__':main()
