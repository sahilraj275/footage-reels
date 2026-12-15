"""Protect the first visible shot without moving the recording or lyric cues."""
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np

from .footage import ROOT, FPS, schedule


def protect_cuts(job, minimum):
    """Cuts are relative to footage frame zero, never to the title."""
    spans = schedule(job)
    if len(spans) < 2 or spans[0][1] >= minimum:
        return job
    # Keep clip order and all subsequent beat markers. Never push a cut into
    # the next one or silently discard an approved clip.
    if spans[1][1] - minimum < min(6, minimum):
        raise ValueError('Opening cuts too close. Choose a later second beat or reduce opening_min_frames.')
    markers = [minimum/FPS] + [a/FPS for a,_,_ in spans[2:]]
    return dict(job, beats=markers, opening_fix=dict(method='extend_first_shot',
                previous_frames=spans[0][1], frames=minimum))


def samples(path, start, count):
    data = subprocess.check_output(['ffmpeg','-v','error','-threads','2','-ss',str(start),
        '-i',str(path),'-an','-frames:v',str(count),'-vf',f'fps={FPS},scale=54:96:flags=area',
        '-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(data,np.uint8).reshape(-1,96,54,3).astype(np.float32)

def usable_tail(frames):
    """Count clean contiguous frames preceding the incoming shot's in-point."""
    if len(frames)<2:
        return 0
    means=frames.mean(axis=(1,2,3))
    delta=np.abs(np.diff(frames,axis=0)).mean(axis=(1,2,3))
    usable=0
    for i in reversed(range(len(delta))):
        if means[i]<max(5,.25*means[-1]) or means[i]>248 or delta[i]>25:
            break
        usable+=1
    return usable


def detect_cut(path, n, window):
    """Conservative fallback for flattened video with no shot manifest."""
    frames=samples(path,n/FPS,window+2)
    if len(frames)<3:
        return None
    change = np.abs(np.diff(frames,axis=0)).mean(axis=3)
    means = change.mean(axis=(1,2))
    for i in range(min(window-1,len(means)-1)):
        if (means[i] > max(19,5*np.median(means)) and (change[i]>16).mean()>.45
                and means[i+1]<means[i]*.45):
            return n+i+1
    return None


def repair(job, n, count, window):
    path = (ROOT/job['main_reel']).resolve()
    manifest = ROOT/'input'/path.parent.name/'footage'/'render_inputs.json'
    shot = None
    if manifest.is_file() and path.is_relative_to((ROOT/'output').resolve()):
        spec = json.loads(manifest.read_text(encoding='utf-8-sig'))
        if spec.get('frame_count')==count and spec.get('frame',{}).get('fps')==FPS:
            shot = next((s for s in spec.get('shots',[]) if n<math.ceil(s['start']*FPS)<n+window),None)
    cut = math.ceil(shot['start']*FPS) if shot else detect_cut(path,n,window)
    if cut is None or cut>=count:
        return job
    gap = cut-n
    if shot and shot.get('source_path'):
        raw = Path(shot['source_path'])
        available=min(gap,math.floor(shot.get('in_point',0)*FPS+1e-6))
        if (available>0 and raw.is_file() and shot.get('speed',1)==1
                and shot.get('crop')==[0,0,1,1]
                and hashlib.sha256(raw.read_bytes()).hexdigest()==shot.get('source_sha256')):
            start=shot['in_point']-available/FPS
            frames=samples(raw,max(0,start),available+1)
            usable=usable_tail(frames) if len(frames)==available+1 else 0
            if usable and gap-usable<=2:
                clips = [{'file':str(raw),'in':max(0,shot['in_point']-usable/FPS),
                          'grade':spec['parameters']['look'],'pad_start':gap-usable},
                         {'file':job['main_reel'],'in':cut/FPS}]
                return dict(job,clips=clips,beats=[gap/FPS],
                            opening_fix=dict(method='source_preroll',frames=gap,cut=cut,
                                             shot=shot['id'],clean_frames=usable))
    # Without source handles, fade in the incoming image during the short gap.
    # Resume the flattened movie on its original frame, keeping all later cues.
    return dict(job,opening_fix=dict(method='fade_incoming',frames=gap,cut=cut))


def visible_frames(frames, job):
    fix=job.get('opening_fix',{})
    if fix.get('method')=='fade_incoming':
        import cv2
        gap=fix['frames']
        for _ in range(gap):
            next(frames)
        incoming=next(frames)
        for k in range(gap):
            yield cv2.convertScaleAbs(incoming,alpha=(k+1)/(gap+1))
        yield incoming
    yield from frames
