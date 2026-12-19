"""Prepare the authorized four-Pinterest edit using the existing pipeline."""
from pathlib import Path
import sys,copy,shutil,ctypes,csv
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash,fingerprint,load_profile
from footage.shared_project import project_configuration,ensure_snapshot,read_snapshot
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.render_handoff import bind_renderer
from footage.visual import make_evidence

def main():
 assert not (P/'footage/progress.json').exists(),'Resume saved state instead of reinitializing'
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 profile=load_profile();oldP=ROOT/'input/NewGhazal_DgxdL'
 titles=['Birds and crimson sunset over water','Birds on a roof beneath hazy hills','Moon beside glass balcony','Canopy lanterns beside green trees']
 entries=read_json(ROOT/'library/pinterest/catalog.json')['entries'].values()
 sources=[next(s for s in entries if s['title']==t) for t in titles]
 starts=[0,3.4,7.8,13.1,16.139274];ins=[.1,.1,.1,.1]
 lyrics=['Na paa sake, na bhula sake','Na bata sake, na jata sake','Tu kya hai mere liye, na khud samajh sake','Na tujhe samjha sake']
 brief=dict(title='Na Khud Samajh Sake',duration=starts[-1],previous_reel='NewGhazal_DgxdL',analysis=dict(meaning='Unable to have, forget or explain someone and unable to understand what they mean.',lyrical_context='Dual prompt-free Hindi/Urdu ASR; performer, poet, composition and recording version remain unverified.',emotional_progression='Moving birds and fading sunset give way to a personal moonlit balcony and warm quiet lanterns.',musical_intensity='Full16.139274second supplied recording retained; recurring short clauses with breaths between phrases.',nostalgia='Everyday roofs, a balcony and canopy lamps suggest ordinary remembered places.',romantic_melancholic_atmosphere='Restrained longing and unsaid feeling.',story='An evening settles while a feeling remains unspoken.'),shots=[])
 for i,s in enumerate(sources):
  brief['shots'].append(dict(id=f'S{i+1:02}',start=starts[i],end=starts[i+1],lyrics=lyrics[i],emotional_intent='Quiet longing and unspoken feeling',scene=s['title'],lighting='Natural sunset or practical warm light per actual scene',palette='Muted warm evening into blue dusk and amber night',perspective='Personal roof, waterside, balcony or canopy view; recording device unknown',movement='Genuine source movement; no added shake',lyric_region=[.08,.12,.92,.40],search_queries=['personal sunset birds','balcony moon','warm canopy lanterns'],source_preference='library'))
 policy=copy.deepcopy(project_configuration());policy['configuration_version']='2026-12-11.pinterest-four.1';policy['selection']['source_mix'].update(max_library_shots=4,preferred_library_shots_min=4)
 old=ensure_snapshot(P,profile,settings());write_json(P/'source_mix_override.json',dict(version='1.0.0',project=P.name,user_instruction='there is a new audio we will use 4 shots this time from pinterest library make the final video',scope='Exactly four Pinterest library shots for this reel only. Global source mix unchanged.',previous_snapshot=old,changed_keys={'selection.source_mix.max_library_shots':[3,4],'selection.source_mix.preferred_library_shots_min':[2,4]}))
 manifest=copy.deepcopy(old);manifest['configuration_version']=policy['configuration_version'];manifest['configurations']['project'].update(version=policy['configuration_version'],fingerprint=fingerprint(policy));manifest.pop('snapshot_id');manifest['snapshot_id']=fingerprint(manifest)
 write_json(P/'footage/configuration/project.json',policy);write_json(P/'footage/configuration/manifest.json',manifest);read_snapshot(P)
 plan=build_plan(brief,profile,policy);write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 selected=[];specs=[];(P/'picks').mkdir(exist_ok=True)
 for i,s in enumerate(sources):
  name=f'library_{i+1:02}.mp4';target=P/'picks'/name;shutil.copy2(s['archived_path'],target);assert file_hash(target)==s['sha256']
  selected.append(dict(s,shot_id=f'S{i+1:02}',pick=name,in_point=ins[i],reel_start=starts[i],reel_end=starts[i+1]));specs.append((starts[i],name,ins[i],1.,.5,1.))
 write_json(P/'selected_sources.json',selected);shutil.copytree(oldP/'fonts',P/'fonts',dirs_exist_ok=True)
 typo=read_json(oldP/'typography_override.json');typo.update(scope=P.name,authorization='Preserve latest accepted ArchivoBlack/Allison typography, grade, animation and upload settings for new requested four-shot reel.');write_json(P/'typography_override.json',typo)
 renderer=(ROOT/'engine/render_new_ghazal_library8.py').read_text(encoding='utf-8').replace('NewGhazal_DgxdL',P.name)
 a=renderer.index('SHOTS = ');b=renderer.index('\nPUSH',a);renderer=renderer[:a]+'SHOTS = '+repr(specs)+renderer[b:]
 renderer=renderer.replace('cy = .38 if t < 3 else .27 if t < 9 else .23 if t < 14 else .25 if t < 19 else .30 if t < 23.26 else .30 if t < 28 else .32 if t < 31.08 else .43','cy = .23 if t < 3.4 else .26 if t < 7.8 else .16 if t < 13.1 else .58')
 renderer=renderer.replace("el['bright'] = t < 9","el['bright'] = t < 7.8")
 renderer=renderer.replace('"""Kya Yeh Mumkin Hai: user-requested muted-wine Roman and smaller thinner Urdu revision, direct two-pass upload only.','"""Na Khud Samajh Sake: four Pinterest shots, existing ArchivoBlack/Allison style.').replace('Composition copied from render_jab_chali_sard_hawa; new song/shot/lyric inputs.','Composition adapted from the latest accepted renderer; new audio, shots and timed lyrics.')
 (ROOT/'engine/render_na_khud_four.py').write_text(renderer,encoding='utf-8')
 groups=[]
 for start,end,main,left,right in [(0,1.34,'PAA','Na','sake'),(1.34,3.4,'BHULA','Na','sake'),(3.4,5.3,'BATA','Na','sake'),(5.3,7.8,'JATA','Na','sake'),(7.8,10.08,'KYA','Tu','hai mere liye'),(10.08,13.1,'SAMAJH','Na khud','sake'),(13.1,16.139274,'SAMJHA','Na tujhe','sake')]:
  els=[dict(kind='en',text=main,cx=.5,cy=.23,size=78,on=start,end=None)]
  els += [dict(kind='script',text=left,cx=.29,cy=.207,size=72,on=start,end=None),dict(kind='script',text=right,cx=.74,cy=.254,size=72,on=start,end=None)]
  groups.append([start,end,els])
 write_json(P/'lyrics_layout.json',groups)
 write_json(P/'source_authorization.json',dict(approved=True,version='1.0.0',user_answer='Use four Pinterest clips and upscale',scope={shot['id']:dict(sha256=s['sha256'],shot_fingerprint=shot['fingerprint'],native_width=720) for shot,s in zip(plan['shots'],selected)},provenance='Pinterest library explicitly requested. Pin URL, creator, country, licence and capture device remain UNVERIFIED. No India claim.'))
 adapter=(oldP/'authorized_review.py').read_text(encoding='utf-8').replace('exact8librarysourcesandfrozen shots','exact4Pinterestlibrarysourcesandfrozen shots');(P/'authorized_review.py').write_text(adapter,encoding='utf-8')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();wf.save(state);bind_renderer(P,plan,ROOT/'engine/render_na_khud_four.py')
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for shot,s in zip(plan['shots'],selected):
  make_evidence(P/'picks'/s['pick'],shot,P/'footage/reviews'/shot['id'],effective,in_point=s['in_point']);print('Evidence ready',shot['id'],flush=True)
 write_json(P/'approved_assets.json',dict(files={str(q.relative_to(P)):file_hash(q) for q in [P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]}))
 write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(ROOT/'engine/render_na_khud_four.py'),config_sha256=file_hash(P/'typography_override.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),source_mix_override_sha256=file_hash(P/'source_mix_override.json'),configuration_snapshot_id=manifest['snapshot_id']))
 catalog=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
 write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in catalog})
 write_json(P/'opening_hook_review.json',dict(selected=titles[0],source_interval=[.1,3.5],compared=['candidate_1.jpg','candidate_2.jpg','candidate_3.jpg','candidate_4.jpg','candidate_5.jpg'],observations=['Crimson sky/water has broad clear lyric area and flock visibly crossing frame immediately; richest moving opening.','Roof pigeons have charming ordinary context but smaller movement and a flatter gold sky; selected second.','Lanterns and balcony are composed personal night views but less immediate movement, better as later scenes.','Ferris wheel is mostly black with changing light and less intimate atmosphere; not selected.'],limits='Actual5context and5first-second samples per candidate; exact intervals and encoded hook still require QA.'))
 print('PREPARED',flush=True)
if __name__=='__main__':main()
