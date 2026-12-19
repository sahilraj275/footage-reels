"""Replace second/third preview sources only; preserve opener exactly."""
from pathlib import Path
import sys, subprocess, io, ctypes
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from footage.visual import probe
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=Path(__file__).resolve().parent/'pinterest_v3';P.mkdir(exist_ok=True)
collection=read_json(ROOT/'library/pinterest/catalog.json')['entries']
titles=['Bonfire beside a lake at blue hour','Night birds above a warm-lit balcony','Orange moon above a garden wall','Rain on a car window by roadside trees']
sources=[]
for title in titles:
 e=next(e for e in collection.values() if e['title']==title)
 path=ROOT/'library/pinterest'/e['file'];assert file_hash(path)==e['sha256']
 info=probe(path);sources.append(dict(e,path=str(path),probe=info))
write_json(P/'candidate_sources.json',sources)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
def frame(path,t,w=264,h=470):
 data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t),'-i',path,'-frames:v','1','-vf',f'scale={w}:{h}','-f','image2pipe','-c:v','png','-'])
 return Image.open(io.BytesIO(data)).convert('RGB')
sheet=Image.new('RGB',(4*276,3*520),(17,20,24));d=ImageDraw.Draw(sheet)
for col,s in enumerate(sources):
 for row,t in enumerate([.3,2.,5.]):
  sheet.paste(frame(s['path'],t),(col*276+6,row*520+45))
  d.text((col*276+6,row*520+5),f'{col+1} | {s["sha256"][:10]} | {t}s',font=font,fill='white')
sheet.save(P/'actual_candidate_comparison.jpg',quality=92)
print('Actual candidate frames ready',flush=True)
# First three selected after inspection: moving fire, moon/leaf silhouettes, warm garden.
specs=[(0,0.,8.8,.3,'Lakeside bonfire'),(1,8.8,13.65,1.,'Night birds above a balcony'),(2,13.65,20.876145,1.,'Orange moon over a garden')]
hero=Image.new('RGB',(3*390,860),(17,20,24));d=ImageDraw.Draw(hero)
titlefont=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
chosen=[]
for col,(index,start,end,si,title) in enumerate(specs):
 s=sources[index];assert si+end-start<=s['probe']['duration']+.01
 im=frame(s['path'],si+1.,378,672);hero.paste(im,(col*390+6,85))
 d.text((col*390+10,10),f'{col+1}. {title}',font=titlefont,fill='white')
 d.text((col*390+10,43),f'{start:.2f}-{end:.2f}s',font=titlefont,fill=(210,210,210))
 d.text((col*390+10,775),'Pinterest library / native portrait',font=titlefont,fill=(210,210,210))
 d.text((col*390+10,812),s['native_size'],font=titlefont,fill=(210,210,210))
 chosen.append(dict(sha256=s['sha256'],md5=s['md5'],path=s['path'],title=s['title'],native_size=s['native_size'],orientation='portrait',source_in=si,speed=1.,reel_start=start,reel_end=end,pin_url=s.get('pin_url'),country='UNVERIFIED',creator='UNVERIFIED',licence='UNVERIFIED',status='PROPOSED_PREVIEW_ONLY'))
hero.save(P/'Pinterest_Three_Shot_Preview.jpg',quality=94)
assert chosen[0] == read_json(P.parent/'pinterest_v2/shot_preview.json')['shots'][0], 'Opener must remain identical'
assert not sources[1]['usage_history'] and not sources[2]['usage_history']
audio=Path.home()/'Downloads/DgIvBUWz6xk.mp3'
write_json(P/'shot_preview.json',dict(status='AWAITING_USER_SHOT_FEEDBACK',authorization='User requests replacing only shots2and3 due repeated use. Keep exact lakeside-bonfire opener. Pinterest-only preview scope; no final render.',previous_preview='PriorPinterestv2shots2and3 rejected for repeated use; preserved in siblingpinterest_v2. Shot1SHA/sourcein/speed/duration unchanged.',audio=dict(path=str(audio),sha256=file_hash(audio),duration=20.876145),shots=chosen,source_mix='3 library shots, within global maximum3',previous_reel='KitniAjeeb_DaKy0; none of its4 sources reused',opening_review=dict(compared=[s['title'] for s in sources],selected=sources[0]['title'],source_interval=[.3,9.1],reason='Actual3context samples of4candidates inspected; priorv2firstsecond comparison retained for bonfire/nightbirds only. Bonfire has visible changing flames, lake ripples, distant mountains and wide uncluttered blue-hour sky. Replacements chosen after actual context inspection and collection delivery-history audit. Night birds have visible flock movement over a warm-lit balcony; orange moon is a calm garden-wall closer. Both have zero recorded collection delivery uses. Dark car-window candidate not selected. Preserve original bonfire opener.'),limits='Sampled actual-frame review, not production approval or provenance proof. All selected native720x1280; production upscale authorization not inferred. User Pinterest-only choice applies to this reel. Country/creator/licence remain unknown. Video is a540x960/15fps ungraded source-motion proxy with full audio; no final lyric overlay, grade or animation decision. Replacement scene exposure is dark and requires actual composed/encoded production review; no quality waiver inferred. No final render/delivery/cleanup.'))
cmd=['ffmpeg','-hide_banner','-loglevel','warning','-y','-threads','2','-filter_complex_threads','1']
for index,start,end,si,title in specs:cmd+=['-ss',str(si),'-t',str(end-start),'-i',sources[index]['path']]
cmd+=['-i',str(audio)]
filters=[]
for i,(_,st,en,_,_) in enumerate(specs):
 filters.append(f"[{i}:v:0]setpts=PTS-STARTPTS,scale=540:960,fps=15,setsar=1,trim=duration={en-st},drawtext=fontfile=reports/shayari_audio_advice_20261212/review_ui.ttf:text='SHOT {i+1} - PINTEREST PREVIEW':fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6:x=12:y=15[v{i}]")
filters.append('[v0][v1][v2]concat=n=3:v=1:a=0[v]')
out=P/'Shayari_PINTEREST_SHOT_PREVIEW.mp4'
cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-map','3:a:0','-t','20.876145','-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-threads','2','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out)]
subprocess.run(cmd,check=True)
subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(out),'-f','null','-'],check=True)
decoded=Image.new('RGB',(3*276,520),(17,20,24));dd=ImageDraw.Draw(decoded)
for i,t in enumerate([1.,10.,16.]):
 decoded.paste(frame(str(out),t),(i*276+6,42));dd.text((i*276+8,7),f'Encoded preview {t}s',font=font,fill='white')
decoded.save(P/'encoded_preview_check.jpg',quality=92)
info=probe(out)
write_json(P/'preview_technical_check.json',dict(status='PASS',full_decode=True,width=info['width'],height=info['height'],video_sha256=file_hash(out),not_production_qa=True))
print('Pinterest-only3shot preview with full audio complete; full decode PASS',flush=True)
