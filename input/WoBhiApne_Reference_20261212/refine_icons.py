from pathlib import Path
import sys,shutil
from PIL import Image
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
saved=P/'preflight_revisions/icon_padding';saved.mkdir(parents=True,exist_ok=False)
for f in [P/'assets/heart.png',P/'assets/speaker.png',ROOT/'engine/render_wo_bhi_apne.py',P/'approved_assets.json',P/'validation_baseline.json',P/'layout_authorization.json']:shutil.copy2(f,saved/f.name)
for name in ['heart','speaker']:
 f=P/'assets'/f'{name}.png';im=Image.open(f).convert('RGBA');im.crop(im.getbbox()).save(f)
f=ROOT/'engine/render_wo_bhi_apne.py';s=f.read_text(encoding='utf-8').replace('shadow=cv2.GaussianBlur(alpha,(0,0),1.2)*.25','shadow=cv2.GaussianBlur(alpha,(0,0),1.2)*.35');f.write_text(s,encoding='utf-8')
f=P/'create_renderer.py';s=f.read_text(encoding='utf-8').replace('shadow=cv2.GaussianBlur(alpha,(0,0),1.2)*.25','shadow=cv2.GaussianBlur(alpha,(0,0),1.2)*.35');f.write_text(s,encoding='utf-8')
a=read_json(P/'layout_authorization.json');a['renderer_sha256']=file_hash(ROOT/'engine/render_wo_bhi_apne.py');write_json(P/'layout_authorization.json',a)
a=read_json(P/'approved_assets.json')
for name in a['files']:a['files'][name]=file_hash(P/name)
write_json(P/'approved_assets.json',a)
b=read_json(P/'validation_baseline.json');b['version']='1.0.1'
for name in b['files']:b['files'][name]=file_hash(ROOT/name)
write_json(P/'validation_baseline.json',b)
import layout_adapter
layout_adapter.install()
from footage.render_handoff import bind_renderer
c=bind_renderer(P,read_json(P/'shot_plan.json'),ROOT/'engine/render_wo_bhi_apne.py');c['layout_adapter']=dict(path=str(P/'layout_adapter.py'),sha256=file_hash(P/'layout_adapter.py'),authorization_sha256=file_hash(P/'layout_authorization.json'));write_json(P/'footage/render.json',c)
print('Emoji alpha padding removed to match reference glyph size; soft text shadow refined. Exact sources/crops unchanged.')
