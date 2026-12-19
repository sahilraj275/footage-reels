"""Use concise new-entry labels that fit the existing contact-sheet cells."""
from pathlib import Path
import sys,csv
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from pinterest_library import refresh,contact_sheet
P=Path(__file__).resolve().parent
titles=['Lakeside bonfire - alternate download','Night birds above a warm-lit balcony','Rain on a car window by roadside trees','Crescent over rooftop wires and plants','Crescent through a window and branches','Warm street lamps and evening birds','Orange moon above a garden wall','Passenger view of a lit night road','Fireworks against a dark night sky']
c=read_json(ROOT/'library/pinterest/catalog.json');receipt=read_json(P/'receipt.json');by_md5={}
for row,title in zip(receipt['files'],titles):
 c['entries'][row['sha256']]['title']=title;row['title']=title;by_md5[row['md5']]=title
write_json(ROOT/'library/pinterest/catalog.json',c)
f=ROOT/'library/catalog.csv';rows=list(csv.DictReader(f.open(encoding='utf-8-sig')))
for row in rows:
 if row['md5'] in by_md5:row.update(what=by_md5[row['md5']],search=by_md5[row['md5']])
with f.open('w',encoding='utf-8',newline='') as h:
 w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
c=refresh(ROOT/'library');contact_sheet(c,ROOT/'library/pinterest')
before=read_json(P/'before.json');rows={r['file']:r for r in csv.DictReader(f.open(encoding='utf-8-sig'))}
assert all(rows[r['file']]==r for r in before['catalog'])
assert file_hash(ROOT/'library/approved/index.json')==before['approved_index_sha256']
write_json(P/'receipt.json',receipt)
print('Concise labels refreshed; all286priorcatalogrows unchanged.',flush=True)
