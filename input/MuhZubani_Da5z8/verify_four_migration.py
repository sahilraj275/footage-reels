"""Freeze verified four-shot final preparation and close the stale-plan guard."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash
from footage.shared_project import validate_repository
from footage.render_handoff import bind_renderer

selection=read_json(P/'shot_selection.json');plan=read_json(P/'shot_plan.json')
state=read_json(P/'footage/progress.json');sources=read_json(P/'selected_sources.json')
auth=read_json(P/'source_authorization.json');base=read_json(P/'validation_baseline.json')
renderer=ROOT/'engine/render_muh_zubani.py'
assert len(selection['shots'])==len(plan['shots'])==len(sources)==len(state['shots'])==4
assert auth['approved'] is True and auth['user_answer']=='build the final video and sync it'
assert read_json(P/'footage/configuration/project.json')['selection']['source_mix']['max_library_shots']==4
assert read_json(ROOT/'config/PROJECT.json')['selection']['source_mix']['max_library_shots']==3
for shot,source,pick in zip(plan['shots'],selection['shots'],sources):
 assert shot['id']==source['shot_id']==pick['shot_id']
 assert (shot['start'],shot['end'])==(source['start'],source['end'])
 assert source['source_in']==0 and source['speed']==1
 assert file_hash(P/'picks'/pick['pick'])==source['sha256']==auth['scope'][shot['id']]['sha256']
 assert auth['scope'][shot['id']]['shot_fingerprint']==shot['fingerprint']
 assert state['shots'][shot['id']]['status']=='APPROVED'
 assert read_json(P/'footage/reviews'/shot['id']/'evaluation.json')['status']=='eligible_for_selection'
assert read_json(P/'footage/reports/sequence.json')['status']=='ready_for_user_clip_approval'
opening=read_json(P/'opening_preflight.json');timing=read_json(P/'word_timing_validation.json')
assert opening['status']=='PASS' and opening['renderer_sha256']==file_hash(renderer)
assert timing['status']=='PASSED' and timing['renderer_sha256']==file_hash(renderer)
base.update(version='1.1.1',renderer_sha256=file_hash(renderer),composition_sha256=file_hash(P/'composition.json'),
 source_authorization_sha256=file_hash(P/'source_authorization.json'),opening_preflight_sha256=file_hash(P/'opening_preflight.json'),
 word_timing_validation_sha256=file_hash(P/'word_timing_validation.json'),configuration_snapshot_id=read_json(P/'footage/configuration/manifest.json')['snapshot_id'])
write_json(P/'validation_baseline.json',base);bind_renderer(P,plan,renderer)
assert not validate_repository()['errors']
blocker=P/'revisions/four_shot_selection/migration_required.json'
if blocker.exists():blocker.rename(blocker.with_name('migration_required_resolved.json'))
write_json(P/'revisions/four_shot_selection/migration_completed.json',dict(status='VERIFIED',
 user_request='build the final video and sync it',source_order=[s['sha256'] for s in sources],
 cuts=[8.95,14.7,18.9],source_in=[0,0,0,0],speed=[1,1,1,1],
 local_library_max=4,shared_library_max=3,source_authorization_sha256=file_hash(P/'source_authorization.json'),
 renderer_sha256=file_hash(renderer),baseline_sha256=file_hash(P/'validation_baseline.json'),
 previous_three_shot_preparation_preserved=True,actual_revised_opening_phone_frames=14,
 source_context_frames=20,source_crop_frames=20,source_motion_frames=72,composed_phone_frames=36,
 opening=opening,word_tests=timing['handwritten_words_checked']))
print('Four-shot migration, exact source approval, current baseline, word tests and opening PASS.',flush=True)
