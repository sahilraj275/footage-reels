"""Bulk-decode the standard review samples once; preserve standard evidence gates."""
from pathlib import Path
import json,subprocess,math
from fractions import Fraction
import numpy as np
from PIL import Image
from footage import visual
from footage.config import file_hash

def make_evidence(path,shot,out,profile,in_point=0.,speed=1.,crop=None,benchmark=False):
    path=Path(path);out=Path(out);cache=out/'bulk_samples';cache.mkdir(parents=True,exist_ok=True)
    data=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=avg_frame_rate,r_frame_rate','-of','json',str(path)],capture_output=True,text=True,check=True).stdout)['streams'][0]
    fps=float(Fraction(data['avg_frame_rate']))
    if fps<=0 or data['avg_frame_rate']!=data['r_frame_rate']:
        return visual.make_evidence(path,shot,out,profile,in_point,speed,crop,benchmark)
    length=shot['required_duration']*speed;last=in_point+max(0,length-.05)
    times=list(np.linspace(min(in_point+min(.04,length*.02),last),last,max(5,profile['minimum_review_frames'])))
    span=min(1.,length*.25)
    times += [max(in_point,min(start+col*span/5,last)) for start in [in_point,in_point+(length-span)/2,in_point+length-span] for col in range(6)]
    indices=sorted({math.ceil(float(t)*fps-1e-6) for t in times})
    select='+'.join(f'eq(n\\,{n})' for n in indices)
    command=['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(path),'-map','0:v:0','-an','-vf',f"select='{select}',scale=960:960:force_original_aspect_ratio=decrease",'-fps_mode','vfr','-frames:v',str(len(indices)),str(cache/'%03d.png')]
    subprocess.run(command,check=True)
    images={n:Image.open(cache/f'{i:03d}.png').convert('RGB') for i,n in enumerate(indices,1)}
    original=visual.frame
    def cached_frame(requested,second):
        if Path(requested).resolve()!=path.resolve():return original(requested,second)
        return images[math.ceil(float(second)*fps-1e-6)].copy()
    # Verify actual sampled pixels against the existing independent seek decoder.
    checks=[]
    for t in [times[0],times[max(5,profile['minimum_review_frames'])-1]]:
        a=np.asarray(original(path,float(t))).astype(float);b=np.asarray(cached_frame(path,float(t))).astype(float)
        difference=float(np.abs(a-b).mean());checks.append({'requested_second':float(t),'mean_rgb_difference':difference})
        if difference>.01:
            return visual.make_evidence(path,shot,out,profile,in_point,speed,crop,benchmark)
    visual.frame=cached_frame
    try:evidence=visual.make_evidence(path,shot,out,profile,in_point,speed,crop,benchmark)
    finally:visual.frame=original
    (out/'bulk_decode_verification.json').write_text(json.dumps({'source_sha256':file_hash(path),'native_fps':fps,'indices':indices,'independent_seek_pixel_checks':checks,'same_standard_evidence_generator':True,'profile_changed':False},indent=2),encoding='utf-8')
    return evidence
