from pathlib import Path
import sys,subprocess
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json,file_hash
out=ROOT/'output'/P.name;video=out/f'{P.name}_UPLOAD.mp4'
files=[(video,'TujheSochen_SleeplessNights_UPLOAD.mp4')]
for t,name in [(0,'TujheSochen_cover1_bonfire.jpg'),(17.1,'TujheSochen_cover2_moon.jpg')]:
 path=out/name
 subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',str(video),'-frames:v','1','-q:v','1',str(path)],check=True)
 files.append((path,name))
for name in ['Instagram_Reels.txt','YouTube_Shorts.txt']:files.append((P/'Captions'/name,'Captions/'+name))
write_json(out/'local_package.json',dict(status='LOCAL_FILES_READY_QA_PENDING',files=[dict(source=str(path),delivery_name=name,bytes=path.stat().st_size,sha256=file_hash(path)) for path,name in files],external_copies=False))
print('Local upload, two covers and two captions staged by exact hash; no external copy yet.')
