"""Verify delivery/library preservation before planning standing scoped recycling."""
from pathlib import Path
import csv, sys
P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import read_json, write_json, file_hash

if __name__ == '__main__':
    out = ROOT / 'output' / P.name
    delivery = read_json(out / 'delivery_manifest.json')
    assert delivery['status'] == 'DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED'
    for row in delivery['files']:
        for root in [delivery['desktop'], delivery['drive']]:
            assert file_hash(Path(root) / row['file']) == row['sha256']
    before = read_json(P / 'library_inventory_before.json')
    catalog = list(csv.DictReader((ROOT / 'library/catalog.csv').open(encoding='utf-8-sig')))
    by_path = {r['file']: r for r in catalog}
    for name, old in before.items():
        path = ROOT / 'library' / name
        assert path.stat().st_size == old['bytes'] and path.stat().st_mtime_ns == old['mtime_ns']
        assert by_path[name]['md5'] == old['md5']
    archived = read_json(P / 'source_library_preservation.json')['files']
    by_sha = {}
    for row in archived:
        path = Path(row['library_path'])
        assert file_hash(path) == row['sha256'] and file_hash(path, 'md5') == row['md5']
        assert any(r['md5'] == row['md5'] for r in catalog)
        by_sha[row['sha256']] = row
    plan = []
    for source in read_json(P / 'download_intake.json')['new_videos']:
        for original in [source['original']] + source['duplicate_downloads']:
            path = Path(original)
            assert path.resolve().parent == Path('C:/Users/shahi/Downloads').resolve()
            if path.exists():
                assert file_hash(path) == source['sha256'] and file_hash(path, 'md5') == source['md5']
                archive = by_sha[source['sha256']]
                plan.append(dict(path=str(path), sha256=source['sha256'], archive=archive['library_path']))
    audio = read_json(P / 'audio_intake_receipt.json')
    audio_path = Path(audio['original'])
    if audio_path.exists():
        assert audio_path.resolve().parent == Path('C:/Users/shahi/Downloads').resolve()
        assert file_hash(audio_path) == audio['sha256'] == file_hash(P / 'song.mp3')
        plan.append(dict(path=str(audio_path), sha256=audio['sha256'], archive=str(P / 'song.mp3')))
    for name in ['upload_2pass-0.log', 'upload_2pass-0.log.mbtree']:
        path = out / name
        assert path.resolve().parent == out.resolve()
        if path.exists():
            plan.append(dict(path=str(path), sha256=file_hash(path), archive=None))
    write_json(P / 'library_preservation_final.json', dict(
        old_catalog_paths_sizes_mtimes_md5_preserved=len(before), catalog_entries=len(catalog),
        selected_sources_md5_sha256_verified=archived, delivery_files_verified=len(delivery['files'])))
    write_json(P / 'cleanup_plan.json', dict(
        authorization='Standing scoped cleanup2026-12-10, after archive and final delivery verification',
        method='SendToRecycleBin; no permanent deletion or Bin emptying', files=plan))
    print('All5delivery files and4archives verified; old263library entries preserved.', flush=True)
