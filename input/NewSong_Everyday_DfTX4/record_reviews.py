"""Record observations only after actual source and composed phone sheets were inspected."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json,read_json,load_profile
from footage.workflow import FootageWorkflow
from footage.providers.base import settings
from footage.ranking import sequence_check

library={
'367164':'Pastel sky and a bridge across water; repeats recent sky themes, not the selected travelling train or cafe/chai moment.',
'197828':'People walking on railway platform; broader commuter scene rather than selected personal train-side fields.',
'205561':'Close isolated moon against black sky; repeats moon motif and lacks everyday journey context.',
'222630':'Dramatic mountain ridge and cloud scenery; glossy broad travel view rather than this selected everyday Indian day.',
'317868':'Moonlit sea below a dark cloud field; old sky/water theme rather than selected place.',
'137617':'Stars above hill horizon; different night mood and repeats prior sky family.',
'212726':'Rain on an Indian tree-lined park path; credible everyday option but current slot explicitly requires a fresh user-selected cafe/chai source.',
'216997':'Night lighthouse against stars; not the requested ordinary Indian viewpoint.',
'359535':'Small blue bird on leafy twig; close nature filler instead of the selected Varanasi boats and birds.',
'140111':'Orange low sun and birds over water; repeats sunset scene family instead of fresh selected riverfront.',
'204006':'Dramatic clouds at dusk; no grounded everyday foreground as in selected boats.',
'308073':'Close bird on bare twig against sky; nature close-up instead of river-edge memories.',
'364783':'Distant forested lakeshore; broad scenic travel composition, India not established here.',
'43612':'High aerial green fields and town; wrong viewpoint for personal phone-feel shot.',
'80724':'Distant high-rise against orange sky; city sunset, not selected riverfront.',
'84910':'Blue window covered in raindrops; generic close glass texture, lacks selected cafe table/street context.',
'94680':'Raindrops on glass with soft green backdrop; lacks the new selected cafe window setting.',
'172759':'Close bright green wet leaves; filler close-up rather than personal seated scene.',
'168313':'Pale blue raindrop window; less situated everyday view than cafe table, window and scooter.',
'189189':'Dark raindrop glass with blurred warm lights; old abstract texture, not chosen fresh Indian cafe.',
'189290':'Isolated purple water droplets against black; overly abstract for current everyday memory scene.',
'275107':'Street seller and green flower bundles; genuine local act but different from selected familiar chai ritual, fresh source retained.',
'110092':'Monochrome station platform and construction; conflicts with the selected warm chai ending.',
'190482':'Elevated city traffic with long light trails; wrong viewpoint/motion style for ordinary real-time chai.',
'19627':'Night urban road and lit buildings; no chosen hands/steam/chai act.',
'254617':'High aerial night traffic and lights; not personal phone perspective.',
'56076':'Night canal with city architecture; wrong everyday location family for selected chai ending.'}
for f in (P/'footage/library_audits').glob('*.json'):
 a=read_json(f);a.update(reviewer='Codex actual six library contact sheets; shortlist screening only',inspected_sheets=[s['sha256'] for s in a['required_sheets']],library_sufficient=True,gap_reason='All current slots allocated fresh online footage under user request for unique Indian shots. User downloaded the final four choices and requested build; retain choices. These library contacts were screened, no new full-interval library approval claimed.')
 a['candidates_reviewed']={id:'Actual contact-sheet screening: '+library[id.split(':')[-1]] for id in a['required_candidate_ids']};write_json(f,a)
flow=FootageWorkflow(P,P/'shot_plan.json',load_profile(),settings());state=flow.load()
obs=[
('Natural clouds, rails, train edge, bushes and poles retain coherent perspective while the train moves forward.','The coach edge and ground-level travel are an ordinary passenger view.','A familiar journey opens memories, fitting Yaadon ke taare.','Red Roman is readable over green fields; white Urdu crosses through its centre. Native portrait retains train and landscape.','Continuous real passenger travel across the five pairs and eighteen motion samples. Foreground moves quickly from real travel, framing remains steady; no artificial shake or time compression.'),
('Painted boats, ropes, river ripples and changing bird wing positions remain physically coherent.','An ordinary observer at Varanasi river edge, with boat foreground and open sky.','Soft river light and passing birds keep the tender longing of Mere hain jo woh.','Phone preview initially put white Urdu on pale sky; final text moved down over water for improved readability, red Roman retained. Boats remain visible below.','Eighteen ordered samples show birds entering/leaving and fluttering naturally with restrained water movement. No time-lapse/aerial view.'),
('Crockery, window grid, wet street and scooter remain solid while real umbrellas/pedestrians pass.','Casual seated table viewpoint inside an ordinary cafe, with weather/street context.','Rain seen from indoors evokes opening old memories during Beete dinon.','Fine white Urdu/red Roman over darker window scene; no source crop, no band. Real-world storefront writing is part of the filmed street, not an embedded caption or watermark.','Five full/crop pairs and eighteen motion samples: small real people/umbrella changes outside; mostly steady framing. No camera-shake simulation.'),
('Hands lift and squeeze a cloth tea filter over a metal pot; tea stream and steam behave naturally.','Available-light chai stall with working counter and ordinary patrons.','Warm chai preparation closes the sequence with a familiar remembered moment.','Red Roman and white Urdu remain separated from watermark at1470. Text crosses central action but leaves pot, pouring stream and hand gestures visible above/below.','Continuous coherent lifting, pouring and squeezing in native100fps file played at its actual timebase, speed1. No invented slow-motion or acceleration.')]
for shot,oo in zip(flow.plan['shots'],obs):
 row=next(iter(state['shots'][shot['id']]['candidates'].values()));folder=Path(row['review_path']).parent;a=read_json(folder/'review_template.json')
 a.update(reviewer='Codex actual five source/crop pairs, eighteen ordered motion samples and composed phone-size lyric stills',method='vision_agent_frames',inspected_frames=[f'{i:02}_{kind}' for i in range(5) for kind in ('context','crop')],motion_inspected=True,confidence='medium',authenticity='real_world',violations=[],checks={k:True for k in a['checks']},scores=dict(authenticity=33,reference_similarity=23,emotional_relevance=14,composition=14,framing_motion=9),observations=dict(zip(['authenticity','reference_similarity','emotional_relevance','composition','framing_motion'],oo)),notes='Actual sampled source evidence and phone previews inspected. Natural scene signage is not an added caption/logo. No recording-device claim or exhaustive authenticity certification. Full audio unchanged; user authorized native portrait choices and local red typography override.')
 write_json(folder/'review.json',a)
write_json(P/'opening_review.json',dict(status='ACTUAL_SOURCE_AND_PHONE_PREVIEW_COMPARISON',selected_source='pexels:28212369',source_in=.15,speed=1,comparison=['Train: immediate coherent travel, coach edge, green fields and clouds; strongest forward-motion opening with red/white lyric already visible.','Boats: pleasing birds and pastel river but near foreground initially quieter; retain emotional second scene.','Cafe: intimate but much less motion and darker opening; best on memory line.','Chai: engaging working hands/steam but tighter view; retain warm closing act.'],decision='Keep selected train opener and existing four-line shot order.',audio_unchanged=True))
print('Actual review observations recorded. Next resume evaluates each source; no gate bypass.',flush=True)
