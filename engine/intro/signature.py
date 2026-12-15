"""Signature title policy. Codex authors and ranks hooks from the selected passage."""
from pathlib import Path
from difflib import SequenceMatcher
import hashlib
import json
import re
import tempfile
import unicodedata
from datetime import datetime,timezone
from functools import lru_cache
from PIL import Image
from .footage import ROOT,W

POLICY=json.loads((ROOT/'config/intro_defaults.json').read_text(encoding='utf-8-sig'))
DEFAULT=POLICY['template']
HISTORY=ROOT/POLICY['history']
BASE=r'[\U0001F300-\U0001FAFF\u2600-\u27BF]'
GLYPH=BASE+r'\ufe0f?[\U0001F3FB-\U0001F3FF]?'
EMOJI=re.compile(GLYPH+r'(?:\u200d'+GLYPH+r')*')
STOP=set('ab bhi hai hain tha thi the ho toh to tum se us ko ke ka ki mein pe aur ek hi main aaj kya par tak nahi mujhe phir tu'.split())

def template_id(job):
    if 'template' in job:
        return job['template']
    # Keep pre-adaptive saved shortlists and standalone title-only calls replayable.
    options=(job.get('signature') or {}).get('candidates',[])
    if (job.get('intro_audio') or job.get('audio',{}).get('crossfade')
            or (options and not any('style' in row for row in options))
            or not (job.get('song') or job.get('main_reel'))):
        return DEFAULT
    return POLICY['new_reel_template']


def normalize(text):
    text=unicodedata.normalize('NFKC',text).casefold()
    return ' '.join(re.findall('[a-z0-9]+',text))

def similar(a,b):
    x,y=normalize(a),normalize(b)
    return x==y or SequenceMatcher(None,x,y).ratio()>=.87 or (
        len(x.split())>=4 and set(x.split())==set(y.split()))

def history():
    return [json.loads(p.read_text(encoding='utf8')) for p in sorted(HISTORY.glob('*.json'))]

def split(text):
    text=text.strip()
    found=list(EMOJI.finditer(text))
    if len(found)!=1 or found[0].end()!=len(text):
        raise ValueError('Use exactly one emoji at the end of the hook')
    body=text[:found[0].start()].strip()
    if not re.fullmatch(r"[A-Za-z0-9\s.,!?'’…:—\-]+",body) or not normalize(body):
        raise ValueError('Use Roman Hindi or Urdu and a single final emoji')
    return body.split(),found[0].group()

def accent_at(tokens,accent):
    keys=[normalize(s) for s in tokens]
    if accent:
        key=normalize(accent)
        if not key or key not in keys:
            raise ValueError('The accent must match a word in the hook')
        return keys.index(key)
    return max(range(len(keys)),key=lambda i:(keys[i] not in STOP,len(keys[i]),-i))

@lru_cache(maxsize=64)
def emoji_image(glyph,size):
    if not EMOJI.fullmatch(glyph):
        raise ValueError('Expected one emoji')
    from html_text import render
    key=hashlib.sha256(glyph.encode()).hexdigest()
    cache=ROOT/'.cache'/'intro-emoji'
    cache.mkdir(parents=True,exist_ok=True)
    path=cache/(key+'.png')
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            try:
                image=render([dict(text=glyph,font=POLICY['emoji_font'],size=112,pad=0)],tmp)[0]
            except (AssertionError, OSError):
                # Local colour font fallback when Edge exits without writing the sprite.
                from PIL import ImageDraw,ImageFont
                if len(glyph.rstrip('\ufe0f')) != 1:
                    raise
                canvas=Image.new('RGBA',(320,320))
                font=ImageFont.truetype(POLICY['emoji_font'],112)
                ImageDraw.Draw(canvas).text((70,70),glyph,font=font,embedded_color=True)
                if not canvas.getbbox():
                    raise
                image=canvas.crop(canvas.getbbox())
            if image.width>image.height*2:
                raise ValueError('Choose an emoji supported by the installed font')
            saved=Path(tmp)/'glyph.png'
            image.save(saved)
            saved.replace(path)
    with Image.open(path) as image:
        scale=size/max(image.size)
        return image.convert('RGBA').resize(tuple(round(d*scale) for d in image.size),Image.Resampling.LANCZOS)

def words(template,text,accent=None):
    tokens,glyph=split(text)
    idx=accent_at(tokens,accent)
    slots=template['words']
    output=[]
    # Reuse the four existing reveal cues, grouping longer phrases onto the same cues.
    for i,token in enumerate(tokens):
        phase=round(3*i/max(1,len(tokens)-1))
        look=slots[POLICY['accent_slot']] if i==idx else slots[[0,0,2,3][phase]]
        cue=slots[phase]
        word=dict(look,text=token,start=cue['start'],fade=cue['fade'])
        if token!=look['text']:
            word.pop('mask',None)
        output.append(word)
    last=slots[-1]
    output.append(dict(text=glyph,emoji=True,size=round(last['size']*.86),color='#ffffff',
                       start=last['start'],fade=last['fade']))
    return output

def fits(template,entry):
    from .visual import ink
    items=words(template,entry['text'],entry.get('accent'))
    width=sum(w['size'] if w.get('emoji') else ink(w,ROOT).width for w in items)
    width+=template['animation']['gap']*(len(items)-1)
    return width<=W*template['animation']['max_width']

def resolve(job,template):
    """Only choose among contextual candidates supplied for this reel. Never recycle a bank."""
    block=job.get('signature') or {}
    override=job.get('intro',{})
    manual=block.get('manual')
    if block and override.get('text'):
        manual=dict(text=override['text'],accent=override.get('accent'))
    if block and not manual and not block.get('candidates'):
        raise ValueError('Add five contextual candidates or a manual hook')
    prior=history()
    if manual:
        selected=manual
    elif block.get('candidates'):
        options=block['candidates']
        if len(options)!=POLICY['candidates'] or not block.get('meaning') or not block.get('reel_id'):
            raise ValueError('Provide the reel ID, lyric meaning and five ranked candidates')
        styles=template.get('hook_styles')
        if styles and (not template.get('adaptive_frames') or any('style' in option for option in options)):
            for option in options:
                if option.get('style') not in styles:
                    raise ValueError('Label each song-first hook with a supported style')
                if option['style']=='lyric_reply' and not block.get('reply'):
                    raise ValueError('Identify the answering lyric in signature.reply')
        viable=[]
        for i,entry in enumerate(options):
            tokens,_=split(entry['text'])
            accent_at(tokens,entry['accent'])
            if not 4<=len(tokens)<=9 or any(similar(entry['text'],x['text']) for x in options[:i]):
                raise ValueError('Write five distinct, concise hooks of 4–9 words')
            if normalize(entry['text']) in normalize(block.get('passage','')):
                raise ValueError('Paraphrase the feeling instead of quoting the passage')
            if any(similar(entry['text'],x['text']) and x['reel_id']!=block['reel_id'] for x in prior):
                continue
            if fits(template,entry):
                viable.append(entry)
        if not viable:
            raise ValueError('Write fresh, shorter hooks. None fit the original type size and history.')
        selected=max(viable,key=lambda x:(x['score'],x.get('breakdown',{}).get('lyrics',0),
                                           x.get('breakdown',{}).get('relatability',0)))
    elif override.get('text') and (EMOJI.search(override['text']) or override.get('accent')):
        selected=dict(text=override['text'],accent=override.get('accent'))
        manual=selected
    else:
        return None
    tokens,glyph=split(selected['text'])
    index=accent_at(tokens,selected.get('accent'))
    if not fits(template,selected):
        raise ValueError('Shorten the hook to keep the signature font sizes')
    return dict(text=' '.join(tokens)+' '+glyph,accent=normalize(tokens[index]),emoji=glyph,
                reel_id=block.get('reel_id') or job.get('main_reel') or job.get('song') or 'manual',
                meaning=block.get('meaning',''),manual=bool(manual))

def record(entry,output):
    if not entry:
        return
    HISTORY.mkdir(parents=True,exist_ok=True)
    key=hashlib.sha256((entry['reel_id']+'\n'+normalize(entry['text'])).encode()).hexdigest()
    path=HISTORY/(key+'.json')
    if path.exists():
        return
    row=dict(entry,output=str(output),created=datetime.now(timezone.utc).isoformat())
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=HISTORY,delete=False) as tmp:
        json.dump(row,tmp,ensure_ascii=False,indent=2)
    Path(tmp.name).replace(path)
