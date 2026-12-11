from pathlib import Path
import json,sys,shutil,csv
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,fingerprint,load_profile
from footage.planning import build_plan
rev=P/'revisions/before_opening_contrast_correction';rev.mkdir(parents=True,exist_ok=True)
for f in [P/'shot_plan.json',P/'visual_brief.json',P/'selected_sources.json',P/'opening_hook_review.json',P/'footage/progress.json',P/'footage/render.json',P/'footage/sequence_review.json']:
    dst=rev/f.relative_to(P);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dst)
shutil.copy2(ROOT/'output'/P.name/'phone_review_current.jpg',rev/'phone_review.jpg')
selected=read_json(P/'selected_sources.json');selected[0],selected[1]=selected[1],selected[0]
for i,s in enumerate(selected):s['shot_id']=f'S{i+1:02}'
write_json(P/'selected_sources.json',selected)
brief=read_json(P/'visual_brief.json');brief['shots'][0]['scene']=selected[0]['what'];brief['shots'][1]['scene']=selected[1]['what']
brief['analysis']['emotional_progression']='Quiet sunset journey, birds in warm river light, shimmering shore, lingering open sea.'
write_json(P/'visual_brief.json',brief);plan=build_plan(brief,load_profile());write_json(P/'shot_plan.json',plan)
state=read_json(P/'footage/progress.json');state['plan_fingerprint']=fingerprint(plan)
for id in ['S01','S02']:
    old=state['shots'][id];old['candidates']={};old['status']='PENDING';old.pop('selected',None);old['library_audit_verified']=False
    old['revision_reason']='Changed first-two order before any pipeline shot approval; prior state/reviews retained in revisions and source bytes unchanged.'
state['opening_revision']=str(rev);write_json(P/'footage/progress.json',state)
with (P/'footage/manual/sources.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['shot_id','filename','source_url','creator']);w.writeheader();w.writerows(dict(shot_id=s['shot_id'],filename=s['file'],source_url=s['source_url'],creator=s['creator']) for s in selected)
renderer=ROOT/'engine/render_kya_yeh_mumkin.py';t=renderer.read_text(encoding='utf-8').replace("(0, 'shot_01.mp4', 4.6", "(0, 'shot_02.mp4', 0.2").replace("(7.5, 'shot_02.mp4', 0.2", "(7.5, 'shot_01.mp4', 4.6");renderer.write_text(t,encoding='utf-8')
write_json(P/'review/opening_revision.json',dict(reason='Actual bird opening comparisons all contrast22.36-26.64<30. Railing first-frame contrast57.65,colourfulness51.28; strongest eligible personal sunset composition after quality gate.',authorization='User requested final; provisional shortlist order explicitly not frozen/approved. Correct before rendering, no protected style change.',changed=['first-two order only','S01/S02 source interval review must be regenerated'],preserved=['all4source bytes','audio','text layout/fonts/animation','grade and gamma1.7','cuts','S03/S04state and evidence','existing frozen configuration']))
print('Revised first-two order; prior state archived, no source bytes changed.')
