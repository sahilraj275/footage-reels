"""Read-only cleanup plan: exact archived Downloads and redundant render backups."""
from pathlib import Path
import csv,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
def digest(p,alg='sha256'):
    h=hashlib.new(alg)
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));by_md5={r['md5']:ROOT/'library'/r['file'] for r in rows}
audio={}
for f in (ROOT/'input').glob('*/song.mp3'):audio[digest(f,'md5')]=f
refs={digest(f,'md5'):f for f in (ROOT/'references').rglob('reference.mp4')}
plan=[];kept=[]
for f in Path('C:/Users/shahi/Downloads').iterdir():
    if not f.is_file() or f.suffix.lower() not in ['.mp4','.mp3']:continue
    if f.stat().st_mtime<1793471400:continue
    h=digest(f,'md5');archive=(by_md5 if f.suffix.lower()=='.mp4' else audio).get(h)
    if not archive:archive=refs.get(h)
    if not archive:kept.append(dict(file=str(f),reason='No verified library/audio/reference archive match'));continue
    sh=digest(f);assert sh==digest(archive)
    plan.append(dict(file=str(f),bytes=f.stat().st_size,sha256=sh,md5=h,archive=str(archive),reason='Redundant Downloads copy; exact archived bytes verified'))
def packets(f):
    return subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(f),'-map','0:v:0','-map','0:a:0','-c','copy','-f','streamhash','-hash','sha256','-'],text=True).strip()
for f in (ROOT/'output').rglob('*_before_metadata_*.mp4'):
    counterpart=f.parent/(f.name.split('_before_metadata_')[0]+'_render.mp4')
    if counterpart.exists():
        a,b=packets(f),packets(counterpart)
        if a==b:plan.append(dict(file=str(f),bytes=f.stat().st_size,sha256=digest(f),archive=str(counterpart),archive_sha256=digest(counterpart),streamhash=a,reason='Obsolete pre-metadata backup; video/audio packet bytes match retained corrected render'))
        else:kept.append(dict(file=str(f),reason='Packet hash differs; preserve'))
    else:kept.append(dict(file=str(f),reason='No exact corrected counterpart identified'))
for f in (ROOT/'output').rglob('*_SMALL.mp4'):
    counterpart=f.with_name(f.name.replace('_SMALL.mp4','_UPLOAD.mp4'))
    if counterpart.exists():plan.append(dict(file=str(f),bytes=f.stat().st_size,sha256=digest(f),archive=str(counterpart),archive_sha256=digest(counterpart),reason='Obsolete SMALL review export; completed UPLOAD and original renderer output retained'))
result=dict(date='2026-12-10',status='READ_ONLY_PLAN',authorization='User requested unnecessary Downloads and unused render cleanup; recycle only after final delivery and current source preservation',files=plan,kept=kept,total_candidate_bytes=sum(x['bytes'] for x in plan))
(P/'cleanup_plan.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(len(plan),'files',result['total_candidate_bytes'],'bytes; no deletion performed',flush=True)
