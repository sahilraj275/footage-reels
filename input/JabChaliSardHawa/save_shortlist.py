"""Save the researched shortlist without approving sources or initializing a render."""
import csv
import hashlib
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[2]
p = Path(__file__).parent
def save(name, obj):
    (p / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

audio = p / 'song.mp3'
probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(audio)]))
save('audio_probe.json', probe)
sources = [
    dict(id='35010963', title='Quiet night street with soft lamplight', slug='quiet-night-street-with-soft-lamplight', width=2160, height=3840, page_seconds=10, fps=30, creator='Raaj Ugar',
         country_evidence='Clip-page tag Mumbai Night; linked preview filename bangalore-street. Both support India, but exact city is unresolved.',
         preview='https://images.pexels.com/videos/35010963/bangalore-street-35010963.jpeg',
         observations='Eye-level pavement beside a tree-lined road, warm globe lamps at upper right, foliage and dark sky; plausible everyday viewpoint. Dark upper-left area is the provisional lyric band. Approaching headlights and leaf movement must be assessed in actual footage.',
         role='Provisional opener: strongest night-mood composition and dark lyric space among inspected stills.'),
    dict(id='40316687', title='Nighttime rain on bustling city streets', slug='nighttime-rain-on-bustling-city-streets', width=1080, height=1920, page_seconds=6, fps=30, creator='Thanzeena Husain',
         country_evidence='Clip-page India Rain and Kerala Rain tags. Country supported by source metadata; exact city unknown.',
         preview='https://images.pexels.com/videos/40316687/pexels-photo-40316687.jpeg',
         observations='Personal shelter-side view of hard rain, wet road, passing auto-rickshaw and warm canopy lights. Readable shop signage and mixed exposure need interval/crop review before approval. No full-motion or sharpness pass claimed from this still.',
         role='Rain and practical warmth for the remembered-person phrase; source length limits this to a short passage.'),
    dict(id='29284005', title='Sunset over Dal Lake in Kashmir', slug='serene-sunset-over-dal-lake-in-kashmir', width=1080, height=1920, page_seconds=6, fps=30, creator='TheLadOfAlps',
         country_evidence='Clip description names Dal Lake, Kashmir; clip tags include Srinagar and Jammu And Kashmir. Other broad tags are not treated as exact locations.',
         preview='https://images.pexels.com/videos/29284005/autumn-sunset-boulevard-dal-lake-kashmir-29284005.jpeg',
         observations='Lake-edge view with a partly cropped shikara at lower left, sun and reflection, low horizon and textured clouds. Ground-level personal framing is promising; check actual motion for time compression and avoid a glossy tourism-montage feel. Potential lyric area above the boat; sun must remain outside text.',
         role='A quiet remembered evening; alternative opener if actual source motion/composition outperforms the lamp shot.'),
    dict(id='35622767', title='Boat on the Ganges at Varanasi', slug='tranquil-boat-ride-on-ganges-river-sunset', width=1080, height=1920, page_seconds=13, fps=60, creator='Gaurav Rajit Maurya',
         country_evidence='Clip description explicitly names Ganges at Varanasi, with Varanasi/Banaras and Indian Landscape tags.',
         preview='https://images.pexels.com/videos/35622767/boating-ganga-gaurav-rajit-maurya-varanasi-35622767.jpeg',
         observations='Small boat against broad warm hazy sky/water, viewed from another boat with a red rope at lower middle. This leaves broad lyric space above the horizon. Keep rope away from lettering; preview still cannot establish camera stability, real-time speed or full interval quality.',
         role='Quiet closing passage; emotionally restrained small human presence and open water.'),
]
for s in sources:
    s['source_url'] = f"https://www.pexels.com/video/{s['slug']}-{s['id']}/"
    s['orientation'] = 'native portrait 9:16 (source-page metadata)'
    s['source_preference'] = 'online'
    s['status'] = 'SHORTLIST_ONLY'
    s['score'] = None
    s['motion_review'] = 'UNVERIFIED; preview still only, no actual source file downloaded'
    f = p / 'search' / (s['id'] + '.jpg')
    s['inspected_still'] = str(f.relative_to(root)).replace('\\', '/')
    s['still_sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()

catalog = list(csv.DictReader((root / 'library/catalog.csv').open(encoding='utf-8-sig', newline='')))
audit = []
for s in sources:
    other = []
    for f in (root / 'input').rglob('*.json'):
        if p in f.parents or 'asr' in f.parts:
            continue
        try:
            if s['id'] in f.read_text(encoding='utf-8-sig'):
                other.append(str(f.relative_to(root)).replace('\\', '/'))
        except (UnicodeError, OSError):
            pass
    audit.append(dict(id=s['id'], catalog_matches=[r['file'] for r in catalog if s['id'] in r['source'] or s['id'] in r['file']], prior_input_json_mentions=other))
save('search/novelty_audit.json', audit)
save('shotlist.json', dict(
    date='2026-12-09', status='SHORTLIST_ONLY', request='Search suitable shots for the new downloaded audio and provide links.',
    audio=dict(path='input/JabChaliSardHawa/song.mp3', original='C:/Users/shahi/Downloads/jab-chali-sard-hawa-viewverse-ghulamalighazals-s-Dgr1CoUNaat.mp3', sha256=hashlib.sha256(audio.read_bytes()).hexdigest(), duration=float(probe['format']['duration'])),
    previous_reel='MohabbatKiRaahon',
    analysis=dict(evidence='Offline medium Hindi/Urdu ASR plus published lyric cross-check; no direct audio-listening claim.', mood='Longing, cold-wind remembrance, and regret. Sustained wording favors calm readable frames and a few considered cuts.', story='An ordinary evening brings back a remembered person, ending on quiet open water.',
        first_phrase='Jab chali sard hawa, main ne tujhe yaad kiya', following_phrase='Iska rona nahin, kyun tumne kiya dil barbaad; iska gham hai ki bahut der mein barbaad kiya',
        lyric_reference='https://www.rekhta.org/ghazals/soz-e-gam-de-ke-mujhe-us-ne-ye-irshaad-kiyaa-josh-malihabadi-ghazals',
        asr_corrections='Both ASR passes mishear hawa and gham; intended words are supported by the filename and published verse. Frame-exact lyric onsets remain provisional.',
        recording_credit='UNVERIFIED. Filename hashtags and matching Ghulam Ali repertoire do not authenticate the downloaded recording/version.'),
    source_mix=dict(library_catalog_count=len(catalog), proposed_library_shots=0, reason='Inspected lamps_lights and night_road_city sheets plus TuBhiTadpe reference contact sheet. Relevant recent lamp/fire/rain clips repeat the last reels or lack concrete India evidence; other catalog candidates are daylight, commercial, foreign, aerial or wrong viewpoint. No forced reuse.', inventory_sha256=hashlib.sha256((root/'library/catalog.csv').read_bytes()).hexdigest()),
    provider_search='search/provider_search.json; six scoped Pixabay searches then six Coverr searches through existing cache/quota clients. Coverr all empty. Portrait Pixabay results lacked supported India context, conflicted with foreign tags, were synthetic or mismatched the required scenes.',
    opening_review=dict(status='PROVISIONAL_STILL_COMPARISON_ONLY', compared=['35010963 lamp: dark lyrical space and everyday night setting', '29284005 shikara: prettier sunset but more travel-like', '40316687 rain: immediate visual energy implied by rain/vehicle, but signs and busy exposure', '35622767 distant boat: quiet closer, less immediate hook'], recommended='35010963', source_in=None, next='Compare actual opening intervals and composed phone lyric previews before freezing order/in-point.'),
    sources=sources,
    next_action='User checks linked videos/downloads chosen native originals. Match bytes to page previews, probe first video stream, inspect full intervals/motion/crops and text before creating validated plan. Do not assume downloads, approval or render authorization from this shortlist.',
    render_state='No immutable plan, footage progress, render binding, source approval, sequence approval, render, delivery or cleanup created.'
))
lines = ['JAB CHALI SARD HAWA - researched shortlist, 2026-12-09', '', 'SHORTLIST ONLY. Four native 9:16 page-verified candidates; still previews inspected. Full motion, native downloaded bytes, exact intervals and lyric-on-shot checks remain unverified.', '', 'Full user audio: 26.495374 seconds. Recording singer/version remains unverified.', 'Mood: quiet longing and regret. Provisional opener: warm lamps and leafy street 35010963; compare actual motion before fixing.', '']
for i,s in enumerate(sources,1):
    lines += [f"{i}. {s['title']} - {s['width']}x{s['height']}, native portrait, page {s['page_seconds']}s", s['source_url'], 'Country evidence: ' + s['country_evidence'], 'Observed: ' + s['observations'], '']
lines += ['Source order and all in-points/cuts are provisional. No source is APPROVED.', 'No library reuse forced; prior recent reels excluded. Six Pixabay then six Coverr query results saved in search/provider_search.json.', 'Next: user checks/downloads choices; actual-file and motion/phone-text review, then validated plan if proceeding.']
(p / 'pitch.txt').write_text('\n'.join(lines)+'\n', encoding='utf-8')
print(json.dumps(audit, ensure_ascii=True))
