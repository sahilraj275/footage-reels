"""Maintain a Pinterest collection of already archived clips, without re-approving footage."""
import argparse
import copy
import csv
import os
import re
import shutil
from pathlib import Path

from footage.config import ROOT, file_hash, read_json, write_json
from footage.locking import file_lock


def apply_collection_metadata(rows, collection):
    """Overlay discovery tags and recorded deliveries; preserve paths and source identities."""
    entries = {e['md5']: e for e in collection.get('entries', {}).values()}
    for row in rows:
        entry = entries.get(row['md5'])
        if not entry:
            continue
        row['tags'] = '; '.join(dict.fromkeys(
            [t.strip() for t in row.get('tags', '').split(';') if t.strip()]
            + ['Pinterest'] + entry['tags']))
        uses = [u.strip() for u in row.get('used_in', '').split(';') if u.strip()]
        delivered = {u['project'] for u in entry.get('usage_history', [])}
        uses += [f"{a['project']} #{a['shot_id']} DELIVERY"
                 for a in entry.get('approved_in', []) if a['project'] in delivered]
        row['used_in'] = '; '.join(dict.fromkeys(uses))
        if uses:
            row['status'] = 'USED'
        if entry.get('pin_url'):
            row['source'] = entry['pin_url']
    return rows


def _refresh_unlocked(library):
    library = Path(library)
    directory = library / 'pinterest'
    collection = read_json(directory / 'catalog.json')
    approved = read_json(library / 'approved/index.json')['entries']
    for digest, entry in collection['entries'].items():
        source = approved[digest]
        entry['usage_history'] = copy.deepcopy(source['usage_history'])
        entry['approved_in'] = copy.deepcopy(source['approved_in'])
        assert file_hash(directory / entry['file']) == digest
        assert file_hash(directory / entry['file'], 'md5') == entry['md5']
    write_json(directory / 'catalog.json', collection)
    fields = ['title', 'file', 'native_size', 'duration', 'pin_url', 'creator',
              'country', 'licence', 'tags', 'used_in', 'sha256', 'md5']
    with (directory / 'catalog.csv').open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for entry in collection['entries'].values():
            row = {k: entry.get(k, '') for k in fields}
            row['tags'] = '; '.join(entry['tags'])
            row['used_in'] = '; '.join(u['project'] for u in entry['usage_history'])
            writer.writerow(row)
    catalog = library / 'catalog.csv'
    if catalog.exists():
        with catalog.open(encoding='utf-8-sig', newline='') as handle:
            rows = list(csv.DictReader(handle))
        apply_collection_metadata(rows, collection)
        temporary = catalog.with_suffix('.csv.tmp')
        with temporary.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        temporary.replace(catalog)
    return collection


def refresh(library=ROOT / 'library'):
    library = Path(library)
    with file_lock(library / 'approved/index.lock'), file_lock(library / 'pinterest/collection.lock'):
        return _refresh_unlocked(library)


def register(digest, title, tags, pin_url=None, library=ROOT / 'library'):
    library = Path(library)
    if not re.fullmatch(r'[a-f0-9]{64}', digest) or not title.strip():
        raise ValueError('Supply an archived SHA256 and descriptive title')
    if pin_url and not re.fullmatch(r'https://(?:[a-z]+\.)?pinterest\.com/pin/[0-9]+/?', pin_url):
        raise ValueError('Use the actual Pinterest pin URL, or leave it unknown')
    directory = library / 'pinterest'
    with file_lock(library / 'approved/index.lock'), file_lock(directory / 'collection.lock'):
        index_path = library / 'approved/index.json'
        index = read_json(index_path)
        approved = index['entries'].get(digest)
        if not approved:
            raise ValueError('Archive and review the clip through the existing footage workflow first')
        source = Path(approved['path'])
        assert file_hash(source) == digest and file_hash(source, 'md5') == approved['md5']
        collection_path = directory / 'catalog.json'
        collection = read_json(collection_path) if collection_path.exists() else dict(
            schema_version=1, version='1.0.0', source_platform='Pinterest', entries={})
        old = collection['entries'].get(digest, {})
        slug = re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_')[:65]
        relative = old.get('file', f'clips/{slug}_{digest[:10]}.mp4')
        target = directory / relative
        assert target.resolve().is_relative_to(directory.resolve())
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            try:
                os.link(source, target)
            except OSError:
                shutil.copy2(source, target)
        assert file_hash(target) == digest and file_hash(target, 'md5') == approved['md5']
        candidate = approved['candidate']
        tags = list(dict.fromkeys(t.strip() for t in tags if t.strip()))
        collection['entries'][digest] = dict(
            sha256=digest, md5=approved['md5'], title=title, file=relative,
            archived_path=approved['path'], source_id=candidate['source_id'],
            native_size=f"{candidate['width']}x{candidate['height']}", duration=candidate['duration'],
            source_platform='Pinterest', platform_evidence='User-confirmed Pinterest download; pin URL unverified unless supplied',
            pin_url=pin_url or old.get('pin_url'), creator='UNVERIFIED', country='UNVERIFIED',
            licence='UNVERIFIED', capture_device='UNVERIFIED', tags=tags,
            approved_in=copy.deepcopy(approved['approved_in']),
            usage_history=copy.deepcopy(approved['usage_history']),
            reuse_status='Candidate for a fitting future reel; fresh interval/motion/lyric review required. Prior resolution and hook exceptions are project-specific.')
        candidate.update(source_platform='pinterest', source_provider='pinterest',
                         source_platform_evidence='User confirmed Pinterest download',
                         tags='; '.join(['Pinterest'] + tags))
        if pin_url:
            candidate['source_url'] = pin_url
        approved['tags'] = candidate['tags']
        approved['source_collection'] = 'pinterest'
        write_json(index_path, index)
        write_json(collection_path, collection)
        return _refresh_unlocked(library)


def contact_sheet(collection, directory):
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    entries = list(collection['entries'].values())
    canvas = Image.new('RGB', (360 * min(3, len(entries)), 750 * ((len(entries) + 2) // 3)), '#141819')
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
    for i, entry in enumerate(entries):
        cap = cv2.VideoCapture(str(directory / entry['file']))
        cap.set(cv2.CAP_PROP_POS_MSEC, 1000)
        ok, frame = cap.read()
        cap.release()
        if not ok:
            raise ValueError('Cannot decode collection preview')
        im = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        im.thumbnail((350, 622))
        x, y = i % 3 * 360, i // 3 * 750
        canvas.paste(im, (x + 5, y + 65))
        draw.text((x + 8, y + 8), entry['title'], font=font, fill='white')
        draw.text((x + 8, y + 34), f"{entry['native_size']} | {entry['duration']:.2f}s", font=font, fill='#d3c2a2')
        draw.text((x + 8, y + 698), 'Pinterest: user-confirmed; creator unknown', font=font, fill='#d3c2a2')
    canvas.save(directory / 'contact_sheet.jpg', quality=93)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['add', 'refresh'])
    parser.add_argument('--sha256')
    parser.add_argument('--title')
    parser.add_argument('--tags', default='')
    parser.add_argument('--pin-url')
    parser.add_argument('--contact-sheet', action='store_true')
    args = parser.parse_args()
    if args.command == 'add':
        if not args.sha256 or not args.title:
            parser.error('add requires --sha256 and --title')
        result = register(args.sha256, args.title, args.tags.split(','), args.pin_url)
    else:
        result = refresh()
    if args.contact_sheet:
        contact_sheet(result, ROOT / 'library/pinterest')
    print(f"Pinterest collection: {len(result['entries'])} clips, hashes verified.")
