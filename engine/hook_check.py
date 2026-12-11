"""Hook gate: check the first 3 seconds of a finished Reel before it is delivered.

Instagram's "skip rate" = share of views that swipe away within the first 3 s. It is the #1 reach
signal, and our first 3 reels had 58-65% (too high) while their share rates were good: the openings
lose people, the content keeps the ones who stay. This script measures the opening and writes a
contact sheet (0, 0.25, 0.5, 1, 1.5, 2, 3 s) to look at.

usage: python engine/hook_check.py <video.mp4> [out_dir]
"""
import subprocess, sys, os
import numpy as np

FPS = 30
W, H = 216, 384          # analysis size (9:16)


def frames(path, seconds=3.0):
    cmd = ["ffmpeg", "-v", "error", "-t", str(seconds), "-i", path,
           "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)


def luma(f):
    return 0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2]


def main():
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(path))
    os.makedirs(out, exist_ok=True)
    name = os.path.splitext(os.path.basename(path))[0]
    fr = frames(path)
    L = np.stack([luma(f) for f in fr])

    f0_mean = L[0].mean()
    f0_contrast = L[0].std()
    dark = (L.reshape(len(L), -1).mean(1) < 18)
    first_lit = int(np.argmax(~dark)) if (~dark).any() else len(L)
    diff = np.abs(np.diff(L, axis=0)).reshape(len(L) - 1, -1)
    moving = (diff > 6).mean(1)            # share of pixels that change per frame
    move_1s = moving[:FPS].mean() * 100
    move_3s = moving.mean() * 100
    # colourfulness (Hasler-Suesstrunk) of frame 0
    r, g, b = fr[0][..., 0], fr[0][..., 1], fr[0][..., 2]
    rg, yb = r - g, 0.5 * (r + g) - b
    colorful = np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)

    fails = []
    if first_lit > 0:
        fails.append(f"frame 0 is black ({first_lit} dark frames) -> black cover/thumbnail + instant skips")
    if f0_contrast < 30:
        fails.append(f"frame 0 is flat (contrast {f0_contrast:.0f} < 30): reads as an empty screen")
    if move_1s < 3:
        fails.append(f"almost nothing moves in the first second ({move_1s:.1f}% of pixels/frame)")
    if colorful < 25:
        fails.append(f"frame 0 is dull (colourfulness {colorful:.0f} < 25)")

    print(f"{name}")
    print(f"  frame0: brightness {f0_mean:.0f}, contrast {f0_contrast:.0f}, colourfulness {colorful:.0f}")
    print(f"  motion: first 1 s {move_1s:.1f}%  |  first 3 s {move_3s:.1f}%  (pixels changing per frame)")
    print("  MANUAL (look at the sheet): is a BIG lyric line readable by 1 s? is the best image of the video "
          "visible by 1 s? is a face/eye contact or an action already happening?")
    for f in fails:
        print("  FAIL:", f)
    if not fails:
        print("  numbers OK")

    sheet = os.path.join(out, f"{name}_hook.jpg")
    sel = "+".join(f"eq(n\\,{n})" for n in (0, 8, 15, 30, 45, 60, 90))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf",
                    f"select='{sel}',scale=270:480,tile=7x1", "-frames:v", "1", sheet], check=True)
    print("  sheet:", sheet)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
