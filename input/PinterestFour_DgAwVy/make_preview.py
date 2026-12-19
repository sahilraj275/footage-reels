"""User-requested source selection preview; no production style or gate approval."""
from pathlib import Path
import sys,subprocess,math,cv2
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
P=Path(__file__).resolve().parent
collection=read_json(ROOT/'library/pinterest/catalog.json')
definitions=[
 ('Rain beside a hanging flower basket and warm lamps',0,6.2,0,'01  Warm-lit rain','Memories: visible rain, warm glow and clear dark space.'),
 ('Empty bench beneath a warm street lamp',6.2,10.5,0,'02  Empty lamplit bench','Conversations remembered in an empty personal place; genuine upward camera drift.'),
 ('Crescent above clouds and a fading sunset',10.5,13.4,1,'03  Fading sunset','A brief day-passing transition with everyday roofs and quiet clouds.'),
 ('Fire beside moonlit water',13.4,18.554150,0,'04  Fire and moonlit water','Lonely nights: moving embers and a moon reflection, with dark lyric space.')]
shots=[];font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',21)
canvas=Image.new('RGB',(1080,1080),'#151515');draw=ImageDraw.Draw(canvas)
for i,(title,start,end,source_in,label,reason) in enumerate(definitions):
    e=next(e for e in collection['entries'].values() if e['title']==title)
    source=(ROOT/'library/pinterest'/e['file']).resolve();assert file_hash(source)==e['sha256']
    assert not e['usage_history'];assert source_in+end-start<=e['duration']
    shot=dict(shot_id=f'S{i+1:02}',title=title,path=str(source),sha256=e['sha256'],md5=e['md5'],
        native_size=e['native_size'],orientation='portrait',source_duration=e['duration'],
        start=start,end=end,source_in=source_in,speed=1,reason=reason,recorded_deliveries=0,
        country='UNVERIFIED',pin_url=e.get('pin_url'),production_status='EDITORIAL_SELECTION_ONLY')
    shots.append(shot)
    cap=cv2.VideoCapture(str(source));cap.set(cv2.CAP_PROP_POS_MSEC,(source_in+.2)*1000)
    ok,f=cap.read();assert ok;im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((260,910))
    x=i*270;canvas.paste(im,(x+5,85));draw.text((x+8,10),label,font=font,fill='white')
    draw.text((x+8,43),f'{start:.1f}-{end:.1f}s',font=font,fill='#e0c9a8')
    draw.text((x+8,1010),'720x1280 | 9:16',font=font,fill='white')
    cap.release()
canvas.save(P/'four_shots.jpg',quality=94)
write_json(P/'shot_selection.json',dict(shots=shots,full_audio_sha256=file_hash(P/'song.mp3'),
    scope='User explicitly requested four Pinterest-library shots; project-only source-mix choice. Source preview, no final build.',
    lyric_context='ASR agrees on memories / conversations / day passes / nights. Pagal and khair are editorial interpretations of ASR errors, not final verified lyrics.',
    direct_audio_listening=False,approximate_phrase_boundaries=[6.2,10.5,13.4],
    opening_review=dict(compared='Eight candidates, actual ordered samples at 0/.3/.8/1.5/3/5 seconds.',
        selected=shots[0]['sha256'],source_in=0,
        reason='Immediate visible rain and warm edge light; stronger readable composition than central fire, moving bench, dark crescent, or lightning flashes.',
        limitations='Editorial comparison only; no numerical hook or production quality pass.'),
    limitations=['All sources native720x1280; future1080export requires upscale authorization.',
        'Country/creator/licence unverified; explicitPinterestselection does not establishIndia.',
        'No final lyric/onset, grade, typography or sequence production QA approval.']))
inputs=[];filters=[]
for i,s in enumerate(shots):
    inputs += ['-ss',str(s['source_in']),'-t',str(s['end']-s['start']),'-i',s['path']]
    filters.append(f'[{i}:v:0]scale=540:960:flags=lanczos,setsar=1,fps=15,trim=duration={s["end"]-s["start"]},setpts=PTS-STARTPTS[v{i}]')
filters.append(''.join(f'[v{i}]' for i in range(4))+'concat=n=4:v=1:a=0[v]')
cmd=['ffmpeg','-hide_banner','-loglevel','warning','-y','-threads','2']+inputs+['-i',str(P/'song.mp3'),
    '-filter_complex_threads','1','-filter_complex',';'.join(filters),'-map','[v]','-map','4:a:0',
    '-c:v','libx264','-preset','veryfast','-crf','22','-threads','2','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-movflags','+faststart',str(P/'Four_Shots_SOURCE_PREVIEW.mp4')]
subprocess.run(cmd,check=True)
write_json(P/'preview_receipt.json',dict(path=str(P/'Four_Shots_SOURCE_PREVIEW.mp4'),
    sha256=file_hash(P/'Four_Shots_SOURCE_PREVIEW.mp4'),type='540x960/15fps ungraded source preview',
    full_audio_input=True,audio_trim=False,speed_changes=False,final_render=False))
print('PREVIEW COMPLETE',flush=True)
