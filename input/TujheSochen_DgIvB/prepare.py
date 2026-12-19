"""Build only the user-approved V3 three-shot composition; shared settings unchanged."""
from pathlib import Path
import sys,copy,shutil,ctypes,csv
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.shared_project import ensure_snapshot
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.render_handoff import bind_renderer
from footage.visual import make_evidence

def main():
 assert not (P/'footage/progress.json').exists(),'Resume persisted project instead of reinitializing'
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 old=ROOT/'input/KitniAjeeb_DaKy0';review=ROOT/'reports/shayari_audio_advice_20261212'
 preview=read_json(review/'pinterest_v3/shot_preview.json');profile=load_profile()
 shutil.copy2(preview['audio']['path'],P/'song.mp3');assert file_hash(P/'song.mp3')==preview['audio']['sha256']
 shutil.copytree(review/'asr',P/'asr',dirs_exist_ok=True);shutil.copytree(old/'fonts',P/'fonts',dirs_exist_ok=True)
 sources=preview['shots'];starts=[0,8.8,13.65,20.876145];gammas=[.7,.9,.78]
 lyrics=['Tujhe sochen toh phir sote kahan hain / Hum itne be-adab hote kahan hain','Bayaan karte bhi hain toh dil ki haalat','Yeh aansu aankh ke hote kahan hain']
 brief=dict(title='Tujhe Sochen',duration=starts[-1],previous_reel='KitniAjeeb_DaKy0',analysis=dict(meaning='Thinking of the beloved keeps the speaker awake; tears describe the heart rather than the eyes.',lyrical_context='Prompt-free Hindi and Urdu ASR, phrase cross-check https://blog.jkmsmkj.fyi/2024/07/. Poetic wording supports sochen, itne be-adab and aansu aankh ke; poet/reciter/version not established. No direct-listening claim.',emotional_progression='Open blue-hour lakeside fire, movement of birds in night, a solitary orange moon above a garden wall.',musical_intensity='Full20.876145second spoken-poetry recording including pauses/tail retained unchanged.',nostalgia='Personal unpolished night views and practical warmth accompany restrained longing.',romantic_melancholic_atmosphere='Intimate sleeplessness and unspoken emotion.',story='An evening stays awake with a remembered person.'),shots=[])
 for i,s in enumerate(sources):
  brief['shots'].append(dict(id=f'S{i+1:02}',start=starts[i],end=starts[i+1],lyrics=lyrics[i],emotional_intent='Quiet sleepless longing',scene=s['title'],lighting='Natural blue hour and practical warm light in night',palette='Cool dusk followed by black sky and warm orange light',perspective='Human-height waterside, balcony and garden-wall viewpoints; country and device unverified',movement='Actual moving flames, birds and gentle camera drift; no synthetic movement',lyric_region=[.08,.14,.92,.43],search_queries=['lakeside fire dusk','birds night balcony','moon garden wall'],source_preference='library'))
 snapshot=ensure_snapshot(P,profile,settings());plan=build_plan(brief,profile)
 write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 (P/'picks').mkdir(exist_ok=True);selected=[];specs=[]
 entries=read_json(ROOT/'library/pinterest/catalog.json')['entries']
 for i,(s,shot) in enumerate(zip(sources,plan['shots'])):
  entry=entries[s['sha256']];name=f'library_{i+1:02}.mp4';target=P/'picks'/name;shutil.copy2(s['path'],target)
  assert file_hash(target)==s['sha256'] and file_hash(target,'md5')==s['md5']
  selected.append(dict(entry,shot_id=shot['id'],pick=name,in_point=s['source_in'],reel_start=s['reel_start'],reel_end=s['reel_end'],approval='User approved V3 Pinterest sequence and requested enhancement/final'))
  specs.append((s['reel_start'],name,s['source_in'],1.,.5,gammas[i]))
 write_json(P/'selected_sources.json',selected)
 typo=read_json(old/'typography_override.json');typo.update(scope=P.name,authorization='Existing ArchivoBlack/Allison retained for the approved quiet shayari concept; current user approves V3 and requests enhancement/final.')
 write_json(P/'typography_override.json',typo)
 groups=[]
 def group(start,end,keyword,keyon,initials,left,right):
  els=[]
  seq=initials+[(keyword,keyon)]
  for j,(word,on) in enumerate(seq):els.append(dict(kind='en',text=word,cx=.5,cy=.30,size=78,on=on,end=seq[j+1][1] if j+1<len(seq) else None))
  if left:els.append(dict(kind='script',text=left,cx=.29,cy=.277,size=72,on=keyon,end=None,context_already_spoken=True))
  if right:els.append(dict(kind='script',text=' '.join(w for w,t in right),cx=.75,cy=.324,size=72,on=right[0][1],end=None,reveal_words=[dict(text=w,on=t) for w,t in right]))
  groups.append([start,end,els])
 group(0,1.52,'SOCHEN',.68,[('TUJHE',0)],'Tujhe',[('toh',1.32)])
 group(1.52,4.8,'SOTE',2.42,[('PHIR',1.52)],'Phir',[('kahan',3.14),('hain',3.48)])
 group(4.8,8.8,'BE-ADAB',5.72,[('HUM',4.8),('ITNE',5.2)],'Hum itne',[('hote',6.96),('kahan',7.72),('hain',8.08)])
 group(8.8,11.84,'BAYAAN',8.8,[],'',[('karte',9.32),('bhi',9.8),('hain',9.96)])
 group(11.84,13.65,'DIL',12.16,[('TOH',11.84)],'Toh',[('ki',12.5),('haalat',12.62)])
 group(13.65,15.98,'AANSU',14.06,[('YEH',13.65)],'Yeh',[('aankh',15.16),('ke',15.78)])
 group(15.98,20.876145,'KAHAN',16.48,[('HOTE',15.98)],'Hote',[('hain',16.96)])
 write_json(P/'lyrics_layout.json',groups)
 write_json(P/'word_alignment.json',dict(evidence=['asr/transcript_hi.json','asr/transcript_ur.json','vocal_levels.txt'],limits='Draft ASR word onsets refined with vocal-band levels; no direct-listening claim. Published poem resolves lexical ASR errors. No added words after final spoken hain; closing held through original tail.',groups=groups))
 (P/'verified_lyrics.txt').write_text('Tujhe sochen toh phir sote kahan hain\nHum itne be-adab hote kahan hain\nBayaan karte bhi hain toh dil ki haalat\nYeh aansu aankh ke hote kahan hain\n\nWording cross-checked with dual ASR and https://blog.jkmsmkj.fyi/2024/07/. Poet and recording reciter unverified.\n',encoding='utf-8')
 renderer=(ROOT/'engine/render_kitni_ajeeb_four.py').read_text(encoding='utf-8').replace('KitniAjeeb_DaKy0',P.name)
 a=renderer.index('SHOTS = ');b=renderer.index('\nPUSH',a);renderer=renderer[:a]+'SHOTS = '+repr(specs)+renderer[b:]
 renderer=renderer.replace('SAT = {}','SAT = {0: 1.15}')
 renderer=renderer.replace('cy = .34 if t < 2.85 else .23 if t < 7.78 else .16 if t < 14.4 else .24','cy = .30 if t < 8.8 else .31 if t < 13.65 else .22')
 renderer=renderer.replace('bright = t < 7.78','bright = t < 8.8').replace("e['cy']=.24","e['cy']=.22")
 renderer=renderer.replace('scale={W}:{H}:flags=lanczos"','hqdn3d=0.8:0.8:0:0,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.20:5:5:0.0"')
 renderer=renderer.replace('Kitni Ajeeb: four Pinterest shots and individually synchronized words','Tujhe Sochen: three approved Pinterest shots and spoken shayari')
 (ROOT/'engine/render_tujhe_sochen.py').write_text(renderer,encoding='utf-8')
 approval='ok good enhance them and make the final video'
 write_json(P/'source_authorization.json',dict(approved=True,version='1.0.0',user_answer=approval,context='User selected Pinterest-only V3; native720x1280 disclosed immediately before approval. Current final/enhancement request authorizes these exact selected bytes scaled to established1080x1920 export. No blanket resolution exception.',preview_sha256=file_hash(review/'pinterest_v3/shot_preview.json'),scope={shot['id']:dict(sha256=s['sha256'],shot_fingerprint=shot['fingerprint'],native_width=720) for shot,s in zip(plan['shots'],selected)},provenance='Explicit Pinterest-only choice. Pin/creator/country/licence/device remain unknown; no India claim.'))
 adapter=(old/'authorized_review.py').read_text(encoding='utf-8').replace('exact4Pinterestlibrarysources','exact3Pinterestlibrarysources');(P/'authorized_review.py').write_text(adapter,encoding='utf-8')
 write_json(P/'enhancement.json',dict(version='1.0.0',authorization=approval,source_preserved=True,source_in_speed_order='Exact approvedV3 unchanged',spatial_denoise='hqdn3d0.8:0.8:0:0; no temporal smoothing',upscale='Lanczos720to1080',detail='unsharp5:5:0.20:5:5:0.0 mild',per_shot_gamma=gammas,per_shot_saturation={'S01':1.15},protected='Existing moody_cinema unchanged; ArchivoBlack/Allison/fonts/sizes/push.07/pop/loop/watermark/full audio/direct9Mbps2pass export retained.'))
 write_json(P/'synchronization_override.json',dict(version='1.0.0',authorization='User approved proposed quiet voice-led shayari approach; phrase pacing and existing spoken-word reveal implementation retained.',timing='Speech-synchronized initial caps, keyword and already-spoken script; context holds over pauses. No future words exposed early. Exact approved shotcuts8.8/13.65 retained.'))
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();wf.save(state);bind_renderer(P,plan,ROOT/'engine/render_tujhe_sochen.py')
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 for shot,s in zip(plan['shots'],selected):
  make_evidence(P/'picks'/s['pick'],shot,P/'footage/reviews'/shot['id'],effective,in_point=s['in_point']);print('Evidence ready',shot['id'],flush=True)
 paths=[P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',P/'enhancement.json',*sorted((P/'picks').glob('*.mp4')),*sorted((P/'fonts').glob('*.ttf'))]
 write_json(P/'approved_assets.json',dict(files={str(q.relative_to(P)):file_hash(q) for q in paths}))
 write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(ROOT/'engine/render_tujhe_sochen.py'),config_sha256=file_hash(P/'typography_override.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),synchronization_override_sha256=file_hash(P/'synchronization_override.json'),enhancement_sha256=file_hash(P/'enhancement.json'),configuration_snapshot_id=snapshot['snapshot_id']))
 catalog=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
 write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in catalog})
 write_json(P/'opening_hook_review.json',dict(preview_approval=approval,selected=preview['opening_review'],unchanged_interval=[.3,9.1],evidence=str(review/'pinterest_v2/opening_motion_comparison.jpg'),notes='User kept exactbonfire opener across replacements; retain exactinterval. Actual composed/encoded hook remains mandatory; no threshold waiver.'))
 write_json(P/'credits.json',dict(poet='UNVERIFIED',reciter='UNVERIFIED',recording_version='UNVERIFIED',wording_crosscheck='https://blog.jkmsmkj.fyi/2024/07/',footage='User-selected Pinterest library; original pin/creator/country/licence unverified'))
 print('PREPARED',flush=True)
if __name__=='__main__':main()
