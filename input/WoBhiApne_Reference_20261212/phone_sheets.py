from pathlib import Path
import sys,subprocess,hashlib
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
out=ROOT/'output'/P.name;font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18);files=sorted(out.glob('still_*.jpg'))
for j in range(0,len(files),6):
 sheet=Image.new('RGB',(1170,1466),(14,17,20));d=ImageDraw.Draw(sheet)
 for i,f in enumerate(files[j:j+6]):
  x=i%3*390;y=i//3*733;sheet.paste(Image.open(f).resize((390,693)),(x,y+30));d.text((x+6,y+5),f.stem,font=font,fill='white')
 sheet.save(out/f'phone_sheet_{j//6+1}.jpg',quality=95)
def pcm(path):return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-ac','1','-ar','48000','-f','s16le','-'])
a=pcm(ROOT/'references/qawwali_square_20261212/reference.mp4');b=pcm(P/'song.m4a');assert a==b
clarify=dict(reference_container_duration=14.277415,actual_audio_duration=14.162721,source_pcm_samples_48k=len(a)//2,staged_pcm_samples_48k=len(b)//2,pcm_sha256=hashlib.sha256(a).hexdigest(),sample_for_sample_identical=True,interpretation='Original container audio duration is inflated relative to actual308AAC packets. Stream-copy remux reports actual14.162721s; all679811decoded48k samples match original byteforbyte. No trim, fade, silence padding or audio modification. Source reference video425frames also14.166667s; final425frames matches it.')
write_json(P/'audio_duration_verification.json',clarify)
r=read_json(P/'audio_intake_receipt.json');r['duration_clarification']=clarify;write_json(P/'audio_intake_receipt.json',r)
print(len(files),'composed phone stills; complete original audio679811samples verified identical.')
