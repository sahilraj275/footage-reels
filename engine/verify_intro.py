"""Check decoded video timing and AAC alignment against each unmixed input."""
import json
from pathlib import Path
import sys
import subprocess
import numpy as np
from render_intro import audio,load,configure,ROOT

def probe(path):
    result = subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)])
    return json.loads(result)['streams']

def alignment(actual,expected):
    a=actual.mean(1).astype(float)
    b=expected.mean(1).astype(float)
    if min(np.linalg.norm(a),np.linalg.norm(b))<1e-6:
        return {'silent':True,'peak':float(abs(a).max())}
    size=1<<(len(a)*2-1).bit_length()
    corr=np.fft.irfft(np.fft.rfft(a,size)*np.fft.rfft(b,size).conj(),size)
    lag=int(corr.argmax())
    if lag>size//2:lag-=size
    return {'zero_lag_correlation':round(float(corr[0]/(np.linalg.norm(a)*np.linalg.norm(b))),6),
            'lag_samples':lag}

def verify(path):
    receipt=load(path.with_suffix('.render.json'))
    j=receipt['job']
    folder,t,n=configure(j)
    cfg=t['audio']|j.get('audio',{})
    split,start,end=[receipt[k] for k in ['intro_end','song_start','total_samples']]
    v,a=probe(path)
    width,height=(360,640) if receipt.get("draft") else (1080,1920)
    if (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),a['sample_rate']) != (width,height,'30/1',end//1600,'48000'):
        raise ValueError('Unexpected stream format or length')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    decoded=audio.read(path,0,end)
    intro=audio.read(ROOT/j['intro_audio'] if j.get('intro_audio') else folder/cfg['file'],cfg.get('intro_in',0),split,True) if split else None
    song=audio.read(ROOT/j['song'],j.get('song_in',0),end-start,pad=bool(j.get('main_reel')))
    report=dict(video_frames=int(v['nb_frames']),fps=30,dimensions=[width,height],color=v['color_space'],
        bitrate=int(v['bit_rate']),audio_codec=a['codec_name'],audio_samples=len(decoded),overlap_samples=split-start,
        intro=alignment(decoded[:start],intro[:start]) if split else None,song=alignment(decoded[split:],song[split-start:]))
    print(json.dumps(report,indent=2))
    for key in ['intro','song']:
        if report[key] is None:continue
        if abs(report[key].get('lag_samples',0))>1 or report[key].get('zero_lag_correlation',1)<.9:
            raise ValueError(key+' alignment failed')
    return report

if __name__=='__main__':
    verify(Path(sys.argv[1]))
