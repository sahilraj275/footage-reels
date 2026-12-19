"""Package and copy the checked UPLOAD unchanged; never encode a second video."""
from pathlib import Path
import argparse,hashlib,json,subprocess,shutil
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'input/WoBhiApne_Reference_20261212';OUT=ROOT/'output'/P.name
VIDEO=OUT/'WoBhiApne_Reference_20261212_UPLOAD.mp4'
DESKTOP_ROOT=Path('C:/Users/shahi/OneDrive/Desktop/Footage Reels');DEST=DESKTOP_ROOT/'WoBhiApne_OneLastQawwali'
DRIVE_ROOT=Path('H:/My Drive/Footage Reels');DRIVE=DRIVE_ROOT/DEST.name
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def checked():
    assert not (P/'render_cancelled_by_user.json').exists(),'User cancelled this render and sync'
    r=read(OUT/'qa_upload/report.json');assert r['sha256']==sha(VIDEO)
    assert r['technical_status']=='PASSED' and all(r['checks'].values())

    layout=read(P/'layout_authorization.json')
    assert layout['approved'] is True
    assert r['reference_layout_qa']['status']=='PASSED' and all(r['reference_layout_qa']['checks'].values())
    assert r['reference_layout_qa']['authorization_sha256']==sha(P/'layout_authorization.json')
    assert layout['composition_sha256']==sha(P/'composition.json')
    assert layout['renderer_sha256']==sha(ROOT/'engine/render_wo_bhi_apne.py')
    # Standard whole-frame hook report remains unchanged. The explicitly selected
    # graphic intro is assessed by its pinned title/square/first-footage contract.

    assert r['manual_status']=='PASSED','Actual encoded visual QA required'
    state=read(P/'footage/progress.json');assert all(s['status']=='APPROVED' for s in state['shots'].values())
    assert read(P/'footage/reports/sequence.json')['status']=='ready_for_user_clip_approval'
    return r
def prepare():
    checked();assert DEST.resolve().is_relative_to(DESKTOP_ROOT.resolve());DEST.mkdir(parents=True,exist_ok=True)
    files=[(VIDEO,DEST/'WoBhiApne_OneLastQawwali_UPLOAD.mp4')]
    for t,name in [(7.8,'WoBhiApne_cover1_fire.jpg'),(12.5,'WoBhiApne_cover2_rain.jpg')]:
        cover=OUT/name
        subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(VIDEO),'-frames:v','1','-q:v','1',str(cover)],check=True)
        files.append((cover,DEST/name))
    for name in ['Instagram_Reels.txt','YouTube_Shorts.txt']:files.append((P/'Captions'/name,DEST/'Captions'/name))
    receipts=[]
    for src,dst in files:
        dst.parent.mkdir(parents=True,exist_ok=True)
        if dst.exists():assert sha(dst)==sha(src),'Existing delivery differs: '+str(dst)
        else:shutil.copy2(src,dst)
        assert sha(dst)==sha(src);receipts.append(dict(file=dst.relative_to(DEST).as_posix(),bytes=dst.stat().st_size,sha256=sha(src)))
    assert len(list(DEST.rglob('*.mp4')))==1
    write(OUT/'package_prepared.json',dict(status='DESKTOP_PACKAGE_SHA256_VERIFIED',video_sha256=sha(VIDEO),desktop=str(DEST),files=receipts,authorization='User requested final; standing automatic Drive delivery2026-12-08; upload-only2026-12-11'))
    print('Prepared one UPLOAD +2covers+2captions; Desktop SHA256 verified.',flush=True)
def sync():
    checked();receipt=read(OUT/'package_prepared.json');assert receipt['video_sha256']==sha(VIDEO)
    if not DRIVE_ROOT.parent.exists():
        write(OUT/'delivery_manifest.json',dict(status='DRIVE_MOUNT_UNAVAILABLE',desktop=str(DEST),local_package_verified=True,cloud_upload_confirmed=False));raise RuntimeError('Drive mount unavailable; local package retained')
    assert DRIVE.resolve().is_relative_to(DRIVE_ROOT.resolve());DRIVE.mkdir(parents=True,exist_ok=True)
    result=subprocess.run(['robocopy',str(DEST),str(DRIVE),'/E','/R:2','/W:2','/NP','/NFL','/NDL'],capture_output=True,text=True);(OUT/'robocopy.log').write_text(result.stdout+result.stderr,encoding='utf-8');assert result.returncode<8
    for row in receipt['files']:
        rel=Path(row['file']);assert sha(DEST/rel)==row['sha256']==sha(DRIVE/rel)
    assert len(list(DEST.rglob('*.mp4')))==len(list(DRIVE.rglob('*.mp4')))==1
    write(OUT/'delivery_manifest.json',dict(status='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED',date='2026-12-12',desktop=str(DEST),drive=str(DRIVE),files=receipt['files'],robocopy_exit_code=result.returncode,cloud_upload_confirmed=False,cloud_note='Mounted Drive folder copies SHA256 verified; independent cloud completion not confirmed.',video_policy='one directly rendered UPLOAD; exact delivery copies, no second encode'))
    print('All5files Desktop/Drive-folder SHA256 verified; cloud completion unconfirmed.',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','sync']);a=ap.parse_args();prepare() if a.command=='prepare' else sync()
