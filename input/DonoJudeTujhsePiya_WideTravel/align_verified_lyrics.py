"""Prompted windows against the unchanged user recording; save raw onsets."""
from pathlib import Path
import subprocess,json,time
import numpy as np
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parent
WINDOWS=[(0.,9.4,'نورِ جہاں اور نورِ محبت دونوں جڑے تجھ سے پیا'),
 (9.0,18.5,'پاگل یا جوگی مجھ کو کہو تم ہاں میرا عشق سب سے جدا'),
 (18.1,27.609932,'تیری ہی خاطر لوں سو جنم میں چاہے ہو جو بھی بھلا')]

def main():
    start=time.time();m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=4,num_workers=1)
    result=[]
    for index,(a,b,text) in enumerate(WINDOWS):
        raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',str(P/'song.mp3'),'-t',str(b-a),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
        segments,info=m.transcribe(np.frombuffer(raw,np.float32),language='ur',initial_prompt=text,word_timestamps=True,beam_size=5,temperature=0,condition_on_previous_text=False)
        for s in segments:
            row={'start':a+s.start,'end':a+s.end,'text':s.text,'words':[{'word':w.word,'start':a+w.start,'end':a+w.end,'probability':w.probability} for w in s.words]};result.append(row);print(json.dumps(row,ensure_ascii=True),flush=True)
    (P/'verified_alignment.json').write_text(json.dumps({'windows':WINDOWS,'segments':result,'elapsed_seconds':round(time.time()-start,2),'closing_word':'بھلا / bhala; verified against original artist official YouTube description','source':'https://www.youtube.com/watch?v=OJixIQFF-wA'},ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
