"""Relatable + SEO caption packs for every delivered Footage Reel (user request 2026-12-16).

Usage: python engine/build_captions_relatable.py [--sync]
Catalog: config/captions_2026-12-16.json. Rules: docs/CAPTIONS_SEO.md.
Without --sync only the Desktop + canonical input copies are written; --sync also copies
into existing H:/My Drive/Footage Reels/<Reel>/Captions folders with SHA256 checks.
Previous differing files are backed up under reports/captions/2026-12-16/previous.
Alt text and private notes are carried over from the previous files (cached in
reports/captions/2026-12-16/extracted.json so reruns stay identical). Media is untouched.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
DAY = '2026-12-16'
CATALOG = ROOT / 'config/captions_2026-12-16.json'
LOCAL = Path('C:/Users/shahi/OneDrive/Desktop/Footage Reels')
DRIVE = Path('H:/My Drive/Footage Reels')
REPORT = ROOT / 'reports/captions' / DAY
NAMES = ('Instagram_Reels.txt', 'YouTube_Shorts.txt')
BANNED = {'#viral', '#fyp', '#foryou', '#explore', '#trending', '#foryoupage'}

# Rotation sets for Instagram (max 5 per post) and extra discovery tags for YouTube.
GENRE = {
    'hindi': dict(ig=['#HindiSongs', '#LoveSongStatus', '#SongLyrics', '#LyricsReels', '#HindiSongLyrics', '#RomanticStatus', '#FeelTheMusic', '#MusicReels'],
                  yt=['#HindiSongs', '#HindiLyrics', '#LyricsStatus', '#LoveSongStatus', '#SongLyrics', '#Lyrics'],
                  tags=['hindi song lyrics', 'lyrics status', 'hindi songs status', 'love song status', 'whatsapp status lyrics', 'aesthetic lyrics video']),
    'urdu': dict(ig=['#UrduSongs', '#SadLyrics', '#SongLyrics', '#LyricsReels', '#HeartTouchingLines', '#DeepLyrics', '#FeelTheMusic', '#UrduPoetry'],
                 yt=['#UrduLyrics', '#SadLyrics', '#LyricsStatus', '#SadSongStatus', '#SongLyrics', '#Lyrics'],
                 tags=['urdu song lyrics', 'sad song status', 'lyrics status', 'heart touching song', 'whatsapp status lyrics', 'aesthetic lyrics video']),
    'punjabi': dict(ig=['#PunjabiSongs', '#PunjabiStatus', '#SongLyrics', '#LyricsReels', '#LoveSongStatus', '#DeepLyrics', '#FeelTheMusic', '#PunjabiMusic'],
                    yt=['#PunjabiLyrics', '#PunjabiSongs', '#LyricsStatus', '#PunjabiStatus', '#SongLyrics', '#Lyrics'],
                    tags=['punjabi song lyrics', 'punjabi status', 'lyrics status', 'punjabi song status', 'whatsapp status lyrics', 'aesthetic lyrics video']),
    'old': dict(ig=['#PuraneGaane', '#RetroSongs', '#EvergreenSongs', '#ClassicSongs', '#OldSongsStatus', '#GoldenEra', '#LyricsReels', '#HindiLyrics'],
                yt=['#OldIsGold', '#OldHindiSongs', '#PuraneGaane', '#EvergreenSongs', '#LyricsStatus', '#Lyrics'],
                tags=['old hindi songs', 'purane gaane', 'old is gold songs', 'evergreen hindi songs', 'old song lyrics status', 'retro song status']),
    'shayari': dict(ig=['#Shayari', '#ShayariLovers', '#HindiShayari', '#Poetry', '#DeepLines', '#UrduPoetry', '#ShayariReels', '#SadPoetry'],
                    yt=['#UrduShayari', '#Shayari', '#ShayariStatus', '#SadShayari', '#UrduPoetry', '#Poetry'],
                    tags=['urdu shayari', 'shayari status', 'sad shayari', 'urdu poetry', 'hindi shayari', 'shayari video']),
    'ghazal': dict(ig=['#Ghazal', '#GhazalLovers', '#Shayari', '#PoetryLovers', '#UrduAdab', '#ClassicGhazal', '#ShayariLovers', '#DeepLines'],
                   yt=['#Ghazal', '#GhazalStatus', '#UrduPoetry', '#GhazalLovers', '#Shayari', '#Poetry'],
                   tags=['ghazal status', 'urdu ghazal', 'ghazal lyrics', 'sad ghazal', 'urdu poetry', 'classic ghazal']),
    'qawwali': dict(ig=['#Qawwali', '#SufiMusic', '#UrduLyrics', '#NightVibes', '#Sukoon', '#QawwaliNight', '#SufiVibes', '#DeepLyrics'],
                    yt=['#Qawwali', '#QawwaliStatus', '#QawwaliLovers', '#SufiMusic', '#UrduLyrics', '#Lyrics'],
                    tags=['qawwali status', 'qawwali lyrics', 'sad qawwali', 'sufi qawwali', 'qawwali whatsapp status', 'night qawwali']),
    'quote': dict(ig=['#Quotes', '#MentalPeace', '#SelfLove', '#PositiveVibes', '#CalmMind', '#HealingJourney', '#DailyReminder', '#MotivationalQuotes'],
                  yt=['#Quotes', '#HealingQuotes', '#MotivationalQuotes', '#Overthinking', '#PeacefulMind', '#SelfLove'],
                  tags=['motivational quotes', 'healing quotes', 'overthinking quotes', 'peaceful quotes', 'self love quotes', 'calm reminder']),
}
COMMON_YT = ['#Shorts', '#YouTubeShorts']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm(text):
    return re.sub(r'[^a-z0-9]+', ' ', text.lower()).strip()


def dedupe(items, exclude=()):
    seen = {x.lower() for x in exclude}
    out = []
    for x in items:
        if x.lower() not in seen:
            seen.add(x.lower())
            out.append(x)
    return out


def extract(old_ig):
    """Alt text and reel-specific private notes from a previous Instagram file."""
    lines = old_ig.splitlines()
    alt, notes, mode = [], [], None
    boiler = ('The caption already includes', 'Post the pinned comment', 'Use the UPLOAD video',
              'Hashtags are already', 'Put the comma-separated', 'Use the title exactly')
    for line in lines:
        s = line.strip()
        if s == 'ALT TEXT':
            mode = 'alt'; continue
        if 'POSTING NOTES' in s and s.upper() == s:
            mode = 'notes'; continue
        if s and s.upper() == s and len(s) > 6 and not s.startswith('#') and mode:
            mode = None; continue
        if not s:
            continue
        if mode == 'alt':
            alt.append(s)
        elif mode == 'notes' and not s.startswith(boiler):
            notes.append(s.lstrip('- '))
    return ' '.join(alt), notes


def resolve(rows):
    by = {r['folder']: r for r in rows}
    out = []
    for r in rows:
        if 'same_as' in r:
            base = dict(by[r['same_as']])
            base.update({k: v for k, v in r.items() if k != 'same_as'})
            r = base
        out.append(r)
    return out


def render(row, alt, notes):
    g = GENRE[row['genre']]
    ig = row['ig']
    credit = '\n'.join(filter(None, [row.get('credit', ''), 'Edit: @scenebysahil']))
    caption = '\n\n'.join([
        row['hook'] + '\n' + row['relate'],
        '🎵 ' + row['song'],
        row['cta'],
        credit,
        ' '.join(ig),
    ])
    pool = dedupe(g['ig'], ig)
    set_b = [ig[0]] + pool[:4]
    set_c = [ig[1]] + pool[4:8]
    yt_tags_hash = dedupe([row['yt_extra'][0], g['yt'][0], '#Shorts'] + row['yt_extra'][1:] + g['yt'][1:] + COMMON_YT)[:15]
    description = '\n\n'.join([
        row['hook'] + '\n' + row['relate'],
        '🎵 ' + row['song'],
        credit,
        'Subscribe @scenebysahil for more lyric & shayari shorts 🔔',
        '🔎 ' + ', '.join(dedupe(row['tags'][:4] + g['tags'][:1])),
        ' '.join(yt_tags_hash),
    ])
    studio = dedupe(row['tags'] + g['tags'] + ['scenebysahil'])
    while len(', '.join(studio)) > 480:
        studio.pop(-2)
    keywords = ', '.join(row['tags'][:6])
    private = '\n'.join('- ' + n for n in notes) if notes else '- No reel-specific notes recorded.'
    ig_file = (
        'CAPTION — COPY THIS BLOCK\n' + caption + '\nEND CAPTION\n\n'
        'MORE HASHTAGS — ROTATE, DO NOT ADD (Instagram caps posts at 5 hashtags)\n'
        'Set B: ' + ' '.join(set_b) + '\nSet C: ' + ' '.join(set_c) + '\n'
        'Use Set B/C instead of the caption set for a repost, Story or test; the caption above already has its 5.\n\n'
        'SEARCH KEYWORDS (already woven into the caption; Instagram search reads caption text)\n' + keywords + '\n\n'
        'PINNED COMMENT\n' + row['pin'] + '\n\n'
        'ALT TEXT (Advanced settings > Accessibility)\n' + alt + '\n\n'
        'PRIVATE POSTING NOTES — DO NOT PASTE\n'
        '- Paste the caption block once. Post the pinned comment separately and pin it.\n'
        '- Use the UPLOAD video in this folder. Attach the matching original audio on Instagram when it is available.\n'
        + private + '\n'
    )
    yt_file = (
        'TITLE\n' + row['title'] + '\n\n'
        'DESCRIPTION — COPY THIS BLOCK\n' + description + '\nEND DESCRIPTION\n\n'
        'TAGS — YOUTUBE STUDIO TAGS FIELD ONLY (Show more > Tags)\n' + ', '.join(studio) + '\n\n'
        'PINNED COMMENT\n' + row['pin'] + '\n\n'
        'PRIVATE POSTING NOTES — DO NOT PASTE\n'
        '- The first three hashtags show above the title; keep their order.\n'
        '- Tags go in the Studio Tags field only, never in the description.\n'
        + private + '\n'
    )
    # Validation
    assert len(row['title']) <= 100, row['folder']
    assert len(caption) <= 2200 and len(description) <= 5000
    assert len(', '.join(studio)) <= 500
    found_ig = re.findall(r'(?<![\w&])#\w+', caption)
    assert found_ig == ig and len(set(x.lower() for x in ig)) == 5, (row['folder'], found_ig)
    assert 10 <= len(yt_tags_hash) <= 15, row['folder']
    assert len(re.findall(r'(?<![\w&])#\w+', description)) == len(yt_tags_hash)
    every = ig + set_b + set_c + yt_tags_hash
    assert all(re.fullmatch(r'#[A-Za-z0-9]+', t) for t in every), row['folder']
    assert not {t.lower() for t in every} & BANNED
    assert '@alfaaz.in.motion' not in ig_file + yt_file
    assert '??' not in caption + description + row['title'] + row['pin']
    key = norm(row['primary_keyword'])
    assert key in norm(row['title']), row['folder']
    pos = norm(caption).find(key)
    assert 0 <= pos < 160, (row['folder'], pos)
    return {NAMES[0]: ig_file, NAMES[1]: yt_file}, dict(
        title_characters=len(row['title']), caption_characters=len(caption),
        description_characters=len(description), studio_tag_characters=len(', '.join(studio)),
        ig_hashtags=len(ig), yt_hashtags=len(yt_tags_hash), primary_keyword=row['primary_keyword'],
        ig_keyword_position=pos)


def canonical_map():
    """Map each Desktop reel folder to its input/<Project>/Captions copy by identical bytes."""
    index = {}
    for f in ROOT.glob('input/*/Captions/Instagram_Reels.txt'):
        index.setdefault(sha(f), []).append(f.parent)
    out = {}
    for d in LOCAL.iterdir():
        f = d / 'Captions' / NAMES[0]
        if f.exists():
            hits = index.get(sha(f), [])
            if len(hits) == 1:
                out[d.name] = hits[0]
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sync', action='store_true')
    args = parser.parse_args()
    data = json.loads(CATALOG.read_text(encoding='utf-8'))
    rows = resolve(data['reels'])
    folders = [r['folder'] for r in rows]
    assert len(set(folders)) == len(folders)
    actual = {p.name for p in LOCAL.iterdir() if (p / 'Captions').is_dir()}
    assert actual == set(folders), ('coverage', sorted(actual ^ set(folders)))
    REPORT.mkdir(parents=True, exist_ok=True)

    cache_path = REPORT / 'extracted.json'
    mapping_path = REPORT / 'canonical_map.json'
    if cache_path.exists():
        cache = json.loads(cache_path.read_text(encoding='utf-8'))
        mapping = {k: ROOT / v for k, v in json.loads(mapping_path.read_text(encoding='utf-8')).items()}
    else:
        cache = {}
        for f in folders:
            alt, notes = extract((LOCAL / f / 'Captions' / NAMES[0]).read_text(encoding='utf-8', errors='replace'))
            cache[f] = dict(alt=alt, notes=notes)
        mapping = canonical_map()
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        mapping_path.write_text(json.dumps({k: v.relative_to(ROOT).as_posix() for k, v in mapping.items()}, indent=1) + '\n', encoding='utf-8')

    drive_ok = DRIVE.is_dir()
    receipt_rows = []
    skip = set(data.get('skip', []))
    for row in rows:
        f = row['folder']
        if f in skip:
            print(f + ': skipped (user: not needed)', flush=True)
            continue
        assert cache[f]['alt'], f + ': no alt text carried over'
        files, validation = render(row, cache[f]['alt'], cache[f]['notes'])
        targets = {'desktop': LOCAL / f / 'Captions'}
        if f in mapping:
            targets['source'] = mapping[f]
        if args.sync and drive_ok and (DRIVE / f).is_dir():
            targets['drive'] = DRIVE / f / 'Captions'
        written = {}
        for where, folder in targets.items():
            folder.mkdir(parents=True, exist_ok=True)
            for name, content in files.items():
                target = folder / name
                data_bytes = content.encode('utf-8')
                if target.exists() and target.read_bytes() != data_bytes:
                    backup = REPORT / 'previous' / f / where
                    backup.mkdir(parents=True, exist_ok=True)
                    if not (backup / name).exists():
                        shutil.copy2(target, backup / name)
                target.write_bytes(data_bytes)
                assert target.read_bytes() == data_bytes
                written.setdefault(name, {})[where] = hashlib.sha256(data_bytes).hexdigest()
        receipt_rows.append(dict(folder=f, title=row['title'], validation=validation,
                                 written_to=sorted(targets), files=written,
                                 canonical=mapping[f].relative_to(ROOT).as_posix() if f in mapping else None))
        print(f'{f}: ' + ' + '.join(sorted(targets)), flush=True)
    receipt = dict(date=DAY, completed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   reels=len(receipt_rows), drive_mount_available=drive_ok, drive_sync_requested=args.sync,
                   drive_folders_missing=[r['folder'] for r in receipt_rows if args.sync and 'drive' not in r['written_to']],
                   source_copies_unmapped=[r['folder'] for r in receipt_rows if not r['canonical']],
                   cloud_upload_independently_confirmed=False, media_changed=False,
                   catalog_sha256=sha(CATALOG), rows=receipt_rows)
    (REPORT / 'delivery_receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('CAPTIONS OK:', len(receipt_rows), 'reels; Drive missing:', receipt['drive_folders_missing'],
          '; no input copy:', receipt['source_copies_unmapped'], flush=True)


if __name__ == '__main__':
    main()
