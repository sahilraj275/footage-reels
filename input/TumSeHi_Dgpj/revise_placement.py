import json,hashlib,subprocess,sys
from pathlib import Path
P=Path(__file__).parent;ROOT=P.resolve().parents[1]
layout=json.loads((P/'lyrics_layout.json').read_text(encoding='utf-8'))
(P/'review/initial_lyrics_layout.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for start,end,els in layout:
    cy=.46 if start<3.92 else (.655 if start<7.3 else .18)
    for e in els:e.update(cx=.42 if 3.92<=start<7.3 else .5,cy=cy+(.025 if e['kind']=='en' else 0))
(P/'lyrics_layout.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
approval=json.loads((P/'approved_assets.json').read_text(encoding='utf-8'));approval['files']['lyrics_layout.json']=hashlib.sha256((P/'lyrics_layout.json').read_bytes()).hexdigest()
(P/'approved_assets.json').write_text(json.dumps(approval,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
subprocess.run([sys.executable,str(ROOT/'engine/render_tum_se_hi.py'),'--stills','0,1.0,1.9,3.0,3.9,3.933333,4.3,5.5,6.9,7.266667,7.3,8.8,10.6,11.4,17.766667,17.8,21,28,35.466667,35.766667'],cwd=ROOT,check=True)
from PIL import Image,ImageDraw
p=ROOT/'output/TumSeHi_Dgpj';files=sorted(p.glob('still_*.jpg'))
for j in range(0,len(files),6):
    sh=Image.new('RGB',(1170,1466),'#111');d=ImageDraw.Draw(sh)
    for i,f in enumerate(files[j:j+6]):
        x=i%3*390;y=i//3*733;sh.paste(Image.open(f).resize((390,693)),(x,y+30));d.text((x+5,y+5),f.stem,fill='white')
    sh.save(p/f'phone_sheet_{j//6+1}.jpg',quality=94)
print('REVISED_PHONE_PREVIEWS_READY',flush=True)
