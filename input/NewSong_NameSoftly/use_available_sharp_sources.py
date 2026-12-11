"""Revise the proposed edit around existing native-HD sources after source exhaustion."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

P = Path(__file__).resolve().parent
old_download = Path('C:/Users/shahi/Downloads/4603941-hd_1080_1920_30fps.mp4')
probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
    '-show_entries', 'stream=width,height,duration', '-of', 'json', str(old_download)]))['streams'][0]
digest = hashlib.sha256(old_download.read_bytes()).hexdigest()
backup = P / 'archive/before_three_shot_revision_20261208'
backup.mkdir(parents=True, exist_ok=True)
for name in ['pitch.txt', 'visual_brief.json', 'portrait_shortlist.json', 'hook_comparison.json']:
    if not (backup / name).exists():
        shutil.copy2(P / name, backup / name)
brief = json.loads((P / 'visual_brief.json').read_text(encoding='utf-8'))
lookup = {s['proposed_candidate']: s for s in brief['shots']}
specs = [
    ('pixabay:216199', 0., 6., .15, 'Tu mera naam le aise ki phir se pyaar ho jaaye', 'soft invitation and falling in love again'),
    ('pexels:35625491', 6., 11.9, .15, 'Tujhe har roz dekhun aur mujhe har baar ho jaaye', 'a familiar view that remains beautiful'),
    ('pixabay:227567', 11.9, 15.024717, .15, 'Phir se pyaar ho jaaye', 'warm returning refrain'),
]
shots = []
for index, (identity, start, end, source_in, lyrics, intent) in enumerate(specs, 1):
    shot = dict(lookup[identity])
    shot.update(id='S0' + str(index), start=start, end=end, proposed_source_in_point=source_in,
                lyrics=lyrics, emotional_intent=intent, approval='UNVERIFIED_FINAL_SHOT_INTERVAL')
    shots.append(shot)
assert all(s['source_dimensions'][0] >= 1080 and s['source_dimensions'][1] > s['source_dimensions'][0] for s in shots)
assert sum(s['source_preference'] == 'library' for s in shots) == 2
brief.update(shots=shots, status='THREE_SHARP_PORTRAIT_SHOTS_PROPOSED_FINAL_LAYOUT_PENDING',
    revision_reason='User confirmed the couple file is the highest format offered. That downloaded source is still720x1280. Retire this source and use the three already-held sharp clips, one per sung phrase; no repeated download request, source upscaling or lowered acceptance threshold.',
    render_authorized_in_this_update=False)
brief['analysis']['story'] = 'A seaside evening so beautiful you would happily live it again; nature-only three-shot revision.'
(P / 'visual_brief.json').write_text(json.dumps(brief, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

shortlist = json.loads((P / 'portrait_shortlist.json').read_text(encoding='utf-8'))
source_lookup = {s['candidate_id']: s for s in shortlist['sources']}
shortlist['sources'] = []
for shot in shots:
    row = dict(source_lookup[shot['proposed_candidate']])
    row.update(shot=shot['id'], start=shot['start'], end=shot['end'], review_status='SOURCE_SAMPLES_INSPECTED_FINAL_INTERVAL_AND_LAYOUT_PENDING')
    shortlist['sources'].append(row)
shortlist['source_mix'] = dict(library=2, fresh_user_download=1)
shortlist['retired_source'] = dict(candidate_id='pexels:4603941', probe=probe, sha256=digest,
    reason='User confirms highest format offered already downloaded; actual file is below source floor. No further retry requested.',
    file_preserved=True)
(P / 'portrait_shortlist.json').write_text(json.dumps(shortlist, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

hook = json.loads((P / 'hook_comparison.json').read_text(encoding='utf-8'))
hook['selected_opening'].update(in_point=.15, end=6.15,
    status='EDITORIAL_OPENING_SELECTED_EXTENDED_INTERVAL_AND_FINAL_TEXT_QA_PENDING')
hook['blocking_source'] = None
hook['retired_source'] = 'pexels:4603941: highest offered download still720x1280; omitted from revised sequence.'
hook['remaining_work'] = 'Final3shot plan, vocal-cut refinement, exact interval/layout/sequence acceptance. No source-resolution blocker remains in the proposed edit.'
(P / 'hook_comparison.json').write_text(json.dumps(hook, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
receipt = dict(date='2026-12-08', user_clarification='I have downloaded the highest format available there',
    actual_couple_probe=probe, actual_couple_sha256=digest,
    repeat_download_requested=False, source_floor_changed=False, final_audio_duration=15.024717,
    proposed_sources=[s['proposed_candidate'] for s in shots],
    media_rendered=False, media_synced=False, existing_source_bytes_preserved=True,
    note='A three-source proposal using existing sharp footage resolves the source limitation; it is not final sequence or video approval.')
(P / 'highest_format_resolution.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
(P / 'pitch.txt').write_text('''TU MERA NAAM LE — THREE SHARP PORTRAIT SHOTS
2026-12-08 | full supplied audio15.024717s | strongest shot first

User confirms the couple file was the highest format available. Actual downloaded
bytes remain720x1280. It is retired from this proposed edit, not upscaled, and
the user does not need to download it again. Original file and prior proposals kept.

0.00-6.00 | Tu mera naam le aise ki phir se pyaar ho jaaye
Golden sunset/shore/surf:Pixabay216199, actual2160x3840, sourcein0.15.
6.00-11.90 | Tujhe har roz dekhun aur mujhe har baar ho jaaye
Clouded sunset beach/footprints:Pexels35625491, actual1080x1920, sourcein0.15.
11.90-15.024717 | Phir se pyaar ho jaaye
Warm reflected sunlight/small surf:Pixabay227567, actual2160x3840, sourcein0.15.

Two library shots and one fresh user download; every source is native portrait
and covers its proposed duration without looping or source-resolution exceptions.
Cut times approximate, to refine against vocal energy. Existing moody_cinema,
grey Roman Bebas/white shaped Urdu, fixed watermark and full audio retained.
No final render/sync in this update. Next:exact intervals, validated plan and
actual lyric/sequence review. Source evidence and hook comparison already saved.
''', encoding='utf-8')
print('Available source rechecked:', probe['width'], 'x', probe['height'])
print('Revised3source portrait proposal saved; all sources native1080x1920or higher; no more download needed.')
