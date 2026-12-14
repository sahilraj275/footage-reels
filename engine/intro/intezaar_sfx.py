"""Isolate the original film cues from Video-61172.mp4. No synthesized layers."""
from pathlib import Path
import subprocess
import sys
import wave
import numpy as np

RATE = 48000
SAMPLES = 187200
CLICKS = ((.310,.470),(.645,.966),(1.540,1.705),(1.812,1.948),
          (2.435,2.622),(2.878,2.990),(3.002,3.134))
SWEEP = (3.442,3.812)

def effects(source):
    # SciPy is needed only to recover the preset, never for a normal render.
    from scipy.signal import stft, istft
    from scipy.ndimage import median_filter, gaussian_filter
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(source),
        '-map','0:a:0','-t','3.9','-ar',str(RATE),'-ac','2','-f','s16le','-'])
    x = np.frombuffer(raw,'<i2').reshape(-1,2)/32768.
    if len(x) != SAMPLES:
        raise ValueError('Expected the original 3.9 s opening')
    params = dict(fs=RATE,nperseg=1440,noverlap=1200)
    f,t,z = stft(x.mean(1),**params)

    def gate(start,end,ramp=.014):
        return np.clip(np.minimum(t-start,end-t)/ramp,0,1)

    def high(low,top):
        return np.clip((f[:,None]-low)/(top-low),0,1)

    # Retain short broadband transients. Downweight sustained singing and
    # low-frequency percussion. Apply one shared mask to preserve stereo timing.
    p = median_filter(abs(z),(13,1))
    h = median_filter(abs(z),(1,35))
    clicks = sum(gate(*region) for region in CLICKS)
    mask = (p**2/(p**2+4*h**2+1e-15))*high(340,1200)*clicks
    # Preserve the low rushing sound of the final flash in its own window.
    sweep = gate(*SWEEP,.035)*(.93-.83*high(360,670))*(1-high(3600,7200))
    for note in (345, 695, 870, 1040, 1390):
        sweep *= 1-.91*np.exp(-.5*((f[:,None]-note)/27)**2)
    mask = gaussian_filter(np.maximum(mask,sweep),(.6,.65))
    return np.column_stack([istft(stft(channel,**params)[2]*mask,**params)[1]
                            for channel in x.T])

def write(path,source):
    pcm = (np.clip(effects(source),-.99,.99)*32767).astype('<i2')
    with wave.open(str(path),'wb') as wav:
        wav.setparams((2,2,RATE,0,'NONE',''))
        wav.writeframes(pcm.tobytes())

if __name__=='__main__':
    write(Path(__file__).resolve().parents[2]/'templates'/'intezaar'/'intro.wav',sys.argv[1])
