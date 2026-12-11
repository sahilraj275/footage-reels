"""Record actual source observations and reorder the still-proposed shotlist."""
import json
from pathlib import Path
import shutil

P = Path(__file__).resolve().parent
backup = P / 'archive/before_strongest_hook_20261208'
backup.mkdir(parents=True, exist_ok=True)
for name in ['pitch.txt', 'visual_brief.json', 'portrait_shortlist.json']:
    if not (backup / name).exists():
        shutil.copy2(P / name, backup / name)

review = dict(date='2026-12-08', reviewer='Codex actual image inspection',
    instruction='User: put our best shots in the opening because the visual hook should discourage swiping.',
    selected_opening=dict(candidate_id='pixabay:216199', in_point=.15, end=3.39,
        reason='Strongest immediate composition: warm sunset under structured clouds, a clear shore/horizon and active incoming surf in the first second. More visual depth and immediate impact than the muted footprints beach; broader lyric space than the close reflective water.',
        status='EDITORIAL_OPENING_SELECTED_SOURCE_AND_TEXT_QA_NOT_FINAL_APPROVAL'),
    comparisons=[
        dict(candidate_id='pexels:35625491', actual_resolution=[1080,1920],
             inspected='Five context/crop pairs across source and three six-frame motion bursts, viewed as sheets.',
             observations='Coherent handheld beach pan; waves change naturally, footprints remain anchored, clouds and horizon remain plausible. Muted orange-grey light and broad sand. Content matches the linked source-page reference despite the different downloaded filename asset ID.',
             opening_decision='Good later context, less immediate visual contrast/depth than216199.'),
        dict(candidate_id='pexels:4603941', actual_resolution=[720,1280],
             inspected='Actual file probe and identity-only2sframe.',
             observations='Matches the small beach couple/palms scene, but source is720x1280despite1080_1920filename.',
             opening_decision='Rejected production source resolution; higher-resolution original required. No full motion approval claimed.'),
        dict(candidate_id='pixabay:227567', actual_resolution=[2160,3840],
             inspected='Five context/crop pairs across source and three six-frame motion bursts, viewed as sheets.',
             observations='Natural small surf advancing and receding over wet sand; steady shoreline detail and plausible warm reflection. Gentle wave speed. Upper area has fine water texture; lyric layout needs a calmer dark patch.',
             opening_decision='Warm closing texture, not the opener because the wide sky/shore composition reads more clearly.'),
        dict(candidate_id='pixabay:216199', actual_resolution=[2160,3840],
             inspected='Five context/crop pairs viewed across0.09to7.18seconds, plus three six-frame ordered motion bursts actually inspected.',
             observations='Structured warm sunset cloud field, real shore and foam, mild handheld pan. First-second foam visibly advances and recedes; sampled waves have a natural pace, with anchored sand texture and a coherent horizon. Strongest phone-size scenic composition. In-point0.15seconds holds the sun near the middle before the pan moves it toward the right.',
             opening_decision='Preferred opener; existing source gate and final lyric preview still required.')],
    limitations='Sparse representative frames and motion bursts are not full playback/provenance certification, and no final shot-plan evaluation, text-layout approval or sequence gate has been passed.',
    blocking_source='pexels:4603941 needs a genuine1080x1920or higher original.',
    final_render_started=False, cloud_sync_requested=False)
motion = P / 'source_review/pixabay_216199/motion.jpg'
review['selected_opening']['motion_sheet_available'] = motion.exists()
review['selected_opening']['motion_sheet_actually_inspected'] = True
(P / 'hook_comparison.json').write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

brief = json.loads((P / 'visual_brief.json').read_text(encoding='utf-8'))
old = brief['shots']
by_candidate = {shot['proposed_candidate']: shot for shot in old}
ordered = [by_candidate[k] for k in ['pixabay:216199', 'pexels:4603941', 'pexels:35625491', 'pixabay:227567']]
boundaries = [0., 3.24, 6., 11.9, 15.024717]
lyrics = ['Tu mera naam le aise ki', 'Phir se pyaar ho jaaye',
          'Tujhe har roz dekhun aur mujhe har baar ho jaaye', 'Phir se pyaar ho jaaye']
emotions = ['soft invitation', 'renewed affection', 'a familiar view that remains beautiful', 'warm refrain and desire to repeat the evening']
for index, shot in enumerate(ordered):
    shot.update(id='S0' + str(index+1), start=boundaries[index], end=boundaries[index+1],
                lyrics=lyrics[index], emotional_intent=emotions[index], approval='UNVERIFIED_FINAL_SHOT_INTERVAL')
ordered[0]['proposed_source_in_point'] = .15
ordered[1]['approval'] = 'REJECTED_SOURCE_RESOLUTION_720x1280_REDOWNLOAD_REQUIRED'
ordered[3]['lyric_region'] = [.08, .38, .92, .62]
brief.update(shots=ordered, hook_review='hook_comparison.json',
             status='SOURCE_REVIEW_IN_PROGRESS_COUPLE_HD_REDOWNLOAD_REQUIRED')
(P / 'visual_brief.json').write_text(json.dumps(brief, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
shortlist = json.loads((P / 'portrait_shortlist.json').read_text(encoding='utf-8'))
lookup = {r['candidate_id']:r for r in shortlist['sources']}
shortlist['sources'] = []
for shot in ordered:
    row = lookup[shot['proposed_candidate']]
    row.update(shot=shot['id'], start=shot['start'], end=shot['end'])
    if row['candidate_id']=='pexels:4603941':
        row.update(downloaded_width=720, downloaded_height=1280,
                   review_status='REJECTED_DOWNLOADED_SOURCE_RESOLUTION',
                   dimensions_evidence='Source page claimed1080x1920; actual downloaded file is720x1280.')
    shortlist['sources'].append(row)
shortlist['updated_for_strongest_opening'] = True
(P / 'portrait_shortlist.json').write_text(json.dumps(shortlist, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
text = '''TU MERA NAAM LE — STRONGEST SHOT FIRST
2026-12-08 | full audio15.024717s | native portrait only

User downloaded the first two source links and asked to use the best shot as hook.
Both downloads copied/hash-verified under downloads/. Original Downloads preserved.
Beach is1080x1920; couple download is720x1280despite its1080_1920filename.
Couple file is rejected for production and needs a genuine1080x1920or higher copy.

REVISED PROPOSED ORDER (same4source choices; reordered before final plan approval)
0.00-3.24 | Tu mera naam le aise ki |216199golden sunset/shore/surf, sourcein0.15: strongest visual first.
3.24-6.00 | Phir se pyaar ho jaaye |4603941small walking couple/palms: HIGHER-RESOLUTION COPY REQUIRED.
6.00-11.90 | Tujhe har roz dekhun aur mujhe har baar ho jaaye |35625491clouded sunset beach/footprints.
11.90-15.024717 | Phir se pyaar ho jaaye |227567warm surf and wet sand; lyric needs quieter dark area.

The2fresh/2library allocation is retained. Hook decision:hook_comparison.json.
User rule persisted in AGENTS/VISUAL_STYLE/FOOTAGE_WORKFLOW and project policy2026-12-08.1.
Original plans preserved under archive/. No full render or Drive sync started.
Next:obtain realHDcouple source, review all final source intervals, refine onsets,
validate the shot plan and existing pipeline state, then check actual lyric layouts
and sequence. Full source review sheets are evidence, not automatic approval.
'''
(P / 'pitch.txt').write_text(text, encoding='utf-8')
print('Hook comparison and proposed source order saved. Couple HD source still required.')
