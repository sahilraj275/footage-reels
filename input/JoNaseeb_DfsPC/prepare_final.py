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
 duration=20.086667;selection=read_json(P/'shot_selection.json');sources=selection['shots']
 profile=load_profile();ensure_snapshot(P,profile,settings());policy=read_json(P/'footage/configuration/project.json')
 lines=['Hui khatm jab se woh sohbaten, mere mashghale bhi badal gaye',
        'Kabhi roye shaam ko baith kar, kabhi maikade ko tahal gaye / Tera haath haath se chhut gaya to lakeeren haath ki mit gayi',
        'Jo likha hua tha woh mit gaya, jo naseeb the woh badal gaye']
 scenes=['Small bonfire on open ground with distant city lights','Night rain seen beneath a balcony roof beside trees and a practical light','Dark night sky framed by palms and green trees']
 regions=[[.15,.38,.90,.52],[.12,.35,.85,.49],[.15,.25,.90,.39]]
 brief=dict(title='Jo Naseeb The Woh Badal Gaye',duration=duration,previous_reel='MuhZubani_Da5z8',
  analysis=dict(meaning='After shared conversations end, routines change; solitary evenings and loss of touch feel like a change of fate.',lyrical_context='Dual prompt-free Hindi/Urdu ASR broadly agrees on four recited couplets. Some plural forms/audienceinterjection uncertain; credits unknown, direct listening unavailable.',emotional_progression='Remembered companionship, solitary evenings and loss of touch, then resigned changed destiny.',musical_intensity='User-supplied spoken recitation; preserve entire20.086667recording including interjection/breaths/music ending. Timing follows ASR plus vocalband evidence; no direct listening claim.',nostalgia='Small fire, sheltered night rain and ordinary tree silhouettes evoke a private evening.',romantic_melancholic_atmosphere='Restrained grief and solitude.',story='A small fire of remembrance, rain outside a shelter, then an empty night sky.'),shots=[])
 for i,s in enumerate(sources):
  assert file_hash(s['path'])==s['sha256'] and file_hash(s['path'],'md5')==s['md5']
  brief['shots'].append(dict(id=s['shot_id'],start=s['start'],end=s['end'],lyrics=lines[i],emotional_intent=s['reason'],scene=scenes[i],lighting=['Warm fire on ground against distant city lights','One practical light catches rain beneath a roof','Nearby practical light on trees against black night sky'][i],palette='Green trees, dark sky and restrained warm highlights',perspective='Ordinary ground-height personal view; source country/device unknown',movement=['Genuine flickering flames and minor camera drift','Continuous falling rain and subtle handheld drift; sourcein1 excludes initial.3s flash','Gentle natural leaf/camera movement'][i],lyric_region=regions[i],source_preference='library',search_queries=[['small bonfire city night','fire ground distant lights','bonfire embers night'],['rain balcony roof trees','rain practical lamp night','night rain beneath roof'],['dark sky palms trees','night sky green trees','palm branches night sky']][i]))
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
 group(0,2.0,[('HUI',0),('KHATM',.4),('JAB',.7),('SE',1.02),('WOH',1.14)],'SOHBATEIN',1.32,'Hui khatm',[])
 group(2.,4.9,[('MERE',2.),('MASHGHALE',2.26),('BHI',2.8)],'BADAL',2.98,'Mere mashghale',[('gaye',3.36)])
 group(4.9,6.84,[('KABHI',4.9),('ROYE',5.36)],'SHAAM',5.72,'Kabhi roye',[('ko',6.1),('baith',6.28),('kar',6.66)])
 group(6.84,9.56,[('KABHI',6.84)],'MAIKADE',7.18,'Kabhi',[('ko',7.78),('tahal',7.92),('gaye',8.32)])
 group(9.56,11.4,[('TERA',9.56),('HAATH',10.),('HAATH',10.32),('SE',10.64)],'CHHUT',10.76,'Tera haath',[('gaya',11.06)])
 group(11.4,14.04,[('TO',11.4),('LAKEEREN',11.56),('HAATH',12.16),('KI',12.44)],'MIT',12.56,'Lakeeren haath ki',[('gayi',12.82)])
 group(14.04,15.96,[('JO',14.04),('LIKHA',14.34),('HUA',14.8),('THA',15.04),('WOH',15.32)],'MIT',15.42,'Jo likha hua',[('gaya',15.66)])
 group(15.96,duration,[('JO',15.96),('NASEEB',16.16),('THE',16.72),('WOH',16.92)],'BADAL',17.04,'Jo naseeb the',[('gaye',17.52)])
 write_json(P/'lyrics_layout.json',groups)
 write_json(P/'word_alignment.json',dict(groups=groups,evidence=['asr/transcript_hi.json','asr/transcript_ur.json'],limits='DualASR timing, some plural forms and audienceinterjection uncertain; no direct listening claim. First word visibleframe0; entire audio retained.'))
 (P/'verified_lyrics.txt').write_text('\n'.join(lines)+'\n\nDualASR crosscheck only. Poet/reciter/version unknown; do not infer from filename.\n',encoding='utf-8')
 specs=[];selected=[];collection=read_json(ROOT/'library/pinterest/catalog.json')['entries']
 for i,s in enumerate(sources):
  name=f'library_{i+1:02}.mp4';shutil.copy2(s['path'],P/'picks'/name);specs.append((s['start'],name,s['source_in'],1.,.5,1.))
  e=copy.deepcopy(collection[s['sha256']]);e.update(shot_id=s['shot_id'],pick=name,in_point=s['source_in'],speed=1.,reel_start=s['start'],reel_end=s['end']);selected.append(e)
 write_json(P/'selected_sources.json',selected)
 text=(ROOT/'engine/render_yaadein_pagal.py').read_text(encoding='utf-8').replace('PinterestFour_DgAwVy',P.name)
 a=text.index('SHOTS = ');b=text.index('\nPUSH',a);text=text[:a]+'SHOTS = '+repr(specs)+text[b:]
 text=text.replace('cy = .56 if t < 6.2 else .43 if t < 10.5 else .37 if t < 13.4 else .56','cy = .45 if t < 4.9 else .44 if t < 14.04 else .34')
 text=text.replace("el['cx'] = (.65 if el['kind']=='en' else .43 if el.get('context_already_spoken') else .78) if t < 6.2 else (.5 if el['kind']=='en' else .22 if el.get('context_already_spoken') else .70)","el['cx'] = .52 if el['kind']=='en' else .24 if el.get('context_already_spoken') else .74")
 text=text.replace("e['cy']=.56","e['cy']=.45").replace("e['cx']=.65 if e['kind']=='en' else .43 if e.get('context_already_spoken') else .78","e['cx']=.52 if e['kind']=='en' else .24 if e.get('context_already_spoken') else .74")
 text=text.replace('Main Usko Aansuon: one approved Pinterest shot and spoken shayari','Jo Naseeb: three selected Pinterest night shots and spoken shayari')
 renderer=ROOT/'engine/render_jo_naseeb.py';renderer.write_text(text,encoding='utf-8')
 write_json(P/'source_authorization.json',dict(version='1.0.0',approved=True,user_answer='Yes, build with these three shots',scope={s['id']:dict(sha256=src['sha256'],shot_fingerprint=s['fingerprint'],native_width=720) for s,src in zip(plan['shots'],sources)},context='User explicitly approves shown exactthree720sources and upscale to established1080delivery: Yes, build with these three shots. No creator-mark/hook exceptions. Country/creator/licence unknown.'))
 write_json(P/'composition.json',dict(version='1.0.0',shots=specs,grade='Existingmoody_cinema',typography='EstablishedArchivoBlack78/Allison72',lyric_positions='Darkspace at.45/.44/.34; fixedwatermark unchanged',export='Sole1080x1920/30fps9Mbpsdirect2passUPLOAD',protected='Existingpush.07/pop.12/loop.36,.20/watermark/fullaudio'))
 (P/'authorized_review.py').write_text((old/'authorized_review.py').read_text(encoding='utf-8').replace('exact4Pinterestlibrarysources','exact3Pinterestlibrarysources'),encoding='utf-8')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);wf.save(wf.load());bind_renderer(P,plan,renderer)
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for i,(shot,src) in enumerate(zip(plan['shots'],sources)):make_evidence(P/'picks'/f'library_{i+1:02}.mp4',shot,P/'footage/reviews'/shot['id'],effective,in_point=src['source_in'],speed=1.)
 assets=[P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',P/'composition.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]
 write_json(P/'approved_assets.json',dict(files={str(f.relative_to(P)):file_hash(f) for f in assets},stage='User final/source/upscale approval recorded; actual source/composedphone/sequence/hook review pending'))
 manifest=read_json(P/'footage/configuration/manifest.json');write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(renderer),typography_sha256=file_hash(P/'typography_override.json'),composition_sha256=file_hash(P/'composition.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),configuration_snapshot_id=manifest['snapshot_id']))
 rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in rows})
 original=read_json(P/'intake.json')['audio_original'];write_json(P/'audio_intake_receipt.json',dict(original=original,preserved=str(P/'song.mp3'),sha256=file_hash(P/'song.mp3'),md5=file_hash(P/'song.mp3','md5')))
 times=[0,.43,.73,1.03,1.33,2.,2.3,2.83,3.,3.4,4.83,4.9,5.4,5.8,6.33,6.7,6.87,7.2,7.97,8.37,9.57,10.07,10.4,10.8,11.1,11.43,11.6,12.2,12.6,12.87,14.,14.07,14.4,14.83,15.1,15.47,15.7,16.,16.2,16.77,17.1,17.57,19.7,19.9,20.07]
 write_json(P/'review_times.json',times)
 subprocess.run([sys.executable,str(renderer),'--stills',','.join(map(str,times))],cwd=ROOT,check=True)
 print('PREPARED source and composed phone evidence. User source/upscale authorization recorded; actual productionreview still required.',flush=True)
if __name__=='__main__':main()
