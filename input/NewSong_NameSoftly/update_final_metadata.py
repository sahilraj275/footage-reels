from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
state=read_json(P/'footage/progress.json');plan=read_json(P/'shot_plan.json')
sources=[]
for shot in plan['shots']:
    row=state['shots'][shot['id']]['selected'];ev=row['evidence'];c=row['candidate']
    sources.append(dict(shot=shot['id'],start=shot['start'],end=shot['end'],source_id=c['source_id'],public_source_url=c['source_url'],source_path=c['path'],source_sha256=ev['clip_sha256'],width=ev['source_info']['width'],height=ev['source_info']['height'],orientation='native portrait9:16',source_in=ev['in_point'],source_end=ev['in_point']+shot['required_duration']*ev['speed'],speed=ev['speed'],score=row['score'],evidence_id=ev['evidence_id'],creator=c.get('author') or 'unverified',license=c.get('licence') or 'unverified'))
write_json(P/'selected_sources.json',dict(date='2026-12-08',sources=sources,provenance_note='Pexels selected page35625491visually matches downloaded asset15097174; original filename mismatch retained in download_intake.json. Sparse visual review is not provenance certification. All sources user-supplied or pre-existing library, no new network download.'))
short=read_json(P/'portrait_shortlist.json')
for old,new in zip(short['sources'],sources):
    old.update(start=new['start'],end=new['end'],width=new['width'],height=new['height'],review_status='ACTUAL_FINAL_INTERVAL_SOURCE_APPROVED',dimensions_evidence='Actual downloaded-byte ffprobe recorded in selected_sources.json and formal evidence.json',source_sha256=new['source_sha256'])
short['source_and_render_state']='All3formal source reviews passed; final render running, encoded QA pending.'
write_json(P/'portrait_shortlist.json',short)
hook=read_json(P/'hook_comparison.json');hook['selected_opening'].update(end=6.27,status='FINAL_INTERVAL_SOURCE_AND_LYRIC_SEQUENCE_APPROVED',evidence_id=sources[0]['evidence_id'])
for c in hook['comparisons']:
    if c['candidate_id']=='pexels:4603941':c['opening_decision']='Retired: user already supplied highest available format; no further download requested. Excluded from final edit.'
hook.update(final_render_started=True,remaining_work='Encoded technical/phone/motion/loop QA, local final file. No Drive sync or cleanup requested.')
write_json(P/'hook_comparison.json',hook)
(P/'pitch.txt').write_text('TU MERA NAAM LE / PHIR SE PYAAR — FINAL THREE PORTRAIT SHOTS\n2026-12-08 | user: make the final video\nFull supplied audio15.024717s,451frames1080x1920/30\n\n0.00-6.12 | Tu mera naam le aise ki phir se pyaar ho jaaye\nGolden sunset/shore/surf:Pixabay216199, native2160x3840, source0.15-6.27\n6.12-11.98 | Tujhe har roz dekhun aur mujhe har baar ho jaaye\nClouded sunset beach/footprints:Pexels35625491, actual1080x1920, source0.15-6.01\n11.98-15.024717 | Phir se pyaar ho jaaye\nWarm reflected sunlight/small surf:Pixabay227567, native2160x3840, source0.15-3.194717\n\nExact selected originals preserved;2library+1fresh, speed1, no source looping.\nActual five context/crop pairs+18ordered motion samples per source inspected;\nformal sources94/92/92and actual sequence passed.17phone lyric stills checked.\nExisting moody_cinema, standard7percent push, grey Roman Bebas/white shaped Urdu\nphrases, background-responsive word Urdu, fixed watermark, full audio retained.\nFinal render running; encoded QA pending. No delivery/sync/cleanup requested.\nPrior proposal states preserved in archive/. Retired720p couple needs no retry.\nRecording singer/version remains unverified.\n',encoding='utf-8')
print('Current source identities/timings/status persisted without changing frozen render inputs.')
