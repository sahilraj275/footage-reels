"""Frame-locked clip scheduling and house grading."""
import subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
import cv2
import looks

ROOT = Path(__file__).resolve().parents[2]
FPS, W, H = 30, 1080, 1920

def schedule(job):
    clips = job['clips']
    n = round(job['duration']*FPS)
    if not clips or n < 1:
        raise ValueError('Need clips and positive main duration')
    offset = job.get('beat_offset',0)
    beats = job.get('beats')
    if beats is None and job.get('bpm'):
        step = 60/job['bpm']*job.get('beats_per_cut',4)
        first = job.get('first_beat',0)
        if step <= 0 or first < 0:
            raise ValueError('Invalid tempo or beat offset')
        beats = np.arange(first+step,job['duration']+offset-0.5/FPS,step)
    if beats is not None:
        beats = [b-offset for b in beats]
    if beats is None:
        beats = [job['duration']*i/len(clips) for i in range(1,len(clips))]
    cuts = [0]+[round(float(b)*FPS) for b in beats]+[n]
    if any(a>=b for a,b in zip(cuts,cuts[1:])):
        raise ValueError('Cut beats must increase strictly inside the main duration')
    return [(a,b,clips[i%len(clips)]) for i,(a,b) in enumerate(zip(cuts,cuts[1:]))]

@lru_cache(maxsize=4)
def preview_table(look):
    """Sample the house look once for drafts. Full renders use the original grade."""
    ramp=np.linspace(0,1,64,dtype=np.float32)
    values=np.stack(np.meshgrid(ramp,ramp,ramp,indexing='ij'),axis=-1).reshape(512,512,3)
    # Remove stochastic and spatial components only from this preview table.
    params=looks.LOOKS[look]
    if not params:
        return None
    # Match hue, saturation, contrast and split tint. Skip bloom, grain and glow.
    hsv=cv2.cvtColor(values,cv2.COLOR_RGB2HSV)
    h=hsv[...,0]
    for hue,width,shift,sat in [(110,50,params['green_shift'],params['green_sat']),
                                 (215,45,params['blue_shift'],params['blue_sat']),(272,45,-45,.65)]:
        weight=np.clip(1-np.abs((h-hue+180)%360-180)/width,0,1)
        h[:]=(h+weight*shift)%360
        hsv[...,1]*=1-weight*(1-sat)
    hsv[...,1]*=params['sat']
    x=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB)
    x+=params['contrast']*(x*x*(3-2*x)-x)
    luma=cv2.cvtColor(x,cv2.COLOR_RGB2GRAY)[...,None]
    x+=(1-luma)**2*np.array(params['sh_tint'])+luma**2*np.array(params['hi_tint'])
    graded=params['lift']+(1-params['lift'])*x
    return np.clip(graded.reshape(-1,3)*255+.5,0,255).astype(np.uint8)

def draft_grade(rgb,look):
    table=preview_table(look)
    if table is None:
        return rgb
    r,g,b=cv2.split(rgb)
    indices=(r.astype(np.int32)>>2)*4096+(g.astype(np.int32)>>2)*64+(b>>2)
    return table[indices]

def frames(job, size=(W,H)):
    width,height=size
    cv2.setNumThreads(2)
    rng = np.random.default_rng(7)
    for a,b,clip in schedule(job):
        start = clip.get('in',0)
        x,y = clip.get('x',.5),clip.get('y',.5)
        if start<0 or not (0<=x<=1 and 0<=y<=1):
            raise ValueError('Invalid crop or trim')
        vf = (f'fps={FPS},scale=trunc(iw*sar/2)*2:ih,setsar=1,'
              f'scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,'
              f'crop={width}:{height}:(iw-ow)*{x}:(ih-oh)*{y}')
        if clip.get('fit')=='contain':
            vf=(f'fps={FPS},scale=trunc(iw*sar/2)*2:ih,setsar=1,'
                f'scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos,'
                f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2')
        if clip.get('pad_start'):
            vf+=f",tpad=start={int(clip['pad_start'])}:start_mode=clone"
        cmd = ['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(start),
               '-i',str(ROOT/clip['file']),'-an','-vf',vf,'-frames:v',str(b-a),
               '-pix_fmt','rgb24','-f','rawvideo','-']
        with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
            try:
                for k in range(a,b):
                    data = proc.stdout.read(width*height*3)
                    if len(data)!=width*height*3:
                        raise ValueError(f"Clip too short at main frame {k}: {clip['file']}")
                    rgb = np.frombuffer(data,np.uint8).reshape(height,width,3)
                    look = clip.get('grade',job.get('grade','moody_cinema'))
                    if look and width<W:
                        rgb=draft_grade(rgb,look)
                    elif look:
                        graded = looks.grade(rgb.astype(np.float32)/255,look,rng)
                        rgb = (np.clip(graded,0,1)*255+.5).astype(np.uint8)
                    yield rgb
            finally:
                proc.stdout.close()
            if proc.wait():
                raise RuntimeError('Clip decode failed')
