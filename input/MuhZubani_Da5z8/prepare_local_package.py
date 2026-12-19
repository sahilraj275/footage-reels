"""Prepare local cover files after technicalQA, before actual finalvisual review."""
from pathlib import Path
import sys,subprocess
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
OUT=ROOT/'output'/P.name
r=read_json(OUT/'qa_upload/report.json');assert r['technical_status']=='PASSED',r['checks']
assert file_hash(r['video'])==r['sha256']
for t,name in [(0,'MuhZubani_cover1_rain.jpg'),(21.7,'MuhZubani_cover2_nightroad.jpg')]:
 subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-filter_threads','1','-ss',str(t),'-i',r['video'],'-frames:v','1','-q:v','1',str(OUT/name)],check=True)
files=[Path(r['video']),OUT/'MuhZubani_cover1_rain.jpg',OUT/'MuhZubani_cover2_nightroad.jpg',P/'Captions/Instagram_Reels.txt',P/'Captions/YouTube_Shorts.txt']
write_json(P/'local_package.json',dict(files=[dict(path=str(p),bytes=p.stat().st_size,sha256=file_hash(p)) for p in files],status='LOCAL_READY_FOR_ACTUAL_ENCODED_AND_COVER_REVIEW',cloud_upload_confirmed=False))
print('Localfivefilepackage ready for actualreview',flush=True)
