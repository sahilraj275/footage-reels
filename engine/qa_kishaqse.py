"""Verify the encoded Kis Haq Se reel, its audio, cuts and loop frames."""
import hashlib
import json
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import render_kishaqse as R


def audio(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-threads", "1", "-i", str(path),
        "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "-",
    ])
    return np.frombuffer(raw, np.float32)


def main():
    video = Path(R.OUT) / "KisHaqSe_render.mp4"
    qa = Path(R.OUT) / "qa"
    qa.mkdir(exist_ok=True)
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video),
    ], text=True))
    (qa / "probe.json").write_text(json.dumps(probe, indent=2), encoding="utf-8")
    vs = next(s for s in probe["streams"] if s["codec_type"] == "video")
    aus = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    assert (vs["width"], vs["height"]) == (1080, 1920)
    assert vs["avg_frame_rate"] == "30/1" and int(vs["nb_frames"]) == R.N
    assert vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p"
    assert vs["color_space"] == "bt709"
    assert aus["channels"] == 2 and aus["codec_name"] == "aac"
    decoded = subprocess.run([
        "ffmpeg", "-v", "error", "-threads", "2", "-i", str(video),
        "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-",
    ], capture_output=True, text=True)
    assert decoded.returncode == 0 and not decoded.stderr.strip(), decoded.stderr
    print(f"Video: {R.N} frames, 1080x1920, 30 fps; complete decode passed", flush=True)

    original, encoded = audio(R.AUDIO), audio(video)
    sr = 16000
    # Estimate any delay using the first two seconds, then compare the whole recording.
    scores = []
    for lag in range(-160, 161):
        ai, bi = max(0, -lag), max(0, lag)
        a, b = original[ai:ai + 32000], encoded[bi:bi + 32000]
        scores.append(float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)))
    lag = int(np.argmax(scores)) - 160
    ai, bi = max(0, -lag), max(0, lag)
    count = min(len(original) - ai, len(encoded) - bi)
    a, b = original[ai:ai + count], encoded[bi:bi + count]
    corr = float(np.corrcoef(a, b)[0, 1])
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)))
    gain_db = float(20 * np.log10((rms(b) + 1e-12) / (rms(a) + 1e-12)))
    head_db = float(20 * np.log10((rms(b[:8000]) + 1e-12) / (rms(a[:8000]) + 1e-12)))
    tail_db = float(20 * np.log10((rms(b[-8000:]) + 1e-12) / (rms(a[-8000:]) + 1e-12)))
    audio_check = dict(source_seconds=len(original) / sr, rendered_seconds=len(encoded) / sr,
                       delay_seconds=lag / sr, correlation=corr, gain_db=gain_db,
                       first_half_second_gain_db=head_db, last_half_second_gain_db=tail_db)
    assert abs(len(original) - len(encoded)) / sr < .08, audio_check
    assert abs(lag) / sr < .01 and corr > .995, audio_check
    assert max(abs(gain_db), abs(head_db), abs(tail_db)) < .25, audio_check
    print(f"Audio: complete recording, correlation {corr:.6f}, gain {gain_db:.3f} dB, delay {lag / sr:.5f}s", flush=True)

    cut_frames = [math.ceil(s[0] * R.FPS) for s in R.SHOTS[1:]]
    groups = [(f"cut {i + 1}", [k - 1, k, k + 1]) for i, k in enumerate(cut_frames)]
    groups += [("loop", [R.N - 12, R.N - 7, R.N - 1])]
    cap = cv2.VideoCapture(str(video))
    font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 17)
    sheet_paths = []
    for page in range(math.ceil(len(groups)/3)):
        sheet = Image.new("RGB", (810, 1536), (18, 20, 24))
        draw = ImageDraw.Draw(sheet)
        for row, (name, frames) in enumerate(groups[page * 3:(page + 1) * 3]):
            for col, frame in enumerate(frames):
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame)
                ok, fr = cap.read()
                assert ok, (name, frame)
                rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
                Image.fromarray(rgb).save(qa / f"frame_{frame:04d}.jpg", quality=94)
                image = Image.fromarray(rgb).resize((270, 480), Image.Resampling.LANCZOS)
                sheet.paste(image, (col * 270, row * 512))
                draw.text((col * 270 + 8, row * 512 + 485),
                          f"{name} | {frame / R.FPS:.3f}s", font=font, fill="white")
        target = qa / f"cuts_loop_{page + 1}.jpg"
        sheet.save(target, quality=92)
        sheet_paths.append(str(target))
    cap.release()

    hook = subprocess.run(["python", str(Path(R.ROOT) / "engine/hook_check.py"), str(video), str(qa)],
                          capture_output=True, text=True)
    (qa / "hook_check.txt").write_text(hook.stdout + hook.stderr, encoding="utf-8")
    print(hook.stdout, flush=True)
    result = dict(video=str(video), frames=R.N, resolution="1080x1920", fps=30,
                  video_decode="passed", audio=audio_check, hook_exit_code=hook.returncode,
                  cut_and_loop_sheets=sheet_paths, visual_review="pending", master_sha256=hashlib.sha256(video.read_bytes()).hexdigest(), status="VISUAL_REVIEW_PENDING" if hook.returncode == 0 else "FAILED_HOOK")
    (qa / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    report=Path(R.ROOT)/"reports/KisHaqSe"
    report.mkdir(parents=True,exist_ok=True)
    (report/"qa.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print("QA sheets and report:", qa, flush=True)


if __name__ == "__main__":
    main()
