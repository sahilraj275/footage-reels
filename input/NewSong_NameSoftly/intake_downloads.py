"""Stage the two user downloads and prepare source review, without rendering."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import load_profile, fingerprint
from footage.visual import make_evidence, probe

P = Path(__file__).resolve().parent
dest = P / 'downloads'
dest.mkdir(exist_ok=True)
specs = [
    ('pexels:35625491', Path('C:/Users/shahi/Downloads/15097174_1080_1920_60fps.mp4'), 'first_beach.mp4'),
    ('pexels:4603941', Path('C:/Users/shahi/Downloads/4603941-hd_1080_1920_30fps.mp4'), 'second_couple.mp4'),
]
sources = []
for identity, source, name in specs:
    target = dest / name
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != digest:
        raise ValueError('Different source already staged: ' + str(target))
    shutil.copy2(source, target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == digest
    info = probe(target)
    eligible = info['height'] > info['width'] >= 1080 and abs(info['width'] / info['height'] - 9 / 16) < .001
    sources.append(dict(candidate_id=identity, source_download=str(source), path=str(target),
        sha256=digest, probe=info, technical_eligible=eligible,
        identity_status='user says first and second; compare content with shortlisted source-page still',
        provenance_note=('Download filename asset15097174differs from page35625491; compare actual content.' if identity.endswith('35625491') else 'Page4603941matches the selected source; actual bytes need resolution checking.')))
    print(name + ' verified ' + str(info['width']) + 'x' + str(info['height']) + ' ' + str(info['duration']) + 's', flush=True)
cat = list(csv.DictReader((ROOT / 'library/catalog.csv').open(encoding='utf-8-sig')))
for identity in ['pixabay:227567', 'pixabay:216199']:
    number = identity.split(':')[1]
    row = next(r for r in cat if r['source'] == 'https://pixabay.com/videos/id-' + number + '/')
    path = ROOT / 'library' / row['file']
    sources.append(dict(candidate_id=identity, path=str(path), probe=probe(path), technical_eligible=True,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(), source_url=row['source']))
(P / 'download_intake.json').write_text(json.dumps(dict(date='2026-12-08', files=sources,
    render_requested=False, source_review_pending=True), indent=2) + '\n', encoding='utf-8')
profile = load_profile()
for index, source in enumerate(sources, 1):
    if not source['technical_eligible']:
        out = P / 'source_review' / source['candidate_id'].replace(':', '_')
        out.mkdir(parents=True, exist_ok=True)
        (out / 'rejection.json').write_text(json.dumps(dict(status='REJECTED_SOURCE_RESOLUTION',
            probe=source['probe'], sha256=source['sha256'], reason='Actual720x1280, below native1080x1920; do not upscale to pass the source gate.'), indent=2), encoding='utf-8')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2', '-i', source['path'],
            '-map', '0:v:0', '-frames:v', '1', '-vf', 'scale=270:480', str(out / 'identity_only.jpg')], check=True)
        print('Rejected source resolution ' + source['candidate_id'] + '; identity preview only', flush=True)
        continue
    # Review each source across its full usable duration before selecting the hook.
    shot = dict(id='SOURCE_' + str(index), required_duration=source['probe']['duration'] - .15,
                lyric_region=[.08, .12, .92, .50])
    shot['fingerprint'] = fingerprint(dict(shot=shot, candidate_id=source['candidate_id'], purpose='full source hook comparison'))
    out = P / 'source_review' / source['candidate_id'].replace(':', '_')
    make_evidence(source['path'], shot, out, profile, in_point=.05)
    print('Evidence ready ' + source['candidate_id'], flush=True)
print('Source intake and comparison evidence ready; no video render.', flush=True)
