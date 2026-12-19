from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
base=(ROOT/'engine/render_tujhe_sochen.py').read_text(encoding='utf-8').replace('TujheSochen_DgIvB',P.name)
a=base.index('SHOTS = ');b=base.index('\nPUSH',a)
base=base[:a]+"SHOTS = [(0.0, 'library_01.mp4', 1.0, 1.0, 0.5, 1.0), (8.4, 'library_02.mp4', 0.2, 1.0, 0.5, 0.85)]\nSQUARE_CROPS = {0: [0.0, 0.240625, 1.0, 0.803125], 1: [0.0, 0.240625, 1.0, 0.803125]}\nINTRO = 3.3"+base[b:]
base=base.replace('SAT = {0: 1.15}','SAT = {}')
a=base.index('# --- text layer');b=base.index('def decode_shot',a)
text_code='''# Reference-specific serif/emoji composition. Existing source grade and export stay intact.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CFG=json.loads(open(os.path.join(P,'composition.json'),encoding='utf-8').read())
GROUPS=CFG['groups']
LOOP_OUT, LOOP_IN = 0.0, 0.0

def ease(u):
    return u*u*(3-2*u)

def rgba_text(text,size):
    font=ImageFont.truetype(os.path.join(P,'fonts/times.ttf'),size)
    l,t,r,b=font.getbbox(text);im=Image.new('RGBA',(r-l+8,b-t+8))
    ImageDraw.Draw(im).text((4-l,4-t),text,font=font,fill=(255,255,255,255))
    return im,font,l,t

def sprites():
    result=[]
    for group in GROUPS:
        im,font,l,t=rgba_text(group['text'],40)
        spans=[];prefix=''
        for i,item in enumerate(group['words']):
            lo=0 if i==0 else round(4-l+font.getlength(prefix))
            prefix+=item['text']
            hi=im.width if i==len(group['words'])-1 else round(4-l+font.getlength(prefix+' '))
            spans.append((lo,hi,item['on']))
            prefix+=' '
        result.append(dict(kind='line',rgba=np.asarray(im).astype(np.float32)/255,x=round(W/2-im.width/2),y=round(969-im.height/2),spans=spans,start=group['start'],end=group['end']))
    title,_,_,_=rgba_text(':-One last qawwali before bed',36)
    speaker=Image.open(os.path.join(P,'assets/speaker.png')).convert('RGBA');speaker.thumbnail((42,42))
    combined=Image.new('RGBA',(speaker.width+6+title.width,max(speaker.height,title.height)))
    combined.alpha_composite(speaker,(0,(combined.height-speaker.height)//2));combined.alpha_composite(title,(speaker.width+6,(combined.height-title.height)//2))
    result.append(dict(kind='title',rgba=np.asarray(combined).astype(np.float32)/255,x=round(W/2-combined.width/2),y=round(960-combined.height/2)))
    heart=Image.open(os.path.join(P,'assets/heart.png')).convert('RGBA');heart.thumbnail((45,45))
    result.append(dict(kind='heart',rgba=np.asarray(heart).astype(np.float32)/255,x=round(W/2-heart.width/2),y=round(922.5-heart.height/2)))
    return result

def paste_rgba(x,e,opacity=1.,word_mask=None):
    rgba=e['rgba'];alpha=rgba[...,3]*opacity
    if word_mask is not None:alpha=alpha*word_mask
    h,w=alpha.shape;region=x[e['y']:e['y']+h,e['x']:e['x']+w]
    shadow=cv2.GaussianBlur(alpha,(0,0),1.2)*.35
    region*=1-shadow[...,None]
    region[:]=region*(1-alpha[...,None])+rgba[...,:3]*alpha[...,None]

def intro_effect(x,t):
    # Two restrained warm film-burn passes inside the approved square panel.
    for begin,end,color in [(.32,.92,(1.,.55,.08)),(2.43,2.98,(1.,.19,.025))]:
        if begin<=t<end:
            u=(t-begin)/(end-begin);amp=.65*np.sin(np.pi*u)
            horizontal=np.clip(1-np.arange(W)/W+u*.2,0,1)**1.5
            x[420:1500]=np.array(color,np.float32)[None,None,:]*horizontal[None,:,None]*amp

def text_at(x,t,els):
    if t<INTRO:
        paste_rgba(x,next(e for e in els if e['kind']=='title'));return
    paste_rgba(x,next(e for e in els if e['kind']=='heart'))
    for e in els:
        if e['kind']!='line' or not e['start']<=t<e['end']:continue
        mask=np.zeros(e['rgba'].shape[:2],np.float32)
        for lo,hi,on in e['spans']:
            if t+1e-6>=on:mask[:,lo:hi]=min(1.,(t-on)/.12)
        paste_rgba(x,e,word_mask=mask)

'''
base=base[:a]+text_code+base[b:]
a=base.index('    cw = min(sw,');b=base.index('    if one_frame is None:',a)
base=base[:a]+'''    box=SQUARE_CROPS[i]
    x0=round(box[0]*sw);y0=round(box[1]*sh);cw=round((box[2]-box[0])*sw);ch=round((box[3]-box[1])*sh)
    vf=f"crop={cw}:{ch}:{x0}:{y0},hqdn3d=0.8:0.8:0:0,scale={W}:{W}:flags=lanczos"
'''+base[b:]
base=base.replace('size = W * H * 3','size = W * W * 3').replace('reshape(H, W, 3)','reshape(W, W, 3)').replace('len(raw) != W * H * 3','len(raw) != W * W * 3')
a=base.index('                z = 1 + PUSH');b=base.index('                text_at(x, k / FPS, S)',a)
base=base[:a]+'''                x=np.zeros((H,W,3),np.float32)
                if k/FPS < INTRO:
                    intro_effect(x,k/FPS)
                else:
                    z=1+PUSH*ease(j/max(1,nfr-1))
                    M=cv2.getRotationMatrix2D((W/2,W/2),0,z)
                    img=cv2.warpAffine(src,M,(W,W),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
                    panel=img.astype(np.float32)/255
                    if SHOTS[i][5]!=1.:panel=panel**SHOTS[i][5]
                    x[420:1500]=looks.grade(panel,a.look,rng)
'''+base[b:]
base=base.replace('Tujhe Sochen: three approved Pinterest shots and spoken shayari','Wo Bhi Apne: approved square-panel reference composition')
(ROOT/'engine/render_wo_bhi_apne.py').write_text(base,encoding='utf-8')
print('Reference renderer authored; older renderers unchanged.')
