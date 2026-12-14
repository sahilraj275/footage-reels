"""Reusable film plates, literal reference glyphs, and fixed-position word reveals."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor
from .footage import W,H,ROOT,FPS

def ink(word,folder):
    if word.get('emoji'):
        from .signature import emoji_image
        return emoji_image(word['text'],word['size'])
    if word.get('mask'):
        im = Image.open(folder/word['mask']).convert('L')
        im = im.crop(im.getbbox())
        return im.resize(tuple(round(v*1.5) for v in im.size),Image.Resampling.LANCZOS)
    font = ImageFont.truetype(str(ROOT/word['font']),word['size']*2)
    box = font.getbbox(word['text'])
    im = Image.new('L',(max(2,box[2]-box[0]),max(2,box[3]-box[1])))
    ImageDraw.Draw(im).text((-box[0],-box[1]),word['text'],font=font,fill=255)
    return im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)

def layout(words,style,folder):
    masks = [ink(w,folder) for w in words]
    gap = style.get('gap',12)
    width = sum(m.width for m in masks)+gap*(len(words)-1)
    scale = min(1,W*style.get('max_width',.90)/max(1,width))
    x = round(W*style['x']-width*scale/2)
    for m,w in zip(masks,words):
        size = (max(1,round(m.width*scale)),max(1,round(m.height*scale)))
        m = m.resize(size,Image.Resampling.LANCZOS)
        y = round(H*style['y']-m.height/2)
        if x<0 or y<0 or x+m.width>W or y+m.height>H:
            raise ValueError(f"Text outside frame: {w['text']}")
        pixels=np.asarray(m,np.float32)
        if m.mode=='RGBA':
            yield x,y,pixels[:,:,3:4]/255,pixels[:,:,:3],w
        else:
            yield x,y,pixels[:,:,None]/255,np.array(ImageColor.getrgb(w['color']),np.float32),w
        x += m.width+round(gap*scale)

def paint(rgb,items,t,shadow=False):
    for x,y,mask,color,w in items:
        elapsed = t-w['start']
        if elapsed<0:
            continue
        a = mask*min(1,elapsed/w['fade'] if w['fade'] else 1)
        h,b = mask.shape[:2]
        if shadow and y+h+3<=H:
            patch = rgb[y+3:y+3+h,x:x+b]
            halo=cv2.GaussianBlur(cv2.dilate(a[:,:,0],np.ones((3,3),np.uint8)),(9,9),1.65)
            patch[:] = patch*(1-.85*halo[:,:,None])
        patch = rgb[y:y+h,x:x+b]
        patch[:] = patch*(1-a)+color*a

def title(folder,template,count):
    style = template['animation']
    fx = template['transition']
    if fx['effect'] not in ('film','cut'):
        raise ValueError('Unknown transition')
    items = list(layout(template['words'],style,folder))
    base = np.full((H,W,3),ImageColor.getrgb(style['background']),np.uint8)
    for i in range(count):
        k = int(i*style['frames']/count)
        if fx['effect']=='film' and any(a<=k<=b for a,b in fx['ranges']):
            file = folder/fx['pattern'].format(frame=k)
            plate = cv2.imread(str(file))
            if plate is None:
                raise FileNotFoundError(file)
            rgb = cv2.resize(cv2.cvtColor(plate,cv2.COLOR_BGR2RGB),(W,H),interpolation=cv2.INTER_CUBIC)
        else:
            rgb = base.copy()
        paint(rgb,items,k)
        yield rgb

def lyrics(job):
    default = dict(font='C:/Windows/Fonts/BASKVILL.TTF',size=45,x=.5,y=.473,
                   color='#ffffff',gap=12,fade=.13)
    for line in job.get('lyrics',[]):
        style = default | job.get('style',{}) | line
        if style['font'].lower().endswith('baskvill.ttf'):
            if any(0x900<=ord(c)<=0x97f for c in line['text']):
                style['font']='C:/Windows/Fonts/Nirmala.ttc'
            elif any(0x600<=ord(c)<=0x6ff for c in line['text']):
                style['font']='C:/Windows/Fonts/arial.ttf'
        tokens = line['text'].split()
        times = line['on']
        if not tokens or len(tokens)!=len(times) or times!=sorted(times) or times[0]<0 or times[-1]>=line['end']:
            raise ValueError('Supply one ordered onset per lyric word before the line end')
        # Wrap into balanced lines before shrinking type on longer subtitles.
        import textwrap
        rows=textwrap.wrap(line['text'],width=style.get('wrap',34),break_long_words=False,break_on_hyphens=False)
        rtl=any(0x600<=ord(c)<=0x6ff for c in line['text'])
        offset=0
        for idx,row in enumerate(rows):
            part=row.split()
            local=style | dict(y=style['y']+(idx-(len(rows)-1)/2)*style['size']*1.3/H)
            words=[local | dict(text=s,start=t) for s,t in zip(part,times[offset:])]
            yield times[offset],line['end'],list(layout(words[::-1] if rtl else words,local,ROOT))
            offset+=len(part)
