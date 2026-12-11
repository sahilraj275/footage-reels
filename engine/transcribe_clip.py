"""Prompt-free dual-language medium transcription; reusable per-song intake."""
import argparse,json,time
from pathlib import Path
from faster_whisper import WhisperModel
ap=argparse.ArgumentParser();ap.add_argument('song');ap.add_argument('out');args=ap.parse_args()
out=Path(args.out);out.mkdir(parents=True,exist_ok=True);start=time.time()
model=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=4,num_workers=1)
for lang in ['hi','ur']:
    segs,info=model.transcribe(args.song,language=lang,word_timestamps=True,beam_size=5,temperature=0,condition_on_previous_text=False)
    rows=[]
    for s in segs:
        row={'s':s.start,'e':s.end,'text':s.text,'words':[{'w':w.word,'s':w.start,'e':w.end,'p':w.probability} for w in s.words]}
        rows.append(row);print(lang,json.dumps(row,ensure_ascii=True),flush=True)
    (out/f'transcript_{lang}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('elapsed seconds',round(time.time()-start,2),flush=True)
