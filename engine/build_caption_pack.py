"""Build and verify the requested 11-reel caption pack without changing media.

Usage: python engine/build_caption_pack.py [--research] [--sync]
Sources/editorial decisions: docs/CAPTIONS_SEO.md and config/captions_2026-12-08.json.
"""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DAY = '2026-12-08'
LOCAL = Path('C:/Users/shahi/OneDrive/Desktop/Footage Reels')
DRIVE = Path('H:/My Drive/Footage Reels')
REPORT = ROOT / 'reports/captions' / DAY


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def suggest(job):
    folder, query, service = job
    params = dict(client='firefox', hl='en', gl='in', q=query)
    if service == 'youtube':
        params['ds'] = 'yt'
    url = 'https://suggestqueries.google.com/complete/search?' + urllib.parse.urlencode(params)
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=12) as response:
            suggestions = json.loads(response.read().decode('utf-8'))[1]
        return dict(folder=folder, query=query, service=service, suggestions=suggestions)
    except Exception as exc:
        return dict(folder=folder, query=query, service=service, error=str(exc))


def render(row):
    credit = '\n'.join(filter(None, [row['credit'], 'Video edit: @scenebysahil']))
    ig_caption = '\n\n'.join([
        row['hook'], row['ig_search'], row['feeling'], row['cta'],
        credit,
        ' '.join(row['ig_hashtags']),
    ])
    yt_description = '\n\n'.join([
        row['yt_open'], row['feeling'], row['cta'],
        credit,
        'For more lyric edits and quiet moments, follow @scenebysahil.',
        ' '.join(row['yt_hashtags']),
    ])
    ig = (
        'CAPTION — COPY THIS BLOCK\n' + ig_caption +
        '\n\nEND CAPTION\n\nPINNED COMMENT\n' + row['pin'] +
        '\n\nALT TEXT\n' + row['alt'] +
        '\n\nPOSTING NOTES — DO NOT PASTE INTO CAPTION\n'
        'The caption already includes its five hashtags. Paste it once.\n'
        'Post the pinned comment separately and pin it after publishing.\n'
        'Use the UPLOAD video in this folder; the SMALL file, where present, is the same reel.\n'
        + row['notes'] + '\n'
    )
    yt = (
        'TITLE\n' + row['title'] + '\n\nDESCRIPTION — COPY THIS BLOCK\n' +
        yt_description + '\n\nEND DESCRIPTION\n\nTAGS — YOUTUBE STUDIO TAGS FIELD ONLY\n' +
        ', '.join(row['tags']) + '\n\nPINNED COMMENT\n' + row['pin'] +
        '\n\nPOSTING NOTES — DO NOT PASTE INTO DESCRIPTION\n'
        'Hashtags are already included at the bottom of the description.\n'
        'Put the comma-separated tags in Studio > Show more > Tags; do not paste them into the description.\n'
        'Use the title exactly as written; post and pin the comment separately.\n' + row['notes'] + '\n'
    )
    assert len(row['title']) <= 100
    assert len(ig_caption) <= 2200
    assert len(yt_description) <= 5000
    assert len(', '.join(row['tags'])) <= 400
    assert len(row['ig_hashtags']) == 5 and len(set(row['ig_hashtags'])) == 5
    assert len(row['yt_hashtags']) == 3
    assert len(re.findall(r'(?<!\w)#[\w]+', ig_caption)) == 5
    assert len(re.findall(r'(?<!\w)#[\w]+', yt_description)) == 3
    assert all(re.fullmatch(r'#[A-Za-z0-9]+', tag) for tag in row['ig_hashtags'] + row['yt_hashtags'])
    assert all(tag.lower() not in ('#viral', '#fyp', '#explore', '#trending') for tag in row['ig_hashtags'] + row['yt_hashtags'])
    assert '@alfaaz.in.motion' not in ig + yt
    assert 0 <= ig_caption.lower().find(row['primary_keyword'].lower()) < 125
    assert row['primary_keyword'].lower() in row['title'].lower()
    return {'Instagram_Reels.txt': ig, 'YouTube_Shorts.txt': yt}, dict(
        title_characters=len(row['title']), caption_characters=len(ig_caption),
        description_characters=len(yt_description), tag_characters=len(', '.join(row['tags'])),
        primary_keyword=row['primary_keyword'], ig_keyword_position=ig_caption.lower().find(row['primary_keyword'].lower()),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--research', action='store_true')
    parser.add_argument('--sync', action='store_true')
    args = parser.parse_args()
    data = json.loads((ROOT / 'config/captions_2026-12-08.json').read_text(encoding='utf-8'))
    reels = data['reels']
    assert len(reels) == 11 and len({r['folder'] for r in reels}) == 11
    actual = {p.name for p in LOCAL.iterdir() if p.is_dir() and list(p.glob('*_UPLOAD.mp4'))}
    assert actual == {r['folder'] for r in reels}, 'Caption coverage must equal the 11 delivered reels'
    REPORT.mkdir(parents=True, exist_ok=True)
    if args.research:
        jobs = [(r['folder'], q, service) for r in reels for q in r['queries'] for service in ('youtube', 'google')]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            research = list(pool.map(suggest, jobs))
        (REPORT / 'autocomplete.json').write_text(json.dumps({
            'date': DAY, 'region': 'India', 'language': 'en',
            'limits': 'Public autocomplete suggestions verify spellings only; no search volume, ranking or virality claim.',
            'results': research,
        }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('Autocomplete:', len(research), 'queries;', sum('error' in x for x in research), 'errors', flush=True)
    if args.sync and not DRIVE.is_dir():
        raise RuntimeError('Existing Drive mount is unavailable; no sync claimed')
    rows = []
    for row in reels:
        assert (LOCAL / row['folder']).is_dir()
        if args.sync:
            assert (DRIVE / row['folder']).is_dir(), 'Do not create a different reel folder on Drive'
        files, validation = render(row)
        canonical = ROOT / 'input' / row['project'] / 'Captions'
        local = LOCAL / row['folder'] / 'Captions'
        canonical.mkdir(parents=True, exist_ok=True)
        local.mkdir(parents=True, exist_ok=True)
        file_rows = []
        for name, content in files.items():
            source = canonical / name
            # Preserve any previous differing copy before replacing a caption file.
            for target in (source, local / name):
                if target.exists() and target.read_text(encoding='utf-8') != content:
                    backup = REPORT / 'previous' / row['folder'] / ('source' if target == source else 'desktop')
                    backup.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(target, backup / name)
            source.write_text(content, encoding='utf-8', newline='\n')
            shutil.copy2(source, local / name)
            assert sha(source) == sha(local / name)
            file_rows.append(dict(file=name, bytes=source.stat().st_size, sha256=sha(source), desktop_verified=True))
        if args.sync:
            dest = DRIVE / row['folder'] / 'Captions'
            for name in files:
                target = dest / name
                if target.exists() and sha(target) != sha(canonical / name):
                    backup = REPORT / 'previous' / row['folder'] / 'drive'
                    backup.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(target, backup / name)
            result = subprocess.run([
                'robocopy', str(local), str(dest), 'Instagram_Reels.txt', 'YouTube_Shorts.txt',
                '/R:2', '/W:1', '/COPY:DAT', '/DCOPY:T', '/NP', '/NFL', '/NDL', '/NJH', '/NJS',
            ], capture_output=True, text=True)
            if result.returncode > 3:
                raise RuntimeError('Scoped copy failed: ' + str(result.returncode) + ' ' + result.stdout)
            for file_row in file_rows:
                assert sha(dest / file_row['file']) == file_row['sha256']
                file_row['drive_folder_verified'] = True
        rows.append(dict(folder=row['folder'], title=row['title'], validation=validation, files=file_rows))
        print(row['folder'] + ': 2 files verified' + (' on Desktop + Drive' if args.sync else ' on Desktop'), flush=True)
    receipt = dict(date=DAY, completed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   reels=len(rows), files=sum(len(r['files']) for r in rows),
                   drive_folder_copy_verified=args.sync, cloud_upload_independently_confirmed=False,
                   media_changed=False, rows=rows,
                   catalog_sha256=sha(ROOT / 'config/captions_2026-12-08.json'))
    (REPORT / 'delivery_receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('CAPTION PACK OK:', len(rows), 'reels / 22 files', flush=True)


if __name__ == '__main__':
    main()
