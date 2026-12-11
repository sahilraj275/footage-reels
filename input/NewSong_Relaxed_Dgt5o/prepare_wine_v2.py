"""User-authorized typography revision; original delivery and frozen sources retained."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
def save(f,o):f.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
typo=dict(version='2.0.0',date='2026-12-10',scope='Current Kya Yeh Mumkin Hai reel typography revision',authorization='User requested muted wine-type readable Roman red and smaller thinner Urdu.',roman=dict(font='Bebas Neue',rgb=[155,65,85],hex='#9B4155',opacity=.90,cap_height_px=210),urdu=dict(font='Noto Nastaliq Urdu',size=64,weight=400,thinning_base=.35,thinning_eroded=.65,thinning='0.35 alpha +0.65 eroded alpha;3x3kernel; retain original alpha to preserve fine joins/dots',colour='warm white'),preserved=['source bytes and order','trims,speed,crops','audio and lyric onsets','Roman size,font','white Urdu colour','text positions,animations,loop','grade,gamma,push,watermark','1080x1920/30fps/direct9Mbps2pass upload'],shared_default_changed=False)
save(P/'typography_override_wine_v2.json',typo)
layout=json.loads((P/'lyrics_layout.json').read_text(encoding='utf-8'))
for g in layout:
    for e in g[2]:
        if e['kind']!='en':e['size']=64
save(P/'lyrics_layout_wine_v2.json',layout)
assets=json.loads((P/'approved_assets.json').read_text(encoding='utf-8'))
assets['authorization']=typo['authorization'];assets['visual_qa']='PENDING actual revised phone comparison'
assets['files'].pop('lyrics_layout.json');assets['files'].pop('typography_override.json')
for f in ['lyrics_layout_wine_v2.json','typography_override_wine_v2.json']:assets['files'][f]=hashlib.sha256((P/f).read_bytes()).hexdigest()
save(P/'approved_assets_wine_v2.json',assets)
r=(ROOT/'engine/render_kya_yeh_mumkin.py').read_text(encoding='utf-8')
r=r.replace('OUT = os.path.join(ROOT, "output", "NewSong_Relaxed_Dgt5o")','OUT = os.path.join(ROOT, "output", "NewSong_Relaxed_Dgt5o", "typography_wine_v2")')
r=r.replace('lyrics_layout.json','lyrics_layout_wine_v2.json').replace('approved_assets.json','approved_assets_wine_v2.json')
r=r.replace('LOOP_OUT, LOOP_IN =','TYPO = json.loads(open(os.path.join(P, "typography_override_wine_v2.json"), encoding="utf-8").read())\nLOOP_OUT, LOOP_IN =',1)
r=r.replace('a = .65 * a + .35 * cv2.erode(a, np.ones((3, 3), np.uint8))','a = TYPO["urdu"]["thinning_base"] * a + TYPO["urdu"]["thinning_eroded"] * cv2.erode(a, np.ones((3, 3), np.uint8))')
r=r.replace('((180, 8, 8), .90) if e.get("force") == "red"','(tuple(TYPO["roman"]["rgb"]), TYPO["roman"]["opacity"]) if e.get("force") == "red"')
r=r.replace('NewSong_Relaxed_Dgt5o_UPLOAD.mp4','KyaYehMumkinHai_WineV2_UPLOAD.mp4')
r=r.replace('approved previous red/white compositor','user-requested muted-wine Roman and smaller thinner Urdu revision')
(ROOT/'engine/render_kya_yeh_mumkin_wine_v2.py').write_text(r,encoding='utf-8')
print('Wine v2 typography configured; prior final, layout, renderer and binding untouched.')
