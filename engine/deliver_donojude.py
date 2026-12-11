"""Prepare the user-requested final local video, preserving checked AAC packets.

Existing footage upload settings; no Drive sync or cleanup is performed here.
"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/DonoJudeTujhsePiya_Final'
MASTER=OUT/'DonoJudeTujhsePiya_Final_render.mp4'
DEST=Path(r'C:/Users/shahi/OneDrive/Desktop/Footage Reels/DonoJudeTujhsePiya_WideTravel')
UPLOAD=OUT/'DonoJudeTujhsePiya_WideTravel_UPLOAD.mp4'
X264=['-vf','format=yuv420p','-c:v','libx264','-preset','slow','-tune','film',
      '-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-color_range','tv',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-b:v','9M','-maxrate','12M','-bufsize','18M','-g','60','-threads:v','2']


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ff(args):
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-threads','2',
                    '-filter_threads','1',*args],check=True)


def main():
    report=json.loads((OUT/'qa_master/report.json').read_text(encoding='utf-8'))
    assert report['technical_status']=='PASSED','Complete master technical QA first'
    assert report['manual_status']=='PASSED','Complete actual encoded visual review first'
    assert sha(MASTER)==report['sha256'],'Master changed after QA'
    log=str(OUT/'donojude_2pass')
    print('Upload encoding pass1/2',flush=True)
    ff(['-i',str(MASTER),'-map','0:v:0',*X264,'-an','-pass','1','-passlogfile',log,'-f','null','-'])
    print('Upload encoding pass2/2',flush=True)
    ff(['-i',str(MASTER),'-map','0:v:0','-map','0:a:0',*X264,'-pass','2',
        '-passlogfile',log,'-c:a','copy','-movflags','+faststart',str(UPLOAD)])
    # Check the upload encoding before copying a final deliverable to Desktop.
    subprocess.run(['python',str(ROOT/'engine/qa_donojude.py'),str(UPLOAD),
                    '--label','upload'],check=True,cwd=ROOT)
    upload_qa=json.loads((OUT/'qa_upload/report.json').read_text(encoding='utf-8'))
    assert upload_qa['technical_status']=='PASSED','Upload technical QA failed'
    ff(['-i',str(MASTER),'-map','0:a:0','-c:a','copy','-f','adts',str(OUT/'master_audio.aac')])
    ff(['-i',str(UPLOAD),'-map','0:a:0','-c:a','copy','-f','adts',str(OUT/'upload_audio.aac')])
    assert sha(OUT/'master_audio.aac')==sha(OUT/'upload_audio.aac'),'Upload changed checked AAC packets'
    for t,name in [(0.0,'Cover_1_NoorEJahaan.jpg'),(6.0,'Cover_2_DonoJude.jpg')]:
        ff(['-ss',str(t),'-i',str(UPLOAD),'-frames:v','1','-q:v','1',str(OUT/name)])
    assert DEST.resolve().is_relative_to(Path(r'C:/Users/shahi/OneDrive/Desktop/Footage Reels').resolve())
    DEST.mkdir(parents=True,exist_ok=True)
    rows=[]
    for source in [UPLOAD,OUT/'Cover_1_NoorEJahaan.jpg',OUT/'Cover_2_DonoJude.jpg']:
        target=DEST/source.name
        if target.exists() and sha(target)!=sha(source):
            raise RuntimeError('A different existing deliverable needs preservation: '+str(target))
        shutil.copy2(source,target)
        assert sha(source)==sha(target)
        rows.append({'file':target.name,'bytes':target.stat().st_size,'sha256':sha(target)})
    receipt={'date':'2026-12-08','authorization':'give me the final video with lyrics on the screen and sync to the drive',
             'desktop':str(DEST),'files':rows,'master_sha256':sha(MASTER),
             'aac_packets_identical':True,'drive_sync_requested':True,
             'upload_visual_status':'PENDING actual final encoded review'}
    (OUT/'delivery_manifest.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('LOCAL FINAL READY '+str(DEST/UPLOAD.name),flush=True)


if __name__=='__main__':main()
