from pathlib import Path
import subprocess,json
from faster_whisper import WhisperModel
p=Path(__file__).parent
subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',str(p/'song.mp3'),'-ss','11.2','-t','24.6','-ac','1','-ar','16000',str(p/'asr/tail.wav')],check=True)
model=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=3,num_workers=1)
out=[]
for lang in ['hi','en']:
    segs,info=model.transcribe(str(p/'asr/tail.wav'),language=lang,word_timestamps=True,beam_size=5,temperature=0,condition_on_previous_text=False,vad_filter=True)
    for s in segs:
        row=dict(lang=lang,s=s.start+11.2,e=s.end+11.2,text=s.text,no_speech_prob=s.no_speech_prob,avg_logprob=s.avg_logprob,words=[dict(w=w.word,s=w.start+11.2,e=w.end+11.2,p=w.probability) for w in s.words]);out.append(row);print(json.dumps(row,ensure_ascii=True),flush=True)
(p/'asr/tail_review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
