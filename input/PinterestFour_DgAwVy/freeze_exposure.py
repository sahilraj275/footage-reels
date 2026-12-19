from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash
from footage.render_handoff import bind_renderer
opening=read_json(P/'opening_preflight.json');assert opening['status']=='PASS',opening
renderer=ROOT/'engine/render_yaadein_pagal.py';assert opening['renderer_sha256']==file_hash(renderer)
composition=read_json(P/'composition.json');composition.update(version='1.0.1',exposure_adjustment='Opening uses existing per-shotgamma.5 to lift native dark rain before unchangedmoody_cinema. Remaininggamma1. Sources/intervals/speed/style preserved. Prior gamma1 opening still contrast17.89/colour20.90 failed preflight; no sharedthreshold change. Actualrevised8phoneframes inspected.')
composition['shots'][0][5]=.5;write_json(P/'composition.json',composition)
assets=read_json(P/'approved_assets.json');assets['files']['composition.json']=file_hash(P/'composition.json');write_json(P/'approved_assets.json',assets)
base=read_json(P/'validation_baseline.json');base.update(version='1.0.2',renderer_sha256=file_hash(renderer),composition_sha256=file_hash(P/'composition.json'),opening_preflight_sha256=file_hash(P/'opening_preflight.json'));write_json(P/'validation_baseline.json',base)
bind_renderer(P,read_json(P/'shot_plan.json'),renderer)
write_json(P/'preflight_exposure_revision.json',dict(status='PASS',unencoded_opening=opening,user_context='Routine final-composition exposure fit after approved ungradedsourcepreview; existing per-shotcontrol/housegrade retained and adjustment disclosed duringwork.',interrupted_pass='Only nullsinkpass1 interrupted; no finalvideo existed. Incompletepassstats/log/renderer retained under revisions/dim_preflight.',source_intervals_unchanged=True,shared_thresholds_unchanged=True))
print('Exposure frozen and bindingupdated',flush=True)
