"""Prepare the exact user-selected single rain shot, retaining the accepted shayari renderer."""
from pathlib import Path
import sys,shutil,copy,subprocess,ctypes,csv
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.shared_project import ensure_snapshot
from footage.providers.base import settings
from footage.planning import build_plan
from footage.workflow import FootageWorkflow
from footage.visual import make_evidence
from footage.render_handoff import bind_renderer,heavy_render_running

def main():
 ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
 assert not heavy_render_running()
 assert not (P/'footage/progress.json').exists(),'Resume existing project'
 selected=read_json(P/'shot_selection.json');source=Path(selected['source'])
 assert file_hash(source)==selected['sha256']
 duration=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(P/'song.mp3')],capture_output=True,text=True,check=True).stdout)
 speed=.885
 profile=load_profile();snapshot=ensure_snapshot(P,profile,settings())
 words='Main usko aansuon se likh raha hoon / Ke mere baad koi padh na paaye'
 brief=dict(title='Main Usko Aansuon Se',duration=duration,previous_reel='WoBhiApne_Reference_20261212',analysis=dict(meaning='The speaker writes a person in tears so nobody can read them after him.',lyrical_context='Dual Hindi/Urdu ASR cross-checked against Rekhta Waseem Barelvi couplet, Mera Kiya p165. Recording reciter/version unknown; no direct-listening claim.',emotional_progression='One uninterrupted rain view supports a private confession and its lingering ending.',musical_intensity='Short spoken-poetry recording with pauses; all original audio retained.',nostalgia='Everyday tree, overhead wires and warm practical light in night rain.',romantic_melancholic_atmosphere='Restrained grief and remembrance.',story='A memory dissolves quietly into rain.'),shots=[dict(id='S01',start=0.,end=duration,lyrics=words,emotional_intent='Intimate tearful remembrance',scene='Rain falling beside a warmly lit tree at night',lighting='Single warm practical light against blue night sky',palette='Deep blue sky and warm green leaves',perspective='Ordinary human-height upward street or balcony view, wires below; country/device unknown',movement='Rain visibly changes fromframe0; gentle leaf movement and minor handheld drift',lyric_region=[.07,.48,.82,.61],search_queries=['rain warm tree night','rain street lamp wires','night rain balcony'],source_preference='library')])
 plan=build_plan(brief,profile);write_json(P/'visual_brief.json',brief);write_json(P/'shot_plan.json',plan)
 (P/'picks').mkdir(exist_ok=True);shutil.copy2(source,P/'picks/library_01.mp4')
 old=ROOT/'input/TujheSochen_DgIvB';shutil.copytree(old/'fonts',P/'fonts',dirs_exist_ok=True)
 typo=read_json(old/'typography_override.json');typo.update(scope=P.name,authorization='Retain existing ArchivoBlack/Allison spoken-shayari typography from completed KitniAjeeb/TujheSochen. Current user approves selectedone-shot final. No new type design.')
 write_json(P/'typography_override.json',typo)
 groups=[]
 def group(start,end,keyword,keyon,initials,left,right):
  els=[];seq=initials+[(keyword,keyon)]
  for j,(word,on) in enumerate(seq):els.append(dict(kind='en',text=word,cx=.39,cy=.54,size=78,on=on,end=seq[j+1][1] if j+1<len(seq) else None))
  if left:els.append(dict(kind='script',text=left,cx=.20,cy=.517,size=72,on=keyon,end=None,context_already_spoken=True))
  if right:els.append(dict(kind='script',text=' '.join(w for w,t in right),cx=.63,cy=.564,size=72,on=right[0][1],end=None,reveal_words=[dict(text=w,on=t) for w,t in right]))
  groups.append([start,end,els])
 group(0,2.26,'USKO',.42,[('MAIN',0)],'Main',[])
 group(2.26,3.8,'AANSUON',2.26,[],'',[('se',3.38)])
 group(3.8,6.28,'LIKH',3.8,[],'',[('raha',4.22),('hoon',4.58)])
 group(6.28,7.42,'BAAD',6.98,[('KE',6.28),('MERE',6.46)],'Ke mere',[])
 group(7.42,duration,'PADH',8.02,[('KOI',7.42)],'Koi',[('na',8.42),('paaye',8.60)])
 write_json(P/'lyrics_layout.json',groups)
 cross='https://www.rekhta.org/couplets/main-us-ko-aansuon-se-likh-rahaa-huun-waseem-barelvi-couplets?lang=ur'
 (P/'verified_lyrics.txt').write_text(words.replace(' / ','\n')+'\n\nPoetry: Waseem Barelvi; wording cross-check '+cross+'\nRecording performer/version unknown.\n',encoding='utf-8')
 write_json(P/'word_alignment.json',dict(groups=groups,evidence=['asr/transcript_hi.json','asr/transcript_ur.json','vocal_levels.txt',cross],limits='ASR word onsets with vocal-band level crosscheck; lexical errors corrected using published couplet. Not a claim of direct audio listening.'))
 text=(ROOT/'engine/render_tujhe_sochen.py').read_text(encoding='utf-8').replace('TujheSochen_DgIvB',P.name)
 a=text.index('SHOTS = ');b=text.index('\nPUSH',a);text=text[:a]+"SHOTS = [(0.0, 'library_01.mp4', 0.0, 0.885, 0.5, 1.0)]"+text[b:]
 text=text.replace('SAT = {0: 1.15}','SAT = {}')
 text=text.replace('cy = .30 if t < 8.8 else .31 if t < 13.65 else .22','cy = .54').replace('bright = t < 8.8','bright = False').replace("e['cy']=.22","e['cy']=.54")
 text=text.replace('hqdn3d=0.8:0.8:0:0,','').replace(',unsharp=5:5:0.20:5:5:0.0','')
 text=text.replace('Tujhe Sochen: three approved Pinterest shots','Main Usko Aansuon: one approved Pinterest shot')
 renderer=ROOT/'engine/render_main_usko.py';renderer.write_text(text,encoding='utf-8')
 write_json(P/'source_authorization.json',dict(version='1.0.0',approved=True,user_answer='make the final video',context='User requests final immediately after exactselected720x1280/10.01s source andabout89percent playback recommendation were shown. Authorizes this exactsource to1080x1920 with0.885speed over fullaudio, one continuousshot. No globalexception.',scope={'S01':dict(sha256=selected['sha256'],shot_fingerprint=plan['shots'][0]['fingerprint'],native_width=720)},provenance='User-selectedPinterest; country/creator/licence/device unverified.'))
 write_json(P/'composition.json',dict(version='1.0.0',authorization='make the final video',shot_count=1,speed=speed,source_in=0.,gamma=1.,saturation=1.,grade='Existingmoody_cinema',typography='ExistingArchivoBlack78/Allison72',layout='Clear left-middle sky; lamp/righttree and lowerwires avoided',audio='Fullunmodifiedsuppliedrecording',export='Only1080x1920/30fps9Mbpsdirect2passUPLOAD',protected='Existingpush.07/pop.12/loop.36,.20/watermark unchanged'))
 adapter=(old/'authorized_review.py').read_text(encoding='utf-8').replace('exact3Pinterestlibrarysources','exact1Pinterestlibrarysource');(P/'authorized_review.py').write_text(adapter,encoding='utf-8')
 write_json(P/'selected_sources.json',[dict(read_json(ROOT/'library/pinterest/catalog.json')['entries'][selected['sha256']],shot_id='S01',pick='library_01.mp4',in_point=0.,speed=speed,reel_start=0.,reel_end=duration)])
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);wf.save(wf.load());bind_renderer(P,plan,renderer)
 effective=copy.deepcopy(profile);effective['minimum_crop_width']=720
 make_evidence(P/'picks/library_01.mp4',plan['shots'][0],P/'footage/reviews/S01',effective,in_point=0.,speed=speed)
 assets=[P/'song.mp3',P/'lyrics_layout.json',P/'typography_override.json',P/'composition.json',P/'picks/library_01.mp4',*sorted((P/'fonts').glob('*.ttf'))]
 write_json(P/'approved_assets.json',dict(files={str(f.relative_to(P)):file_hash(f) for f in assets}))
 write_json(P/'validation_baseline.json',dict(version='1.0.0',renderer_sha256=file_hash(renderer),typography_sha256=file_hash(P/'typography_override.json'),composition_sha256=file_hash(P/'composition.json'),source_authorization_sha256=file_hash(P/'source_authorization.json'),configuration_snapshot_id=snapshot['snapshot_id']))
 rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')))
 write_json(P/'library_inventory_before.json',{r['file']:dict(bytes=(ROOT/'library'/r['file']).stat().st_size,mtime_ns=(ROOT/'library'/r['file']).stat().st_mtime_ns,md5=r['md5']) for r in rows})
 subprocess.run([sys.executable,str(renderer),'--stills','0,.43,1.4,2.3,3.4,3.83,4.23,4.6,6.3,6.5,7,7.43,8.03,8.43,8.63,9.8,10.9,11.1,11.23'],cwd=ROOT,check=True)
 print('PREPARED evidence and phone stills; actual review required.',flush=True)
if __name__=='__main__':main()
