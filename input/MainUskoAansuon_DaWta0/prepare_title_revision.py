"""Preserve completed v1 and prepare the user-approved two-second title export."""
from pathlib import Path
import sys,shutil,json,subprocess
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash
from footage.render_handoff import bind_renderer
OLD=ROOT/'output'/P.name
R=P/'revisions/title_2s';R.mkdir(parents=True,exist_ok=True)
assert not (R/'authorization.json').exists(),'Resume saved title revision'
base=OLD/(P.name+'_UPLOAD.mp4');assert file_hash(base)=='073a93e4dfd2db7eb4ee8a18af519725d78f084193f62576d233dcb56733bf25'
for name in ['composition.json','validation_baseline.json','approved_assets.json','recipe_memory.json','RESUME.md','completion_verification.json','encoded_review.json']:
 shutil.copy2(P/name,R/('previous_'+name.replace('/','_')))
for name in ['render.json','render_inputs.json','progress.json']:
 shutil.copy2(P/'footage'/name,R/('previous_'+name))
for name in ['qa_upload/report.json','delivery_manifest.json','package_prepared.json']:
 shutil.copy2(OLD/name,R/('previous_'+name.replace('/','_')))
font=ROOT/'input/WoBhiApne_Reference_20261212/fonts/times.ttf';target=P/'fonts/times.ttf';shutil.copy2(font,target)
text='One last thought before bed';f=ImageFont.truetype(str(target),36);bbox=f.getbbox(text)
im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im)
x=540-(bbox[2]-bbox[0])/2-bbox[0];y=960-(bbox[3]-bbox[1])/2-bbox[1]
d.text((x+1,y+2),text,font=f,fill=(0,0,0,150));d.text((x,y),text,font=f,fill=(255,255,255,255))
im.save(R/'title.png')
auth=dict(version='1.0.0',user_answer='One last thought before bed go with this one render fast and everything else remains exactly same',scope='Add this exact heading over movingrain atframes0-59 only; existinglyric/grade/push/loop/watermark/source/trim/audio retained. No blackcard/extraeffect added.',text=text,start_frame=0,end_frame_exclusive=60,font=str(target),font_sha256=file_hash(target),font_size=36,center=[540,960],base_video=str(base),base_video_sha256=file_hash(base),title_png_sha256=file_hash(R/'title.png'),export='Existing1080x1920/30fps/direct9Mbps2passsoleUPLOAD settings. Checkedencodedcomposition reused as approvedbase for fastsmall edit; ordinaryencoding differences permitted only within strictcomparison QA.',preservation='Originalv1video/package/receipts remain intact. Revision delivered as separately namedUPLOAD within same existingfolder; no replacement/deletion of completedv1.')
write_json(R/'authorization.json',auth)
out=OLD/'title_2s';out.mkdir(exist_ok=True)
renderer=ROOT/'engine/render_main_usko_title.py'
template='''"""User-approved two-second title on frozen checked composition; direct sole upload export."""
import os,json,subprocess,hashlib,argparse
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=os.path.join(ROOT,'input','MainUskoAansuon_DaWta0')
W,H,FPS=1080,1920,30
SHOTS=[(0.0,'library_01.mp4',0.0,0.885,0.5,1.0)]
R=os.path.join(P,'revisions','title_2s')
OUT=os.path.join(ROOT,'output','MainUskoAansuon_DaWta0','title_2s')
AUDIO=os.path.join(P,'song.mp3')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',default=os.path.join(OUT,'MainUskoAansuon_DaWta0_TITLE_UPLOAD.mp4'));a=ap.parse_args()
 auth=json.load(open(os.path.join(R,'authorization.json'),encoding='utf-8'))
 assert hashlib.sha256(open(auth['base_video'],'rb').read()).hexdigest()==auth['base_video_sha256']
 assert hashlib.sha256(open(os.path.join(R,'title.png'),'rb').read()).hexdigest()==auth['title_png_sha256']
 os.makedirs(OUT,exist_ok=True)
 for pass_number in [1,2]:
  command=['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-filter_complex_threads','1','-i',auth['base_video'],'-loop','1','-i',os.path.join(R,'title.png'),'-i',AUDIO,
   '-filter_complex',"[0:v:0][1:v:0]overlay=0:0:enable='lt(n,60)':format=auto,scale=in_range=tv:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]",'-map','[v]',
   '-c:v','libx264','-preset','slow','-tune','film','-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
   '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-b:v','9M','-maxrate','12M','-bufsize','18M','-g','60','-threads:v','2','-r','30','-frames:v','338']
  if pass_number==1:command+=['-an','-pass','1','-passlogfile',os.path.join(OUT,'upload_2pass'),'-f','null','-']
  else:command+=['-map','2:a:0','-c:a','aac','-b:a','256k','-ar','48000','-pass','2','-passlogfile',os.path.join(OUT,'upload_2pass'),'-movflags','+faststart',a.out]
  print('Title direct upload pass',pass_number,flush=True);subprocess.run(command,check=True)
 print('TITLE_UPLOAD_COMPLETE',flush=True)
if __name__=='__main__':main()
'''
renderer.write_text(template,encoding='utf-8')
binding=bind_renderer(P,read_json(P/'shot_plan.json'),renderer);binding['output']=str(out/'MainUskoAansuon_DaWta0_TITLE_UPLOAD.mp4');binding['revision']=dict(id='title_2s',authorization=str(R/'authorization.json'),base_video_sha256=auth['base_video_sha256'],preserves_previous=True);write_json(P/'footage/render.json',binding)
write_json(R/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(renderer),authorization_sha256=file_hash(R/'authorization.json'),font_sha256=file_hash(target),base_video_sha256=auth['base_video_sha256'],configuration_snapshot=read_json(P/'footage/configuration/manifest.json')['snapshot_id']))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(base),'-i',str(R/'title.png'),'-filter_complex','[0:v:0][1:v:0]overlay=0:0:format=auto','-frames:v','1',str(R/'phone_preview.jpg')],check=True)
print('Revision prepared; source/plan/snapshot/v1delivery preserved.',flush=True)
if __name__=='__main__':pass
