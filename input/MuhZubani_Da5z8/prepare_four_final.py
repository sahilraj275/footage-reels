"""Prepare exact selected sources and composed phone evidence; never render final."""
from pathlib import Path
import sys, copy, shutil, subprocess, ctypes, csv, math
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile,fingerprint
from footage.shared_project import ensure_snapshot
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.visual import make_evidence
from footage.render_handoff import bind_renderer

def main():
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 assert not (P/'footage/progress.json').exists(),'Resume existing state'
 duration=24.730658;selection=read_json(P/'shot_selection.json');sources=selection['shots']
 profile=load_profile();ensure_snapshot(P,profile,settings());policy=read_json(P/'footage/configuration/project.json')
 policy['selection']['source_mix']['max_library_shots']=4
 policy['local_authorization']=dict(version='1.0.0',scope=P.name,user_request='we need to add one more shot; build the final video and sync it',change='Four exact presented Pinterest sources; disclosed native720upscale approved for this reel only; shared defaults unchanged.')
 write_json(P/'footage/configuration/project.json',policy)
 manifest=read_json(P/'footage/configuration/manifest.json');manifest['configurations']['project']['fingerprint']=fingerprint(policy);manifest['snapshot_id']=fingerprint({k:v for k,v in manifest.items() if k!='snapshot_id'});write_json(P/'footage/configuration/manifest.json',manifest)
 lines=['Muh zabani na jatata ke mohabbat kya hai / Main tujhe kar ke dikhata ke mohabbat kya hai',
        'Kaise seene se lagaun ke kisi aur ke ho',
        'Kaise seene se lagaun ke kisi aur ke ho',
        'Mere hote to batata ke mohabbat kya hai']
 scenes=['Rainy street beneath trees and flowers with a practical lamp','Warm lamp behind flowers above an ordinary archway','Empty waterside bench and hanging branches beneath a warm lamp','Empty curved road and roadside trees at night']
 regions=[[.28,.30,.88,.44],[.15,.22,.88,.36],[.15,.43,.88,.55],[.15,.20,.88,.34]]
 brief=dict(title='Muh Zabani Na Jatata',duration=duration,previous_reel='PinterestFour_DgAwVy',
  analysis=dict(meaning='Love shown through actions, impossible closeness to someone who belongs to another, and regret.',lyrical_context='Dual prompt-free Hindi/Urdu ASR agrees on five recited lines including the repeated third line. Credits unknown; direct listening unavailable.',emotional_progression='Devotion, distance and wistful regret.',musical_intensity='Short spoken recitation over a musical bed; entire original audio including ending retained.',nostalgia='Rain outside and a warm distant home suggest a remembered private place.',romantic_melancholic_atmosphere='Restrained longing through dark personally observed everyday scenes.',story='Rain outside, a warm place out of reach, then an empty night road.'),shots=[])
 for i,s in enumerate(sources):
  assert file_hash(s['path'])==s['sha256'] and file_hash(s['path'],'md5')==s['md5']
  brief['shots'].append(dict(id=s['shot_id'],start=s['start'],end=s['end'],lyrics=lines[i],emotional_intent=s['reason'],scene=scenes[i],lighting='One practical warm lamp in deep natural night shadows',palette='Green trees, dark sky and restrained warm highlights',perspective='Ordinary ground-height personal view; source country/device unknown',movement=['Natural rain streaks and gentle camera drift','Gentle movement of framing and flowering branches','Gentle real camera drift across branches, bench and water','Slow coherent camera drift over a quiet road'][i],lyric_region=regions[i],source_preference='library',search_queries=[['rain street trees warm lamp','wet street flowers night','night rain street lamp'],['lamp flowers archway night','warm lamp flowering tree','night home light leaves'],['bench warm lamp waterside','night bench hanging branches','wet path bench lamp'],['empty road trees night','curved night road lamp','quiet road green trees']][i]))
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
 group(0,2.18,[('MUH',0),('ZUBANI',.60),('NA',1.26)],'JATATA',1.42,'Muh zabani',[('ke',2.04)])
 group(2.18,4.48,[],'MOHABBAT',2.18,'ke',[('kya',2.72),('hai',3.06)])
 group(4.48,7.14,[('MAIN',4.48),('TUJHE',4.94),('KAR',5.84),('KE',6.20)],'DIKHATA',6.38,'Main tujhe',[('ke',7.02)])
 group(7.14,8.95,[],'MOHABBAT',7.14,'ke',[('kya',7.82),('hai',8.08)])
 group(8.95,11.62,[('KAISE',8.95),('SEENE',9.44),('SE',9.90)],'LAGAUN',10.02,'Kaise seene se',[('ke',11.40)])
 group(11.62,14.70,[('KISI',11.62)],'AUR',12.08,'kisi',[('ke',12.36),('ho',12.50)])
 group(14.70,16.94,[('KAISE',14.70),('SEENE',15.50),('SE',16.04)],'LAGAUN',16.18,'Kaise seene se',[('ke',16.76)])
 group(16.94,18.90,[('KISI',16.94)],'AUR',17.42,'kisi',[('ke',17.72),('ho',17.88)])
 group(18.90,20.74,[('MERE',18.90),('HOTE',19.44),('TO',19.86)],'BATATA',19.98,'Mere hote to',[('ke',20.64)])
 group(20.74,duration,[],'MOHABBAT',20.74,'ke',[('kya',21.34),('hai',21.58)])
 write_json(P/'lyrics_layout.json',groups)
 write_json(P/'word_alignment.json',dict(groups=groups,evidence=['asr/transcript_hi.json','asr/transcript_ur.json'],limits='ASR timing, combined na-jatata onset split is estimated; no direct listening claim. First word visibleframe0; entire audio retained.'))
 (P/'verified_lyrics.txt').write_text('\n'.join(lines)+'\n\nDualASR crosscheck only. Poet/reciter/version unknown; do not infer from filename.\n',encoding='utf-8')
 specs=[];selected=[];collection=read_json(ROOT/'library/pinterest/catalog.json')['entries']
 for i,s in enumerate(sources):
  name=f'library_{i+1:02}.mp4';shutil.copy2(s['path'],P/'picks'/name);specs.append((s['start'],name,s['source_in'],1.,.5,1.))
  e=copy.deepcopy(collection[s['sha256']]);e.update(shot_id=s['shot_id'],pick=name,in_point=s['source_in'],speed=1.,reel_start=s['start'],reel_end=s['end']);selected.append(e)
 write_json(P/'selected_sources.json',selected)
 text=(ROOT/'engine/render_yaadein_pagal.py').read_text(encoding='utf-8').replace('PinterestFour_DgAwVy',P.name)
 a=text.index('SHOTS = ');b=text.index('\nPUSH',a);text=text[:a]+'SHOTS = '+repr(specs)+text[b:]
 text=text.replace('cy = .56 if t < 6.2 else .43 if t < 10.5 else .37 if t < 13.4 else .56','cy = .37 if t < 8.95 else .29 if t < 14.7 else .49 if t < 18.9 else .27')
 text=text.replace("el['cx'] = (.65 if el['kind']=='en' else .43 if el.get('context_already_spoken') else .78) if t < 6.2 else (.5 if el['kind']=='en' else .22 if el.get('context_already_spoken') else .70)","el['cx'] = .52 if el['kind']=='en' else .24 if el.get('context_already_spoken') else .74")
 text=text.replace("e['cy']=.56","e['cy']=.37").replace("e['cx']=.65 if e['kind']=='en' else .43 if e.get('context_already_spoken') else .78","e['cx']=.52 if e['kind']=='en' else .24 if e.get('context_already_spoken') else .74")
 text=text.replace('Main Usko Aansuon: one approved Pinterest shot and spoken shayari','Muh Zabani: four selected Pinterest night shots and spoken shayari')
 renderer=ROOT/'engine/render_muh_zubani.py';renderer.write_text(text,encoding='utf-8')
 write_json(P/'source_authorization.json',dict(version='1.1.0',approved=True,user_answer='build the final video and sync it',scope={s['id']:dict(sha256=src['sha256'],shot_fingerprint=s['fingerprint'],native_width=720) for s,src in zip(plan['shots'],sources)},context='Explicit final+sync request follows shown four exactsources and native720upscale disclosure. Only these four sources and this project authorized; fullaudio/sourcein0/speed1 preserved. Country/creator/licence unknown.'))
 write_json(P/'composition.json',dict(version='1.0.0',shots=specs,grade='Existingmoody_cinema',typography='EstablishedArchivoBlack78/Allison72',lyric_positions='Dark space at.37/.29/.49/.27; fixedwatermark unchanged',export='Sole1080x1920/30fps9Mbpsdirect2passUPLOAD',protected='Existingpush.07/pop.12/loop.36,.20/watermark/fullaudio'))
 (P/'authorized_review.py').write_text((old/'authorized_review.py').read_text(encoding='utf-8').replace('exact4Pinterestlibrarysources','exact4Pinterestlibrarysources'),encoding='utf-8')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);wf.save(wf.load());bind_renderer(P,plan,renderer)
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for i,(shot,src) in enumerate(zip(plan['shots'],sources)):make_evidence(P/'picks'/f'library_{i+1:02}.mp4',shot,P/'footage/reviews'/shot['id'],effective,in_point=src['source_in'],speed=1.)
 assets=[P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',P/'composition.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]
 write_json(P/'approved_assets.json',dict(files={str(f.relative_to(P)):file_hash(f) for f in assets},stage='User authorized final; exactsources/hash-frozen composition, actual production review pending'))
 manifest=read_json(P/'footage/configuration/manifest.json');write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(renderer),typography_sha256=file_hash(P/'typography_override.json'),composition_sha256=file_hash(P/'composition.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),configuration_snapshot_id=manifest['snapshot_id']))
 rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in rows})
 original=read_json(P/'intake.json')['audio_original'];write_json(P/'audio_intake_receipt.json',dict(original=original,preserved=str(P/'song.mp3'),sha256=file_hash(P/'song.mp3'),md5=file_hash(P/'song.mp3','md5')))
 times=[0,.6,1.3,1.5,2.1,2.2,2.8,3.1,4.5,5,6.4,7.2,8.1,8.93,9,10.1,11.7,12.1,12.6,14.7,15.6,16.2,17,17.5,18,18.87,18.93,19.5,20,20.8,21.4,21.7,23.8,24.4,24.57,24.73]
 write_json(P/'review_times.json',times)
 subprocess.run([sys.executable,str(renderer),'--stills',','.join(map(str,times))],cwd=ROOT,check=True)
 print('PREPARED source and composed phone evidence. User final authorization recorded; actual production review still required.',flush=True)
if __name__=='__main__':main()
