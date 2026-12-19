"""Explicitly requested source-motion preview and composed still proposal only."""
from pathlib import Path
import sys, subprocess, json, io, ctypes, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
import looks,watermark
P=Path(__file__).resolve().parent
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sources={r['id']:r for r in read_json(P/'candidate_sources.json')}
specs=[('12518558',0.,8.8,.3,'Mumbai night rain','Tujhe soche toh phir','SOTE','kahan hain',.39),
       ('40316687',8.8,13.65,.2,'Kerala rain street','Bayaan karte bhi hain toh','DIL','ki haalat',.26),
       ('35010963',13.65,20.876145,.3,'Quiet warm-lit street','hote','KAHAN HAIN','',.24)]
country={
 '12518558':dict(country='India; Mumbai tag reported in saved source-page snippet',evidence='input/MohabbatKiRaahon/shortlist.md; Mumbai tag snippet only; exact city remains provisional',url='https://www.pexels.com/video/12518558/'),
 '40316687':dict(country='India',evidence='input/JabChaliSardHawa/shotlist.json: source-page India Rain and Kerala Rain tags',url='https://www.pexels.com/video/nighttime-rain-on-bustling-city-streets-40316687/'),
 '35010963':dict(country='India; exact city unresolved',evidence='input/JabChaliSardHawa/shotlist.json: Mumbai Night tag; Bangalore preview filename; both India',url='https://www.pexels.com/video/quiet-night-street-with-soft-lamplight-35010963/')}
fontdir=ROOT/'input/KitniAjeeb_DaKy0/fonts'
bold=fontdir/'ArchivoBlack-Regular.ttf';script=fontdir/'Allison-Regular.ttf'
ui=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
sheet=Image.new('RGB',(3*390,860),(17,20,24));draw=ImageDraw.Draw(sheet)
temporal=Image.new('RGB',(6*180,3*360),(17,20,24));td=ImageDraw.Draw(temporal)
chosen=[]
def frame(path,t,w=1080,h=1920):
 data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t),'-i',path,'-frames:v','1','-vf',f'scale={w}:{h}','-f','image2pipe','-c:v','png','-'])
 return Image.open(io.BytesIO(data)).convert('RGB')
def ink(im,text,fontpath,size,cx,cy,maxwidth,fill):
 font=ImageFont.truetype(str(fontpath),size)
 box=font.getbbox(text);layer=Image.new('RGBA',(box[2]-box[0]+16,box[3]-box[1]+16))
 d=ImageDraw.Draw(layer);d.text((8-box[0],8-box[1]),text,font=font,fill=fill,stroke_width=1,stroke_fill=(15,15,15,130))
 if layer.width>maxwidth:layer=layer.resize((maxwidth,round(layer.height*maxwidth/layer.width)),Image.Resampling.LANCZOS)
 im.alpha_composite(layer,(round(cx*1080-layer.width/2),round(cy*1920-layer.height/2)))
for i,(id,start,end,sourcein,title,left,word,right,cy) in enumerate(specs):
 s=sources[id];assert s['info']['width']==1080 and s['info']['height']==1920
 assert sourcein+end-start<=s['info']['duration']+.01
 raw=frame(s['path'],sourcein+1.)
 rgb=np.asarray(raw).astype(np.float32)/255
 rgb=np.uint8(np.clip(looks.grade(rgb,'moody_cinema',np.random.default_rng(7)),0,1)*255)
 im=Image.fromarray(watermark.apply(rgb.copy())).convert('RGBA')
 ink(im,left,script,72,.30,cy-.035,550,(250,248,244,255))
 ink(im,word,bold,78,.50,cy,690,(168,158,144,194))
 if right:ink(im,right,script,72,.73,cy+.035,380,(250,248,244,255))
 im.convert('RGB').save(P/f'proposed_shot_{i+1:02}.jpg',quality=94)
 sheet.paste(im.resize((378,672),Image.Resampling.LANCZOS),(i*390+6,85))
 draw.text((i*390+10,10),f'{i+1}. {title}',font=ui,fill='white')
 draw.text((i*390+10,42),f'{start:.2f}-{end:.2f}s',font=ui,fill=(210,210,210))
 draw.text((i*390+10,772),'Native 1080 x 1920 / portrait',font=ui,fill=(210,210,210))
 draw.text((i*390+10,810),'Proposed shot + sample text',font=ui,fill=(210,210,210))
 for j in range(6):
  t=sourcein+(end-start)*j/6
  f=frame(s['path'],t,174,310);temporal.paste(f,(j*180+3,i*360+35))
  td.text((j*180+4,i*360+6),f'{i+1} | {t:.2f}s',fill='white')
 chosen.append(dict(id=id,path=s['path'],sha256=s['sha256'],native=[1080,1920],orientation='portrait',reel_start=start,reel_end=end,source_in=sourcein,speed=1,title=title,country=country[id],status='PROPOSED_NOT_APPROVED'))
sheet.save(P/'three_shot_preview.jpg',quality=94);temporal.save(P/'temporal_review.jpg',quality=92)
audio=Path.home()/'Downloads/DgIvBUWz6xk.mp3'
write_json(P/'shot_preview.json',dict(status='PREVIEW_ONLY_AWAITING_USER',audio=dict(path=str(audio),sha256=file_hash(audio),duration=20.876145),shots=chosen,source_mix='3 library positions, within global maximum3',previous_reel='KitniAjeeb_DaKy0; no repeated selected sources',text='Illustrative phrase placement using existing ArchivoBlack/Allison; exact wording/onsets remain draft',opening_comparison='Actual source frames: Mumbai rain provides immediately visible falling water and darker left space; Kerala rain has brighter buildings/signs and camera swing; lamp is calmer with less immediate movement. Cafe rejected for daylight. No production quality pass claimed.',preview='Motion video is ungraded source-only, full audio, 540x960/15fps review proxy. Composed stills show existing moody_cinema grade and sample text. Not a production render or source approval.'))
cmd=['ffmpeg','-hide_banner','-loglevel','warning','-y','-threads','2','-filter_complex_threads','1']
for id,start,end,si,*_ in specs:cmd+=['-ss',str(si),'-t',str(end-start),'-i',sources[id]['path']]
cmd+=['-i',str(audio)]
shutil.copy2('C:/Windows/Fonts/arial.ttf',P/'review_ui.ttf')
filters=[]
for i,(_,st,en,*_) in enumerate(specs):filters.append(f"[{i}:v:0]setpts=PTS-STARTPTS,scale=540:960,fps=15,setsar=1,trim=duration={en-st},drawtext=fontfile=reports/shayari_audio_advice_20261212/review_ui.ttf:text='SHOT {i+1} - SOURCE PREVIEW':fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6:x=12:y=15[v{i}]")
filters.append('[v0][v1][v2]concat=n=3:v=1:a=0[v]')
cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-map','3:a:0','-t','20.876145','-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-threads','2','-c:a','aac','-b:a','192k','-movflags','+faststart',str(P/'Shayari_SHOT_PREVIEW.mp4')]
subprocess.run(cmd,check=True)
print('Preview stills, temporal samples, exact source manifest and full-audio motion preview complete',flush=True)
