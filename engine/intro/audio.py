"""Independent stereo buses. The picture cut and all fades share the 48 kHz clock."""
import subprocess
import wave
import numpy as np
from .footage import FPS, ROOT

RATE = 48000
SPF = RATE//FPS

def read(path, offset, count, pad=False):
    if offset < 0:
        raise ValueError('Audio offsets must be nonnegative')
    data = subprocess.check_output(['ffmpeg','-v','error','-ss',str(offset),'-i',str(path),
        '-map','0:a:0','-vn','-ar',str(RATE),'-ac','2','-t',str(count/RATE),'-f','f32le','-'])
    pcm = np.frombuffer(data,'<f4').reshape(-1,2)[:count].copy()
    if not len(pcm) or (not pad and len(pcm)<count-1):
        raise ValueError(f'Insufficient audio in {path} for {count/RATE}s from {offset}s')
    return np.pad(pcm,((0,count-len(pcm)),(0,0)))

def fade(pcm, samples, tail=False):
    if samples:
        view = pcm[::-1] if tail else pcm
        view[:samples] *= np.linspace(0,1,samples,dtype=np.float32)[:,None]

def mix(folder, template, job, intro_frames, main_frames, dest):
    cfg = template.get('audio',{}) | job.get('audio',{})
    split, length = intro_frames*SPF, main_frames*SPF
    def seconds(key,default):
        value=round(cfg.get(key,default)*RATE)
        if value<0:
            raise ValueError('Negative '+key)
        return value
    cross=seconds('crossfade',0) if split and length else 0
    edge=cfg.get('edge_fade',.012)
    fi=seconds('intro_fade_in',edge)
    fo=cross or seconds('intro_fade_out',edge)
    si=cross or seconds('song_fade_in',edge)
    so=seconds('song_fade_out',cfg.get('end_fade',.08))
    if (split and (fi+fo>split or cross>=split)) or (length and si+so>length+cross):
        raise ValueError('Fades exceed available audio')
    out=np.zeros((split+length,2),np.float32)
    def bus(path,key,offset,count,up,down,pad=False):
        gain=cfg.get(key,1)
        if not np.isfinite(gain) or gain<0:
            raise ValueError('Check gain')
        track=read(path,offset,count,pad)
        track*=gain
        fade(track,up)
        fade(track,down,True)
        return track
    continuous=template.get('kind')=='song_first'
    if continuous:
        if cross or job.get('intro_audio') or si+so>len(out):
            raise ValueError('Invalid song-first mix')
        out[:]=bus(ROOT/job['song'],'song_gain',job.get('song_in',0),len(out),si,so,bool(job.get('main_reel')))
    elif split:
        path=ROOT/job['intro_audio'] if job.get('intro_audio') else folder/cfg['file']
        out[:split]=bus(path,'intro_gain',cfg.get('intro_in',0),split,fi,fo,cfg.get('allow_padding',False))
    if length and not continuous:
        out[split-cross:]+=bus(ROOT/job['song'],'song_gain',job.get('song_in',0),length+cross,si,so)
    peak=max(1,float(np.abs(out).max())/.97)
    # The signature's fixed intro gain must not depend on a loud replacement song.
    song_trim=1.
    if not continuous and template.get('selected_hook') and not cross and length:
        song_trim=max(1,float(np.abs(out[split:]).max())/.97)
        out[split:]/=song_trim
        peak=max(1,float(np.abs(out[:split]).max())/.97)
    with wave.open(str(dest),'wb') as wav:
        wav.setparams((2,2,RATE,len(out),'NONE',''))
        wav.writeframes(np.rint(out*(32767/peak)).astype('<i2').tobytes())
    if continuous:
        return dict(rate=RATE,intro_end=split,song_start=0,overlap_samples=0,master_gain=1/peak,
                    song_trim=1,total_samples=len(out),fade_samples=[0,0,si,so],continuous_song=True)
    return dict(rate=RATE,intro_end=split,song_start=split-cross if length else None,
                overlap_samples=cross,master_gain=1/peak,song_trim=1/song_trim,total_samples=len(out),
                fade_samples=[fi if split else 0,fo if split else 0,si if length else 0,so if length else 0])
