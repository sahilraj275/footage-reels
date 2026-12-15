"""Resolve a song-first picture reveal once, before planning previews or exports."""
import json
import math
from . import opening, timing
from .footage import FPS, ROOT, schedule


def existing_cues(src, lo, hi, minimum):
    from .attach import probe
    path = (ROOT/src).resolve()
    track = next(s for s in probe(path) if s['codec_type']=='video')
    count = int(track['nb_frames'])
    folder = ROOT/'input'/path.parent.name
    manifest = folder/'footage'/'render_inputs.json'
    cuts, lyrics = [], []
    if path.is_relative_to((ROOT/'output').resolve()) and manifest.is_file():
        spec = json.loads(manifest.read_text(encoding='utf-8-sig'))
        if spec.get('frame_count')==count and spec.get('frame',{}).get('fps')==FPS:
            cuts = [math.ceil(s['start']*FPS) for s in spec.get('shots',[]) if s['start']>0]
            layout = folder/'lyrics_layout.json'
            if layout.is_file():
                rows = json.loads(layout.read_text(encoding='utf-8-sig'))
                if isinstance(rows,list):
                    lyrics = [round(row[0]*FPS) for row in rows
                              if isinstance(row,list) and row and isinstance(row[0],(int,float))]
    if not cuts:
        # Look past the candidate window to avoid landing just before a second cut.
        cursor = lo-1
        while cursor < hi+minimum:
            cut = opening.detect_cut(path,cursor,hi+minimum-cursor+1)
            if cut is None:
                break
            cuts.append(cut)
            cursor = cut
    return cuts+[count],lyrics


def choose(target,lo,hi,minimum,cuts,lyrics,beats):
    """Prefer a shot boundary with a phrase or beat, then an uncluttered cue."""
    def safe(k):
        return lo<=k<=hi and not any(k<c<k+minimum for c in cuts)
    def distance(k,markers):
        return min((abs(k-m) for m in markers),default=FPS)
    def cost(k):
        return abs(k-target) + 2*min(10,distance(k,lyrics)) + min(6,distance(k,beats))
    for kind,options in [('shot',cuts[:-1]),('phrase',lyrics),('beat',beats),('nominal',[target])]:
        viable=[k for k in options if safe(k) and k<cuts[-1]]
        if viable:
            return min(viable,key=cost),kind
    # Keep the existing short-remnant repair for unusually dense edits.
    return target,'guard'


def resolve(job,template,target):
    bounds=template.get('adaptive_frames')
    if (not bounds or 'duration' in job.get('intro',{}) or
            not (job.get('main_reel') or job.get('song'))):
        return job,target
    lo,hi=bounds
    minimum=int(job.get('opening_min_frames',template['opening_min_frames']))
    src=job.get('main_reel')
    offset=job.get('song_in',0)
    marker=job.get('transition_beat')
    if marker is not None:
        # An explicit source beat outside the automatic window retains the
        # existing seek-to-beat behaviour.
        candidate=round((marker-offset)*FPS)
        if not lo<=candidate<=hi or src:
            return job,target
        selected,reason=candidate,'selected beat'
        job=dict(job)
        job.pop('transition_beat')
    else:
        if src:
            cuts,lyrics=existing_cues(src,lo,hi,minimum)
        else:
            lyrics=[target+round(line['on'][0]*FPS) for line in job.get('lyrics',[]) if line.get('on')]
            if lyrics:
                hi=min(hi,min(lyrics))
            end=target+round(job.get('duration',10)*FPS)
            cuts=[end]
            # Keep the first approved clip visible. Its end is a constraint,
            # not a candidate reveal (which would skip the clip entirely).
            if job.get('clips') and 'duration' in job and ('beats' in job or not job.get('auto_beats')):
                first_end=target+schedule(job)[0][1]
                hi=min(hi,first_end-minimum)
                if lo<=hi<target:
                    cuts=[first_end]
            hi=min(hi,end-1)
        try:
            grid=timing.beats(src or job['song'],offset,7)['times']
        except ValueError:
            grid=[]
        beats=[round((time-offset)*FPS) for time in grid]
        selected,reason=choose(target,lo,hi,minimum,cuts,lyrics,beats)
        if not src and reason=='guard' and lo<=hi<target:
            selected,reason=hi,'shot length'
    j=dict(job,intro=dict(job.get('intro',{}),duration=selected/FPS),
           reveal=dict(reason=reason,nominal_frame=target,frame=selected))
    if selected!=target and not src:
        # Source-relative lyric and later edit times must not drift when the
        # opening changes. Only the visible part of the first shot changes.
        delta=(target-selected)/FPS
        if 'duration' in job:
            j['duration']=job['duration']+delta
            if job.get('clips') and ('beats' in job or not job.get('auto_beats')):
                j['beats']=[a/FPS+delta for a,_,_ in schedule(job) if a and a/FPS+delta>.5/FPS]
        if 'lyrics' in job:
            j['lyrics']=[dict(line,on=[max(0,round(t+delta,6)) for t in line['on']],
                              end=round(line['end']+delta,6))
                         for line in job['lyrics'] if line['end']+delta>0]
    return j,selected
