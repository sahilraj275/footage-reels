"""Deliver FOOTAGE REELS #1 Ishq Mohabbat Tumse Hui: ONE upload file (IG + YT Shorts, 2-pass x264 9 Mbps), 2 covers,
into Desktop\\Footage Reels\\<Reel> and mirror Desktop\\Footage Reels -> H:\\My Drive\\Footage Reels (own folder, apart from
Teal Reels), SHA256-checked. Run from c:\\footage-reels after output/IshqMohabbat/IshqMohabbat_render.mp4 is approved.
"""
from pathlib import Path
import subprocess, hashlib, time

MASTER = Path('output/IshqMohabbat/IshqMohabbat_render.mp4').resolve()
ROOT_DESK = Path(r'C:\Users\shahi\OneDrive\Desktop\Footage Reels')
DEST = ROOT_DESK / 'IshqMohabbat_SunsetToNight'
DRIVE = Path(r'H:\My Drive\Footage Reels')
X264 = ['-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'film', '-profile:v', 'high', '-level', '4.2',
        '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-g', '60']


def ff(args):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert MASTER.exists(), 'render first'
    DEST.mkdir(parents=True, exist_ok=True)
    dst = DEST / 'IshqMohabbat_SunsetToNight_UPLOAD.mp4'
    log = str(MASTER.parent / 'ishq_2pass')
    ff(['-i', str(MASTER), *X264, '-an', '-pass', '1', '-passlogfile', log, '-f', 'null', '-'])
    ff(['-i', str(MASTER), *X264, '-pass', '2', '-passlogfile', log, '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
        '-movflags', '+faststart', str(dst)])
    print('wrote', dst)
    for sec, name in [(0.0, 'IshqMohabbat_cover1_sunset_sea.jpg'), (9.6, 'IshqMohabbat_cover2_moon_fence.jpg')]:
        ff(['-ss', str(sec), '-i', str(MASTER), '-frames:v', '1', '-q:v', '1', str(DEST / name)])
    if not DRIVE.parent.exists():                                   # Google Drive for desktop not running: start it
        subprocess.Popen(['cmd', '/c', r'C:\Program Files\Google\Drive File Stream\launch.bat'])
        for _ in range(36):
            if DRIVE.parent.exists():
                break
            time.sleep(5)
    DRIVE.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(['robocopy', str(ROOT_DESK), str(DRIVE), '/E', '/R:2', '/W:2', '/NP', '/NFL', '/NDL'],
                       capture_output=True, text=True)
    print('robocopy exit', r.returncode, '(0-3 = OK)')
    for f in sorted(DEST.iterdir()):
        d = DRIVE / DEST.name / f.name
        print(f.name, 'SHA256 match' if d.exists() and sha(f) == sha(d) else 'MISSING / MISMATCH')


if __name__ == '__main__':
    main()
