"""Readable handwriting revision; same source, crop, grade and audio plan."""
from pathlib import Path
import sys,json,hashlib,subprocess,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path.insert(0,str(ROOT/'engine'));import looks
OUT=P/'font_review_v2';OUT.mkdir(exist_ok=True)
FONT=Path('C:/Windows/Fonts/segoepr.ttf')
LINES=['Your path is','already planned','Stop stressing']
TIMES=[0.,10.5,20.8];COLOR=(244,210,142)

def main():
    state=json.loads((P/'shotlist_state.json').read_text(encoding='utf-8'))
    source=Path(state['source'])
    scale=3;font=ImageFont.truetype(str(FONT),72*scale)
    ink=Image.new('RGBA',(1080*scale,1920*scale));d=ImageDraw.Draw(ink)
    for line,y in zip(LINES,[470,582,726]):
        box=d.textbbox((0,0),line,font=font)
        width=d.textlength(line,font=font)
        d.text(((1080*scale-width)/2,y*scale-box[1]),line,font=font,fill=(*COLOR,255))
    ink=ink.resize((1080,1920),Image.Resampling.LANCZOS)
    shadow=Image.new('RGBA',ink.size,(0,0,0,0));shadow.putalpha(ink.getchannel('A').point(lambda x:int(x*.65)).filter(ImageFilter.GaussianBlur(3)))
    overlay=Image.alpha_composite(shadow,ink);overlay.save(OUT/'quote_overlay.png')
    frames=[]
    for t in TIMES:
        raw=subprocess.run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t*.85),'-i',str(source),'-map','0:v:0','-frames:v','1','-vf','scale=1080:1920:flags=lanczos','-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
        native=Image.open(io.BytesIO(raw)).convert('RGB')
        grade=looks.grade(np.asarray(native).astype(np.float32)/255,'moody_cinema',np.random.default_rng(7))
        plate=Image.fromarray(np.uint8(np.clip(grade,0,1)*255)).convert('RGBA')
        still=Image.alpha_composite(plate,overlay).convert('RGB');frames.append(still)
        still.save(OUT/f'shot_{t:.1f}.jpg',quality=96,subsampling=0)
    frames[0].resize((390,693),Image.Resampling.LANCZOS).save(OUT/'phone_preview.jpg',quality=97)
    sheet=Image.new('RGB',(1420,1040),(15,18,17));d=ImageDraw.Draw(sheet)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    d.text((32,24),'YOUR PATH IS ALREADY PLANNED / CLEARER HANDWRITING',font=title,fill=(233,222,202))
    d.text((32,68),'Same street-lamp shot. Fuller letters, three short lines, soft gold against clear dark sky.',font=small,fill=(166,174,168))
    for i,(t,im) in enumerate(zip(TIMES,frames)):
        x=20+i*470;sheet.paste(im.resize((450,800),Image.Resampling.LANCZOS),(x,118))
        d.text((x+8,936),f'SAME SHOT / {t:.1f}s',font=small,fill=COLOR)
    d.text((28,990),'FONT REVIEW ONLY | Full quote stays visible | Full 21.11s audio',font=small,fill=(166,174,168))
    sheet.save(OUT/'StreetLamp_Font_Review.jpg',quality=97,subsampling=0)
    state.update(status='FONT_REVISION_PENDING_USER_APPROVAL',shot_user_feedback='it is good',font_feedback='quote is hard to read improve the font style',font='Segoe Print Regular, natural letter proportions, no compression or artificial slant',font_path=str(FONT),font_sha256=hashlib.sha256(FONT.read_bytes()).hexdigest(),font_size=72,gold_rgb=list(COLOR),display_lines=LINES,line_top_y=[470,582,726],quote='Your path is already planned\nStop stressing',next='User review of revised typography before final video',video_rendered=False)
    state.pop('line_widths',None);state.pop('text_size_note',None);state.pop('delivery_review',None)
    (OUT/'review_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    print(OUT/'StreetLamp_Font_Review.jpg')

if __name__=='__main__':main()
