"""Prepare exact selected sources and composed phone evidence; never render final."""
from pathlib import Path
import sys, copy, shutil, subprocess, ctypes, csv, math
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.shared_project import ensure_snapshot
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.visual import make_evidence
from footage.render_handoff import bind_renderer

def main():
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 assert not (P/'footage/progress.json').exists(),'Resume existing state'
 duration=15.256916;selection=read_json(P/'shot_selection.json');sources=selection['shots']
 profile=load_profile();ensure_snapshot(P,profile,settings());policy=read_json(P/'footage/configuration/project.json')
 lines=['Suna hai log use aankh bhar ke dekhte hain','So us ke shehar mein kuch din thehar ke dekhte hain','Suna hai bole to baaton se phool jhadte hain / Ye baat hai to chalo baat kar ke dekhte hain']
 scenes=['Illuminated night rain beside green leaves','Warm flowering vines and a bicycle in an everyday courtyard','Pale flowers beside a house against the dark night sky']
 regions=[[.12,.35,.85,.49],[.1,.22,.85,.38],[.15,.30,.90,.44]]
 brief=dict(title='Suna Hai Log Use',duration=duration,previous_reel='JoNaseeb_DfsPC',analysis=dict(meaning='Romantic curiosity and admiration for the beloved, visiting their city and hoping to speak.',lyrical_context='Dual Hindi/Urdu ASR supports four spoken lines; published wording and poet Ahmad Faraz crosschecked Rekhta. Recording identity unknown; no direct listening claim.',emotional_progression='Admiration, imagined visit, then flowers and hopeful conversation.',musical_intensity='Spoken recitation over quiet accompaniment; all source audio retained. Timing from dual ASR plus vocal evidence, not direct listening.',nostalgia='Private rain observation and an inhabited courtyard at night.',romantic_melancholic_atmosphere='Tender romantic longing, gently hopeful.',story='Rain, a softly lit courtyard, then flowers against night sky.'),shots=[])
 for i,s in enumerate(sources):
  assert file_hash(s['path'])==s['sha256'] and file_hash(s['path'],'md5')==s['md5']
  brief['shots'].append(dict(id=s['shot_id'],start=s['start'],end=s['end'],lyrics=lines[i],emotional_intent=s['reason'],scene=scenes[i],lighting=['A practical light catches falling rain and green leaves','Warm string lights over flowering vines beside a bicycle','Soft practical light on pale flowers beside house'][i],palette='Green trees, dark sky and restrained warm highlights',perspective='Ordinary ground-height personal view; source country/device unknown',movement=['Continuous natural rain and subtle drift','Gentle camera breathing with natural exposure variation','Gentle independent leaves and camera breathing'][i],lyric_region=regions[i],source_preference='library',search_queries=[['small bonfire city night','fire ground distant lights','bonfire embers night'],['rain balcony roof trees','rain practical lamp night','night rain beneath roof'],['dark sky palms trees','night sky green trees','palm branches night sky']][i]))
 plan=build_plan(brief,profile,policy);write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 old=ROOT/'input/PinterestFour_DgAwVy';shutil.copytree(old/'fonts',P/'fonts',dirs_exist_ok=True);(P/'picks').mkdir(exist_ok=True)
 typo=read_json(old/'typography_override.json');typo.update(scope=P.name,authorization='Preserve latest established ArchivoBlack78/Allison72 typography, grade, animation and watermark for user-requested new shayari.');write_json(P/'typography_override.json',typo)
 groups=[]
 def group(start,end,initial,key,keyon,left,right):
  seq=initial+[(key,keyon)];els=[]
  for j,(w,on) in enumerate(seq):els.append(dict(kind='en',text=w,cx=.5,cy=.5,size=78,on=on,end=seq[j+1][1] if j+1<len(seq) else None))
  if left:els.append(dict(kind='script',text=left,cx=.22,cy=.477,size=72,on=keyon,end=None,context_already_spoken=True))
  if right:els.append(dict(kind='script',text=' '.join(w for w,t in right),cx=.70,cy=.524,size=72,on=right[0][1],end=None,reveal_words=[dict(text=w,on=t) for w,t in right]))
  groups.append([start,end,els])
 group(0,.58,[('SUNA',0)],'HAI',.44,'Suna',[])
 group(.58,1.42,[('LOG',.58)],'USE',.96,'Suna hai log',[])
 group(1.42,3.98,[('AANKH',1.42)],'BHAR',1.96,'Aankh',[('ke',2.36),('dekhte',2.56),('hain',3.34)])
 group(3.98,5.18,[('SO',3.98),('US',4.34),('KE',4.42)],'SHEHAR',4.52,'So us ke',[('mein',5.04)])
 group(5.18,7.94,[('KUCH',5.18),('DIN',5.5)],'THEHAR',5.76,'Kuch din',[('ke',6.28),('dekhte',6.46),('hain',7.02)])
 group(7.94,9.14,[('SUNA',7.94),('HAI',8.4)],'BOLE',8.54,'Suna hai',[('to',9.)])
 group(9.14,11.64,[('BAATON',9.14),('SE',9.74)],'PHOOL',9.88,'Baaton se',[('jhadte',10.3),('hain',10.96)])
 group(11.64,13.1,[('YE',11.64),('BAAT',11.88),('HAI',12.28),('TO',12.48)],'CHALO',12.64,'Ye baat hai to',[])
 group(13.1,duration,[('BAAT',13.1),('KAR',13.56),('KE',13.86)],'DEKHTE',14.08,'Baat kar ke',[('hain',14.76)])
 write_json(P/'lyrics_layout.json',groups)
 write_json(P/'word_alignment.json',dict(groups=groups,evidence=['asr/transcript_hi.json','asr/transcript_ur.json'],limits='DualASR timing, some plural forms and audienceinterjection uncertain; no direct listening claim. First word visibleframe0; entire audio retained.'))
 (P/'verified_lyrics.txt').write_text('\n'.join(lines)+'\n\nDualASR crosscheck only. Poet/reciter/version unknown; do not infer from filename.\n',encoding='utf-8')
 specs=[];selected=[];collection=read_json(ROOT/'library/pinterest/catalog.json')['entries']
 for i,s in enumerate(sources):
  name=f'library_{i+1:02}.mp4';shutil.copy2(s['path'],P/'picks'/name);specs.append((s['start'],name,s['source_in'],1.,.5,1.))
  e=copy.deepcopy(collection[s['sha256']]);e.update(shot_id=s['shot_id'],pick=name,in_point=s['source_in'],speed=1.,reel_start=s['start'],reel_end=s['end']);selected.append(e)
 write_json(P/'selected_sources.json',selected)
 text=(ROOT/'engine/render_jo_naseeb.py').read_text(encoding='utf-8').replace('JoNaseeb_DfsPC',P.name)
 a=text.index('SHOTS = ');b=text.index('\nPUSH',a);text=text[:a]+'SHOTS = '+repr(specs)+text[b:]
 text=text.replace('cy = .45 if t < 4.9 else .44 if t < 14.04 else .34','cy = .44 if t < 3.98 else .28 if t < 7.94 else .38')
 text=text.replace("e['cy']=.45","e['cy']=.44")
 text=text.replace('Jo Naseeb: three selected Pinterest night shots and spoken shayari','Suna Hai: three approved Pinterest shots and romantic shayari')
 renderer=ROOT/'engine/render_quiet_feelings.py';renderer.write_text(text,encoding='utf-8')
 write_json(P/'source_authorization.json',dict(version='1.0.0',approved=True,user_answer='Yes, build with these three shots',scope={s['id']:dict(sha256=src['sha256'],shot_fingerprint=s['fingerprint'],native_width=720) for s,src in zip(plan['shots'],sources)},context='User explicitly approves shown exactthree720sources and upscale to established1080delivery: Yes, build with these three shots. No creator-mark/hook exceptions. Country/creator/licence unknown.'))
 write_json(P/'composition.json',dict(version='1.0.0',shots=specs,grade='Existingmoody_cinema',typography='EstablishedArchivoBlack78/Allison72',lyric_positions='Darkspace at.44/.28/.38; fixedwatermark unchanged',export='Sole1080x1920/30fps9Mbpsdirect2passUPLOAD',protected='Existingpush.07/pop.12/loop.36,.20/watermark/fullaudio'))
 (P/'authorized_review.py').write_text((old/'authorized_review.py').read_text(encoding='utf-8').replace('exact4Pinterestlibrarysources','exact3Pinterestlibrarysources'),encoding='utf-8')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);wf.save(wf.load());bind_renderer(P,plan,renderer)
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for i,(shot,src) in enumerate(zip(plan['shots'],sources)):make_evidence(P/'picks'/f'library_{i+1:02}.mp4',shot,P/'footage/reviews'/shot['id'],effective,in_point=src['source_in'],speed=1.)
 assets=[P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',P/'composition.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]
 write_json(P/'approved_assets.json',dict(files={str(f.relative_to(P)):file_hash(f) for f in assets},stage='User final/source/upscale approval recorded; actual source/composedphone/sequence/hook review pending'))
 manifest=read_json(P/'footage/configuration/manifest.json');write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(renderer),typography_sha256=file_hash(P/'typography_override.json'),composition_sha256=file_hash(P/'composition.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),configuration_snapshot_id=manifest['snapshot_id']))
 rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in rows})
 original=read_json(P/'intake.json')['audio_original'];write_json(P/'audio_intake_receipt.json',dict(original=original,preserved=str(P/'song.mp3'),sha256=file_hash(P/'song.mp3'),md5=file_hash(P/'song.mp3','md5')))
 times=[0,.43,.47,.6,.98,1.4,1.47,1.93,2.,2.4,2.6,3.37,3.93,4.,4.37,4.57,5.07,5.23,5.53,5.8,6.33,6.5,7.07,7.9,7.97,8.43,8.57,9.03,9.2,9.8,9.93,10.37,11.,11.6,11.67,11.93,12.33,12.53,12.67,13.13,13.6,13.9,14.13,14.8,14.93,15.07,15.23]
 write_json(P/'review_times.json',times)
 subprocess.run([sys.executable,str(renderer),'--stills',','.join(map(str,times))],cwd=ROOT,check=True)
 print('PREPARED source and composed phone evidence. User source/upscale authorization recorded; actual productionreview still required.',flush=True)
if __name__=='__main__':main()
