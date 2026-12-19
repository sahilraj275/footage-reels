from pathlib import Path
import sys,shutil,copy
sys.path.insert(0,'engine')
from footage.config import read_json,write_json,load_profile
from footage.visual import make_evidence
p=Path('input/NewGhazal_DgxdL');rev=p/'footage/revisions/opening_contrast';rev.mkdir(parents=True,exist_ok=True)
for f in ['selected_sources.json','footage/render.json','footage/sequence_review.json','footage/reviews/S01/evidence.json','footage/reviews/S01/review.json','footage/reviews/S01/evaluation.json']:
 q=rev/f;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p/f,q)
s=read_json(p/'selected_sources.json');s[0]['in_point']=2.8;write_json(p/'selected_sources.json',s)
r=Path('engine/render_new_ghazal_library8.py');text=r.read_text(encoding='utf-8').replace("(0, 'library_01.mp4', 1.2,","(0, 'library_01.mp4', 2.8,");r.write_text(text,encoding='utf-8')
pr=copy.deepcopy(load_profile());pr['minimum_crop_width']=720
make_evidence(p/'picks/library_01.mp4',read_json(p/'shot_plan.json')['shots'][0],p/'footage/reviews/S01',pr,in_point=2.8)
write_json(p/'opening_revision.json',dict(reason='Composed firstframe contrast28.17below30; same source revised2.8s gives39.64, colour35.57. No grade/style/threshold change.',before=1.2,after=2.8,scope='OnlyS01interval; oldbinding/evidence retained underrevisions.'))
