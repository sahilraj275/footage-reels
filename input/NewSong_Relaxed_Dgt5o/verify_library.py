import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def md5(p):
    h=hashlib.md5()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));selected=json.loads((P/'selected_sources.json').read_text(encoding='utf-8'));proof=[]
for s in selected:
    download=Path(s['download']);src=download if download.exists() else P/'picks'/s['file'];matches=[r for r in rows if r['md5']==md5(src)];assert matches,'Source not archived: '+str(src)
    dst=ROOT/'library'/matches[0]['file'];assert sha(src)==s['sha256']==sha(dst)
    proof.append(dict(source_id=s['source_id'],download=str(src),library=str(dst),sha256=s['sha256'],md5=matches[0]['md5']))
(P/'library_preservation.json').write_text(json.dumps(dict(date='2026-12-10',status='ALL4DOWNLOADS_SHA256_PRESERVED',catalog_count=len(rows),files=proof,cleanup_performed=False,delivery_use_recorded=False),indent=2)+'\n',encoding='utf-8');print('All4Downloads preserved; catalog',len(rows),flush=True)
