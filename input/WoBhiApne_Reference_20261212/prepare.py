"""Freeze the approved two-source reference edit and exact square composition."""
from pathlib import Path
import sys,shutil,csv,copy
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,fingerprint,load_profile
from footage.shared_project import ensure_snapshot
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.visual import probe
import layout_adapter

def main():
 assert not (P/'footage/progress.json').exists(),'Resume existing frozen state instead of reinitializing'
 proposal=read_json(P/'proposed_sources.json');T=float(read_json(P/'audio_intake_receipt.json')['probe']['format']['duration'])
 approval='it is good and make the final video and sync to the drive'
 sources=[];(P/'picks').mkdir(exist_ok=True);(P/'fonts').mkdir(exist_ok=True);(P/'assets').mkdir(exist_ok=True)
 shutil.copy2(P/'song.m4a',P/'song.mp3');assert file_hash(P/'song.mp3')==file_hash(P/'song.m4a')
 shutil.copy2('C:/Windows/Fonts/times.ttf',P/'fonts/times.ttf')
 # System emoji rendering is headless; no user browser window or desktop control.
 import html_text
 icons=html_text.render([dict(text='❤️‍🩹',font='C:/Windows/Fonts/seguiemj.ttf',size=45,color=(255,255,255)),dict(text='🗣️',font='C:/Windows/Fonts/seguiemj.ttf',size=42,color=(255,255,255))],str(P/'emoji_shaping'))
 for im,name in zip(icons,['heart.png','speaker.png']):im.save(P/'assets'/name)
 starts=[0,8.4,T];ins=[1.,.2];box=[0.,.240625,1.,.803125]
 for i,s in enumerate(proposal['shots']):
  assert file_hash(s['path'])==s['sha256'];pick=f'library_{i+1:02}.mp4';shutil.copy2(s['path'],P/'picks'/pick);info=probe(s['path'])
  sources.append(dict(s,shot_id=f'S{i+1:02}',pick=pick,md5=file_hash(s['path'],'md5'),in_point=ins[i],speed=1.,crop=box,native_width=info['width'],reel_start=starts[i],reel_end=starts[i+1],source_info=info,download_origins=[]))
 write_json(P/'selected_sources.json',sources)
 groups=[dict(start=3.3,end=8.4,text='Wo bhi apne na hue',words=[dict(text=w,on=t) for w,t in [('Wo',3.4),('bhi',3.95),('apne',4.35),('na',4.9),('hue',5.1)]]),dict(start=8.4,end=10.8,text='Dil bhi gaya',words=[dict(text=w,on=t) for w,t in [('Dil',8.55),('bhi',8.95),('gaya',9.4)]]),dict(start=10.8,end=T,text='Haathon se',words=[dict(text=w,on=t) for w,t in [('Haathon',10.95),('se',11.15)]])]
 composition=dict(version='1.0.0',project=P.name,user_approval=approval,reference_sha256=file_hash(ROOT/'references/qawwali_square_20261212/reference.mp4'),canvas=[1080,1920],panel=dict(left=0,top=420,width=1080,height=1080),intro_end=3.3,fire_rain_cut=8.4,full_audio_duration=T,sources=[dict(sha256=s['sha256'],native=s['source_info'],in_point=s['in_point'],crop=box) for s in sources],groups=groups,typography=dict(font='fonts/times.ttf',font_sha256=file_hash(P/'fonts/times.ttf'),body_size=40,title_size=36,body_center=[540,969],heart_center=[540,922.5],reveal='Fixed full-phrase box; words fade in over.12s after observed reference visual onsets. No future words early; no recentering.',ending='Hold Haathon se through full audio, matching reference; no inherited lyric-return loop.'),intro=dict(title='One last qawwali before bed',first_frame='Full title visible from framezero; avoid reference initialblankframe while retaining approvedblackintro.',flashes=[[.32,.92],[2.43,2.98]],style='Restrained procedural warm film-burn passes, within central square only; no reference pixels used.'),protected=dict(grade='moody_cinema unchanged, applied to footage panel only',watermark='Existingfixed@scenebysahil unchanged',push=.07,export='Sole1080x1920/30fps/direct9Mbps2passUPLOAD',audio='FullAAC/M4A bytes retained in song.m4a; byte-identical song.mp3 alias satisfies existingpipeline filename contract, no re-encoding.'))
 write_json(P/'composition.json',composition)
 profile=load_profile();snapshot=ensure_snapshot(P,profile,settings())
 brief=dict(title='Wo Bhi Apne Na Hue',duration=T,previous_reel='TujheSochen_DgIvB',analysis=dict(meaning='They never became mine, and the heart also slipped away.',lyrical_context='Visible reference Roman text and dualHindi/Urdu ASR agree on3phrases. Current user selects the reference audio; singer/version unverified. No direct-listening claim.',emotional_progression='A bedtime title leads to living fire and then a quiet rain-window perspective.',musical_intensity='Full14.277415s supplied reference AAC retained with intro and ending; visible word changes calibrated against actual reference frames.',nostalgia='Fire embers and a personal rainy-car window suggest private late-night remembrance.',romantic_melancholic_atmosphere='Restrained qawwali-labeled longing and loss.',story='One last song before bed, moving from warmth to rain.'),shots=[])
 for i,s in enumerate(sources):
  brief['shots'].append(dict(id=s['shot_id'],start=s['reel_start'],end=s['reel_end'],lyrics='Black title card, then Wo bhi apne na hue' if i==0 else 'Dil bhi gaya / Haathon se',emotional_intent='Quiet longing and loss',scene=s['title'],lighting='Warm practical fire at night' if i==0 else 'Overcast natural light through rain on a car window',palette='Warm orange fire and deep shadow' if i==0 else 'Muted green grey rain and dark car interior',perspective='Approved personal close view of fire' if i==0 else 'Personal view from inside a car',movement='Natural changing flames and drifting sparks' if i==0 else 'Natural droplets and passing roadside detail',lyric_region=[.12,.42,.88,.62],search_queries=['small fire logs night','fire embers warm night','firepit dark coals'] if i==0 else ['rain car window trees','raindrops passenger window','car window rainy road'],source_preference='library'))
 plan=build_plan(brief,profile);write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 write_json(P/'source_authorization.json',dict(version='1.0.0',approved=True,user_answer=approval,context='User approved displayed general-library fire1080portrait and Pinterest rain720portrait layout after dimensions/platforms disclosed. Current request authorizes exact2sources and squarepanel scaling.',scope={shot['id']:dict(sha256=s['sha256'],shot_fingerprint=shot['fingerprint'],native_width=s['native_width'],crop=box) for shot,s in zip(plan['shots'],sources)},country='Unverified; user explicitly selected these proposed sources. No India claim.'))
 write_json(P/'layout_authorization.json',dict(version='1.0.0',approved=True,user_answer=approval,composition_sha256=file_hash(P/'composition.json'),reference_sha256=composition['reference_sha256'],renderer_sha256=file_hash(ROOT/'engine/render_wo_bhi_apne.py'),scope='This2shot square-panel/serif/emoji/film-burn/title-card reference edit only. Title visibleframezero. Standardwholeframe hook report retained; deliberateblackintro assessed by strict reference-layout/titlelegibility tests plus unchangednumericthresholds on first actualfootagepanel. No global thresholds or priorreels changed.'))
 layout_adapter.install();wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();wf.save(state)
 from footage.render_handoff import bind_renderer
 contract=bind_renderer(P,plan,ROOT/'engine/render_wo_bhi_apne.py');contract['layout_adapter']=dict(path=str(P/'layout_adapter.py'),sha256=file_hash(P/'layout_adapter.py'),authorization_sha256=file_hash(P/'layout_authorization.json'));write_json(P/'footage/render.json',contract)
 for shot,s in zip(plan['shots'],sources):
  effective=copy.deepcopy(profile);effective['minimum_crop_width']=s['native_width']
  layout_adapter.make_evidence(P/'picks'/s['pick'],shot,P/'footage/reviews'/shot['id'],effective,s['in_point'],s['crop']);print('Actualsquare evidence ready',shot['id'],flush=True)
 receipt=read_json(P/'audio_intake_receipt.json');receipt.update(canonical_pipeline_alias=str(P/'song.mp3'),alias_sha256=file_hash(P/'song.mp3'),container_note='song.mp3 is a byte-identical compatibility alias of the preserved AAC/M4A; actual format is not claimed MP3.');write_json(P/'audio_intake_receipt.json',receipt)
 assets=[P/'song.mp3',P/'song.m4a',P/'composition.json',*sorted((P/'fonts').glob('*.ttf')),*sorted((P/'assets').glob('*.png')),*sorted((P/'picks').glob('*.mp4'))]
 write_json(P/'approved_assets.json',dict(files={str(f.relative_to(P)):file_hash(f) for f in assets}))
 write_json(P/'validation_baseline.json',dict(version='1.0.0',snapshot_id=snapshot['snapshot_id'],files={str(f.relative_to(ROOT)):file_hash(f) for f in [P/'composition.json',P/'layout_adapter.py',P/'layout_authorization.json',P/'source_authorization.json',ROOT/'engine/render_wo_bhi_apne.py',ROOT/'references/qawwali_square_20261212/reference.mp4']}))
 catalog=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
 write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in catalog})
 write_json(P/'credits.json',dict(recording_performer='UNVERIFIED',recording_version='UNVERIFIED',composition='Visible phrase Wo bhi apne na hue; original credits not yet verified',fire_catalog_source=proposal['shots'][0]['path'],pinterest_rain='Pin URL/creator/country/licence unverified',reference='User-supplied style/audio reference, not production footage'))
 print('Prepared approved2source square-reference edit; sharedsettings untouched.',flush=True)
if __name__=='__main__':main()
