"""Persist this user-authorized eight-library-shot project, then extract evidence."""
from pathlib import Path
import sys,copy,shutil,ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash,fingerprint,load_profile
from footage.shared_project import project_configuration,ensure_snapshot,read_snapshot
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.render_handoff import bind_renderer
from footage.visual import make_evidence

def main():
 if (P/'footage/progress.json').exists():
  raise RuntimeError('Project already initialized. Resume its saved state; do not rerun intake.')
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 profile=load_profile();sources=read_json(P/'provisional_sources.json')
 catalog=read_json(ROOT/'library/pinterest/catalog.json')
 entries=list(catalog['entries'].values())
 rejected=sources[1];sources[1]=next(x for x in entries if x['title']=='Birds and palms in an overcast sky')
 write_json(P/'selection_decisions.json',dict(rejected=[dict(title=rejected['title'],reason='Small added white text at lower left in inspected native frame')],opening='Compared actual first-second source motion and context. Gold-cloud birds at1.2s has11.62percent motion, ample contrast and natural everyday viewpoint; strongest immediately moving choice.'))
 starts=[0,3,9,14,19,23.26,28,31.08,36.805034];ins=[1.2,.2,.2,.2,.2,.2,.2,5.5]
 lyrics=['Jab chali sard hawa','Maine tujhe yaad kiya','Iska rona nahin','Kyun tumne kiya dil barbaad','Iska gham hai ke bahut der mein','Barbaad kiya','Instrumental; previous phrase held','Humko kiske gham ne maara']
 brief=dict(title='Jab Chali Sard Hawa — Humko Kiske Gham Ne Maara',duration=starts[-1],previous_reel='MulaqaatHoNaHo_DfMNd',analysis=dict(meaning='Cold wind recalls someone; the hurt is how late a heart was broken, leading into a question about grief.',lyrical_context='Dual offline Hindi/Urdu ASR timing, corrected against Josh Malihabadi prelude and Masroor Anwar ghazal lyrics. Downloaded performer/version unverified.',emotional_progression='Moving birds and gold sky lead through wind and rain into quiet warm lights and night memories.',musical_intensity='Complete36.805034second recording retained; sparse poetic delivery and instrumental pause25.5–31.08s, followed by ghazal opening.',nostalgia='Ordinary roofs, palms, lamps and courtyard suggest a remembered evening.',romantic_melancholic_atmosphere='Calm heartbreak and remembered companionship.',story='Weather triggers a memory that settles into quiet night grief.'),shots=[])
 for i,s in enumerate(sources):
  brief['shots'].append(dict(id=f'S{i+1:02}',start=starts[i],end=starts[i+1],lyrics=lyrics[i],emotional_intent='Remembered companionship and quiet grief',scene=s['title'],lighting='Natural sky or practical warm lights according to inspected source',palette='Natural muted sky, amber practical lights and dark silhouettes',perspective='Personal ground, roof or courtyard viewpoint; capture device unknown',movement='Genuine gentle source movement; no synthesized shake',lyric_region=[.08,.12,.92,.60],search_queries=['clouds above palm trees','warm street lamps night','moon above rooftops'],source_preference='library'))
 policy=copy.deepcopy(project_configuration());policy['configuration_version']='2026-12-11.ghazal-library8.1';policy['selection']['source_mix'].update(max_library_shots=8,preferred_library_shots_min=6)
 old=ensure_snapshot(P,profile,settings());write_json(P/'source_mix_override.json',dict(version='1.0.0',project=P.name,user_instruction='we have to use 6-8 shots from the library which suitable for this video and make a final video',scope='Only this new reel; eight library shots. Global maximum3 unchanged.',previous_snapshot=old,changed_keys={'selection.source_mix.max_library_shots':[3,8],'selection.source_mix.preferred_library_shots_min':[2,6]},quality='All existing quality, provider, typography, grade and export gates retained.'))
 manifest=copy.deepcopy(old);manifest['configuration_version']=policy['configuration_version'];manifest['configurations']['project'].update(version=policy['configuration_version'],fingerprint=fingerprint(policy));manifest.pop('snapshot_id');manifest['snapshot_id']=fingerprint(manifest)
 write_json(P/'footage/configuration/project.json',policy);write_json(P/'footage/configuration/manifest.json',manifest);read_snapshot(P)
 plan=build_plan(brief,profile,policy);write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 selected=[];specs=[]
 for i,s in enumerate(sources):
  name=f'library_{i+1:02}.mp4';target=P/'picks'/name;shutil.copy2(s['archived_path'],target);assert file_hash(target)==s['sha256']
  selected.append(dict(s,shot_id=f'S{i+1:02}',pick=name,in_point=ins[i],reel_start=starts[i],reel_end=starts[i+1]));specs.append((starts[i],name,ins[i],1.,.5,1.))
 write_json(P/'selected_sources.json',selected)
 oldP=ROOT/'input/MulaqaatHoNaHo_DfMNd';shutil.copytree(oldP/'fonts',P/'fonts',dirs_exist_ok=True)
 typo=read_json(oldP/'typography_override.json');typo.update(scope=P.name,version='1.0.0',background_response='Existing dark caps on bright sky, warm grey on dark scenes; fine white Allison and protected animation unchanged.');write_json(P/'typography_override.json',typo)
 renderer=(ROOT/'engine/render_mulaqaat_four_shots.py').read_text(encoding='utf-8').replace('MulaqaatHoNaHo_DfMNd',P.name)
 a=renderer.index('SHOTS = ');b=renderer.index('\nPUSH',a);renderer=renderer[:a]+'SHOTS = '+repr(specs)+renderer[b:]
 renderer=renderer.replace("e['rgb'],e['a']=tuple(TYPO['night_bold_fill']),TYPO['night_bold_opacity']","bright = float(reg.mean()) > .30\n        e['rgb'],e['a']=tuple(TYPO['bold_fill'] if bright else TYPO['night_bold_fill']),TYPO['bold_opacity'] if bright else TYPO['night_bold_opacity']")
 renderer=renderer.replace("cy = .49 if t < 5 else .22 if t < 8 else .13 if t < 13.56 else .19","cy = .38 if t < 3 else .27 if t < 9 else .23 if t < 14 else .25 if t < 19 else .30 if t < 23.26 else .30 if t < 28 else .32 if t < 31.08 else .27")
 renderer=renderer.replace('    if os.path.exists(os.path.join(P,', '    if os.path.exists(os.path.join(P,',1)
 (ROOT/'engine/render_new_ghazal_library8.py').write_text(renderer,encoding='utf-8')
 def el(kind,text,cx,on,end=None):return dict(kind=kind,text=text,cx=cx,cy=.38+(0 if kind=='en' else -.023 if cx<.5 else .024),size=78 if kind=='en' else 72,on=on,end=end)
 groups=[]
 for start,end,main,left,right in [(0,3,'HAWA','Jab chali sard',''),(3,9,'YAAD','Maine tujhe','kiya'),(9,12.96,'RONA','Iska','nahin'),(12.96,15.88,'KYUN','tumne','kiya'),(15.88,18.86,'BARBAAD','dil',''),(18.86,21.14,'GHAM','Iska','hai ke'),(21.14,23.26,'DER','bahut','mein'),(23.26,31.08,'BARBAAD','','kiya'),(31.08,36.805034,'GHAM','Humko kiske','ne maara')]:
  group=[el('en',main,.5,start)];group += [el('script',left,.30,start)] if left else [];group += [el('script',right,.73,start)] if right else [];groups.append([start,end,group])
 write_json(P/'lyrics_layout.json',groups)
 auth=dict(approved=True,version='1.0.0',user_answer='Use6–8suitable libraryshots and makefinal; inherited localPinterest upscale workflow.',scope={shot['id']:dict(sha256=s['sha256'],shot_fingerprint=shot['fingerprint'],native_width=720) for shot,s in zip(plan['shots'],selected)})
 write_json(P/'source_authorization.json',auth)
 adapter=(oldP/'authorized_review.py').read_text(encoding='utf-8').replace('Native720resolution; onlyS04explicitcurrentuserrequestedpreviousreelreuse; exactsourceSHAandfrozen shot','Native720resolution; exact8librarysourcesandfrozen shots; no other quality gate changed')
 (P/'authorized_review.py').write_text(adapter,encoding='utf-8')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();wf.save(state);bind_renderer(P,plan,ROOT/'engine/render_new_ghazal_library8.py')
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for shot,s in zip(plan['shots'],selected):
  folder=P/'footage/reviews'/shot['id'];make_evidence(P/'picks'/s['pick'],shot,folder,effective,in_point=s['in_point']);print('Evidence ready',shot['id'],flush=True)
 write_json(P/'approved_assets.json',dict(files={str(q.relative_to(P)):file_hash(q) for q in [P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]}))
 write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(ROOT/'engine/render_new_ghazal_library8.py'),config_sha256=file_hash(P/'typography_override.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),source_mix_override_sha256=file_hash(P/'source_mix_override.json'),configuration_snapshot_id=manifest['snapshot_id']))
 print('PREPARED',flush=True)
if __name__=='__main__':main()
