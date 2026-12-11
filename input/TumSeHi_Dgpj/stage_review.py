import hashlib,json,shutil,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
p=Path(__file__).parent
mapping=[('34759747','14736145_1080_1920_30fps.mp4'),('35314761','14961557_1080_1920_30fps.mp4'),('20700988','20700988-hd_1080_1920_60fps.mp4'),('28955423','12527568_1080_1920_30fps.mp4')]
short=json.loads((p/'shotlist.json').read_text(encoding='utf-8'));byid={s['id']:s for s in short['sources']};selected=[]
(p/'picks').mkdir(exist_ok=True);(p/'pexels').mkdir(exist_ok=True)
for i,(sid,filename) in enumerate(mapping):
    s=byid[sid];src=Path('C:/Users/shahi/Downloads')/filename;digest=hashlib.sha256(src.read_bytes()).hexdigest();fn=f'shot_{i+1:02}.mp4'
    for dst in [p/'picks'/fn,p/'pexels'/fn]:
        if not dst.exists():shutil.copy2(src,dst)
        assert hashlib.sha256(dst.read_bytes()).hexdigest()==digest
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(src)]))['streams'][0];duration=float(info['duration'])
    row=dict(shot_id=f'S{i+1:02}',file=fn,download=str(src),source_id='pexels:'+sid,source_url=s['source_url'],creator=s['creator'],what=s['title'],country=s['country_evidence'],native=f"{info['width']}x{info['height']} first video stream",duration=duration,sha256=digest,identity_evidence='Actual .2s download frame visually matched to official source-page preview; not filename order.',source_preference=s['source_preference']);selected.append(row)
    review=p/'review'/sid;review.mkdir(exist_ok=True)
    ts=[.2,.7,1.2,2.2,duration*.4,duration*.6,duration*.8,duration-.2]
    sheet=Image.new('RGB',(1080,1000),'#101010');d=ImageDraw.Draw(sheet)
    for j,t in enumerate(ts):
        dest=review/f'{j:02}_{t:.3f}.jpg'
        subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(src),'-map','0:v:0','-frames:v','1','-vf','scale=260:462',str(dest)],check=True)
        x=j%4*270;y=j//4*500;sheet.paste(Image.open(dest),(x,y+25));d.text((x+5,y+5),f'{sid} {t:.2f}s',fill='white')
    sheet.save(review/'actual_context_motion.jpg',quality=92)
    # Dense first-second samples compare actual opening movement and lighting.
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss','0.2','-i',str(src),'-map','0:v:0','-t','1.2','-vf',"fps=8,scale=180:320,tile=9x1",'-frames:v','1',str(review/'opening_motion.jpg')],check=True)
    print('staged and evidence',sid,digest,flush=True)
(p/'selected_sources.json').write_text(json.dumps(selected,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
library=Path('library/night_road_city/night_road_city_night-street_pexels14744463.mp4')
print('S01 library bytes identical:',hashlib.sha256(library.read_bytes()).hexdigest()==selected[0]['sha256'],flush=True)
