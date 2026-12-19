"""Read-only verification and exact Downloads recycle plan."""
from pathlib import Path
import sys, re
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import file_hash, read_json, write_json
P = Path(__file__).resolve().parent
downloads = Path.home() / 'Downloads'
collection = read_json(ROOT / 'library/pinterest/catalog.json')
archives = {}
for digest, entry in collection['entries'].items():
    path = (ROOT / 'library/pinterest' / entry['file']).resolve()
    assert path.is_relative_to((ROOT / 'library/pinterest').resolve())
    assert file_hash(path) == digest
    assert file_hash(path, 'md5') == entry['md5']
    archives[digest] = (path, entry)
matched, unmatched, retained = [], [], []
for path in sorted(downloads.iterdir()):
    if not path.is_file() or path.suffix.lower() not in {'.mp4', '.mov', '.mkv', '.webm'}:
        continue
    if not re.fullmatch(r'[0-9a-f]{31,32}(?:_720w)?\.mp4', path.name):
        retained.append(str(path)); continue
    digest = file_hash(path)
    if digest not in archives:
        unmatched.append(dict(path=str(path), sha256=digest)); continue
    archive, entry = archives[digest]
    md5 = file_hash(path, 'md5')
    assert md5 == entry['md5'] and path.stat().st_size == archive.stat().st_size
    matched.append(dict(path=str(path.resolve()), archive=str(archive), sha256=digest,
                        md5=md5, bytes=path.stat().st_size, title=entry['title']))
receipt = dict(authorization='User 2026-12-12: keep Pinterest Downloads in project library and delete Downloads originals',
    collection_count=len(archives), verified_archives=len(archives), files=matched,
    new_unarchived=unmatched, unrelated_retained=retained,
    collection_sha256=file_hash(ROOT/'library/pinterest/catalog.json'),
    main_catalog_sha256=file_hash(ROOT/'library/catalog.csv'),
    approved_index_sha256=file_hash(ROOT/'library/approved/index.json'))
write_json(P/'audit.json', receipt)
print(f'{len(archives)} library archives MD5/SHA256 verified; {len(matched)} matching Downloads ({sum(r["bytes"] for r in matched):,} bytes); {len(unmatched)} new; {len(retained)} unrelated retained.')
for row in unmatched: print('NEW:', row['path'])
