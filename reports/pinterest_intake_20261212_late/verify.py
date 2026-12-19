from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
P=Path(__file__).resolve().parent
audit=read_json(P/'audit.json'); before=read_json(P/'before.json')
cleanup=read_json(P/'cleanup_receipt.json')
assert len(cleanup['files'])==len(audit['files'])==18
for item in audit['files']:
    assert not Path(item['path']).exists()
    assert file_hash(item['archive'])==item['sha256']
    assert file_hash(item['archive'],'md5')==item['md5']
batch={Path(i['path']).name for i in audit['files']}
unrelated=0
for name,stat in before['downloads'].items():
    if name in batch: continue
    p=Path.home()/'Downloads'/name
    assert p.exists() and dict(bytes=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns)==stat,name
    unrelated+=1
collection=read_json(ROOT/'library/pinterest/catalog.json')
for sha,entry in collection['entries'].items():
    target=ROOT/'library/pinterest'/entry['file']
    assert file_hash(target)==sha and file_hash(target,'md5')==entry['md5']
assert file_hash(ROOT/'library/approved/index.json')==before['approved_index_sha256']
write_json(P/'verification.json',dict(status='PASS',moved=18,added=audit['added'],
    collection_count=len(collection['entries']),all_collection_dual_hash_verified=True,
    unrelated_downloads_preserved=unrelated,prior_library_state_preserved=True,
    originals_recycled=True,recycle_bin_emptied=False))
print(f"PASS: 18 moved; {audit['added']} new; {len(collection['entries'])} total; {unrelated} unrelated Downloads preserved")
