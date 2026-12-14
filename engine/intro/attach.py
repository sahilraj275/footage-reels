"""Prepend a signature to a completed house renderer output without re-encoding its picture."""
import json
import subprocess
import tempfile
from pathlib import Path
from . import audio,signature
from .footage import ROOT,FPS

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']

def attach(job,dest,folder,t,n,compose,encode):
    main=(ROOT/job['main_reel']).resolve()
    tracks=probe(main)
    v=next(s for s in tracks if s['codec_type']=='video')
    if (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'])!=('h264',1080,1920,'30/1'):
        raise ValueError('Use the clips workflow for non-house footage. Expected H.264 1080x1920 at 30 fps.')
    if not n:
        raise ValueError('The existing main reel is already the no-intro version')
    if job.get('audio',{}).get('crossfade',0) or job.get('song_in',0):
        raise ValueError('Use a standard Studio job for a new music edit or a crossfade')
    count=int(v['nb_frames'])
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        tmp=Path(temp)
        sound=tmp/'intro.wav'
        audio.mix(folder,t,job,n,0,sound)
        encode(compose({},folder,t,n,0),tmp/'title.mp4',sound,tmp,False)
        # Normalize track timescales and strip all audio before the video splice.
        for key,src in [('opening',tmp/'title.mp4'),('body',main)]:
            subprocess.run(['ffmpeg','-v','error','-i',str(src),'-map','0:v:0','-c:v','copy',
                            '-video_track_timescale','15360',str(tmp/(key+'.mp4'))],check=True)
        (tmp/'join.txt').write_text(f'file opening.mp4\nduration {n/FPS:.9f}\nfile body.mp4\n',encoding='ascii')
        final=tmp/'combined.mp4'
        split=n*audio.SPF
        end=(n+count)*audio.SPF
        # Only the fractional last video frame can outlast the soundtrack.
        a=next(s for s in tracks if s['codec_type']=='audio')
        if abs(float(a['duration'])-count/FPS)>.06:
            raise ValueError('Source A/V duration mismatch. Check the main edit before attaching.')
        graph=(f'[1:a]atrim=end_sample={split},asetpts=N/SR/TB[a];'
               f'[2:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=end_sample={count*audio.SPF},'
               'asetpts=N/SR/TB[b];[a][b]concat=n=2:v=0:a=1[mix]')
        subprocess.run(['ffmpeg','-v','error','-f','concat','-i',str(tmp/'join.txt'),'-i',str(sound),
                        '-i',str(main),'-filter_complex',graph,'-map','0:v:0','-map','[mix]','-c:v','copy',
                        '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(final)],check=True)
        stream=probe(final)[0]
        if int(stream['nb_frames'])!=n+count or abs(float(stream['duration'])-end/48000)>.001:
            raise RuntimeError('Unexpected frame count or duration after stream copy')
        receipt=dict(job=dict(job,song=job['main_reel']),intro_frames=n,main_frames=count,
                     intro_end=split,song_start=split,overlap_samples=0,rate=48000,total_samples=end,
                     selected_hook=t.get('selected_hook'),cuts=[n],main_picture='stream copy')
        final.rename(dest)
        dest.with_suffix('.render.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf8')
    signature.record(t.get('selected_hook'),dest)
    print(dest,flush=True)
