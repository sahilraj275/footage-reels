"""Opt-in intro compositor for Footage Reels. Run from the project root."""
import argparse
import json
import subprocess
import tempfile
import os
from pathlib import Path
import cv2
from intro import timing, signature, song_first
from intro import audio, footage, visual
from intro.footage import ROOT, FPS, W, H

LIBRARY = ROOT/'templates'

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def library():
    result = {}
    for path in LIBRARY.glob('*/template.json'):
        cfg = load(path)
        if cfg['id'] in result or cfg['version']!=1:
            raise ValueError(f'Duplicate template or unsupported version: {path}')
        result[cfg['id']] = (path.parent,cfg)
    return result

def configure(job):
    key=signature.template_id(job)
    if not key or key=='none':
        return ROOT,dict(words=[],audio={},kind='none',duration=0),0
    folder,t = library()[key]
    override = job.get('intro',{})
    continuous=t.get('kind')=='song_first'
    if key==signature.DEFAULT or continuous:
        if continuous and set(override)-{'text','accent','duration'}:
            raise ValueError('Song-first supports hook, accent and lead-in duration')
        entry=signature.resolve(job,t)
        if continuous and not entry:
            if override.get('text'):
                raise ValueError('End the hook with one emoji')
            entry=signature.resolve(dict(job,intro=t['demo_hook']),t)
        if entry:
            if not continuous and job.get('signature') and (job.get('intro_audio') or any(k in override for k in ('duration','styles','audio','transition','animation'))):
                raise ValueError('Signature jobs change only the hook. Use manual Studio mode for design edits.')
            t['words']=signature.words(t,entry['text'],entry['accent'])
            t['selected_hook']=entry
            override={k:v for k,v in override.items() if k not in ('text','styles')}
    if t.get('kind')=='reference':
        t['audio'].update(override.get('audio',{}))
        n=round(override.get('duration',t['duration'])*FPS)
        if not 1<=n<=round(t['duration']*FPS):
            raise ValueError('Edit the template cut to extend a reference')
        return folder,t,n
    for key in ['animation','audio','transition']:
        t[key].update(override.get(key,{}))
    if 'text' in override:
        tokens = override['text'].split()
        if not tokens:
            raise ValueError('Empty title')
        original = t['words']
        t['words'] = []
        for i,s in enumerate(tokens):
            w = original[min(i,len(original)-1)].copy()
            if w['text']!=s:
                w.pop('mask',None)
            if i>=len(original):
                w['start'] += (i-len(original)+1)*5
            t['words'].append(w | dict(text=s))
    for i,patch in override.get('styles',{}).items():
        w = t['words'][int(i)]
        if set(patch)&{'font','size','text'}:
            w.pop('mask',None)
        w.update(patch)
    n = round(override.get('duration',t['duration'])*FPS)
    if continuous and n<30:
        raise ValueError('Allow at least one second to read the hook')
    if n<1 or any(w['start']>=t['animation']['frames'] or w['fade']<0 for w in t['words']):
        raise ValueError('Invalid duration or word reveal timing')
    return folder,t,n

def compose(job,folder,t,n,delay,draft=False):
    size=(360,640) if draft else (W,H)
    if t.get('kind')=='reference':
        clip={'file':str(folder/t['video']),'fit':'contain'}
        yield from footage.frames(dict(clips=[clip],duration=n/FPS,grade=None),size)
    elif n:
        if t.get('visual_source'):
            folder=LIBRARY/t['visual_source']
        title=song_first.title if t['transition']['effect']=='warm_leak' else visual.title
        for rgb in title(folder,t,n):
            yield cv2.resize(rgb,size,interpolation=cv2.INTER_AREA) if draft else rgb
    if 'clips' in job:
        lines = list(visual.lyrics(job))
        frames=footage.frames(job,size)
        if t.get('kind')=='song_first' and job.get('main_reel'):
            from intro.opening import visible_frames
            frames=visible_frames(frames,job)
        for i,rgb in enumerate(frames):
            if t.get('kind')=='song_first' and i<t['transition'].get('reveal_frames',0):
                rgb=cv2.convertScaleAbs(rgb,alpha=(i+1)/t['transition']['reveal_frames'])
            if draft and lines:
                rgb=cv2.resize(rgb,(W,H))
            if not rgb.flags.writeable:
                rgb = rgb.copy()
            now = i/FPS + delay
            for start,end,items in lines:
                if start<=now<end:
                    visual.paint(rgb,items,now,True)
            if job.get('watermark',False):
                import watermark
                watermark.apply(rgb,now)
            yield cv2.resize(rgb,size,interpolation=cv2.INTER_AREA) if draft and lines else rgb

def encode(frames,dest,wav,tmp,preview,hd=False):
    for p in ([0] if preview else [1,2]):
        cmd = ['ffmpeg','-y','-v','error','-filter_threads','1','-f','rawvideo','-pix_fmt','rgb24',
               '-s','360x640' if preview and not hd else f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(wav),'-map','0:v',
               '-vf','scale='+'in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
               '-c:v','libx264','-threads:v','2','-preset','fast' if preview else 'slow','-tune','film',
               '-profile:v','high','-level','4.2','-color_range','tv','-colorspace','bt709',
               '-color_primaries','bt709','-color_trc','bt709','-g','60']
        if p:
            cmd += ['-b:v','9M','-maxrate','12M','-bufsize','18M','-pass',str(p),'-passlogfile',str(tmp/'pass')]
        else:
            cmd += ['-crf','17']
        cmd += ['-an','-f','null','-'] if p==1 else ['-map','1:a','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(dest)]
        print('Preview' if preview else f'Pass {p}/2',flush=True)
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
            try:
                with (tmp/'frames.rgb').open('rb' if p==2 else 'wb') as cache:
                    if p==2:
                        while data:=cache.read(W*H*3):
                            process.stdin.write(data)
                    else:
                        for i,rgb in enumerate(frames):
                            data = rgb.tobytes()
                            process.stdin.write(data)
                            if p==1:
                                cache.write(data)
                            if i%30==0:
                                print(f'{i/FPS:.0f}s',flush=True)
            finally:
                process.stdin.close()
            if process.wait():
                raise RuntimeError('FFmpeg encoding failed')

def render(job,dest,preview=False,draft=False,transition=False):
    job=dict(job,template=signature.template_id(job))
    folder,t,n = configure(job)
    continuous=t.get('kind')=='song_first'
    if continuous:
        from intro import reveal
        job,n=reveal.resolve(job,t,n)
        job=song_first.plan(job,t,n,preview,transition)
    elif t.get('selected_hook') and job.get('signature'):
        for k,v in job.get('audio',{}).items():
            if k not in ('song_gain','song_fade_out','end_fade') and t['audio'].get(k)!=v:
                raise ValueError('Signature intro audio and cut are fixed')
    if not continuous and job.get('main_reel') and not preview:
        from intro.attach import attach
        dest=Path(dest).resolve()
        if dest.suffix.lower()!='.mp4' or dest.exists() or dest.with_suffix('.render.json').exists():
            raise ValueError('Provide a new MP4 path')
        dest.parent.mkdir(parents=True,exist_ok=True)
        if draft or transition:
            raise ValueError('Use --hook-preview JOB for a signature title preview')
        return attach(job,dest,folder,t,n,compose,encode)
    if preview and not n:
        raise ValueError('Select a template to preview')
    if not preview and not continuous:
        defaults={k:v for k,v in t.get('audio',{}).items() if k!='file'}
        job=timing.plan(dict(job,audio=defaults | job.get('audio',{})),n)
        if round(job['duration']*FPS)<1:
            raise ValueError('Main duration must be at least one frame')
        if transition:
            # Keep the real edit schedule while shortening the main tail.
            delay=job.get('audio',{}).get('crossfade',0) if n else 0
            original=footage.schedule(dict(job,beat_offset=delay))
            stop=min(round(job['duration']*FPS),3*FPS)
            job=dict(job,duration=stop/FPS,beats=[a/FPS+delay for a,_,_ in original if 0<a<stop])
    main = 0 if preview else round(job['duration']*FPS)
    draft=preview or draft or transition
    if not preview and ('clips' not in job or 'song' not in job):
        raise ValueError('Select clips and song')
    dest = Path(dest).resolve()
    if dest.suffix.lower()!='.mp4':
        raise ValueError('Choose an MP4 output file')
    if dest.exists() or dest.with_suffix('.render.json').exists():
        raise FileExistsError(f'Choose a new output path: {dest}')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        tmp = Path(tmp)
        wav = tmp/'mix.wav'
        info = audio.mix(folder,t,job,n,main,wav)
        delay = info['overlap_samples']/audio.RATE
        job = dict(job,beat_offset=delay)
        if preview:
            job.pop('clips',None)
        info.update(intro_frames=n,main_frames=main,job=job,
                    cuts=[] if preview else [a+n for a,b,c in footage.schedule(job)])
        if job.get('opening_fix',{}).get('method')=='source_preroll':
            # The handle and original incoming shot form one continuous visual.
            info['cuts'].remove(job['opening_fix']['cut'])
        info.update(selected_hook=t.get('selected_hook'),draft=draft,template_id=job.get('template'),song_at_picture_cut=job.get('song_in',0)+(n/FPS if continuous else delay))
        hd=bool(transition and continuous and job.get('review_hd'))
        info['review_hd']=hd
        encode(compose(job,folder,t,n,delay,draft and not hd),tmp/'video.mp4',wav,tmp,draft,hd)
        os.rename(tmp/'video.mp4',dest)
        dest.with_suffix('.render.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
    if not draft:
        signature.record(t.get("selected_hook"),dest)
    print(dest,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('job',nargs='?')
    parser.add_argument('--history',action='store_true')
    parser.add_argument('--hook-preview',metavar='JOB')
    parser.add_argument('--draft',action='store_true')
    parser.add_argument('--transition',action='store_true')
    parser.add_argument('--list',action='store_true')
    parser.add_argument('--preview',metavar='ID')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.history:
        import sys
        sys.stdout.reconfigure(encoding='utf8')
        for row in signature.history():
            print(row['reel_id'],row['text'])
    elif args.list:
        for id,(folder,t) in library().items():
            print(id,t['name'],t['duration'],folder/t['preview'])
    elif args.hook_preview:
        render(load(args.hook_preview),args.out or ROOT/'output'/(Path(args.hook_preview).stem+'_hook.mp4'),True)
    elif args.preview:
        folder,t=library()[args.preview]
        render({'template':args.preview},args.out or folder/t['preview'],True)
    elif args.job:
        render(load(args.job),args.out or ROOT/'output'/(Path(args.job).stem+('_draft.mp4' if args.draft or args.transition else '_UPLOAD.mp4')),draft=args.draft,transition=args.transition)
    else:
        parser.error('Specify a job JSON, --preview ID or --list')
