"""Approved red/64px fine-Urdu rebuild using the frozen approved composition."""
from pathlib import Path
import sys,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
from footage.render_handoff import bind_renderer
rev=P/'revisions/before_red_small_urdu_final';rev.mkdir(parents=True,exist_ok=True)
for name in ['footage/render.json','footage/render_inputs.json','footage/progress.json','footage/sequence_review.json','recipe_memory.json','delivery_complete.json']:
    src=P/name;dst=rev/name;dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():shutil.copy2(src,dst)
typo=read_json(P/'typography_override_red_small_urdu_preview.json')
typo.update(version='4.0.1',scope='Approved current-reel final typography revision',authorization='User2026-12-10: original red with smaller thinner Urdu preview selected; render it and sync.')
write_json(P/'typography_override_red_small_urdu_final.json',typo)
assets=read_json(P/'approved_assets_red_small_urdu_preview.json');assets['files'].pop('typography_override_red_small_urdu_preview.json')
assets['files']['typography_override_red_small_urdu_final.json']=hashlib.sha256((P/'typography_override_red_small_urdu_final.json').read_bytes()).hexdigest()
assets['authorization']=typo['authorization'];assets['visual_qa']='PASSED actual9phone-still review and user selected final; source4APPROVED intervals retained; encoded QA required'
write_json(P/'approved_assets_red_small_urdu_final.json',assets)
renderer=(ROOT/'engine/render_kya_yeh_mumkin_red_small_urdu_preview.py').read_text(encoding='utf-8')
renderer=renderer.replace('typography_red_small_urdu_preview','typography_red_small_urdu_final').replace('typography_override_red_small_urdu_preview.json','typography_override_red_small_urdu_final.json').replace('approved_assets_red_small_urdu_preview.json','approved_assets_red_small_urdu_final.json').replace('OriginalRed_SmallUrdu_PREVIEW_ONLY_UPLOAD.mp4','KyaYehMumkinHai_RedSmallUrdu_UPLOAD.mp4')
renderer=renderer.replace('    if not a.stills:\n        raise RuntimeError("Preview-only renderer; full video requires a new explicit instruction.")\n','')
(ROOT/'engine/render_kya_yeh_mumkin_red_small_urdu_final.py').write_text(renderer,encoding='utf-8')
old=read_json(P/'lyrics_layout.json');new=read_json(P/'lyrics_layout_small_urdu_preview.json')
for a,b in zip(old,new):
    assert a[:2]==b[:2] and len(a[2])==len(b[2])
    for x,y in zip(a[2],b[2]):
        assert {k:v for k,v in x.items() if k!='size'}=={k:v for k,v in y.items() if k!='size'}
        assert y['size']==(x['size'] if x['kind']=='en' else 64)
state=read_json(P/'footage/progress.json');assert all(v['status']=='APPROVED' for v in state['shots'].values())
old_contract=read_json(rev/'footage/render.json');contract=bind_renderer(P,read_json(P/'shot_plan.json'),ROOT/'engine/render_kya_yeh_mumkin_red_small_urdu_final.py')
assert contract['shots']==old_contract['shots'] and contract['audio_sha256']==old_contract['audio_sha256']
assert contract['shared']['configuration_snapshot_id']==old_contract['shared']['configuration_snapshot_id']
out=ROOT/'output'/P.name/'typography_red_small_urdu_final';out.mkdir(exist_ok=True)
contract['output']=str(out/'KyaYehMumkinHai_RedSmallUrdu_UPLOAD.mp4');write_json(P/'footage/render.json',contract)
for f in (ROOT/'output'/P.name/'typography_red_small_urdu_preview').glob('still_*.jpg'):shutil.copy2(f,out/f.name)
seq=read_json(P/'footage/sequence_review.json');seq['notes']['lyric_framing']='User-approved original Roman RGB180/8/8@.90,size210; smaller64px fine white Urdu (.35base+.65eroded alpha). All8phrases inspected across9phone stills. Same placement,onsets,pop,loop,watermark,grade,gamma,push. Source intervals/order unchanged.';write_json(P/'footage/sequence_review.json',seq)
write_json(P/'typography_validation_red_small_urdu_final.json',dict(version='4.0.1',authorization=typo['authorization'],source_shots_unchanged=True,audio_unchanged=True,configuration_snapshot_unchanged=True,roman_original_red=True,urdu_size=64,urdu_thinning=[.35,.65],only_layout_change='Urdu font size92to64; original lyrics,onsets and positions retained',full_upload='one direct9Mbps2pass1080x1920/30fps',original_delivery='Preserved',phone_review='9actualphoneframes/all8phrases inspected and user selected final treatment',files={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in ['typography_override_red_small_urdu_final.json','lyrics_layout_small_urdu_preview.json']}))
q=(ROOT/'engine/qa_kya_yeh_mumkin_wine_v2.py').read_text(encoding='utf-8').replace('typography_wine_v2','typography_red_small_urdu_final').replace('KyaYehMumkinHai_WineV2_UPLOAD.mp4','KyaYehMumkinHai_RedSmallUrdu_UPLOAD.mp4')
(ROOT/'engine/qa_kya_yeh_mumkin_red_small_urdu_final.py').write_text(q,encoding='utf-8')
d=(ROOT/'engine/deliver_kya_yeh_mumkin.py').read_text(encoding='utf-8').replace("OUT=ROOT/'output'/P.name","OUT=ROOT/'output'/P.name/'typography_red_small_urdu_final'").replace("VIDEO=OUT/(P.name+'_UPLOAD.mp4')","VIDEO=OUT/'KyaYehMumkinHai_RedSmallUrdu_UPLOAD.mp4'").replace("DEST=DESKTOP_ROOT/'KyaYehMumkinHai_SunsetHope'","DEST=DESKTOP_ROOT/'KyaYehMumkinHai_SunsetHope_SmallUrdu'")
(ROOT/'engine/deliver_kya_yeh_mumkin_red_small_urdu_final.py').write_text(d,encoding='utf-8')
print('Final small-Urdu revision prepared and bound; original approved sources/audio/snapshot preserved.')
