"""Contact sheets of actual ordered source frames for shortlisted Pinterest candidates (selection review only)."""
import json,sys,cv2
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
cat=json.load(open(ROOT/'library/pinterest/catalog.json',encoding='utf-8'))['entries']
titles=[l.strip() for l in open(P/'candidate_titles.txt',encoding='utf-8') if l.strip()]
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
FR=[0,.25,.5,.75,.95]; per=6
for sheet in range(0,len(titles),per):
    group=titles[sheet:sheet+per]
    cw,ch=150,267; im=Image.new('RGB',(len(FR)*(cw+4)+240,len(group)*(ch+6)),'#111');d=ImageDraw.Draw(im)
    for r,t in enumerate(group):
        e=next(e for e in cat.values() if e['title']==t)
        cap=cv2.VideoCapture(str(ROOT/'library/pinterest'/e['file']))
        y=r*(ch+6); n=len(e.get('usage_history') or [])
        d.text((4,y+4),f"{sheet+r+1}. {t}"[:60],font=font,fill='white')
        d.multiline_text((4,y+60),f"{e['native_size']}\n{e['duration']:.1f}s\nuses {n}",font=font,fill='#e0c9a8')
        for c,f in enumerate(FR):
            cap.set(cv2.CAP_PROP_POS_MSEC,f*e['duration']*1000);ok,fr=cap.read()
            if not ok: continue
            th=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)).resize((cw,ch))
            im.paste(th,(240+c*(cw+4),y)); d.text((244+c*(cw+4),y+ch-24),f"{f*e['duration']:.1f}s",font=font,fill='yellow')
        cap.release()
    im.save(P/f'review/candidates_{sheet//per+1}.jpg',quality=88)
print('ok')
