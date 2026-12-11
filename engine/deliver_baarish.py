"""Deliver FOOTAGE REELS #7 Baarish Mein Phir / Thehro Na: ONE upload file (IG + YT Shorts, 2-pass x264 9 Mbps), 2 covers,
into Desktop\\Footage Reels\\<Reel> and mirror Desktop\\Footage Reels -> H:\\My Drive\\Footage Reels (own folder, apart from
Teal Reels), SHA256-checked. Run from c:\\footage-reels after output/BaarishMeinPhir/BaarishMeinPhir_render.mp4 is approved.
"""
from pathlib import Path
import subprocess, hashlib, json

MASTER = Path('output/BaarishMeinPhir/BaarishMeinPhir_render.mp4').resolve()
ROOT_DESK = Path(r'C:\Users\shahi\OneDrive\Desktop\Footage Reels')
DEST = ROOT_DESK / 'BaarishMeinPhir_AWishInTheRain'
DRIVE = Path(r'H:\My Drive\Footage Reels')
X264 = ['-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'film', '-profile:v', 'high', '-level', '4.2',
        '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-g', '60', '-threads:v', '4']


def ff(args, progress=None):
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-threads', '2', '-filter_threads', '1']
    if progress:
        cmd += ['-stats_period', '2', '-progress', str(progress)]
    subprocess.run([*cmd, *args], check=True)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert MASTER.exists(), 'render first'
    qa = json.loads((Path('reports/BaarishMeinPhir/qa.json')).read_text(encoding='utf-8'))
    assert qa['status'] == 'PASSED', 'complete master QA first'
    assert sha(MASTER) == qa['master_sha256'], 'master differs from the checked final video'
    assert DEST.resolve().is_relative_to(ROOT_DESK.resolve())
    assert DRIVE.parent.exists(), 'Google Drive is unavailable'
    DEST.mkdir(parents=True, exist_ok=True)
    dst = DEST / 'BaarishMeinPhir_AWishInTheRain_UPLOAD.mp4'
    log = str(MASTER.parent / 'baarish_2pass')
    print('Encoding upload: pass 1/2', flush=True)
    ff(['-i', str(MASTER), '-map', '0:v:0', *X264, '-an', '-pass', '1', '-passlogfile', log, '-f', 'null', '-'],
       MASTER.parent / 'delivery_pass1.txt')
    print('Encoding upload: pass 2/2', flush=True)
    ff(['-i', str(MASTER), '-map', '0:v:0', '-map', '0:a:0', *X264, '-pass', '2', '-passlogfile', log,
        '-c:a', 'copy', '-movflags', '+faststart', str(dst)], MASTER.parent / 'delivery_pass2.txt')
    print('wrote', dst, flush=True)
    for sec, name in [(1.0, 'BaarishMeinPhir_cover1_thehro_rain.jpg'), (10.5, 'BaarishMeinPhir_cover2_khwahish_lamp.jpg')]:
        ff(['-ss', str(sec), '-i', str(MASTER), '-frames:v', '1', '-q:v', '1', str(DEST / name)])
    drive_dest = DRIVE / DEST.name
    drive_dest.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(['robocopy', str(DEST), str(drive_dest), '/E', '/R:2', '/W:2', '/NP', '/NFL', '/NDL'],
                       capture_output=True, text=True)
    if r.returncode >= 8:
        raise RuntimeError(f'robocopy failed ({r.returncode}): {r.stdout} {r.stderr}')
    print('robocopy exit', r.returncode, flush=True)
    verified = []
    for f in sorted(DEST.iterdir()):
        d = DRIVE / DEST.name / f.name
        digest = sha(f)
        assert d.exists() and digest == sha(d), f'MISSING / MISMATCH: {f.name}'
        verified.append(dict(file=f.name, bytes=f.stat().st_size, sha256=digest))
        print(f.name, 'SHA256 match', flush=True)
    result = dict(date='2026-12-06', desktop=str(DEST), drive=str(drive_dest), files=verified,
                  robocopy_exit_code=r.returncode, audio='AAC stream copied directly from the checked master')
    (MASTER.parent / 'delivery_manifest.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
