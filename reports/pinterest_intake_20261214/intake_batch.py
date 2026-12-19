"""Scoped user-authorized late Pinterest intake; archive without shot approval."""
from pathlib import Path
import csv, re, sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import read_json, write_json, file_hash
from footage.visual import probe
P = Path(__file__).resolve().parent

def prepare():
    import cv2
    from PIL import Image, ImageDraw
    downloads = Path.home() / 'Downloads'
    files = sorted(p for p in downloads.iterdir() if p.is_file()
                   and re.fullmatch(r'[a-f0-9]{32}(?:_720w)?\.mp4', p.name)
                   and p.stat().st_mtime >= __import__('datetime').datetime(2026,12,14,0,0).timestamp())
    assert len(files) == 15, f'Unexpected batch size: {len(files)}'
    collection = read_json(ROOT / 'library/pinterest/catalog.json')
    rows = list(csv.DictReader((ROOT / 'library/catalog.csv').open(encoding='utf-8-sig')))
    write_json(P / 'before.json', dict(collection=collection, catalog=rows,
        approved_index_sha256=file_hash(ROOT/'library/approved/index.json'),
        library_files={r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,
            mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns) for r in rows},
        downloads={p.name:dict(bytes=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns)
                   for p in downloads.iterdir() if p.is_file()}))
    canvas = Image.new('RGB',(1440,1050),'#151515')
    draw = ImageDraw.Draw(canvas)
    items=[]
    for i,p in enumerate(files):
        info=probe(p)
        sha=file_hash(p)
        items.append(dict(path=str(p),sha256=sha,md5=file_hash(p,'md5'),bytes=p.stat().st_size,
                          probe=info,already_archived=sha in collection['entries']))
        cap=cv2.VideoCapture(str(p)); cap.set(cv2.CAP_PROP_POS_MSEC,min(1000,info['duration']*500))
        ok,frame=cap.read(); cap.release(); assert ok,p
        im=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)); im.thumbnail((230,305))
        x=(i%6)*240; y=(i//6)*350
        canvas.paste(im,(x,y+25)); draw.text((x+3,y+3),f'{i+1:02} {p.stem[:8]}',fill='white')
        draw.text((x+3,y+330),f"{info['width']}x{info['height']} {info['duration']:.1f}s",fill='white')
    canvas.save(P/'overview.jpg')
    write_json(P/'intake.json',dict(files=items))
    print(f'Prepared {len(items)} shots',flush=True)

def archive():
    from pinterest_library import archive_download, contact_sheet
    labels = [('Dark street with scattered night lights', ['street', 'night', 'dark']), ('Bonfire at night with a phone in the foreground', ['bonfire', 'flames', 'night', 'phone']), ('Orange sunset behind tree silhouettes and layered clouds', ['sunset', 'orange sky', 'clouds', 'trees']), ('Low sunset through a vehicle window beneath textured clouds', ['sunset', 'vehicle window', 'clouds']), ('Red dusk clouds above a road lined with street lamps', ['dusk', 'red clouds', 'road', 'street lamps']), ('Moon above a flower-trimmed illuminated building corner', ['moon', 'night', 'building', 'flowers']), ('Curved landscaped road beneath dramatic dusk clouds', ['road', 'trees', 'dusk', 'clouds']), ('Warmly lit entrance and trees beneath an evening sky', ['entrance', 'warm lights', 'trees', 'evening']), ('Pink clouds and small birds in an open blue sky', ['pink clouds', 'birds', 'blue sky']), ('Sunlit cloud tops against a deep blue sky', ['clouds', 'blue sky', 'golden light']), ('Peach cloud above a city framed by bare branches', ['cloud', 'city', 'branches', 'dusk']), ('Distant illuminated skyline above dark water at night', ['skyline', 'water', 'night', 'city lights']), ('Birds over a traffic signal and road at dusk', ['birds', 'traffic signal', 'road', 'dusk']), ('Night road and traffic beneath warm street lights', ['night', 'road', 'traffic', 'street lights']), ('Purple lightning above dark trees', ['lightning', 'storm', 'purple sky', 'trees', 'night'])]
    before=read_json(P/'before.json'); items=read_json(P/'intake.json')['files']; receipts=[]
    for item,(title,tags) in zip(items,labels,strict=True):
        source=Path(item['path'])
        assert source.parent.resolve()==(Path.home()/'Downloads').resolve()
        assert file_hash(source)==item['sha256'] and file_hash(source,'md5')==item['md5']
        collection=archive_download(source,title,tags,[
            'Archive only: one actual context frame inspected for descriptive naming; full motion and production review pending.',
            'Native dimensions recorded; no upscale or source quality exception granted.',
            'Pin URL, creator, country, licence and capture device unverified.',
            'Byte uniqueness does not establish a new scene; compare existing shots before production use.'
        ],ROOT/'library')
        entry=collection['entries'][item['sha256']]
        target=(ROOT/'library/pinterest'/entry['file']).resolve()
        assert file_hash(target)==item['sha256'] and file_hash(target,'md5')==item['md5']
        receipts.append(dict(path=str(source),archive=str(target),sha256=item['sha256'],md5=item['md5'],
                             bytes=item['bytes'],new=not item['already_archived'],title=entry['title']))
        print('Verified: '+entry['title'],flush=True)
    assert file_hash(ROOT/'library/approved/index.json')==before['approved_index_sha256']
    for sha,entry in before['collection']['entries'].items():
        current=dict(collection['entries'][sha]); old=dict(entry)
        current.pop('download_origins',None); old.pop('download_origins',None)
        assert current==old,sha
    rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
    now={r['file']:r for r in rows}
    for old in before['catalog']:
        assert now[old['file']]==old,old['file']
        stat=(ROOT/'library'/old['file']).stat()
        assert dict(bytes=stat.st_size,mtime_ns=stat.st_mtime_ns)==before['library_files'][old['file']]
    contact_sheet(collection,ROOT/'library/pinterest')
    write_json(P/'audit.json',dict(files=receipts,added=sum(r['new'] for r in receipts),
        collection_count=len(collection['entries']),old_entries_preserved=len(before['collection']['entries']),
        old_catalog_rows_preserved=len(before['catalog']),approved_index_unchanged=True,production_approval_granted=False))
    print('ARCHIVE COMPLETE',flush=True)

if __name__=='__main__':
    archive() if 'archive' in sys.argv else prepare()
