"""Offline beat analysis, lyric import and local alignment."""
import re
import subprocess
import numpy as np
from .footage import ROOT,FPS

def samples(path,start,length):
    if start<0 or length<=0:
        raise ValueError('Check song start and length')
    raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(ROOT/path),
        '-vn','-ac','1','-ar','16000','-t',str(length),'-f','f32le','-'])
    return np.frombuffer(raw,'<f4').copy()

def beats(path,start=0,length=30):
    from scipy.signal import correlate,find_peaks,stft
    from scipy.ndimage import median_filter
    x=samples(path,start,length)
    if len(x)<16000:
        raise ValueError('Use at least one second for beat analysis')
    f,t,z=stft(x,16000,nperseg=1024,noverlap=864)
    spec=np.log1p(500*abs(z[f<7500]))
    flux=np.maximum(0,np.diff(spec,axis=1)).mean(0)
    flux=np.maximum(0,flux-median_filter(flux,21))
    peaks=find_peaks(flux,distance=15,prominence=np.std(flux)*.6)[0]
    if len(peaks)<2:
        raise ValueError('No reliable pulse. Enter cut times manually.')
    ac=correlate(flux,flux)[len(flux)-1:]
    lags=np.arange(30,min(len(ac),101))
    period=int(lags[np.argmax(ac[lags]*np.exp(-.45*np.log(lags/52)**2))])
    phase=max(range(period),key=lambda i:sum(flux[i::period]))
    times=[]
    for center in range(phase,len(flux),period):
        near=peaks[abs(peaks-center)<=period*.22]
        if len(near):
            center=int(near[np.argmax(flux[near])])
        stamp=round(start+center*.01,4)
        if stamp<start+length and (not times or stamp-times[-1]>.2):
            times.append(stamp)
    return dict(bpm=round(6000/period,2),times=times)

def plan(job,n):
    j=job.copy()
    cross=j.get('audio',{}).get('crossfade',0) if n else 0
    if j.get('transition_beat') is not None:
        j['song_in']=round(j['transition_beat']-cross,6)
        if j['song_in']<0:
            raise ValueError('Select a later beat or reduce the crossfade')
    if j.get('auto_beats') and 'beats' not in j:
        start=j.get('song_in',0)+cross
        grid=beats(j['song'],start,j['duration'])
        step=int(j.get('beats_per_cut',4))
        if step<1:
            raise ValueError('Use at least one beat per cut')
        markers=[v for v in grid['times'] if v>start+.15]
        j['detected']=grid
        j['beats']=[round(v-j.get('song_in',0),5) for v in markers[step-1::step]
                    if v<start+j['duration']-.5/FPS]
    return j

def stamp(value):
    fields=value.replace(',','.').split(':')
    return sum(float(v)*60**i for i,v in enumerate(reversed(fields)))

def line(text,a,b,times=None):
    tokens=text.split()
    if not tokens or b<=a:
        raise ValueError('Check lyric text and interval')
    if times is None:
        weights=np.array([max(2,len(w)) for w in tokens])
        times=a+(b-a)*np.r_[0,weights.cumsum()[:-1]]/weights.sum()
    return dict(text=' '.join(tokens),on=[round(float(v),4) for v in times],end=round(b,4))

def subtitles(path,start,length):
    raw=path.read_text(encoding='utf-8-sig').replace('\r','')
    rows=[]
    if path.suffix.lower()=='.srt':
        for part in re.split(r'\n\s*\n',raw.strip()):
            m=re.search(r'([\d:,\.]+)\s*-->\s*([\d:,\.]+)[^\n]*\n(.*)',part,re.S)
            if m:
                rows.append((stamp(m[1]),stamp(m[2]),re.sub('<[^>]+>','',m[3])))
    else:
        offset=re.search(r'\[offset:([+-]?\d+)\]',raw,re.I)
        shift=int(offset[1])/1000 if offset else 0
        entries=[]
        for text in raw.splitlines():
            for ts in re.findall(r'\[(\d+:\d+(?:\.\d+)?)\]',text):
                entries.append((stamp(ts)+shift,re.sub(r'\[[^\]]+\]|<[^>]+>','',text).strip()))
        entries.sort()
        for i,(a,text) in enumerate(entries):
            rows.append((a,entries[i+1][0] if i+1<len(entries) else a+5,text))
    result=[line(text,max(0,a-start),min(length,b-start)) for a,b,text in rows
            if text.strip() and min(b,start+length)>max(start,a)]
    if not result:
        raise ValueError('No lyric cues in this song interval')
    return result

def align(path,start,length,plain='',language=None):
    from faster_whisper import WhisperModel
    model=WhisperModel('base',device='cpu',compute_type='int8',cpu_threads=3,local_files_only=True)
    segments,_=model.transcribe(samples(path,start,length),word_timestamps=True,language=language or None,
                                initial_prompt=plain[:300] or None,beam_size=3,condition_on_previous_text=False)
    words=[w for seg in segments for w in seg.words if w.word.strip() and w.start<length]
    if not words:
        raise ValueError('No vocals recognized. Try LRC or SRT.')
    lines=[s.strip() for s in plain.splitlines() if s.strip()]
    if not lines:
        lines=[' '.join(w.word.strip() for w in words[i:i+5]) for i in range(0,len(words),5)]
    count=sum(len(s.split()) for s in lines)
    # Map user spellings or transliterations to the recognized vocal timing.
    end=min(length,max(words[-1].end,words[-1].start+.2))
    ticks=np.interp(np.linspace(0,len(words),count+1),np.arange(len(words)+1),
                    [w.start for w in words]+[end])
    output=[]
    i=0
    for text in lines:
        j=i+len(text.split())
        if ticks[j]>ticks[i]:
            output.append(line(text,ticks[i],ticks[j],np.minimum(ticks[i:j],ticks[j]-.001).clip(0)))
        i=j
    return output
