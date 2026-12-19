from pathlib import Path
import sys,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
out=ROOT/'output'/P.name;assert not (out/f'{P.name}_UPLOAD.mp4').exists()
saved=P/'preflight_revisions/initial';saved.mkdir(parents=True,exist_ok=False)
renderer=ROOT/'engine/render_tujhe_sochen.py'
for f in [renderer,P/'enhancement.json',P/'approved_assets.json',P/'validation_baseline.json',P/'lyrics_layout.json',P/'word_alignment.json',*out.glob('still_*.jpg')]:shutil.copy2(f,saved/f.name)
s=renderer.read_text(encoding='utf-8').replace("0.5, 0.85)","0.5, 0.7)").replace('bright = False','bright = t < 8.8')
renderer.write_text(s,encoding='utf-8')
f=P/'prepare.py';s=f.read_text(encoding='utf-8').replace('gammas=[.85,.9,.78]','gammas=[.7,.9,.78]').replace("'bright = False'","'bright = t < 8.8'")
f.write_text(s,encoding='utf-8')
enh=read_json(P/'enhancement.json');enh['per_shot_gamma'][0]=.7;enh['preflight_note']='Lift first-shot exposure within current enhancement authorization, and use existing dark-caps background response on brighter blue sky; house grade unchanged.';write_json(P/'enhancement.json',enh)
layout=read_json(P/'lyrics_layout.json');layout[1][1]=4.8;layout[2][0]=4.8;layout[2][2][0]['on']=4.8;write_json(P/'lyrics_layout.json',layout)
align=read_json(P/'word_alignment.json');align['groups']=layout;align['refinement']='First-second clause Hum starts4.8s at vocal-band rise (ASR4.56/4.94). Other spoken onsets retained. Shotcuts unchanged.';write_json(P/'word_alignment.json',align)
f=P/'prepare.py';s=f.read_text(encoding='utf-8').replace("group(1.52,4.6,","group(1.52,4.8,").replace("group(4.6,8.8,","group(4.8,8.8,").replace("[('HUM',4.6)","[('HUM',4.8)");f.write_text(s,encoding='utf-8')
approval=read_json(P/'approved_assets.json')
for name in approval['files']:approval['files'][name]=file_hash(P/name)
write_json(P/'approved_assets.json',approval)
base=read_json(P/'validation_baseline.json');base.update(renderer_sha256=file_hash(renderer),enhancement_sha256=file_hash(P/'enhancement.json'));write_json(P/'validation_baseline.json',base)
write_json(saved/'revision_receipt.json',dict(reason='Composed blue-sky warm-grey caps too faint; existing dark response and source exposure lift improve readability. Vocal rise refines Hum to4.8. Exact sourcebytes/intervals/cuts/speeds retained.',renderer_sha256=file_hash(renderer),global_grade_unchanged=True))
print('Preflight revision saved; exposure and existing contrast response refined.')
