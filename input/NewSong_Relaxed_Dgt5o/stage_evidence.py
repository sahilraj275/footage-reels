import json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw
P=Path(__file__).parent
for i,s in enumerate(json.loads((P/'selected_sources.json').read_text())):
    d=P/'review'/s['shot_id'];d.mkdir(exist_ok=True)
    times=[.2,.7,1.2,2.2,s['duration']*.4,s['duration']*.6,s['duration']*.8,s['duration']-.2]
    sheet=Image.new('RGB',(1080,1000),'#181818');draw=ImageDraw.Draw(sheet)
    for j,t in enumerate(times):
        f=d/f'{j:02}_{t:.3f}.jpg'
        subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(P/'picks'/s['file']),'-map','0:v:0','-frames:v','1','-vf','scale=260:462',str(f)],check=True)
        x=j%4*270;y=j//4*500;sheet.paste(Image.open(f),(x,y+25));draw.text((x+5,y+5),f"{s['shot_id']} {t:.2f}s",fill='white')
    sheet.save(d/'context.jpg')
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss','0.2','-i',str(P/'picks'/s['file']),'-map','0:v:0','-t','1.2','-vf','fps=8,scale=180:320,tile=9x1','-frames:v','1',str(d/'opening.jpg')],check=True)
    print(s['shot_id'],'ready',flush=True)
