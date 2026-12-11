"""Encoded QA for this saved selection. Run from PowerShell after render completion."""
import json
import hashlib
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / 'input/BaarishMeinPhir'
OUT = ROOT / 'output/BaarishMeinPhir'
REPORT = Path(__file__).resolve().parent


def command(args):
    result = subprocess.run(args, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')[-3000:])
    return result.stdout


def probe(path):
    return json.loads(command(['ffprobe', '-v', 'error', '-show_streams',
                               '-show_format', '-of', 'json', str(path)]))


def pcm(path):
    return np.frombuffer(command(['ffmpeg', '-v', 'error', '-threads', '2',
        '-i', str(path), '-map', '0:a:0', '-ac', '1', '-ar', '8000',
        '-f', 'f32le', '-']), dtype='<f4').astype(np.float64)


def main():
    state = json.loads((PROJECT/'footage/progress.json').read_text(encoding='utf-8'))
    inputs = json.loads((PROJECT/'footage/render_inputs.json').read_text(encoding='utf-8'))
    plan = json.loads((PROJECT/'shot_plan.json').read_text(encoding='utf-8'))
    master = Path(state['render']['output'])
    expected = math.ceil(plan['duration']*30)
    data = probe(master)
    video = next(s for s in data['streams'] if s['codec_type'] == 'video')
    audio = next(s for s in data['streams'] if s['codec_type'] == 'audio')
    checks = dict(dimensions=(video['width'], video['height']) == (1080,1920),
        fps=video['avg_frame_rate'] == '30/1',
        frames=int(video['nb_frames']) == expected == 851,
        video_codec=video['codec_name'] == 'h264',
        pixel_format=video['pix_fmt'] == 'yuv420p',
        bt709=video.get('color_space') == 'bt709',
        audio_codec=audio['codec_name'] == 'aac',
        audio_start_zero=abs(float(audio['start_time'])) < .001)
    # Complete video AND audio decode, failing on any decoder error.
    decoded = command(['ffmpeg', '-v', 'error', '-xerror', '-err_detect', 'explode',
        '-threads', '2', '-i', str(master), '-map', '0:v:0', '-map', '0:a:0',
        '-progress', 'pipe:1', '-nostats', '-f', 'null', '-']).decode()
    frame_counts = [int(x.split('=',1)[1]) for x in decoded.splitlines() if x.startswith('frame=')]
    checks['complete_decode'] = bool(frame_counts) and frame_counts[-1] == expected
    source, encoded = pcm(PROJECT/'song.mp3'), pcm(master)
    a, b = source-source.mean(), encoded-encoded.mean()
    size = 1 << (len(a)+len(b)-1).bit_length()
    cross = np.fft.irfft(np.fft.rfft(b,size)*np.conj(np.fft.rfft(a,size)),size)
    radius = 1600
    window = np.concatenate([cross[-radius:],cross[:radius+1]])
    lag = int(np.argmax(window))-radius
    if lag >= 0:
        count = min(len(a),len(b)-lag); x,y = a[:count], b[lag:lag+count]
    else:
        count = min(len(a)+lag,len(b)); x,y = a[-lag:-lag+count], b[:count]
    correlation = float(np.dot(x,y)/np.sqrt(np.dot(x,x)*np.dot(y,y)))
    checks['audio_alignment'] = abs(lag) <= 1 and correlation >= .99
    checks['full_audio_coverage'] = len(encoded) >= len(source)-1 and len(encoded)-len(source) <= 400
    hook = subprocess.run([sys.executable,str(ROOT/'engine/hook_check.py'),str(master),str(OUT)],capture_output=True,text=True)
    (REPORT/'hook_check.txt').write_text(hook.stdout+hook.stderr,encoding='utf-8')
    checks['hook_check'] = hook.returncode == 0
    indices = {0,15,round((plan['duration']-.30)*30),round((plan['duration']-.15)*30),expected-1}
    for shot in plan['shots'][1:]:
        cut = math.ceil(shot['start']*30); indices.update([cut-1,cut])
    indices = sorted(indices)
    evidence = OUT/'encoded_qa'; evidence.mkdir(exist_ok=True)
    selected = '+'.join(f'eq(n\\,{n})' for n in indices)
    command(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-i',str(master),
        '-map','0:v:0','-an','-vf',f'select={selected},scale=540:960',
        '-fps_mode','vfr','-frames:v',str(len(indices)),'-q:v','2',str(evidence/'frame_%02d.jpg')])
    sheet = Image.new('RGB',(1350,((len(indices)+4)//5)*520),(15,18,22))
    draw = ImageDraw.Draw(sheet); font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
    for i,n in enumerate(indices):
        x,y = i%5*270,i//5*520
        im = Image.open(evidence/f'frame_{i+1:02d}.jpg').convert('RGB').resize((270,480),Image.Resampling.LANCZOS)
        sheet.paste(im,(x,y+30)); draw.text((x+5,y+3),f'f{n} | {n/30:.3f}s',font=font,fill='white')
    sheet.save(OUT/'encoded_cut_loop_review.jpg',quality=94)
    result = dict(status='automatic_checks_passed_visual_review_required' if all(checks.values()) else 'failed',
        output=str(master),render_inputs_id=inputs['render_inputs_id'],checks=checks,
        video=video,audio=audio,decoded_video_frames=frame_counts[-1],
        colour_metadata=dict(matrix=video.get('color_space'),primaries=video.get('color_primaries','unspecified'),
            transfer=video.get('color_transfer','unspecified'),
            requirement='config/VIDEO_GENERATION.json master.colorspace=bt709. Primaries/transfer are recorded; additional mandatory tags are not defined by this saved contract.'),
        audio_comparison=dict(sample_rate=8000,source_samples=len(source),output_samples=len(encoded),
            lag_samples=lag,lag_ms=lag/8,normalized_waveform_correlation=correlation,
            note='Lossy AAC is compared to the decoded original; encoder tail padding is recorded, not called a source edit.'),
        inspected_encoded_frame_indices=indices,visual_review='pending actual inspection of encoded sheet/hook/loop')
    digest = hashlib.sha256()
    with master.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024*1024), b''):
            digest.update(chunk)
    result['master_sha256'] = digest.hexdigest()
    (REPORT/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status=result['status'],checks=checks,audio_comparison=result['audio_comparison']),indent=2))
    return 0 if all(checks.values()) else 2


if __name__ == '__main__':
    sys.exit(main())
