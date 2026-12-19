"""Prepare the authorized four-Pinterest edit using the existing pipeline."""
from pathlib import Path
import sys,copy,shutil,ctypes,csv
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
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
 profile=load_profile();oldP=ROOT/'input/NaKhudSamajh_Da18X'
 titles=['Birds over gold clouds and a hillside','Warm street lamps and evening birds','Crescent through a window and branches','Crescent over rooftop wires and plants']
 entries=read_json(ROOT/'library/pinterest/catalog.json')['entries'].values()
 sources=[next(s for s in entries if s['title']==t) for t in titles]
 starts=[0,2.85,7.78,14.4,19.575828];ins=[2.8,.1,.1,.1]
 lyrics=['Kisi ko nafrat hai mujhse','Koi pyar kar baitha hai; kisi ko yaqeen nahin mujh pe','Koi aitbaar kar baitha hai; kitni ajeeb hai na yeh duniya','Koi milna nahin chahta aur koi intezaar kar baitha hai']
 brief=dict(title='Kitni Ajeeb Hai Na Yeh Duniya',duration=starts[-1],previous_reel='NaKhudSamajh_Da18X',analysis=dict(meaning='Different people feel hate, love, doubt or trust; one avoids meeting while another waits.',lyrical_context='Dual prompt-free Hindi/Urdu ASR with word timestamps; published-text search did not establish a reliable poet/performer. Urdu chahta and baitha resolve Hindi ASR errors.',emotional_progression='Moving birds in gold clouds lead into evening lamps, a reflective home window and a quiet rooftop crescent.',musical_intensity='Full19.575828second supplied spoken-poetry recording retained, with clause pauses.',nostalgia='Ordinary upward sky, street lamps and a window suggest private memories.',romantic_melancholic_atmosphere='Reflective longing, conflicting feelings and waiting.',story='The same evening holds different feelings for different people.'),shots=[])

 for i,s in enumerate(sources):
  brief['shots'].append(dict(id=f'S{i+1:02}',start=starts[i],end=starts[i+1],lyrics=lyrics[i],emotional_intent='Quiet longing and unspoken feeling',scene=s['title'],lighting='Natural sunset or practical warm light per actual scene',palette='Muted warm evening into blue dusk and amber night',perspective='Personal roof, waterside, balcony or canopy view; recording device unknown',movement='Genuine source movement; no added shake',lyric_region=[.08,.12,.92,.40],search_queries=['personal sunset birds','balcony moon','warm canopy lanterns'],source_preference='library'))
 policy=copy.deepcopy(project_configuration());policy['configuration_version']='2026-12-11.kitni-four.1';policy['selection']['source_mix'].update(max_library_shots=4,preferred_library_shots_min=4)
 old=ensure_snapshot(P,profile,settings());write_json(P/'source_mix_override.json',dict(version='1.0.0',project=P.name,user_instruction='Newest Downloads audio, best4shots, same typography, words appearing as lyrics go; Use four Pinterest clips and upscale',scope='Exactly four Pinterest library shots for this reel only. Global source mix unchanged.',previous_snapshot=old,changed_keys={'selection.source_mix.max_library_shots':[3,4],'selection.source_mix.preferred_library_shots_min':[2,4]}))
 manifest=copy.deepcopy(old);manifest['configuration_version']=policy['configuration_version'];manifest['configurations']['project'].update(version=policy['configuration_version'],fingerprint=fingerprint(policy));manifest.pop('snapshot_id');manifest['snapshot_id']=fingerprint(manifest)
 write_json(P/'footage/configuration/project.json',policy);write_json(P/'footage/configuration/manifest.json',manifest);read_snapshot(P)
 plan=build_plan(brief,profile,policy);write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 selected=[];specs=[];(P/'picks').mkdir(exist_ok=True)
 for i,s in enumerate(sources):
  name=f'library_{i+1:02}.mp4';target=P/'picks'/name;shutil.copy2(s['archived_path'],target);assert file_hash(target)==s['sha256']
  selected.append(dict(s,shot_id=f'S{i+1:02}',pick=name,in_point=ins[i],reel_start=starts[i],reel_end=starts[i+1]));specs.append((starts[i],name,ins[i],1.,.5,1.))
 write_json(P/'selected_sources.json',selected);shutil.copytree(oldP/'fonts',P/'fonts',dirs_exist_ok=True)
 typo=read_json(oldP/'typography_override.json');typo.update(scope=P.name,authorization='Preserve latest accepted ArchivoBlack/Allison typography, grade, animation and upload settings for new requested four-shot reel.');write_json(P/'typography_override.json',typo)
 from lyric_plan import build_groups,TEXT_FUNCTION
 renderer=(ROOT/'engine/render_na_khud_four.py').read_text(encoding='utf-8').replace('NaKhudSamajh_Da18X',P.name)
 a=renderer.index('SHOTS = ');b=renderer.index('\nPUSH',a);renderer=renderer[:a]+'SHOTS = '+repr(specs)+renderer[b:]
 a=renderer.index('def text_at(');b=renderer.index('def decode_shot(',a);renderer=renderer[:a]+TEXT_FUNCTION+'\n\n'+renderer[b:]
 marker="        e['alpha']=fit(np.asarray(im).astype(np.float32)/255,.64 if e['kind']=='en' else .34)"
 extra="""
        if e.get('reveal_words'):
            factor=e['alpha'].shape[1]/im.width
            words=e['reveal_words'];spans=[];prefix=''
            for i,item in enumerate(words):
                lo=0 if i==0 else int((6-l+font.getlength(prefix))*factor)
                prefix += item['text']
                hi=e['alpha'].shape[1] if i==len(words)-1 else int((6-l+font.getlength(prefix+' '))*factor)
                spans.append((max(0,lo),min(e['alpha'].shape[1],hi),item['on']))
                prefix += ' '
            e['reveal_spans']=spans
"""
 renderer=renderer.replace(marker,marker+extra)
 renderer=renderer.replace('Na Khud Samajh Sake: four Pinterest shots','Kitni Ajeeb: four Pinterest shots and individually synchronized words')
 (ROOT/'engine/render_kitni_ajeeb_four.py').write_text(renderer,encoding='utf-8')
 groups=build_groups()
 write_json(P/'lyrics_layout.json',groups)
 write_json(P/'source_authorization.json',dict(approved=True,version='1.0.0',user_answer='Use four Pinterest clips and upscale',scope={shot['id']:dict(sha256=s['sha256'],shot_fingerprint=shot['fingerprint'],native_width=720) for shot,s in zip(plan['shots'],selected)},provenance='Pinterest library explicitly requested. Pin URL, creator, country, licence and capture device remain UNVERIFIED. No India claim.'))
 adapter=(oldP/'authorized_review.py').read_text(encoding='utf-8').replace('exact8librarysourcesandfrozen shots','exact4Pinterestlibrarysourcesandfrozen shots');(P/'authorized_review.py').write_text(adapter,encoding='utf-8')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();wf.save(state);bind_renderer(P,plan,ROOT/'engine/render_kitni_ajeeb_four.py')
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for shot,s in zip(plan['shots'],selected):
  make_evidence(P/'picks'/s['pick'],shot,P/'footage/reviews'/shot['id'],effective,in_point=s['in_point']);print('Evidence ready',shot['id'],flush=True)
 write_json(P/'approved_assets.json',dict(files={str(q.relative_to(P)):file_hash(q) for q in [P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]}))
 write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(ROOT/'engine/render_kitni_ajeeb_four.py'),config_sha256=file_hash(P/'typography_override.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),source_mix_override_sha256=file_hash(P/'source_mix_override.json'),configuration_snapshot_id=manifest['snapshot_id']))
 catalog=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
 write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in catalog})
 write_json(P/'opening_hook_review.json',dict(selected=titles[0],source_interval=[2.8,5.65],compared=['candidate_1.jpg','candidate_2.jpg','candidate_3.jpg','candidate_4.jpg','candidate_5.jpg','opening_gold_comparison.jpg'],observations=['Compared actual5context+5firstsecond samples of5new scenes and5source samples ofgoldbirds at2.8-5.6s.','Evening lamps/birds have natural movement but low changed-pixel motion .08-.35percent; retain second for warm atmosphere.','Rain/car view is very dark, orange-moon view has raw mean brightness14.89/contrast12.1; not strongest opening.','Window has visible personal camera motion but dim nearly monochrome light; chosen third for trust/reflection.','Gold birds at2.8s show a moving flock, textured glowing clouds and hillside with open lyric sky: strongest opening. Not used in immediately preceding NaKhudSamajh reel.','Rooftop crescent is calm and personal with clear lyric sky; chosen closer for waiting.'],limits='Sparse actual-frame review, not continuous playback or provenance proof. Actual composed and encoded hook QA remains mandatory.'))

 print('PREPARED',flush=True)
if __name__=='__main__':main()
