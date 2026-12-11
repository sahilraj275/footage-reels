import csv,hashlib,json,os,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
sys.path.insert(0,str(ROOT/'engine'))
from footage.planning import build_plan
from footage.config import load_profile,write_json
selected=json.loads((P/'selected_sources.json').read_text(encoding='utf-8'))
cuts=[0,7.5,15.08,22.64,29.653288];ins=[4.6,.2,.2,.2]
short=json.loads((P/'shotlist.json').read_text(encoding='utf-8'))['shortlist']
manual=P/'footage/manual';manual.mkdir(parents=True,exist_ok=True)
shots=[];credits={}
for i,s in enumerate(selected):
    s['identity_evidence']='Actual downloaded contact sheet visually matched to saved official page preview; source identity confirmed from scene, not file-number order.'
    dst=manual/s['file']
    if not dst.exists():os.link(P/'picks'/s['file'],dst)
    assert hashlib.sha256(dst.read_bytes()).hexdigest()==s['sha256']
    shots.append(dict(id=s['shot_id'],start=cuts[i],end=cuts[i+1],lyrics=short[i]['lyric'],emotional_intent='Tender hope that affection will be reciprocated',scene=s['what'],lighting='Natural warm hazy sunset or dawn',palette='Restrained peach sky and warm reflections over natural water',perspective='Personally observed river, passenger railing and ground-level shore',movement='Natural birds and water movement, restrained handheld or genuine passenger travel',lyric_region=[.12,.36 if i<2 else .12,.88,.55 if i<2 else .27],search_queries=['india sunset birds river','mumbai sunset passenger railing','india warm sea reflection'],source_preference=s['source_preference']))
    credits[s['file']]=dict(source=s['source_url'],author=s['creator'],licence='Pexels License',query=s['what'],tags='India; source-page evidence in shotlist.json')
with (manual/'sources.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['shot_id','filename','source_url','creator']);w.writeheader();w.writerows(dict(shot_id=s['shot_id'],filename=s['file'],source_url=s['source_url'],creator=s['creator']) for s in selected)
write_json(P/'selected_sources.json',selected)
brief=dict(title='Phir Na Aisi Raat Aayegi - Kya Yeh Mumkin Hai',duration=cuts[-1],previous_reel='JabChaliSardHawa',analysis=dict(meaning='Hope that the beloved may return the same affection, accept an embrace and look back with love.',lyrical_context='Offline medium Hindi and Urdu agree on the four complete sung lines; eight shorter Urdu phrases retain readable size. Original composition identified from published lyric and official T-Series credits; downloaded recording version unverified.',emotional_progression='Warm birds and reflection, quiet passenger view, glimmering shore, still open sea.',musical_intensity='Phrase onsets supported by Hindi/Urdu word timestamps; no claim of independent auditory performance review. Preserve all29.653288s.',nostalgia='A personal remembered journey and water at the end of day.',romantic_melancholic_atmosphere='Tender yearning with hope rather than forced darkness.',story='A hopeful look across water becomes a quiet journey and returns to the evening horizon.'),shots=shots)
write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',build_plan(brief,load_profile()));write_json(P/'credits.json',credits)
# Urdu text from the supplied audio ASR, orthography corrected; no lyrics copied
# from the external credit sources. Fine phrase size/word style follows last reel.
ur=['کیا یہ ممکن ہے کبھی','تم میرے ہو پاؤ گے','میں یہ بانہیں کھول دوں گا','تم گلے لگ جاؤ گے','جس طرح امید سے','دیکھتا ہوں میں تمہیں','تم مجھے بھی اُس نظر سے','دیکھنے لگ جاؤ گے']
starts=[0,3.84,7.5,11.42,15.08,18.82,22.64,26.4]
words=[ [('KYA',0),('YEH',.72),('MUMKIN',.94),('HAI',1.98),('KABHI',2.5)], [('TUM',3.84),('MERE',4.34),('HO',5.08),('PAAOGE',5.8)], [('MAIN',7.5),('YEH',8.1),('BAAHEIN',8.34),('KHOL',9.52),('DOONGA',10.22)], [('TUM',11.42),('GALE',11.88),('LAG',12.68),('JAAOGE',13.18)], [('JIS',15.08),('TARAH',15.72),('UMMEED',16.4),('SE',17.64)], [('DEKHTA',18.82),('HOON',20.36),('MAIN',20.84),('TUMHEIN',21.32)], [('TUM',22.64),('MUJHE',23.2),('BHI',23.9),('US',24.56),('NAZAR',25.02),('SE',25.66)], [('DEKHNE',26.4),('LAG',27.58),('JAAOGE',28.2)] ]
groups=[]
for i,(start,u,ws) in enumerate(zip(starts,ur,words)):
    end=starts[i+1] if i+1<len(starts) else None
    cy=.43 if start<15.08 else .15
    els=[dict(kind='urp',text=u,cx=.5,cy=cy,size=92,on=start,end=None,force='white')]
    els += [dict(kind='en',text=w,cx=.5,cy=cy+.025,size=210,on=on,end=ws[j+1][1] if j+1<len(ws) else None,force='red') for j,(w,on) in enumerate(ws)]
    groups.append([start,end,els])
write_json(P/'lyrics_layout.json',groups)
(P/'verified_lyrics.txt').write_text('Supplied audio offline Hindi+Urdu ASR reconciled; phrase boundaries within0.22s except orthography. Urdu بانہیں/امید/تمہیں corrected. Complete audio retained. Original Phir Na Aisi Raat Aayegi composition identified; downloaded recording performer/version unverified.\n'+'\n'.join(f'{t:.2f} {u}' for t,u in zip(starts,ur))+'\n',encoding='utf-8')
override=json.loads((ROOT/'input/JabChaliSardHawa/typography_override.json').read_text(encoding='utf-8'));override.update(scope='Kya Yeh Mumkin Hai reel',authorization='Current user request final video; preserve established latest red Roman and fine white Urdu typography');write_json(P/'typography_override.json',override)
assets=['song.mp3','lyrics_layout.json','verified_lyrics.txt','typography_override.json']+['picks/'+s['file'] for s in selected]
write_json(P/'approved_assets.json',dict(authorization='User downloaded shortlisted sources and requested final plus scoped cleanup; source/sequence review pending.',files={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in assets},visual_qa='PENDING'))
renderer=(ROOT/'engine/render_tum_se_hi.py').read_text(encoding='utf-8').replace('TumSeHi_Dgpj',P.name)
renderer=re.sub(r'SHOTS = \[.*?\]\nPUSH','SHOTS = '+repr([(cuts[i],s['file'],ins[i],1.,.5,1.7) for i,s in enumerate(selected)])+'\nPUSH',renderer,flags=re.S)
renderer=renderer.replace('Tum Se Hi:','Kya Yeh Mumkin Hai:')
(ROOT/'engine/render_kya_yeh_mumkin.py').write_text(renderer,encoding='utf-8')
print('Plan, layouts and upload-only renderer prepared.',flush=True)
