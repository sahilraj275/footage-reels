"""Lyric-prompted whisper on a window of the clip (clean words + onsets once the lyric is roughly known).
usage: python engine/transcribe_prompted.py song.mp3 start end "prompt text" [lang]"""
import sys, subprocess, tempfile, os
from faster_whisper import WhisperModel

song, a, b, prompt = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
lang = sys.argv[5] if len(sys.argv) > 5 else "hi"
wav = os.path.join(tempfile.gettempdir(), "_win.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", song, "-ac", "1", "-ar", "16000", wav],
               check=True)
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(wav, language=lang, initial_prompt=prompt, word_timestamps=True, beam_size=5, temperature=0,
                       condition_on_previous_text=False)
for s in segs:
    print(f"{s.start + a:6.2f}-{s.end + a:6.2f} {s.text.strip()}")
    print("   ", " ".join(f"{w.word.strip()}@{w.start + a:.2f}" for w in s.words))
