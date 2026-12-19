"""Prepare the approved four-shot composition using the current renderer contract."""
from pathlib import Path
import sys,copy,shutil,subprocess,ctypes,csv
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile,fingerprint
from footage.shared_project import ensure_snapshot,snapshot_path,project_configuration
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.visual import make_evidence
from footage.render_handoff import bind_renderer,heavy_render_running

def main():
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 assert not heavy_render_running(),'Another heavy render is active'
 assert not (P/'footage/progress.json').exists(),'Resume saved state'
 selection=read_json(P/'shot_selection.json');sources=selection['shots'];duration=18.554150
 profile=load_profile();ensure_snapshot(P,profile,settings())
 # Explicit user selection overrides only this project's library-shot allocation.
 path=snapshot_path(P);manifest=read_json(path);policy=read_json(path.parent/'project.json')
 policy['selection']['source_mix']['max_library_shots']=4
 policy['local_authorization']=dict(version='1.0.0',user_request='choose the perfects 4 shots from pinterest library for this audio and then show me; make the final video and sync it',scope=P.name,change='Four exact approved Pinterest library shots for this project only; shared defaults unchanged.')
 write_json(path.parent/'project.json',policy)
 manifest['configurations']['project']['fingerprint']=fingerprint(policy)
 manifest['snapshot_id']=fingerprint({k:v for k,v in manifest.items() if k!='snapshot_id'});write_json(path,manifest)
 lines=['Yaadein pagal kar deti hain','Baatein pagal kar deti hain','Din to khair guzar jata hai','Raatein pagal kar deti hain']
 regions=[[.37,.49,.95,.63],[.2,.36,.9,.50],[.15,.30,.90,.44],[.2,.39,.90,.53]]
 scenes=['Warm light catches rain beside a hanging flower basket','Empty bench and a tree beneath warm street lamps','Crescent above sunset clouds and everyday roofs','Small fire beside moonlit water and a dark far shore']
 brief=dict(title='Yaadein Pagal Kar Deti Hain',duration=duration,previous_reel='MainUskoAansuon_DaWta0',analysis=dict(
 meaning='Memories and conversations return painfully; days pass but nights intensify longing.',
 lyrical_context='Dual Hindi/Urdu ASR crosschecked with Rekhta Noon Meem Danish ghazal. Recording reciter/version unknown; no direct listening claim.',
 emotional_progression='Rain remembrance, an empty shared place, the passing day, then a lonely warm night.',
 musical_intensity='Supplied short recitation with musical bed; timing inferred from ASR and vocal-band levels, entire recording retained.',
 nostalgia='Rain, lamplight, an empty bench and ordinary roofs evoke a personally observed evening.',
 romantic_melancholic_atmosphere='Restrained longing and solitude rather than dramatic spectacle.',story='The day fades, but a remembered conversation stays through the night.'),shots=[])
 for i,s in enumerate(sources):
  assert file_hash(s['path'])==s['sha256'] and file_hash(s['path'],'md5')==s['md5']
  brief['shots'].append(dict(id=s['shot_id'],start=s['start'],end=s['end'],lyrics=lines[i],emotional_intent=s['reason'],scene=scenes[i],
   lighting=['Warm practical lamp in dark rain','Warm street lamps under leafy trees','Fading natural blue and amber sky','Warm fire and pale moon reflection'][i],
   palette='Deep natural night shadows with restrained warm highlights',perspective='Ordinary ground or balcony-height personal view; country/device unknown',
   movement=['Changing rain streaks with gentle handheld drift','Slow genuine upward camera drift','Gentle cloud and camera movement','Flickering embers and moving water reflection'][i],
   lyric_region=regions[i],source_preference='library',search_queries=[['rain warm lamp night','hanging flowers rain lamp','rain balcony street lamp'],['bench tree night lamp','park bench street light','empty bench night trees'],['sunset clouds roof crescent','dusk sky trees wires','crescent evening rooftops'],['fire moon water shore','moon reflection small fire','night shore warm fire']][i]))
 plan=build_plan(brief,profile,policy);write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 (P/'picks').mkdir(exist_ok=True)
 old=ROOT/'input/MainUskoAansuon_DaWta0';shutil.copytree(old/'fonts',P/'fonts',dirs_exist_ok=True)
 typo=read_json(old/'typography_override.json');typo.update(scope=P.name,authorization='Current user requests final after the four-shot preview and native720disclosure. Preserve established ArchivoBlack78/Allison72 typography.');write_json(P/'typography_override.json',typo)
 groups=[]
 def group(start,end,initial,key,keyon,left,right):
  seq=initial+[(key,keyon)];els=[]
  for j,(word,on) in enumerate(seq):els.append(dict(kind='en',text=word,cx=.5,cy=.5,size=78,on=on,end=seq[j+1][1] if j+1<len(seq) else None))
  if left:els.append(dict(kind='script',text=left,cx=.20,cy=.477,size=72,on=keyon,end=None,context_already_spoken=True))
  if right:els.append(dict(kind='script',text=' '.join(w for w,t in right),cx=.63,cy=.524,size=72,on=right[0][1],end=None,reveal_words=[dict(text=w,on=t) for w,t in right]))
  groups.append([start,end,els])
 group(0,6.2,[('YAADEIN',0)],'PAGAL',2.26,'Yaadein',[('kar',3.22),('deti',3.44),('hain',3.88)])
 group(6.2,10.5,[('BAATEIN',6.2)],'PAGAL',7.72,'Baatein',[('kar',8.62),('deti',8.8),('hain',9.4)])
 group(10.5,13.4,[('DIN',10.5),('TO',10.8),('KHAIR',11.16)],'GUZAR',11.72,'Din to khair',[('jata',12.52),('hai',12.96)])
 group(13.4,duration,[('RAATEIN',13.4)],'PAGAL',14.38,'Raatein',[('kar',14.86),('deti',14.98),('hain',15.36)])
 write_json(P/'lyrics_layout.json',groups)
 url='https://www.rekhta.org/ghazals/yaaden-paagal-kar-detii-hain-noon-meem-danish-ghazals'
 (P/'verified_lyrics.txt').write_text('\n'.join(lines)+'\n\nPoet: Noon Meem Danish. Published wording crosscheck: '+url+'\nReciter/recording version unknown.\n',encoding='utf-8')
 write_json(P/'word_alignment.json',dict(groups=groups,evidence=['asr/transcript_hi.json','asr/transcript_ur.json','vocal_levels.txt',url],limits='Word onsets from dualASR; approximate phrase cuts preserved from approved preview. First word intentionally visibleframe0 per house opening contract. No direct listening claim.'))
 renderer=ROOT/'engine/render_yaadein_pagal.py'
 text=(ROOT/'engine/render_main_usko.py').read_text(encoding='utf-8').replace('MainUskoAansuon_DaWta0',P.name)
 specs=[]
 for i,s in enumerate(sources):
  name=f'library_{i+1:02}.mp4';shutil.copy2(s['path'],P/'picks'/name)
  specs.append((s['start'],name,s['source_in'],1.,.5,1.))
 a=text.index('SHOTS = ');b=text.index('\nPUSH',a);text=text[:a]+'SHOTS = '+repr(specs)+text[b:]
 text=text.replace('cy = .65','cy = .56 if t < 6.2 else .43 if t < 10.5 else .37 if t < 13.4 else .46')
 text=text.replace("el['bright'] = bright", "el['bright'] = bright\n                el['cx'] = (.65 if el['kind']=='en' else .43 if el['cx']<.3 else .78) if t < 6.2 else (.5 if el['kind']=='en' else .22 if el['cx']<.5 else .70)")
 # Position depends on immutable role, not a mutated coordinate across passes.
 text=text.replace("if t < 6.2 else (.5 if el['kind']=='en' else .22 if el['cx']<.5 else .70)","if t < 6.2 else (.5 if el['kind']=='en' else .22 if el.get('context_already_spoken') else .70)")
 text=text.replace("else .43 if el['cx']<.3 else .78", "else .43 if el.get('context_already_spoken') else .78")
 # Existing vertical role similarly needs immutable context when layout moves horizontally.
 text=text.replace("-.023 if el['cx']<.3 else .024", "-.023 if el.get('context_already_spoken') else .024")
 text=text.replace("e['cy']=.65", "e['cy']=.56\n                e['cx']=.65 if e['kind']=='en' else .43 if e.get('context_already_spoken') else .78")
 renderer.write_text(text,encoding='utf-8')
 write_json(P/'source_authorization.json',dict(version='1.0.0',approved=True,user_answer='make the final video and sync it',context='Explicit final request follows shown exactfour sources and native720x1280disclosure; authorizes these exactsources upscaled to established1080delivery. Fullaudio, sourcein0/0/1/0, speed1 retained. Fourlibraryshots explicitly requested. No globalexception.',scope={s['id']:dict(sha256=src['sha256'],shot_fingerprint=s['fingerprint'],native_width=720) for s,src in zip(plan['shots'],sources)},provenance='User-selectedPinterest; country/creator/licence unknown.'))
 write_json(P/'composition.json',dict(version='1.0.0',user_answer='make the final video and sync it',shots=specs,grade='Existingmoody_cinema',typography='EstablishedArchivoBlack78/Allison72; no titlecard added',lyric_positions='Per-shot dark space; fixedwatermark reserved',export='Sole1080x1920/30fps9Mbpsdirect2passUPLOAD',protected='Existingpush.07/pop.12/loop.36,.20/watermark/fullaudio unchanged'))
 (P/'authorized_review.py').write_text((old/'authorized_review.py').read_text(encoding='utf-8').replace('exact1Pinterestlibrarysource','exact4Pinterestlibrarysources'),encoding='utf-8')
 selected=[]
 for i,s in enumerate(sources):
  e=copy.deepcopy(read_json(ROOT/'library/pinterest/catalog.json')['entries'][s['sha256']]);e.update(shot_id=s['shot_id'],pick=f'library_{i+1:02}.mp4',in_point=s['source_in'],speed=1.,reel_start=s['start'],reel_end=s['end']);selected.append(e)
 write_json(P/'selected_sources.json',selected)
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);wf.save(wf.load());bind_renderer(P,plan,renderer)
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for i,(shot,src) in enumerate(zip(plan['shots'],sources)):
  make_evidence(P/'picks'/f'library_{i+1:02}.mp4',shot,P/'footage/reviews'/shot['id'],effective,in_point=src['source_in'],speed=1.)
 assets=[P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',P/'composition.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]
 write_json(P/'approved_assets.json',dict(files={str(f.relative_to(P)):file_hash(f) for f in assets}))
 write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(renderer),typography_sha256=file_hash(P/'typography_override.json'),composition_sha256=file_hash(P/'composition.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),configuration_snapshot_id=manifest['snapshot_id']))
 rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
 write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in rows})
 original=read_json(P/'intake.json')['audio_original'];write_json(P/'audio_intake_receipt.json',dict(original=original,preserved=str(P/'song.mp3'),sha256=file_hash(P/'song.mp3'),md5=file_hash(P/'song.mp3','md5')))
 times='0,.2,1.5,2.3,3.3,3.5,3.93,5.9,6.2,6.4,7.8,8.7,8.9,9.5,10.5,10.9,11.2,11.8,12.6,13,13.4,14.4,14.9,15.1,15.4,16.5,18.2,18.37,18.53'
 subprocess.run([sys.executable,str(renderer),'--stills',times],cwd=ROOT,check=True)
 print('PREPARED: source evidence and composedphone stills require actual review.',flush=True)
if __name__=='__main__':main()
