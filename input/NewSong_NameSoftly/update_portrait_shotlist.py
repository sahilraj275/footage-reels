"""Persist the user's portrait correction, preserving the prior proposed brief."""
import csv
import json
from pathlib import Path
import shutil

P = Path(__file__).resolve().parent
archive = P / 'archive/landscape_shortlist_20261208'
archive.mkdir(parents=True, exist_ok=True)
for name in ['pitch.txt', 'visual_brief.json']:
    if not (archive / name).exists():
        shutil.copy2(P / name, archive / name)

rows = [
    dict(shot='S01', start=0, end=3.24, candidate_id='pexels:35625491',
         url='https://www.pexels.com/video/serene-sunset-beach-with-waves-and-footprints-35625491/',
         width=1080, height=1920, duration=11, source_preference='online',
         scene='wide sunset beach with footprints, natural surf and open clouded sky',
         preview='portrait_review/pexels35625491.jpg',
         dimensions_evidence='Pexels source page explicitly lists1080x1920/9:16; original file not downloaded',
         observation='Actual source-page reference still inspected: warm horizon beneath grey clouds, beach footprints, sea and surf; broad lyric space.'),
    dict(shot='S02', start=3.24, end=6, candidate_id='pexels:4603941',
         url='https://www.pexels.com/video/a-couple-walking-on-the-beach-4603941/',
         width=1080, height=1920, duration=12, source_preference='online',
         scene='small couple walking on a beach beneath an open dusk sky with palms at right',
         preview='portrait_review/pexels4603941.jpg',
         dimensions_evidence='Pexels source page explicitly lists1080x1920/9:16; original file not downloaded',
         observation='Actual source-page reference still inspected: distant pair walking, palms right, broad clear blue/gold sky and natural sand; no forced landscape crop.'),
    dict(shot='S03', start=6, end=11.9, candidate_id='pixabay:227567',
         url='https://pixabay.com/videos/id-227567/', width=2160, height=3840, duration=18.733333,
         source_preference='library', scene='small waves wash over wet sand with warm reflected sunlight',
         preview='portrait_review/227567.jpg', dimensions_evidence='Existing actual library file ffprobe:first video stream2160x3840,30fps,18.733333s',
         observation='Actual2s source frame inspected: rippling surf and wet sand, warm reflection; catalog name door-light is wrong and must not govern the scene.'),
    dict(shot='S04', start=11.9, end=15.024717, candidate_id='pixabay:216199',
         url='https://pixabay.com/videos/id-216199/', width=2160, height=3840, duration=7.333333,
         source_preference='library', scene='wide sunset shoreline with surf, wet sand and warm clouds',
         preview='216199.jpg', dimensions_evidence='Existing actual library file ffprobe:first video stream2160x3840,60fps,7.333333s',
         observation='Actual2s source frame inspected in initial shortlist: vertical surf/shore/sunset clouds. This original portrait candidate is retained.'),
]
for row in rows:
    assert row['height'] > row['width'] >= 1080
    assert abs(row['width'] / row['height'] - 9 / 16) < .001
    row['review_status'] = 'SHORTLISTED_STILL_INSPECTED_FULL_INTERVAL_PENDING'

brief = json.loads((P / 'visual_brief.json').read_text(encoding='utf-8'))
brief['orientation_requirement'] = dict(native_portrait_only=True, aspect_ratio='9:16', minimum_width=1080,
    reason='User rejected landscape source links on2026-12-08; applies to this corrected shotlist.')
for shot, row in zip(brief['shots'], rows):
    shot.update(scene=row['scene'], proposed_candidate=row['candidate_id'], source_preference=row['source_preference'],
                source_url=row['url'], source_dimensions=[row['width'], row['height']], approval='UNVERIFIED_FULL_INTERVAL')
brief['shots'][0].update(perspective='human eye-level from the beach', movement='real shore surf',
    search_queries=['sunset beach footprints','beach sunset waves','shore waves dusk'])
brief['shots'][1].update(perspective='human eye-level from the beach',
    search_queries=['couple walking beach sunset','seaside promenade evening','seafront walking dusk'])
brief['shots'][2].update(perspective='human low shore-level view',
    search_queries=['sea wet sand sunset','shore waves dusk','beach sunset waves'])
(P / 'visual_brief.json').write_text(json.dumps(brief, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(P / 'portrait_shortlist.json').write_text(json.dumps(dict(date='2026-12-08', user_feedback='Some links are landscape, not portrait',
    native_portrait_only=True, sources=rows, no_video_download_or_final_approval_claim=True), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

header = 'TU MERA NAAM LE — CORRECTED NATIVE PORTRAIT SHOTLIST\n2026-12-08 | full audio15.024717s | @scenebysahil\n\n'
body = '\n\n'.join(f"{r['shot']} {r['start']:.2f}-{r['end']:.2f}s | {r['scene']}\n{r['url']}\nNative{r['width']}x{r['height']} (9:16) | {r['source_preference']}\n{r['dimensions_evidence']}" for r in rows)
notes = '''

The user correctly identified landscape sources in the previous proposed list.
Original138588,20454and21175 are withdrawn for this portrait-only revision.
Original216199is native portrait and retained. Prior proposed files are preserved
under archive/landscape_shortlist_20261208; no approved selection was reset.

Two fresh Pexels sources and two existing library sources keep the2+2allocation.
Pixabay6queries found portrait217457(pool/water, not the desired shore),377587
(top-down aerial, rejected),383544(blown sun highlights, rejected), plus existing
227567/216199. Other results were drones/unrelated. Coverr3couplequeries had no
eligible portrait matches;3wavequeries produced AI/720p/timelapse results, rejected.
Search receipts:portrait_search.json,portrait_coverr_search.json,
portrait_coverr_waves.json. Manual Pexels fallback pages were then researched.

Actual source-page reference stills inspected for Pexels35625491and4603941,
and actual library frames for227567/216199. Their portrait dimensions are supported
by source-page metadata(first two) and actual local file probes(last two).
Pexels9241543was considered but not chosen: bright closer posed-looking pair in
pale outfits, less like the small silhouettes and open sky of this direction.

This is a corrected shotlist, not full source/sequence approval. Pexels originals
need manual download, then actual-byte probe and full interval/crop/motion review.
No browser/desktop control, final rendering or Drive sync was performed.
Download only the two Pexels clips for the next stage; the other two already exist
in the library. Preserve all source files. Approximate sung cuts still require
vocal-energy refinement. Existing lyrics, style, grade, watermark and full audio
remain the intended production contract.
'''
(P / 'pitch.txt').write_text(header + body + notes, encoding='utf-8')
print('Corrected4source portrait-only shortlist saved;2source-page dimensions +2actual file probes verified.')
