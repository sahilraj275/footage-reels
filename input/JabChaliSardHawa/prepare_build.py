import csv,hashlib,json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
sys.path.insert(0,str(ROOT/'engine'))
from footage.planning import build_plan
from footage.config import load_profile,write_json
short=json.loads((P/'shotlist.json').read_text(encoding='utf-8'))
mapping=['14831569_1080_1920_30fps.mp4','17221944_1080_1920_30fps.mp4','12630301_1080_1920_30fps.mp4','15096411_1080_1920_60fps.mp4']
cuts=[0,9.0,14.62,19.02,26.495374];ins=[0.2,0.2,0.3,1.0]
lyrics=['Jab chali sard hawa, main ne tujhe yaad kiya','Iska rona nahin','Kyun tumne kiya dil barbaad','Iska gham hai ki bahut der mein barbaad kiya']
shots=[];selected=[];credits={};manual=P/'footage/manual';manual.mkdir(parents=True,exist_ok=True);(P/'picks').mkdir(exist_ok=True)
for i,(s,dl) in enumerate(zip(short['sources'],mapping)):
    sid=f'S{i+1:02}';fn=f'shot_{i+1:02}.mp4';src=Path('C:/Users/shahi/Downloads')/dl
    for dst in [P/'picks'/fn,manual/fn]:
        shutil.copy2(src,dst);assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(dst.read_bytes()).digest()
    shots.append(dict(id=sid,start=cuts[i],end=cuts[i+1],lyrics=lyrics[i],emotional_intent='Quiet remembrance and regret',scene=s['title'],lighting='Natural dusk or practical night lighting',palette='Natural muted warm and cool evening tones',perspective='Ordinary person at street or water edge',movement='Restrained genuine camera and environmental movement',lyric_region=[.12,.36,.88,.6],search_queries=[s['title'].lower(), 'india evening street water','india night light trees'],source_preference='online'))
    selected.append(dict(shot_id=sid,file=fn,download=str(src),source_url=s['source_url'],source_id='pexels:'+s['id'],creator=s['creator'],what=s['title'],country=s['country_evidence'],native='1080x1920 portrait first stream',sha256=hashlib.sha256(src.read_bytes()).hexdigest(),identity_evidence='Actual download frame matched to saved official source-page preview, not filename order.'))
    credits[fn]=dict(source=s['source_url'],author=s['creator'],licence='Pexels License',query=s['title'],tags='India; source-page evidence in shotlist.json')
with (manual/'sources.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['shot_id','filename','source_url','creator']);w.writeheader();w.writerows(dict(shot_id=s['shot_id'],filename=s['file'],source_url=s['source_url'],creator=s['creator']) for s in selected)
brief=dict(title='Jab Chali Sard Hawa',duration=cuts[-1],previous_reel='MohabbatKiRaahon',analysis=dict(meaning='Cold wind recalls the beloved; regret deepens through the final couplet.',lyrical_context='Offline Hindi/Urdu ASR cross-checked against Josh Malihabadi verse. Recording version unverified.',emotional_progression='Remembrance, held grief, heartbreak, lingering regret.',musical_intensity='Slow sustained ghazal phrasing with space between lines.',nostalgia='An ordinary night and remembered dusk on water.',romantic_melancholic_atmosphere='Quiet tender longing and regret.',story='A familiar night revives a memory that lingers on water.'),shots=shots)
write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',build_plan(brief,load_profile()));write_json(P/'selected_sources.json',selected);write_json(P/'credits.json',credits)
lines=[(0,'جب چلی سرد ہوا',[('JAB',0),('CHALI',1.0),('SARD',1.98),('HAWA',2.66)]),(3.54,'میں نے تجھے یاد کیا',[('MAIN',3.54),('NE',4.0),('TUJHE',4.28),('YAAD',4.92),('KIYA',5.58)]),(9,'اس کا رونا نہیں',[('ISKA',9),('RONA',10.6),('NAHIN',12.02)]),(14.62,'کیوں تم نے کیا دل برباد',[('KYUN',14.62),('TUMNE',15.04),('KIYA',15.64),('DIL',16.5),('BARBAAD',17.08)]),(19.02,'اس کا غم ہے کہ',[('ISKA',19.02),('GHAM',20.46),('HAI',20.64),('KI',21.48)]),(21.7,'بہت دیر میں برباد کیا',[('BAHUT',21.7),('DER',22.58),('MEIN',23.62),('BARBAAD',23.84),('KIYA',24.94)])]
groups=[]
for i,(start,ur,words) in enumerate(lines):
    end=lines[i+1][0] if i+1<len(lines) else None
    els=[dict(kind='urp',text=ur,cx=.5,cy=.46,size=92,on=start,end=None,force='white')]
    for j,(word,on) in enumerate(words):els.append(dict(kind='en',text=word,cx=.5,cy=.485,size=210,on=on,end=words[j+1][1] if j+1<len(words) else None,force='red'))
    groups.append([start,end,els])
write_json(P/'lyrics_layout.json',groups)
(P/'verified_lyrics.txt').write_text('Lyrics: offline hi/ur ASR reconciled with supplied filename and published Josh Malihabadi verse. ASR hawa/gham errors corrected. Onsets reconciled between hi/ur; exact recording singer/version UNVERIFIED.\n'+'\n'.join(f'{x[0]:.2f} {x[1]}' for x in lines)+'\n',encoding='utf-8')
override=json.loads((ROOT/'input/MohabbatKiRaahon/typography_override.json').read_text(encoding='utf-8'));override.update(scope='This Jab Chali Sard Hawa reel',authorization='User 2026-12-09: make final video with red typography made earlier');write_json(P/'typography_override.json',override)
files=['song.mp3','lyrics_layout.json','verified_lyrics.txt','typography_override.json']+['picks/'+s['file'] for s in selected]
write_json(P/'approved_assets.json',dict(authorization='User requested final video with the earlier red typography.',files={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in files},visual_qa='Source/sequence approval required before final render'))
renderer=(ROOT/'engine/render_mohabbat_ki_raahon.py').read_text(encoding='utf-8').replace('MohabbatKiRaahon','JabChaliSardHawa')
spec=[(cuts[i],f'shot_{i+1:02}.mp4',ins[i],1.0,.5,[1.0,1.0,1.7,1.7][i]) for i in range(4)]
renderer=re.sub(r'SHOTS = \[.*?\]\nPUSH', 'SHOTS = '+repr(spec)+'\nPUSH',renderer,flags=re.S)
(ROOT/'engine/render_jab_chali_sard_hawa.py').write_text(renderer,encoding='utf-8')
print('Staged and hash verified four sources; plan and matching renderer ready.')
