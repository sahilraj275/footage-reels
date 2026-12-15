"""Local template storage. Never transcode or modify a reference master."""
import json
import re
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
import cv2
import numpy as np
from .footage import ROOT, FPS
from . import audio

BASE = ROOT/'templates'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def write(folder,cfg):
    temp = folder/'template.json.tmp'
    temp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
    temp.replace(folder/'template.json')

def items():
    result={}
    for p in BASE.glob('*/template.json'):
        cfg=read(p)
        if cfg['id'] in result or cfg['id']=='none' or cfg['version']!=1:
            raise ValueError(f'Invalid or duplicate template ID in {p}')
        result[cfg['id']]=(p.parent,cfg)
    return result

def probe(path):
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
    video=next((s for s in streams if s['codec_type']=='video' and not s['disposition']['attached_pic']),None)
    if not video:
        raise ValueError('No video stream')
    return float(video['duration']),any(s['codec_type']=='audio' for s in streams)

def detect(path):
    """Rank persistent shot changes over short flashes. Clock is the export frame grid."""
    duration,has_audio=probe(path)
    seconds=min(30,duration)
    data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(path),
        '-t',str(seconds),'-an','-vf','fps=30,scale=48:80','-pix_fmt','rgb24','-f','rawvideo','-'])
    x=np.frombuffer(data,np.uint8).reshape(-1,80,48,3).astype(np.float32)
    d=np.abs(np.diff(x,axis=0)).mean((1,2,3))
    candidates=[]
    for k in np.flatnonzero(d>8)+1:
        if k<8 or k+5>=len(x):
            continue
        before=np.median(x[max(0,k-24):k],axis=0)
        after=np.median(x[k:k+21],axis=0)
        change=np.abs(before-after).mean()
        stable=np.median(np.abs(x[k:k+18]-x[k]).mean((1,2,3)))
        score=float(min(d[k-1],change*1.25)*np.exp(-stable/32)/(1+k/550))
        if after.std()>20 and before.std()<18:
            score*=1.8
        candidates.append((score,int(k)))
    ranked=[]
    for score,k in sorted(candidates,reverse=True):
        if all(abs(k-j)>8 for _,j in ranked):
            ranked.append((score,k))
        if len(ranked)==5:
            break
    score,k=ranked[0] if ranked else (0,max(1,round(min(duration/3,3)*FPS)))
    return dict(seconds=k/FPS,duration=duration,has_audio=has_audio,
                confidence='review' if score<25 else 'likely',
                candidates=[round(j/FPS,4) for _,j in ranked])

def thumbnail(path,seconds):
    return subprocess.check_output(['ffmpeg','-v','error','-ss',str(max(0,seconds)),
        '-i',str(path),'-frames:v','1','-vf','scale=108:192:force_original_aspect_ratio=decrease,pad=108:192:(ow-iw)/2:(oh-ih)/2',
        '-f','image2pipe','-c:v','png','-'])

def unique(name):
    if not name.strip():
        raise ValueError('Enter a name')
    return (re.sub('[^a-z0-9]+','-',name.lower()).strip('-')[:42] or 'intro')+'-'+uuid.uuid4().hex[:8]

def prepare(folder,cfg,seconds,replacement=None):
    video=folder/cfg['video']
    total,sound=probe(video)
    frames=round(seconds*FPS)
    if not 1<=frames<=round(total*FPS):
        raise ValueError(f'Choose an end within {total:.3f} seconds')
    if replacement:
        local='soundtrack'+Path(replacement).suffix.lower()
        shutil.copyfile(replacement,folder/local)
        cfg['audio_source']=local
    if not sound and not cfg.get('audio_source'):
        raise ValueError('This MP4 needs a separate audio file')
    source=folder/cfg.get('audio_source',cfg['video'])
    cfg['duration']=frames/FPS
    pcm=audio.read(source,0,frames*audio.SPF)
    import wave
    with wave.open(str(folder/'intro.wav'),'wb') as wav:
        wav.setparams((2,2,audio.RATE,0,'NONE',''))
        wav.writeframes(np.rint(np.clip(pcm,-1,1)*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-y','-v','error','-threads','2','-i',str(video),'-i',str(folder/'intro.wav'),
        '-map','0:v:0','-map','1:a:0','-t',str(cfg['duration']),'-vf',
        'fps=30,scale=trunc(iw*sar/2)*2:ih,setsar=1,scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2',
        '-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-threads','2',
        '-c:a','aac','-b:a','192k',str(folder/'preview.mp4')],check=True)
    (folder/'thumbnail.png').write_bytes(thumbnail(folder/'preview.mp4',max(0,(frames//2-1)/FPS)))
    write(folder,cfg)

def add(path,name,seconds=None,replacement=None):
    path=Path(path)
    if path.suffix.lower()!='.mp4':
        raise ValueError('Select an MP4')
    key=unique(name)
    BASE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BASE.parent) as tmp:
        staged=Path(tmp)/key
        staged.mkdir()
        shutil.copyfile(path,staged/'source.mp4')
        cfg=dict(id=key,name=name,version=1,kind='reference',preview='preview.mp4',
                 video='source.mp4',audio={'file':'intro.wav','intro_gain':1,'crossfade':0})
        prepare(staged,cfg,detect(path)['seconds'] if seconds is None else seconds,replacement)
        staged.rename(BASE/key)
    return key

def duplicate(key,name):
    folder,cfg=items()[key]
    new=unique(name)
    with tempfile.TemporaryDirectory(dir=BASE.parent) as tmp:
        staged=Path(tmp)/new
        shutil.copytree(folder,staged)
        cfg.update(id=new,name=name,protected=False)
        write(staged,cfg)
        staged.rename(BASE/new)
    return new

def archive(key):
    folder,cfg=items()[key]
    if cfg.get('protected'):
        raise ValueError('Duplicate this protected preset before editing')
    trash=BASE.parent/'.intro-archive'
    trash.mkdir(exist_ok=True)
    dest=trash/(folder.name+'-'+uuid.uuid4().hex[:10])
    folder.rename(dest)
    return dest

def edit(key,name,seconds=None,replacement=None,title=None):
    folder,cfg=items()[key]
    if cfg.get('protected'):
        raise ValueError('Duplicate this protected preset before editing')
    if not name.strip():
        raise ValueError('Enter a name')
    cfg['name']=name
    if seconds is None and not replacement and title is None:
        write(folder,cfg)
        return
    with tempfile.TemporaryDirectory(dir=BASE.parent) as tmp:
        staged=Path(tmp)/folder.name
        shutil.copytree(folder,staged)
        if cfg.get('kind')=='reference':
            prepare(staged,cfg,seconds if seconds is not None else cfg['duration'],replacement)
        else:
            from render_intro import configure,render
            changes={'duration':cfg['duration'] if seconds is None else seconds}
            if title is not None:
                changes['text']=title
            _,spec,n=configure({'template':key,'intro':changes})
            if cfg.get('kind')=='song_first':
                if replacement:
                    raise ValueError('Choose a main song instead of an intro track.')
                hook=spec['selected_hook']
                cfg.update(demo_hook=dict(text=hook['text'],accent=hook['accent']),duration=n/FPS)
            else:
                cfg.update(words=spec['words'],duration=n/FPS)
            job={'template':key,'intro':changes}
            if replacement:
                local='soundtrack'+Path(replacement).suffix.lower()
                shutil.copyfile(replacement,staged/local)
                cfg['audio']['file']=local
                job['intro_audio']=str(staged/local)
            render(job,staged/'new.mp4',True)
            (staged/'new.mp4').replace(staged/cfg['preview'])
            (staged/'new.render.json').unlink()
            (staged/'thumbnail.png').write_bytes(thumbnail(staged/cfg['preview'],n//2/FPS))
            write(staged,cfg)
        old=archive(key)
        try:
            staged.rename(folder)
        except Exception:
            old.rename(folder)
            raise
