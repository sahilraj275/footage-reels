"""Prepare six watermarked reels locally. Never overwrites Desktop or Drive deliveries.

python engine/watermark_reels.py --preview
python engine/watermark_reels.py --render
"""
import argparse
import ast
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont
import watermark

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output/Scenebysahil_ReferenceWatermark"
DESKTOP = Path(r"C:\Users\shahi\OneDrive\Desktop\Footage Reels")
REELS = [
    ("IshqMohabbat_SunsetToNight", "IshqMohabbat/IshqMohabbat_render.mp4", "render_footage_ishq", "Ishq Mohabbat"),
    ("TereLayiGulab_RosesToStars", "TereLayiGulab/TereLayiGulab_render.mp4", "render_gulab", "Tere Layi Gulab"),
    ("AashiqDil_LookingUp", None, "render_aashiq", "Aashiq Dil"),
    ("PhirSe_RainToNight", None, "render_phirse", "Phir Se"),
    ("TereBadle_RainAndWarmth", "TereBadleMainRoLeta/TereBadleMainRoLeta_render.mp4", "render_terebadle", "Tere Badle"),
    ("WohBaharein_NightsWeShared", "WohBaharein/WohBaharein_render.mp4", "render_wohbaharein", "Woh Baharein"),
]


def ff(args, **kwargs):
    return subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-threads", "2",
                           "-filter_threads", "1", "-filter_complex_threads", "1", *map(str, args)], check=True, **kwargs)


def probe(path):
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))


def video(info):
    return next(s for s in info["streams"] if s["codec_type"] == "video")


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def audio_hash(path):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-c:a", "copy",
                                    "-f", "hash", "-hash", "sha256", "-"], text=True).strip()


def frame(path, sec, width=1080):
    buf = ff(["-ss", f"{sec:.6f}", "-i", path, "-map", "0:v:0", "-frames:v", "1", "-vf", f"scale={width}:-1",
              "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(buf)).convert("RGB")


def shot_times(renderer):
    tree = ast.parse((ROOT / "engine" / f"{renderer}.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SHOTS" for t in node.targets):
            return [float(row[0]) for row in ast.literal_eval(node.value)]
    raise RuntimeError(f"No SHOTS in {renderer}")


def sources(reel):
    name, master, _, _ = reel
    upload = DESKTOP / name / f"{name}_UPLOAD.mp4"
    src = ROOT / "output" / master if master else ROOT / "input/WatermarkOriginals" / upload.name
    assert src.is_file() and upload.is_file(), f"Missing source: {src} / {upload}"
    return src, upload


def placements(reel):
    return watermark.plan(None, None, None)


def image_mark(im, sec, placement):
    sprite, (x, y) = watermark.sprite(im.width, im.height)
    y += round((watermark.center_at(sec, placement) - watermark.CENTER[1]) * im.height / 1920)
    im.paste(sprite, (x, y), sprite)
    return im


def sheet(tiles, path, cols=3, tile_width=360):
    font = ImageFont.truetype(str(watermark.FONT), 17)
    rows = math.ceil(len(tiles) / cols)
    canvas = Image.new("RGB", (cols * tile_width, rows * 674), (19, 22, 26))
    d = ImageDraw.Draw(canvas)
    for i, (im, label) in enumerate(tiles):
        x, y = i % cols * tile_width, i // cols * 674
        canvas.paste(im.resize((tile_width, 640), Image.Resampling.LANCZOS), (x, y + 30))
        d.text((x + 9, y + 5), label, font=font, fill=(236, 237, 239))
    canvas.save(path, quality=94)


def preview():
    OUT.mkdir(parents=True, exist_ok=True)
    watermark.save_png(OUT / "watermark.png")
    tiles = []
    for reel in REELS:
        src, _ = sources(reel)
        placement = placements(reel)
        times = shot_times(reel[2])
        frames = []
        for i, start in enumerate(times):
            im = frame(src, start + 0.4)
            image_mark(im, start + .4, placement)
            frames.append((im, f"{i+1} | {start + .4:.2f}s"))
        folder = OUT / reel[0]
        folder.mkdir(exist_ok=True)
        (folder / "placement.json").write_text(json.dumps(placement, indent=2), encoding="utf-8")
        sheet(frames, folder / "placement_check.jpg", cols=3)
        frames[0][0].save(folder / "preview.jpg", quality=96)
        tiles.append((frames[0][0], reel[3]))
        print("Preview:", reel[3], flush=True)
    sheet(tiles, OUT / "watermark_preview.jpg")
    print(OUT / "watermark_preview.jpg", flush=True)


def qa(dst, src, audio_src, folder, renderer, placement):
    original, encoded = video(probe(src)), video(probe(dst))
    assert (encoded["width"], encoded["height"], encoded["r_frame_rate"]) == (1080, 1920, "30/1")
    assert encoded["nb_frames"] == original["nb_frames"], "frame count changed"
    orig_audio, new_audio = audio_hash(audio_src), audio_hash(dst)
    assert orig_audio == new_audio, "AAC packet stream changed"
    ff(["-xerror", "-i", dst, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"])
    duration = float(encoded["duration"])
    cuts = shot_times(renderer)
    times = sorted({0.0, duration - 1/30, max(0, duration - .3), *[max(0, t - 1/30) for t in cuts[1:]],
                    *[t + 1/30 for t in cuts[1:]], *[t + .4 for t in cuts]})
    tiles = [(frame(dst, t, 360), f"{t:.2f}s") for t in times if t < duration]
    sheet(tiles, folder / "encoded_qa.jpg", cols=5)
    hook_cmd = ["python", str(ROOT / "engine/hook_check.py")]
    hook_run = subprocess.run([*hook_cmd, str(dst), str(folder / "qa")], capture_output=True, text=True)
    assert hook_run.returncode in (0, 1), hook_run.stderr
    hook = hook_run.stdout
    inherited_warnings = []
    if hook_run.returncode:
        baseline = subprocess.run([*hook_cmd, str(src), str(folder / "qa/source")], capture_output=True, text=True)
        assert baseline.returncode in (0, 1), baseline.stderr
        original_warnings = {s.strip() for s in baseline.stdout.splitlines() if "FAIL:" in s}
        revised_warnings = {s.strip() for s in hook.splitlines() if "FAIL:" in s}
        assert revised_warnings <= original_warnings, f"New hook warnings: {revised_warnings - original_warnings}"
        inherited_warnings = sorted(revised_warnings)
        (folder / "source_hook_check.txt").write_text(baseline.stdout, encoding="utf-8")
    (folder / "hook_check.txt").write_text(hook, encoding="utf-8")
    result = dict(video=str(dst), source=str(src), audio_source=str(audio_src), width=1080, height=1920, fps=30,
                  frames=int(encoded["nb_frames"]), duration=duration, audio_hash=new_audio, audio_unchanged=True,
                  decode_passed=True, sha256=sha(dst), source_sha256=sha(src), audio_source_sha256=sha(audio_src),
                  watermark=dict(**watermark.style(), placement=placement), hook=hook, inherited_hook_warnings=inherited_warnings)
    (folder / "qa.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def covers(reel, placement):
    name = reel[0]
    folder = OUT / name
    cover_times = [(0, 9.6), (0, 17.2), (0, 15), (0, 11), (0, 26), (0, 6.1)][REELS.index(reel)]
    for i, cover in enumerate(sorted((DESKTOP / name).glob("*_cover*.jpg"))):
        im = Image.open(cover).convert("RGB")
        image_mark(im, cover_times[i], placement)
        im.save(folder / cover.name, quality=96)


def render():
    OUT.mkdir(parents=True, exist_ok=True)
    mark = OUT / "watermark.png"
    x, y = watermark.save_png(mark)
    results = []
    for reel in REELS:
        name, _, renderer, title = reel
        src, audio_src = sources(reel)
        assert video(probe(src))["nb_frames"] == video(probe(audio_src))["nb_frames"]
        folder = OUT / name
        folder.mkdir(exist_ok=True)
        placement = json.loads((folder / "placement.json").read_text(encoding="utf-8"))
        dst = folder / f"{name}_UPLOAD.mp4"
        pending = folder / f"{name}_pending.mp4"
        if (folder / "qa.json").is_file() and dst.is_file():
            previous = json.loads((folder / "qa.json").read_text(encoding="utf-8"))
            if previous["sha256"] == sha(dst) and previous["watermark"] == dict(**watermark.style(), placement=placement):
                covers(reel, placement)
                results.append(previous)
                print("Already checked:", title, flush=True)
                continue
        y_expr = str(placement[-1][1] - watermark.CENTER[1] + y)
        for k in range(len(placement) - 2, -1, -1):
            y_expr = f"if(lt(t,{placement[k+1][0]}),{placement[k][1] - watermark.CENTER[1] + y},{y_expr})"
        overlay = f"[0:v:0][1:v:0]overlay=x={x}:y='{y_expr}':eval=frame:eof_action=repeat:format=yuv420,format=yuv420p[v]"
        codec = ["-c:v", "libx264", "-preset", "medium", "-tune", "film", "-profile:v", "high", "-level:v", "4.2",
                 "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
                 "-color_trc", "bt709", "-b:v", "9M", "-maxrate", "12M", "-bufsize", "18M", "-g", "60", "-threads:v", "4"]
        for pass_no in (1, 2):
            print(f"{title}: pass {pass_no}/2", flush=True)
            args = ["-stats_period", "2", "-progress", folder / f"pass{pass_no}_progress.txt", "-i", src, "-i", mark]
            if pass_no == 2:
                args += ["-i", audio_src]
            args += ["-filter_complex", overlay, "-map", "[v]", *codec, "-pass", str(pass_no), "-passlogfile", folder / "x264"]
            if pass_no == 1:
                args += ["-an", "-f", "null", "-"]
            else:
                args += ["-map", "2:a:0", "-c:a", "copy", "-movflags", "+faststart", pending]
            ff(args)
        pending.replace(dst)
        print(title + ": checking frames, full decode and exact audio", flush=True)
        result = qa(dst, src, audio_src, folder, renderer, placement)
        covers(reel, placement)
        results.append(result)
        print(title + ": QA passed", flush=True)
        (OUT / "manifest.json").write_text(json.dumps(dict(status="prepared; awaiting delivery instruction", reels=results), indent=2,
                                                      ensure_ascii=False) + "\n", encoding="utf-8")
    sheet([(frame(Path(r["video"]), .4), REELS[i][3]) for i, r in enumerate(results)], OUT / "encoded_preview.jpg")
    print("All six prepared and checked:", OUT, flush=True)


def verify_timing():
    """Check stream timing independently of the compressed-audio payload check."""
    checked = []
    for reel in REELS:
        name = reel[0]
        src, audio_src = sources(reel)
        folder = OUT / name
        record = json.loads((folder / "qa.json").read_text(encoding="utf-8"))
        dst = Path(record["video"])
        assert sha(dst) == record["sha256"]
        before, after = probe(audio_src), probe(dst)
        a0 = next(s for s in before["streams"] if s["codec_type"] == "audio")
        a1 = next(s for s in after["streams"] if s["codec_type"] == "audio")
        tolerance = 1 / int(a0["sample_rate"]) + .000001
        for key in ("start_time", "duration"):
            assert abs(float(a0[key]) - float(a1[key])) <= tolerance, f"Audio {key} changed: {name}"
        assert abs(float(video(probe(src))["duration"]) - float(video(after)["duration"])) < .000001
        record["timing"] = dict(audio_start_time=float(a1["start_time"]), audio_duration=float(a1["duration"]),
                                start_and_duration_unchanged=True, video_duration_unchanged=True)
        (folder / "qa.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        checked.append(record)
        print(name + ": timing unchanged", flush=True)
    (OUT / "manifest.json").write_text(json.dumps(dict(status="prepared; awaiting delivery instruction", reels=checked),
                                                  indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--verify-timing", action="store_true")
    args = ap.parse_args()
    if args.preview:
        preview()
    if args.render:
        render()
    if args.verify_timing:
        verify_timing()
    if not (args.preview or args.render or args.verify_timing):
        ap.error("choose --preview, --render or --verify-timing")
