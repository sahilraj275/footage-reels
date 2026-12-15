"""One uninterrupted song, with a title over its opening phrase."""
import cv2
import numpy as np
from .footage import ROOT, FPS, W, H
from . import timing


def plan(job, template, n, preview, transition):
    """song_in is audible start. Lyrics, duration and cuts are footage-relative."""
    j = dict(job)
    if j.get('intro_audio') or j.get('audio', {}).get('crossfade'):
        raise ValueError('Song-first uses one track. Clear intro audio and crossfade.')
    if j.get('main_reel'):
        from .attach import probe
        src = j['main_reel']
        tracks = probe(ROOT / src)
        video = next(s for s in tracks if s['codec_type']=='video')
        sound = next((s for s in tracks if s['codec_type']=='audio'), None)
        if (video['width'],video['height'],video['avg_frame_rate']) != (W,H,'30/1') or not sound:
            raise ValueError('Use an unsigned 1080x1920 30fps reel with its soundtrack.')
        if j.get('song_in',0) or j.get('transition_beat') is not None:
            raise ValueError('Set intro.duration to the reveal cue for a finished reel.')
        count = int(video['nb_frames'])
        if count <= n or abs(float(sound['duration'])-count/FPS) > .06:
            raise ValueError('Check reel length and A/V alignment.')
        # Replace only the picture over the opening, never prepend or loop audio.
        j.update(song=src, clips=[{'file':src,'in':n/FPS}], duration=(count-n)/FPS,
                 grade=None, lyrics=[], beats=[], watermark=False)
    if not j.get('song'):
        if not preview or j.get('signature'):
            raise ValueError('Select the recording for this hook')
        j['song'] = template['demo_song']
    cue = j.get('transition_beat')
    if cue is None:
        cue = j.get('song_in',0) + n/FPS
    start = round(cue - n/FPS, 9)
    if start < 0:
        raise ValueError('Select a later beat or shorten the intro to fit the song lead-in.')
    if not preview:
        if not j.get('clips') or round(j.get('duration',0)*FPS)<1:
            raise ValueError('Select footage and positive main duration')
        j = timing.plan(dict(j,song_in=cue), n)
        from . import opening
        if j.get('main_reel'):
            guard=int(j.get('opening_guard_frames',template.get('opening_guard_frames',0)))
            if guard>1:
                j=opening.repair(j,n,count,guard)
        else:
            minimum=int(j.get('opening_min_frames',template.get('opening_min_frames',0)))
            if minimum>1:
                j=opening.protect_cuts(j,minimum)
        if transition:
            from .footage import schedule
            stop = min(round(j['duration']*FPS), 6*FPS)
            cuts = [a/FPS for a,_,_ in schedule(j) if 0<a<stop]
            j.update(duration=stop/FPS,beats=cuts)
    return dict(j, song_in=start)


def title(folder,template,count):
    """Animated film exposure in warm colours. The title stays readable in the centre."""
    from .visual import layout, paint
    style = template['animation']
    items = list(layout(template['words'],style,folder))
    rng = np.random.default_rng(42)
    y,x = np.mgrid[0:320,0:180].astype(np.float32)
    y /= 319
    x /= 179
    texture = cv2.resize(rng.normal(size=(13,7)).astype(np.float32),(180,410),interpolation=cv2.INTER_CUBIC)
    edge = 1 - .74*np.exp(-((y-.5)/.25)**2-((x-.5)/.46)**2)
    def pulse(u,centre,width):
        return np.exp(-((u-centre)/width)**2)
    def tint(a,r,g,b):
        return a[...,None]*np.array([r,g,b],np.float32)
    for i in range(count):
        u = i/max(1,count-1)
        k = u*style['frames']
        # An oblique cream flare, then crimson, rose and amber leaks.
        top = round(90*(1-u))
        drift = texture[top:top+320]
        band = x + .52*y + .065*np.sin(8*y+u*11) + .034*drift
        flare = pulse(band,1.38-8*u,.28)*pulse(u,.06,.095)
        red = pulse(x+.56*(1-y),1.75*u-.60,.51)*pulse(u,.46,.19)
        rose = pulse(band,2.35-1.95*u,.70)*pulse(u,.68,.16)
        amber = pulse(.8*y-x,3.4-4*u,.64)*pulse(u,.856,.052)
        plate = 7 + tint(flare,280,226,160) + tint(red,197,33,7)
        plate += tint(rose,160,22,67)+tint(amber,295,115,23)
        plate += np.float32(190*pulse(u,.785,.016)+110*pulse(u,.038,.020))
        plate *= 1 + .055*drift[...,None]
        plate *= (edge+(1-edge)*pulse(u,.035,.042))[...,None]
        plate += rng.normal(0,1.5,edge.shape)[...,None]
        rgb = cv2.resize(np.clip(plate,0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC)
        paint(rgb,items,k,True)
        if u>.91:
            rgb = cv2.convertScaleAbs(rgb,alpha=max(0,(.99-u)/.08))
        yield rgb
