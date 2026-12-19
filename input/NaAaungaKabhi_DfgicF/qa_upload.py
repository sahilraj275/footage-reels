"""Encoded QA on the sole NaAaungaKabhi UPLOAD; no media mutation."""
from pathlib import Path
import json, math, hashlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import correlate, correlation_lags
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT/'engine'))
from qa_rainquote import frame, audio, run
P = Path(__file__).resolve().parent; OUT = ROOT/'output'/P.name

def main():
    video = OUT/'NaAaungaKabhi_UPLOAD.mp4'; qa = OUT/'qa_upload'; qa.mkdir(exist_ok=True)
    expected = 819
    info = json.loads(run(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', str(video)]))
    s = next(x for x in info['streams'] if x['codec_type'] == 'video'); a = next(x for x in info['streams'] if x['codec_type'] == 'audio')
    kbps = int(info['format']['bit_rate'])/1000
    checks = dict(native_1080x1920=(s['width'], s['height']) == (1080, 1920), fps30=s['avg_frame_rate'] == '30/1',
                  frames_819=int(s['nb_read_frames']) == expected,
                  bt709=all(s.get(k) == 'bt709' for k in ['color_space', 'color_primaries', 'color_transfer']),
                  tv_range=s.get('color_range') == 'tv', aac48k=a['codec_name'] == 'aac' and a['sample_rate'] == '48000',
                  bitrate_near_9M=8000 < kbps < 10500)
    run(['ffmpeg', '-v', 'error', '-threads', '2', '-i', str(video), '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-']); checks['complete_decode'] = True
    src, dst = audio(P/'song.mp3'), audio(video)
    x, y = src[::12].astype(float), dst[::12].astype(float)
    cc = correlate(y, x, mode='full', method='fft'); lags = correlation_lags(len(y), len(x), mode='full'); m = abs(lags) <= 800
    lag = int(lags[m][np.argmax(cc[m])])*12; n = min(len(src), len(dst)-max(lag, 0))
    aa = src[:n].astype(float); bb = dst[max(lag, 0):max(lag, 0)+n].astype(float)
    corr = float(np.corrcoef(aa, bb)[0, 1]); gain = float(20*np.log10(np.sqrt(np.mean(bb**2))/np.sqrt(np.mean(aa**2))))
    checks.update(full_audio_not_truncated=len(dst) >= len(src)-1600, zero_delay=abs(lag) <= 12, audio_correlation=corr > .999, audio_gain_unchanged=abs(gain) < .1)
    R = 79/30
    times = [0, .5, 1.5, 2.5, R-1/30, R, R+1/30, 4.0, 5.9, 202/30, 203/30, 7.6, 8.9, 286/30, 287/30, 11.0, 390/30, 391/30, 14.0, 16.2, 17.8,
             627/30, 628/30, 22.0, 23.3, 727/30, 728/30, 25.6, 26.8, (expected-1)/30]
    frames = []
    for i, t in enumerate(times):
        im = frame(video, t); im.save(qa/f'frame_{i:02d}_{t:.3f}.jpg', quality=92); frames.append(im)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 18)
    for j in range(0, len(frames), 6):
        sheet = Image.new('RGB', (1170, 1466), (12, 15, 16)); d = ImageDraw.Draw(sheet)
        for i, (t, im) in enumerate(zip(times[j:j+6], frames[j:j+6])):
            xx = i % 3*390; yy = i//3*733; sheet.paste(im.resize((390, 693), Image.Resampling.LANCZOS), (xx, yy+30)); d.text((xx+8, yy+5), f'{t:.3f}s', font=font, fill=(235, 225, 203))
        sheet.save(qa/f'encoded_phone_sheet_{j//6+1}.jpg', quality=92)
    ns = [b+k for b in [79, 203, 287, 391, 628, 728] for k in [0, 6, 12, 18, 24, 30] if b+k < expected]
    sel = '+'.join(f'eq(n\\,{v})' for v in ns)
    run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', str(video), '-vf', f"select='{sel}',scale=180:320,tile=6x6", '-fps_mode', 'vfr', '-frames:v', '1', str(qa/'encoded_motion_sheet.jpg')])
    main_lumas = [float(np.asarray(im).mean()) for t, im in zip(times, frames) if t >= R]
    checks['no_black_main_samples'] = min(main_lumas) > 8
    data = video.read_bytes(); checks['faststart'] = 0 < data.find(b'moov') < data.find(b'mdat')
    rec = json.loads((OUT/'NaAaungaKabhi_UPLOAD.render.json').read_text(encoding='utf-8'))
    checks['reveal_frame_79_as_approved'] = rec['intro_frames'] == 79
    checks['approved_hook'] = rec['selected_hook']['text'] == 'Itni door aakar kya mila tumhe? 🥀'
    vi = subprocess.run([sys.executable, str(ROOT/'engine/verify_signature.py'), str(video)], capture_output=True, text=True)
    (qa/'verify_signature.txt').write_text(vi.stdout+vi.stderr, encoding='utf-8'); checks['verify_signature_pass'] = vi.returncode == 0
    hook = subprocess.run([sys.executable, str(ROOT/'engine/hook_check.py'), str(video), str(qa)], capture_output=True, text=True)
    (qa/'hook_check.txt').write_text(hook.stdout+hook.stderr, encoding='utf-8')
    result = dict(video=str(video), sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), kbps=kbps, checks=checks,
                  technical_status='PASSED' if all(checks.values()) else 'FAILED',
                  audio=dict(source_samples_48k=len(src), output_samples_48k=len(dst), delay_samples=lag, correlation=corr, gain_db=gain),
                  frame_count=int(s['nb_read_frames']), hook_exit_code=hook.returncode, hook_output=hook.stdout[-1500:],
                  hook_note='Opening 0-2.633 s is the approved black Intezaar title card; generic first-3s footage gate is informational for signature reels.',
                  manual_status='PENDING actual encoded phone and motion review')
    (qa/'report.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['sha256', 'bytes', 'kbps', 'checks', 'technical_status', 'audio', 'hook_exit_code']}, indent=1, ensure_ascii=False), flush=True)
if __name__ == '__main__': main()
