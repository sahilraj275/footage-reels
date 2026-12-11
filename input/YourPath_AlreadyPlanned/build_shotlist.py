"""Background-only shotlist stills; no video render or screen automation."""
from pathlib import Path
import importlib.util,subprocess,io,json,hashlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[2]
P=Path(__file__).resolve().parent
OUT=P/'shotlist_review';OUT.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('approved_signature',ROOT/'input/RainQuote_OneShot/build_sheet_v2.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
sys.path.insert(0,str(ROOT/'engine'));import looks
SOURCE=P/'footage/pixabay/pixabay_134383.mp4'
LINES=['Your path is already planned','Stop stressing']
TIMES=[0.0,10.5,20.8]

def main():
    overlay=Image.new('RGBA',(1080,1920))
    # Same approved signature lettering, stroke/slant/gold. Long first line has
    # room to remain readable rather than being squeezed to the old short width.
    f=ImageFont.truetype(str(m.FONT),86)
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    widths=[660,round(660*d.textlength(LINES[1],font=f)/d.textlength(LINES[0],font=f))]
    for line,width,y in zip(LINES,widths,[235,303]):
        word=m.script_line(line,width)
        overlay.alpha_composite(word,((1080-word.width)//2,y))
    overlay.save(OUT/'quote_overlay.png')
    frames=[]
    for t in TIMES:
        raw=subprocess.run(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t),
            '-i',str(SOURCE),'-map','0:v:0','-frames:v','1',
            '-vf','crop=1215:2160:1312:0,scale=1080:1920:flags=lanczos',
            '-f','image2pipe','-c:v','png','-'],capture_output=True,check=True).stdout
        native=Image.open(io.BytesIO(raw)).convert('RGB')
        graded=looks.grade(np.asarray(native).astype(np.float32)/255,'moody_cinema',np.random.default_rng(7))
        plate=Image.fromarray(np.uint8(np.clip(graded,0,1)*255))
        still=Image.alpha_composite(plate.convert('RGBA'),overlay).convert('RGB')
        still.save(OUT/f'shot_{t:.1f}.jpg',quality=96,subsampling=0);frames.append(still)
    frames[0].resize((390,693),Image.Resampling.LANCZOS).save(OUT/'phone_preview.jpg',quality=97)
    sheet=Image.new('RGB',(1420,1040),(15,18,17));d=ImageDraw.Draw(sheet)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',28)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18)
    d.text((32,24),'YOUR PATH IS ALREADY PLANNED  /  ONE SHOT',font=title,fill=(233,222,202))
    d.text((32,68),'Gentle breeze, warm light, quiet background. Same gold handwriting as the rain reel.',font=small,fill=(166,174,168))
    for i,(t,im) in enumerate(zip(TIMES,frames)):
        x=20+i*470;sheet.paste(im.resize((450,800),Image.Resampling.LANCZOS),(x,118))
        d.text((x+8,936),f'SAME SHOT  /  {t:.1f}s',font=small,fill=(229,185,97))
    d.text((28,990),'SHOTLIST REVIEW ONLY  |  Full 21.11s audio  |  One continuous shot; quote stays visible',font=small,fill=(166,174,168))
    sheet.save(OUT/'Shotlist_YourPath_AlreadyPlanned.jpg',quality=97,subsampling=0)
    candidate=json.loads((P/'footage/reviews/S01/pixabay_134383/candidate.json').read_text(encoding='utf-8'))
    state={'date':'2026-12-07','status':'SHOTLIST_PENDING_USER_APPROVAL','source_id':'pixabay:134383',
        'source_url':candidate.get('source_url'),'creator':candidate.get('author') or candidate.get('creator'),
        'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'audio_duration':21.108345,'audio_identity':'unverified; quote supplied by user is the only display text',
        'quote':'\n'.join(LINES),'font':'Same Freehand Signature, thin compressed right-slanted treatment from approved previous reel',
        'gold_rgb':[229,185,97],'line_widths':widths,'line_top_y':[235,303],
        'source_in':0.0,'speed':1.0,'crop_command':'crop=1215:2160:1312:0,scale=1080:1920:flags=lanczos',
        'visual_review':'Actually inspected five source/crop pairs and all18 ordered motion tiles. Coherent real grass/seed heads, gradual breeze, static camera, no visible text/watermark or artificial scene signs. Proposed source only; not final-approved.',
        'video_rendered':False,'background_only':True,'next':'Wait for user shot/image approval before any final render.'}
    (P/'shotlist_state.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
    (P/'shotlist.txt').write_text('YOUR PATH IS ALREADY PLANNED\n\n00:00-00:21.11 — ONE continuous shot. Close view of sunlit foxtail grasses swaying gently in a light breeze, soft dark foliage behind them. Static camera, natural movement only.\n\nQUOTE (fixed in full throughout):\nYour path is already planned\nStop stressing\n\nTEXT: same fine, flat, right-slanted Freehand Signature in gold229/185/97 as the approved rain reel; placed in the clear upper area above the seed heads.\n\nFEEL: safe, quiet and unhurried. The grass bends with the breeze without fighting it, supporting the reassurance of the quote.\n\nSOURCE: '+str(state['source_url'])+'\n\nFull supplied audio preserved. Source/shot approval pending; no final video or sync.\n',encoding='utf-8')
    print(OUT/'Shotlist_YourPath_AlreadyPlanned.jpg')

if __name__=='__main__':main()
