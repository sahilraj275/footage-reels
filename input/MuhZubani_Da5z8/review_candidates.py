from pathlib import Path
import sys, cv2
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
P=Path(__file__).resolve().parent
collection=read_json(ROOT/'library/pinterest/catalog.json')
titles=['Rainy street beneath green and pink flowering trees', 'Wet night road beneath green trees and street lights', 'Warm lamp behind pink flowers above an archway', 'Waterside bench beneath a warm lamp and hanging branches', 'Empty curved road beneath trees at night', 'Dark night sky framed by palms and green leaves', 'Pale flowers beside a house against the night sky', 'Small bonfire overlooking distant city lights']
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
items=[]
for page in range(2):
    canvas=Image.new('RGB',(1080,1450),'#151515');draw=ImageDraw.Draw(canvas)
    for row,title in enumerate(titles[page*4:page*4+4]):
        entry=next(e for e in collection['entries'].values() if e['title']==title)
        source=ROOT/'library/pinterest'/entry['file'];assert file_hash(source)==entry['sha256']
        cap=cv2.VideoCapture(str(source));times=[0,.3,.8,1.5,3,5]
        for col,t in enumerate(times):
            cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read();assert ok
            im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB));im.thumbnail((176,313))
            canvas.paste(im,(col*180,row*360+40));draw.text((col*180+3,row*360+20),f'{t:.1f}s',font=font,fill='white')
        cap.release();draw.text((3,row*360),title,font=font,fill='white')
        items.append(dict(title=title,path=str(source),sha256=entry['sha256'],native_size=entry['native_size'],
                          duration=entry['duration'],usage_history=entry['usage_history'],sample_times=times))
    canvas.save(P/f'candidates_{page+1}.jpg',quality=92)
write_json(P/'candidate_audit.json',dict(items=items,review_scope='Actual ordered source samples; production approval pending'))
print('Candidate samples ready',flush=True)
