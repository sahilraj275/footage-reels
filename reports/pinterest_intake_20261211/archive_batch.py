"""Archive only the twenty explicitly identified new Pinterest Downloads files."""
from pathlib import Path
import csv
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import read_json, write_json, file_hash
from pinterest_library import archive_download, contact_sheet

if __name__ == '__main__':
    batch = Path(__file__).resolve().parent
    intake = read_json(batch / 'intake.json')
    before = read_json(ROOT / 'library/pinterest/catalog.json')
    approved_before = (ROOT / 'library/approved/index.json').read_bytes()
    old_rows = list(csv.DictReader((ROOT / 'library/catalog.csv').open(encoding='utf-8-sig')))
    old_paths = {r['md5']: r['file'] for r in old_rows}
    labels = [
        ('Birds on a roof beneath hazy hills', ['rooftop','birds','hills','golden hour','warm','nostalgic']),
        ('Birds over gold clouds and a hillside', ['birds','clouds','sunset','hills','open sky','peaceful']),
        ('Magenta flowers framing bright sky', ['flowers','bright sky','clouds','sunlight','romantic','foreground foliage']),
        ('Birds and crimson sunset over water', ['birds','sunset','red clouds','water','romantic','open sky']),
        ('Palm silhouettes beneath orange clouds', ['palms','orange clouds','sunset','warm','quiet']),
        ('Large moon beside a palm at dusk', ['moon','palm','dusk','birds','possible_composite']),
        ('Bonfire beside a lake at blue hour', ['bonfire','lake','chairs','mountains','blue hour','warm light','quiet']),
        ('Crescent above palms and an amber horizon', ['crescent','palms','dusk','amber horizon','night','romantic']),
        ('Moon and birds above a cafe courtyard', ['moon','birds','courtyard','trees','building','cafe lights','dusk']),
        ('Warm street lamps and string lights at night', ['street lamps','string lights','night','bunting','trees','warm light']),
        ('Lit Ferris wheel against a night sky', ['Ferris wheel','night','blue lights','green lights','city','nostalgic']),
        ('Rainy street under dark storm clouds', ['rain','street','storm clouds','reflections','cars','warm lights','melancholic']),
        ('Storm clouds behind a roadside tree', ['storm clouds','tree','wires','overcast','dark sky','melancholic']),
        ('Windy palms beneath storm clouds', ['palms','wind','storm clouds','overcast','nature','melancholic']),
        ('Birds and palms in an overcast sky', ['birds','palms','clouds','wires','overcast','nature']),
        ('Moon above rooftops and street lights', ['moon','birds','rooftops','street lights','clouds','dusk','phone feel']),
        ('Birds around a bright moon beside a roof', ['moon','birds','roof','pink sky','possible_composite']),
        ('Crescent and birds in pink clouds', ['crescent','birds','pink clouds','dusk','romantic','open sky']),
        ('Crescent moon and a flying silhouette', ['crescent','flying silhouette','foliage','pink sky','possible_composite']),
        ('Window grid framing a crescent moon', ['window','grid','crescent','tree','flowers','blue hour','very_low_resolution']),
    ]
    assert len(intake['items']) == len(labels) == 20
    receipts = []
    for item, (title, tags) in zip(intake['items'], labels):
        source = Path(item['original'])
        assert source.parent.resolve() == Path('C:/Users/shahi/Downloads').resolve()
        assert file_hash(source) == item['sha256'] and file_hash(source, 'md5') == item['md5']
        cautions = ['Full motion/authenticity, lyric-space and interval review pending',
                    'Native resolution below usual1080pminimum; no production exception granted']
        if 'possible_composite' in tags:
            cautions.append('Possible compositing/scale inconsistency in sampled frames; authenticity unverified')
        if item['index'] in [4, 9, 13]:
            cautions.append('Changing sky/exposure across samples; inspect actual motion and time compression')
        if item['index'] == 20:
            cautions.append('Very low native234x416detail; archive only, no quality approval')
        collection = archive_download(source, title, tags, cautions, ROOT / 'library')
        entry = collection['entries'][item['sha256']]
        receipts.append(dict(original=str(source), archive=entry['archived_path'],
                             title=entry['title'], sha256=item['sha256'], md5=item['md5'],
                             native_size=entry['native_size'], duration=entry['duration'],
                             review_status=entry['review_status']))
        print(f"Archived {item['index']:02d}/20: {title}", flush=True)
    assert (ROOT / 'library/approved/index.json').read_bytes() == approved_before
    for digest, entry in before['entries'].items():
        current = collection['entries'][digest]
        for key in ['file','sha256','md5','source_id','approved_in','usage_history']:
            assert current[key] == entry[key]
    new_rows = list(csv.DictReader((ROOT / 'library/catalog.csv').open(encoding='utf-8-sig')))
    paths = {r['md5']: r['file'] for r in new_rows}
    assert all(paths[digest] == name for digest, name in old_paths.items())
    for item in receipts:
        assert file_hash(item['archive']) == item['sha256']
        assert file_hash(item['archive'],'md5') == item['md5']
        assert Path(item['original']).exists()
    contact_sheet(collection, ROOT / 'library/pinterest')
    write_json(batch / 'receipt.json', dict(status='TWENTY_CANDIDATES_ARCHIVED_MD5_SHA256_VERIFIED',
        date='2026-12-11', added=20, collection_total=len(collection['entries']),
        main_catalog_total=len(new_rows), old_catalog_paths_preserved=len(old_paths),
        approved_index_unchanged=True, production_approval_granted=False,
        originals_retained_in_downloads=True, cleanup_performed=False,
        unrelated_downloads_untouched=True, files=receipts))
    print('COMPLETE:20newcandidates,26Pinterestclips,total286catalogentries;noapprovalfabricated,noDownloadsdeleted.', flush=True)
