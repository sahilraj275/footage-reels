from pathlib import Path
import json,subprocess,hashlib,sys
from PIL import Image
root=Path.cwd(); out=root/'output/KisHaqSe'; report=root/'reports/KisHaqSe'
receipt=json.loads((out/'delivery_manifest.json').read_text(encoding='utf-8'))
files=receipt['files']; desktop=Path(receipt['desktop']); drive=Path(receipt['drive'])
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for f in files:
 assert sha(desktop/f['file'])==f['sha256']==sha(drive/f['file'])
video=next(desktop/f['file'] for f in files if f['file'].endswith('.mp4'))
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)],text=True))
vs=next(s for s in probe['streams'] if s['codec_type']=='video');aus=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert (vs['width'],vs['height'],int(vs['nb_frames']),vs['avg_frame_rate'])==(1080,1920,1472,'30/1')
assert vs['codec_name']=='h264' and vs['pix_fmt']=='yuv420p' and vs['color_space']=='bt709'
assert aus['codec_name']=='aac' and aus['channels']==2 and abs(float(aus['start_time']))<.001
res=subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,text=True)
assert res.returncode==0 and not res.stderr.strip(),res.stderr
print('Upload complete video/audio decode and 1472-frame export check passed',flush=True)
def audiohash(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
master=root/'output/KisHaqSe/KisHaqSe_render.mp4'; ah=audiohash(master);assert ah==audiohash(video),'Upload AAC differs from checked master'
for f in files:
 if f['file'].endswith('.jpg'):
  with Image.open(desktop/f['file']) as im:assert im.size==(1080,1920);im.verify()
hook=subprocess.run([sys.executable,'engine/hook_check.py',str(video),str(report/'delivery')],capture_output=True,text=True)
(report/'delivery').mkdir(exist_ok=True);(report/'delivery/hook_check.txt').write_text(hook.stdout+hook.stderr,encoding='utf-8')
print(hook.stdout,flush=True);assert hook.returncode==0,'Upload hook check failed'
result=dict(status='PASSED',video=str(video),drive_video=str(drive/video.name),frame_count=1472,frame_rate='30/1',resolution='1080x1920',complete_decode=True,aac_payload_matches_checked_master=True,aac_hash=ah,files_sha256_matched_on_both_destinations=True,covers_verified=2,hook_exit_code=hook.returncode,drive_upload_status='ACTUAL_UI_VERIFICATION_PENDING')
(report/'delivery_qa.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('DELIVERY_QA_PASSED',flush=True)
