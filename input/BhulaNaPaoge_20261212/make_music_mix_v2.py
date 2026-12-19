"""User correction 2026-12-16: play the user-supplied karaoke straight from 1:01 (61.0 s), original speed and pitch,
softly under the friend's a cappella vocal. No pitch shift, no time-stretch. Video stream copied unchanged."""
from pathlib import Path
import json, hashlib, subprocess
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; P = Path(__file__).resolve().parent; OUT = ROOT/'output'/P.name
SR = 48000; N = 2265600; KAR = P/'karaoke/karaoke_source.mp3'; START = 61.0; BELOW = 15.0
def dec(args, ch):
    raw = subprocess.run(['ffmpeg', '-v', 'error'] + args + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()
vocal = dec(['-i', str(P/'song.m4a')], 1)[:N, 0]; assert len(vocal) == N
bed = dec(['-ss', f'{START}', '-t', f'{N/SR+0.5}', '-i', str(KAR), '-af', 'highpass=f=90,lowpass=f=7000'], 2)[:N]
assert len(bed) == N
active = np.convolve(vocal**2, np.ones(4800)/4800, 'same') > 10**(-40/10)
g = np.sqrt(np.mean(vocal[active]**2))/np.sqrt(np.mean(bed[active]**2))*10**(-BELOW/20); bed *= g
fi, fo = int(0.5*SR), int(1.8*SR)
bed[:fi] *= np.linspace(0, 1, fi)[:, None]**2; bed[-fo:] *= np.linspace(1, 0, fo)[:, None]**1.5
mix = vocal[:, None] + bed; raw_peak = float(np.abs(mix).max()); master = min(1.0, 10**(-1/20)/raw_peak); mix *= master
wav = P/'karaoke/mix_with_music_v2.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', str(wav)], input=mix.astype(np.float32).tobytes(), check=True)
src = OUT/'BhulaNaPaoge_UPLOAD.mp4'; dst = OUT/'BhulaNaPaoge_WithMusic_v2_UPLOAD.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-i', str(wav), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', str(dst)], check=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = dict(output=str(dst), sha256=sha(dst), source_video_sha256=sha(src), video='stream copy, unchanged', karaoke_sha256=sha(KAR),
           karaoke_start_seconds=START, karaoke_end_seconds=round(START+N/SR, 3), pitch='original', tempo='original',
           bed_gain_db=round(float(20*np.log10(g)), 2), bed_below_vocal_db=BELOW, master_gain_db=round(float(20*np.log10(master)), 2),
           mix_peak=round(float(np.abs(mix).max()), 4), eq='highpass 90 Hz, lowpass 7 kHz', fades='in 0.5 s, out 1.8 s')
(P/'karaoke/music_mix_v2_receipt.json').write_text(json.dumps(rec, indent=2)+'\n', encoding='utf-8'); print(json.dumps(rec, indent=1))
