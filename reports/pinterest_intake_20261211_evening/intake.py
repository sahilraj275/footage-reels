"""Read-only scoped intake of new hash-named Pinterest Downloads."""
from pathlib import Path
import sys,re,subprocess,io,csv
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from footage.visual import probe
P=Path(__file__).resolve().parent
collection=read_json(ROOT/'library/pinterest/catalog.json');known=collection['entries'];files=[];duplicates=[]
for f in sorted(Path('C:/Users/shahi/Downloads').glob('*.mp4')):
 if not re.fullmatch(r'[0-9a-f]{31,32}(?:_720w)?\.mp4',f.name):continue
 digest=file_hash(f)
 if digest in known:
  duplicates.append(dict(path=str(f),sha256=digest));continue
 info=probe(f);files.append(dict(path=str(f),sha256=digest,md5=file_hash(f,'md5'),bytes=f.stat().st_size,info=info))
write_json(P/'intake.json',dict(new=files,already_archived=duplicates,scope='Hash-named MP4 downloads only; unrelated older/personal media excluded.'))
write_json(P/'before.json',dict(collection=collection,approved_index_sha256=file_hash(ROOT/'library/approved/index.json'),catalog=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig'))),library_files={r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns) for r in csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig'))}))
for k in range(0,len(files),3):
 sheet=Image.new('RGB',(1080,3*420),(14,17,20));d=ImageDraw.Draw(sheet)
 for row,r in enumerate(files[k:k+3]):
  for col,t in enumerate([.2,r['info']['duration']/2,max(.2,r['info']['duration']-.3)]):
   b=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-filter_threads','1','-ss',str(t),'-i',r['path'],'-frames:v','1','-vf','scale=350:350:force_original_aspect_ratio=decrease','-f','image2pipe','-c:v','png','-'])
   im=Image.open(io.BytesIO(b));sheet.paste(im,(col*360+(350-im.width)//2,row*420+55));d.text((col*360+5,row*420+35),f'{t:.2f}s',fill='white')
  d.text((5,row*420+5),f'{k+row+1:02} {Path(r["path"]).name} {r["info"]["width"]}x{r["info"]["height"]} {r["info"]["duration"]:.2f}s',fill='white')
 sheet.save(P/f'intake_sheet_{k//3+1:02}.jpg',quality=94)
print(f'{len(files)} new unique candidates; {len(duplicates)} already archived downloads.',flush=True)
