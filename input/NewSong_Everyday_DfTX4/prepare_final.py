"""Stage user-selected sources and a per-reel red typography override."""
from pathlib import Path
import csv,json,shutil,sys,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import load_profile,write_json,file_hash
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.providers.base import settings

j=json.loads((P/'shotlist.json').read_text(encoding='utf-8'))
analysis=dict(meaning='Shared memories and the days spent together cannot simply be forgotten.',lyrical_context='Saiyaara verse Yaadon ke taare; prompt-free medium Hindi and Urdu transcripts already saved. Original song identified; downloaded recording singer/version unverified.',emotional_progression='Remembering the bond, refusing its loss, opening old memories, holding on to passing moments.',musical_intensity='Soft flowing vocal with held notes and four sung lines across the full supplied 23.151701 seconds.',nostalgia='Ordinary Indian journeys, the riverfront, rainy cafe windows and a familiar chai stall.',romantic_melancholic_atmosphere='Tender wistful longing rather than dramatic despair.',story='Everyday Indian places bring shared memories back into view.')
queries=[['india train fields','indian railway passenger','india train cloudy sky'],['varanasi river boats','ganges boats birds','varanasi river sunset'],['mumbai cafe rain','mumbai rainy window','india cafe window'],['india chai stall','indian tea preparation','chai pouring street']]
for i,s in enumerate(j['shots']):
 s.update(emotional_intent='Familiar everyday places bring shared memories back',lighting='Natural overcast, pastel evening or indoor available light',palette='Muted real greens, pastel river light and warm cafe/stall tones',perspective='Personal passenger, river-edge or seated viewpoint',movement='Real train travel, birds, rain and tea preparation; natural speed',lyric_region=[.08,.36,.92,.62],search_queries=queries[i])
brief=dict(title=j['title'],duration=j['duration'],analysis=analysis,previous_reel='NewSong_PhoneUnique_DgacO',shots=j['shots'])
write_json(P/'visual_brief.json',brief);plan=build_plan(brief,load_profile());write_json(P/'shot_plan.json',plan)
specs=[('12329205_1080_1920_60fps.mp4','01_train.mp4'),('15799561_1080_1920_24fps.mp4','02_boats.mp4'),('14325437_1080_1920_30fps.mp4','03_cafe.mp4'),('17408507_1080_1920_100fps.mp4','04_chai.mp4')]
manual=P/'footage/manual';manual.mkdir(parents=True,exist_ok=True);(P/'picks').mkdir(exist_ok=True)
sources=[]
for i,((download,name),s) in enumerate(zip(specs,j['shots'])):
 src=Path('C:/Users/shahi/Downloads')/download
 for dest in (manual/f'shot_{i+1:02d}.mp4',P/'picks'/name):
  if dest.exists():assert file_hash(dest)==file_hash(src)
  else:shutil.copy2(src,dest)
  assert file_hash(dest)==file_hash(src)
 sources.append(dict(shot_id=s['id'],source_url=s['source_url'],source_id=s['source_id'],creator=s.get('creator',''),download=str(src),file=name,sha256=file_hash(src),identity_evidence='Actual downloaded frame compared with the shortlisted source-page still; same scene/objects, not filename order.'))
with (manual/'sources.csv').open('w',encoding='utf-8',newline='') as h:
 w=csv.DictWriter(h,fieldnames=['shot_id','filename','source_url','creator']);w.writeheader()
 for i,s in enumerate(sources):w.writerow(dict(shot_id=s['shot_id'],filename=f'shot_{i+1:02d}.mp4',source_url=s['source_url'],creator=s['creator']))
write_json(P/'selected_sources.json',sources)
flow=FootageWorkflow(P,P/'shot_plan.json',load_profile(),settings());state=flow.load();flow.save(state)
from footage.sourcing import scout_library
for shot in plan['shots']:
 report=scout_library(plan,shot,load_profile(),P/'footage/library_reports'/(shot['id']+'.json'))
 write_json(P/'footage/library_audits'/(shot['id']+'.json'),report['audit_template'])
print('Four hash-verified sources staged; plan and configuration frozen. Library/source review pending.',flush=True)

urs=['یادوں کے تارے ٹوٹیں گے کیسے','میرے ہیں جو وہ روٹھیں گے کیسے','بیتے دنوں کی کھولی کتابیں','گزرے پلوں کو کیسے بھلا دیں']
words=[[('YAADON',0),('KE',.92),('TAARE',1.14),('TOOTENGE',3.00),('KAISE',4.04)],[('MERE',5.92),('HAIN JO',6.68),('WOH',7.56),('ROOTHENGE',8.34),('KAISE',9.86)],[('BEETE',11.28),('DINON',12.42),('KI',13.40),('KHOLI',14.56),('KITAABEIN',15.28)],[('GUZRE',17.48),('PALON',18.30),('KO',19.28),('KAISE',19.94),('BHULA DEIN',21.06)]]
groups=[]
for s,ur,ww in zip(plan['shots'],urs,words):
 cy=.46
 els=[dict(kind='urp',text=ur,cx=.5,cy=cy,size=58,on=s['start'],end=None,force='white')]
 for k,(word,on) in enumerate(ww):els.append(dict(kind='en',text=word,cx=.5,cy=cy+.025,size=230,on=on,end=ww[k+1][1] if k+1<len(ww) else None,force='red'))
 groups.append([s['start'],s['end'],els])
write_json(P/'lyrics_layout.json',groups)
(P/'verified_lyrics.txt').write_text('\n'.join(s['lyrics']+' | '+u for s,u in zip(plan['shots'],urs))+'\n',encoding='utf-8')
write_json(P/'typography_override.json',dict(date='2026-12-09',scope='This Saiyaara reel',authorization='User requested final with attached coloured typography reference',reference='User image: large deep-red TADPAN, small white Urdu crossing its middle on dark footage',roman=dict(font='Bebas Neue',rgb=[180,8,8],opacity=.90),urdu=dict(font='Noto Nastaliq Urdu',size=58,weight=400,thinning='.65 alpha + .35 eroded alpha',colour='warm white'),shared_style_changed=False))
renderer=(ROOT/'engine/render_ishqbhitu.py').read_text(encoding='utf-8')
renderer=renderer.replace('NewSong_PhoneUnique_DgacO','NewSong_Everyday_DfTX4')
start=renderer.index('SHOTS = ');end=renderer.index('\nPUSH = ',start)
renderer=renderer[:start]+"SHOTS = [(0, '01_train.mp4', 0.15, 1.0, 0.5, 1.0), (5.92, '02_boats.mp4', 0.15, 1.0, 0.5, 1.0), (11.28, '03_cafe.mp4', 0.15, 1.0, 0.5, 1.0), (17.48, '04_chai.mp4', 0.15, 1.0, 0.5, 1.0)]"+renderer[end:]
renderer=renderer.replace('e["rgb"], e["a"] = GHOST_DARK if dark else GHOST_LIGHT','e["rgb"], e["a"] = ((180, 8, 8), .90) if e.get("force") == "red" else (GHOST_DARK if dark else GHOST_LIGHT)')
renderer=renderer.replace('User final-video authorization2026-12-08; dark Roman correction requested after v1.','User final-video authorization2026-12-09; per-reel red Roman reference override.').replace('All Roman elements use the saved force=dark override','All Roman elements use the user-authorized force=red override')
(ROOT/'engine/render_saiyaara_memories.py').write_text(renderer,encoding='utf-8')
write_json(P/'approved_assets.json',dict(authorization='User downloaded all four selected portrait shots and requested final video with attached red Roman/white Urdu reference.',files={f:file_hash(P/f) for f in ['song.mp3','lyrics_layout.json','verified_lyrics.txt','shot_plan.json','typography_override.json']+[f'picks/{x[1]}' for x in specs]},typography='Red Roman override local to this reel; shared defaults unchanged',visual_qa='Required before render'))
print('Red typography renderer and layout prepared; no final render started.',flush=True)
