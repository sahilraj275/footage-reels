"""Prepare and SHA256-sync only this approved final reel package, without UI."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,shutil
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'input/JabChaliSardHawa';OUT=ROOT/'output'/P.name
MASTER=OUT/(P.name+'_render.mp4')
DESKTOP_ROOT=Path('C:/Users/shahi/OneDrive/Desktop/Footage Reels')
DEST=DESKTOP_ROOT/'JabChaliSardHawa_NightMemories'
DRIVE_ROOT=Path('H:/My Drive/Footage Reels');DRIVE=DRIVE_ROOT/DEST.name
UPLOAD=DEST/(DEST.name+'_UPLOAD.mp4')
X264=['-vf','format=yuv420p','-c:v','libx264','-preset','slow','-tune','film','-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-b:v','9M','-maxrate','12M','-bufsize','18M','-g','60','-threads:v','2']

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):
    d=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):d.update(b)
    return d.hexdigest()
def ff(args,progress=None):
    command=['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1']
    if progress:command+=['-stats_period','2','-progress',str(progress)]
    subprocess.run(command+args,check=True)

def checked_report(label,video,manual=True):
    r=read(OUT/('qa_'+label)/'report.json')
    assert r['sha256']==sha(video),'Video changed after QA'
    assert r['technical_status']=='PASSED' and all(r['checks'].values()),'Technical QA failed'
    if r['hook_exit_code']!=0:
        authorization=read(P/'delivery_authorization.json')
        assert authorization['master_sha256']==sha(MASTER)=='ed5ce5dc970642ea9b76682ad4b55635e92fb9cab84fcda1e336d6ca914752d3'
        assert r['hook_exit_code']==1 and r['frame_count']==795
        failures=[line for line in r['hook_output'].splitlines() if 'FAIL:' in line]
        assert len(failures)==1 and 'almost nothing moves in the first second' in failures[0], 'Unapproved hook failure'
        # User asked to sync the shown final after its exact motion warning was disclosed.
        # Only that retained opening's motion warning is accepted for this reel;
        # technical/visual gates and global hook thresholds remain unchanged.
    if manual:assert r['manual_status']=='PASSED','Actual encoded visual review required'
    return r

def prepare():
    checked_report('master',MASTER)
    assert DEST.resolve().is_relative_to(DESKTOP_ROOT.resolve())
    DEST.mkdir(parents=True,exist_ok=True)
    if not UPLOAD.exists():
        temp=DEST/(DEST.name+'_encoding.mp4');log=str(OUT/'sard_hawa_2pass')
        print('Upload pass1/2',flush=True)
        ff(['-i',str(MASTER),'-map','0:v:0',*X264,'-an','-pass','1','-passlogfile',log,'-f','null','-'],OUT/'delivery_pass1.txt')
        print('Upload pass2/2',flush=True)
        ff(['-i',str(MASTER),'-map','0:v:0','-map','0:a:0',*X264,'-pass','2','-passlogfile',log,'-c:a','copy','-movflags','+faststart',str(temp)],OUT/'delivery_pass2.txt')
        temp.replace(UPLOAD)
    subprocess.run([sys.executable,str(ROOT/'engine/qa_jab_chali_sard_hawa.py'),str(UPLOAD),'--label','upload'],cwd=ROOT,check=True)
    checked_report('upload',UPLOAD,manual=False)
    for t,name in [(0,'JabChaliSardHawa_cover1_lamps.jpg'),(22.8,'JabChaliSardHawa_cover2_ganges.jpg')]:
        ff(['-ss',str(t),'-i',str(UPLOAD),'-frames:v','1','-q:v','1',str(DEST/name)])
    (DEST/'Captions').mkdir(exist_ok=True)
    for name in ['Instagram_Reels.txt','YouTube_Shorts.txt']:
        src=P/'Captions'/name;dst=DEST/'Captions'/name
        if dst.exists() and sha(dst)!=sha(src):raise RuntimeError('Existing caption differs; inspect before replacing '+str(dst))
        shutil.copy2(src,dst);assert sha(src)==sha(dst)
    def aac_hash(video):
        data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(video),'-map','0:a:0','-c:a','copy','-f','adts','-'])
        return hashlib.sha256(data).hexdigest()
    master_aac=aac_hash(MASTER);assert aac_hash(UPLOAD)==master_aac,'Copied AAC payload changed'
    write(OUT/'package_prepared.json',dict(master_sha256=sha(MASTER),upload=str(UPLOAD),upload_sha256=sha(UPLOAD),aac_payload_sha256=master_aac,desktop=str(DEST),status='PREPARED_UPLOAD_VISUAL_REVIEW_PENDING',authorization='Standing user instruction2026-12-08always sync after build'))
    print('Package prepared; inspect encoded upload samples before sync.',flush=True)

def sync():
    checked_report('master',MASTER);checked_report('upload',UPLOAD)
    assert DRIVE_ROOT.parent.exists(),'Google Drive mount unavailable; local package retained'
    receipt=read(OUT/'package_prepared.json');assert receipt['upload_sha256']==sha(UPLOAD)
    DRIVE.mkdir(parents=True,exist_ok=True)
    result=subprocess.run(['robocopy',str(DEST),str(DRIVE),'/E','/R:2','/W:2','/NP','/NFL','/NDL'],capture_output=True,text=True)
    (OUT/'robocopy.log').write_text(result.stdout+result.stderr,encoding='utf-8')
    assert result.returncode<8,'Robocopy failed; inspect saved log'
    files=[]
    for src in sorted(DEST.rglob('*')):
        if not src.is_file():continue
        rel=src.relative_to(DEST);dst=DRIVE/rel;digest=sha(src)
        assert dst.is_file() and sha(dst)==digest,'Drive copy missing/mismatched: '+str(rel)
        files.append(dict(file=rel.as_posix(),bytes=src.stat().st_size,sha256=digest))
    assert len(files)==6,'Expected exact final master,upload,2covers,2caption files'
    write(OUT/'delivery_manifest.json',dict(date='2026-12-09',desktop=str(DEST),drive=str(DRIVE),files=files,robocopy_exit_code=result.returncode,audio='AAC payload copied byte-for-byte from checked master',cloud_upload_confirmed=False,cloud_note='SHA256-verified mounted Drive-folder copies; independent cloud upload completion not available from this check.',status='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED'))
    print('Desktop and Drive folder: all6files SHA256 verified. Cloud upload status not independently confirmed.',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=['prepare','sync']);args=parser.parse_args()
    prepare() if args.command=='prepare' else sync()
