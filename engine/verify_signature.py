"""Check a completed house reel plus signature against the original main and template."""
import sys,json,subprocess
from pathlib import Path
import cv2
import numpy as np
from intro import audio
from render_intro import ROOT,configure,load,visual
from verify_intro import alignment

def checksums(path):
    data=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(path),
                                  '-map','0:v:0','-f','framemd5','-'],text=True)
    return [line.split(',')[-1].strip() for line in data.splitlines() if not line.startswith('#')]

def verify(path):
    receipt=load(path.with_suffix('.render.json'))
    job=receipt['job']
    folder,t,n=configure(job)
    if t.get('kind')=='song_first':
        from verify_intro import verify as verify_mix
        if receipt['selected_hook']!=t['selected_hook']:
            raise ValueError('Hook mismatch')
        return verify_mix(path) | dict(title=t['selected_hook']['text'],accent=t['selected_hook']['accent'])
    src=ROOT/job['main_reel']
    main=checksums(src)
    frames=checksums(path)
    if frames[n:]!=main:
        raise ValueError('Decoded main frames changed')
    base=load(folder/'template.json')
    hook=t['selected_hook']
    items=list(visual.layout(t['words'],t['animation'],folder))
    if sum(w['color'].lower()=='#ffdf10' for w in t['words'])!=1 or not t['words'][-1].get('emoji'):
        raise ValueError('Invalid accent or emoji')
    if hook!=receipt['selected_hook'] or n!=base['animation']['frames'] or any(
        t[k]!=base[k] for k in ['audio','animation','transition','duration']):
        raise ValueError('Signature drift')
    cfg=base['audio']
    raw=audio.read(folder/cfg['file'],0,n*audio.SPF)*cfg['intro_gain']
    actual=audio.read(path,0,len(frames)*audio.SPF)
    song=audio.read(src,0,len(main)*audio.SPF,pad=True)
    intro_sync=alignment(actual[:len(raw)],raw)
    main_sync=alignment(actual[len(raw):],song)
    for sync in (intro_sync,main_sync):
        if sync.get('lag_samples')!=0 or sync['zero_lag_correlation']<.98:
            raise ValueError(f'Audio drift: {sync}')
    # Compare the entire burn sequence outside the editable centre band.
    capture=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(path),'-frames:v',str(n),
        '-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=full','-pix_fmt','rgb24','-f','rawvideo','-'],
        stdout=subprocess.PIPE)
    errors=[]
    for i,ref in enumerate(visual.title(folder,base,n)):
        picture=np.frombuffer(capture.stdout.read(1080*1920*3),np.uint8).reshape(ref.shape)
        diff=cv2.absdiff(picture,ref)
        diff[880:1040]=0
        errors.append(float(diff.mean()))
    capture.stdout.close()
    if capture.wait():
        raise ValueError('Intro decode failed')
    if max(errors)>6:
        raise ValueError(f'Background mismatch {max(errors)}')
    result=dict(title=hook['text'],accent=hook['accent'],intro_frames=n,main_picture_frames_identical=len(main),
                intro_audio=intro_sync,main_audio=main_sync,max_encoded_background_mae=round(max(errors),3),
                audio_start_sample=receipt['song_start'],overlap_samples=receipt['overlap_samples'],
                title_width=items[-1][0]+items[-1][2].shape[1]-items[0][0])
    return result

if __name__=='__main__':
    for arg in sys.argv[1:]:
        path=Path(arg)
        result=verify(path)
        path.with_suffix('.qa.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
        print(path.stem,json.dumps(result),flush=True)
