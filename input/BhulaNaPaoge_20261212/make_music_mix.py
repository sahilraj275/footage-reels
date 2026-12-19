"""User request 2026-12-16: add the user-supplied karaoke as a mild, soft background bed under the friend's a cappella vocal.
Vocal unprocessed; whole mix gets one uniform master gain so the sum peaks at -1 dBFS (source vocal already hits 0 dBFS). Karaoke verse (62.018 s, 16-beat lines of 9.03 s) pitch-shifted -485 cents and
stretched line by line onto the vocal line onsets. Video stream copied unchanged from the delivered UPLOAD."""
from pathlib import Path
import json, hashlib, subprocess, sys
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; P = Path(__file__).resolve().parent; OUT = ROOT/'output'/P.name
SR = 48000; N = 2265600                      # exact audio length of the delivered UPLOAD (47.2 s)
KAR = P/'karaoke/karaoke_source.mp3'; PITCH = 2**(-485/1200)
K0, SLOT = 62.018, 9.03                       # karaoke verse start and 16-beat line length
VOC = [0.8, 9.0, 17.1, 23.9, 32.3, 40.1]      # friend's line onsets (vocal energy)
BED_BELOW_VOCAL_DB = 15.0; XF = 0.06

def dec(args, ch):
    raw = subprocess.run(['ffmpeg', '-v', 'error'] + args + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()

def segment(src_start, src_dur, tempo):
    af = f'rubberband=tempo={tempo:.6f}:pitch={PITCH:.6f}:pitchq=quality:transients=smooth'
    return dec(['-ss', f'{src_start:.4f}', '-t', f'{src_dur+XF*tempo:.4f}', '-i', str(KAR), '-af', af], 2)

vocal = dec(['-i', str(P/'song.m4a')], 1)[:N, 0]
assert len(vocal) == N
bed = np.zeros((N + SR, 2), np.float32)
ends = VOC[1:] + [N/SR]
plan = []
for i, (a, b) in enumerate(zip(VOC, ends)):
    tempo = SLOT/(b-a) if i < 5 else SLOT/(ends[4]-VOC[4])   # last line keeps the previous pace, faded at the end
    src = K0 + SLOT*i; tgt = a
    if i == 0:                                               # lead-in under the 0.8 s pre-roll
        src -= a*tempo; tgt = 0.0
    dur = (b - tgt)*tempo
    seg = segment(src, dur, tempo)
    s = int(round(tgt*SR)); L = min(len(seg), len(bed)-s); seg = seg[:L]
    x = int(XF*SR)
    if i > 0:                                                # equal-power crossfade into the previous segment's tail
        r = np.linspace(0, 1, x)[:, None]; seg[:x] *= np.sin(r*np.pi/2)
        bed[s:s+x] *= np.cos(r*np.pi/2)
        bed[s+x:s+L] = 0
    bed[s:s+L] += seg
    plan.append(dict(line=i+1, karaoke_start=round(src, 3), karaoke_dur=round(dur, 3), tempo=round(tempo, 4), target_start=round(tgt, 3)))
bed = bed[:N]
# soft tone: high-pass 90 Hz, low-pass 7 kHz
tmp = P/'karaoke/bed_raw.f32'; bed.astype(np.float32).tofile(tmp)
bed = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', str(tmp),
      '-af', 'highpass=f=90,lowpass=f=7000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:N].copy()
tmp.unlink()
# level: bed RMS (while vocal sings) sits BED_BELOW_VOCAL_DB under vocal RMS
active = np.convolve(vocal**2, np.ones(4800)/4800, 'same') > 10**(-40/10)
v_rms = np.sqrt(np.mean(vocal[active]**2)); b_rms = np.sqrt(np.mean(bed[active]**2))
g = v_rms/b_rms*10**(-BED_BELOW_VOCAL_DB/20); bed *= g
# fades: in over the first 1.0 s, out over the last 1.8 s
fi = int(1.0*SR); fo = int(1.8*SR)
bed[:fi] *= np.linspace(0, 1, fi)[:, None]**2; bed[-fo:] *= np.linspace(1, 0, fo)[:, None]**1.5
mix = vocal[:, None] + bed
raw_peak = float(np.abs(mix).max())
master = min(1.0, 10**(-1/20)/raw_peak)                      # source vocal already peaks at 0 dBFS: uniform master gain to -1 dBFS
mix *= master; peak = float(np.abs(mix).max())
wav = P/'karaoke/mix_with_music.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', str(wav)],
               input=mix.astype(np.float32).tobytes(), check=True)
bedwav = P/'karaoke/bed_only.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', str(bedwav)],
               input=bed.astype(np.float32).tobytes(), check=True)
src_video = OUT/'BhulaNaPaoge_UPLOAD.mp4'; dst = OUT/'BhulaNaPaoge_WithMusic_UPLOAD.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src_video), '-i', str(wav), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', str(dst)], check=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
rec = dict(output=str(dst), sha256=sha(dst), source_video=str(src_video), source_video_sha256=sha(src_video), video='stream copy, unchanged',
           karaoke=str(KAR), karaoke_sha256=sha(KAR), pitch_cents=-485, slot_seconds=SLOT, verse_start=K0, segments=plan,
           bed_gain_db=round(20*np.log10(g), 2), bed_below_vocal_db=BED_BELOW_VOCAL_DB, vocal_processing='none (shape/balance unchanged)', master_gain_db=round(20*np.log10(master), 2), raw_sum_peak=round(raw_peak, 4), mix_peak=round(peak, 4),
           eq='highpass 90 Hz, lowpass 7 kHz', fades='in 1.0 s, out 1.8 s')
(P/'karaoke/music_mix_receipt.json').write_text(json.dumps(rec, indent=2, default=float)+'\n', encoding='utf-8')
print(json.dumps(rec, indent=1, default=float))
