from pathlib import Path
import sys, cv2
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
P=Path(__file__).resolve().parent
collection=read_json(ROOT/'library/pinterest/catalog.json')
titles=['Warm lights over flowering vines and a bicycle', 'String lights above a courtyard at dusk', 'Crescent through a window and branches', 'Night rain beside illuminated green leaves', 'Pale flowers beside a house against the night sky', 'Wet night road beneath green trees and street lights', 'Small crescent through leaf silhouettes in purple dusk', 'Twin warm lamps against a deep blue night sky']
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

# Save full-native context and enlarged lower-frame details before any production approval.
folder=P/'native_audit';folder.mkdir(exist_ok=True)
for i,item in enumerate(items):
 cap=cv2.VideoCapture(item['path']);bottom=Image.new('RGB',(1440,790),'#111515');d=ImageDraw.Draw(bottom)
 for j,t in enumerate([0,5.]):
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,fr=cap.read();assert ok
  im=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB));im.save(folder/f'{i+1:02}_{j}_full.jpg',quality=98)
  roi=im.crop((0,int(im.height*.70),im.width,im.height));roi=roi.resize((1440,768),Image.Resampling.LANCZOS)
  # Native bottom half-width details, each enlarged2x, in a tall two-time audit sheet.
  roi.thumbnail((1440,370));bottom.paste(roi,(0,j*395+25));d.text((5,j*395+5),item['title']+f' {t}s bottom30percent',fill='white')
 cap.release();bottom.save(folder/f'{i+1:02}_bottom.jpg',quality=97)
print('Eight actual candidate motion/contact and native audits ready',flush=True)
