"""Snap whisper word times to the singer's real onsets (vocal band 300-3000 Hz) and show the gaps between sung lines.

python engine/snap_onsets.py input/<Song>/song.mp3 0.0 4.56 9.38 ...      -> snapped onset per whisper time
python engine/snap_onsets.py input/<Song>/song.mp3 --levels 4.1-4.8 8.5-9.8 -> level (dB) every 0.05 s in each window:
                                                                              a dip then a rise = the line break = CUT

How it was used on reel #4: whisper put line starts at the previous line's end (9.38); the level print showed the dip
at 9.35-9.70 and the rise at 9.75, so the cut went to 9.72. Cuts sit on the rise, a frame or two early is fine.
"""
import subprocess, sys
import numpy as np

SR = 16000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-af",
                          "highpass=f=300,lowpass=f=3000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    path, args = sys.argv[1], sys.argv[2:]
    x = load(path)
    if args and args[0] == "--levels":
        for w in args[1:]:
            a, b = map(float, w.split("-"))
            lv = [20 * np.log10(np.sqrt((x[int(t * SR):int(t * SR) + 800] ** 2).mean()) + 1e-6)
                  for t in np.arange(a, b, 0.05)]
            print(f"{a}-{b}: " + " ".join(f"{v:.0f}" for v in lv))
        return
    hop = 160                                                       # 10 ms
    e = np.array([np.sqrt((x[i:i + 400] ** 2).mean()) for i in range(0, len(x) - 400, hop)])
    db = 20 * np.log10(e + 1e-6)
    rise = np.r_[np.zeros(5), db[5:] - db[:-5]]
    for t in map(float, args):
        i0, i1 = max(int((t - .35) * 100), 0), int((t + .25) * 100)
        seg = rise[i0:i1]
        j = int(np.argmax(seg)) + i0
        print(f"{t:6.2f} -> {j / 100 - 0.03:6.2f}  (rise {seg.max():.1f} dB)")


if __name__ == "__main__":
    main()
