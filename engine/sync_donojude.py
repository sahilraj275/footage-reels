"""Scoped background Drive-folder copy after actual finished export review."""
from pathlib import Path
import hashlib,json,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/DonoJudeTujhsePiya_Final'
SOURCE=Path('C:/Users/shahi/OneDrive/Desktop/Footage Reels/DonoJudeTujhsePiya_WideTravel')
DEST=Path('H:/My Drive/Footage Reels/DonoJudeTujhsePiya_WideTravel')

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    qa=json.loads((OUT/'qa_upload/report.json').read_text(encoding='utf-8'))
    delivery=json.loads((OUT/'delivery_manifest.json').read_text(encoding='utf-8'))
    assert qa['technical_status']=='PASSED' and qa['manual_status']=='PASSED'
    assert delivery['upload_visual_status']=='PASSED'
    assert (DEST.parent).exists(),'Drive mount missing; start existing client hidden and retry.'
    for row in delivery['files']:assert sha(SOURCE/row['file'])==row['sha256']
    start=time.monotonic()
    command=['robocopy',str(SOURCE),str(DEST),'/E','/R:1','/W:1','/NFL','/NDL','/NJH','/NJS','/NP']
    result=subprocess.run(command,capture_output=True,text=True)
    if result.returncode not in (0,1,2,3):raise RuntimeError('Robocopy failed: '+str(result.returncode)+' '+result.stdout+result.stderr)
    rows=[]
    for row in delivery['files']:
        target=DEST/row['file'];assert sha(target)==row['sha256']
        rows.append(dict(row,drive_path=str(target),sha256_verified=True))
    receipt=dict(date='2026-12-08',authorization='give me the final video with lyrics on the screen and sync to the drive',source=str(SOURCE),destination=str(DEST),robocopy_exit=result.returncode,elapsed_seconds=round(time.monotonic()-start,3),files=rows,drive_folder_copy='VERIFIED',cloud_upload_completion='NOT_INDEPENDENTLY_CONFIRMED',desktop_or_browser_control=False)
    (OUT/'drive_sync_verification.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print('Drive folder copied and all SHA256 hashes verified in '+str(receipt['elapsed_seconds'])+'s.')

if __name__=='__main__':main()
