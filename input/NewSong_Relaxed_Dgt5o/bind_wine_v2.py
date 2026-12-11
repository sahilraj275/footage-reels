from pathlib import Path
import json,shutil,sys,hashlib
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
from footage.render_handoff import bind_renderer
rev=P/'revisions/typography_before_wine_v2';rev.mkdir(parents=True,exist_ok=True)
for name in ['footage/render.json','footage/render_inputs.json','footage/progress.json','footage/sequence_review.json','recipe_memory.json','delivery_complete.json']:
    src=P/name;dst=rev/name;dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():shutil.copy2(src,dst)
old=read_json(P/'lyrics_layout.json');new=read_json(P/'lyrics_layout_wine_v2.json')
for a,b in zip(old,new):
    assert a[:2]==b[:2] and len(a[2])==len(b[2])
    for x,y in zip(a[2],b[2]):
        assert {k:v for k,v in x.items() if k!='size'}=={k:v for k,v in y.items() if k!='size'}
        assert y['size']==(x['size'] if x['kind']=='en' else 64)
state=read_json(P/'footage/progress.json');assert all(s['status']=='APPROVED' for s in state['shots'].values())
original=read_json(rev/'footage/render.json');plan=read_json(P/'shot_plan.json')
contract=bind_renderer(P,plan,ROOT/'engine/render_kya_yeh_mumkin_wine_v2.py')
assert contract['shots']==original['shots'] and contract['audio_sha256']==original['audio_sha256']
assert contract['shared']['configuration_snapshot_id']==original['shared']['configuration_snapshot_id']
contract['output']=str(ROOT/'output'/P.name/'typography_wine_v2/KyaYehMumkinHai_WineV2_UPLOAD.mp4')
write_json(P/'footage/render.json',contract)
typo=read_json(P/'approved_assets_wine_v2.json');typo['visual_qa']='PASSED actual8composed phone previews and before_after comparison; encoded QA remains required';write_json(P/'approved_assets_wine_v2.json',typo)
write_json(P/'typography_validation_wine_v2.json',dict(version='2.0.0',authorization='User requested muted wine Roman and smaller thinner Urdu2026-12-10',layout_changes_only='Urdu92to64px; allother layout values/onsets unchanged',renderer_changes_only='Wine RGB155,65,85 at.90; Urdu alpha.35base+.65eroded; revision input/output bindings',source_shots_unchanged=contract['shots']==original['shots'],audio_sha256=contract['audio_sha256'],configuration_snapshot_unchanged=contract['shared']['configuration_snapshot_id'],source_reviews='Existing4APPROVED sources/intervals retained',phone_review='Actual8stills plus before_after inspected; no continuous-playback claim',files={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in ['typography_override_wine_v2.json','lyrics_layout_wine_v2.json']}))
print('WineV2 binding saved to distinct revision output; approved sources/audio/snapshot unchanged.')
