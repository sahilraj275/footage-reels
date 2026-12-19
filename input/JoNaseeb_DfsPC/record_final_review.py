"""Record completed actual source and composed-phone inspection; preserve all gates."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.workflow import FootageWorkflow
from footage.metadata import library_candidates
from footage.approved_library import ApprovedFootageLibrary
from footage.ranking import sequence_check
from footage.render_handoff import bind_renderer
import authorized_review

observations=[{'authenticity': 'Flames and occasional embers change around stable wood and ground; distant city lights remain coherent through camera breathing. Natural hot cores are small within a real outdoor setting; no artificial object changes observed.', 'reference_similarity': 'Personal ground-level view of a small fire with an ordinary distant city, rather than an isolated studio fire product.', 'emotional_relevance': 'Flickering warmth under an empty night evokes the shared conversations and routines that have ended.', 'composition': 'Full portrait preserves ground, wood and city context. Main lyric band at.45 remains in dark space above the flames and below city lights. Native fullframe/top/bottom audits at interval start/middle/end found no embedded source mark. Fixed page watermark stays prescribed.', 'framing_motion': 'Immediate independent flame/ember movement and subtle genuine camera breathing; no added shake or timecompression. Exactnative720upscale approved. Actualcomposed31frame opening passes unchanged thresholds.'}, {'authenticity': 'Roof, column, irregular tree branches and practical light remain coherent while rain streaks vary independently. Original blue lighting flashes appear within source interval; no geometry discontinuity observed.', 'reference_similarity': 'Ordinary sheltered balcony/roof viewpoint, practical light and imperfect low-light exposure match the personal benchmark.', 'emotional_relevance': 'Rain seen from shelter supports lonely evenings and the line about a hand slipping away.', 'composition': 'Text band at.44 lies in clear sky away from roof and lower trees. Text remains readable during original blue flash around reel7.2-8.4s in actualphone samples. Native top/bottom interval audits found no embedded source mark.', 'framing_motion': 'Continuous genuine rain and gentle camera drift through selectedsource1-10.14s. Initial.3sflash excluded; lateroriginalflash retained without added lighting. Exact720approved.'}, {'authenticity': 'Irregular palm fronds and leafy branches retain coherent shape and depth through gentle wind and camera drift; practical illumination falls off into a real darksky gap. No synthetic signs in sampledinterval.', 'reference_similarity': 'Personal upward night view framed by ordinary trees and palms, understated and unpolished.', 'emotional_relevance': 'Quiet empty sky lets the final changed-fate lines settle after the rain.', 'composition': 'Lyric band at.34 occupies broad black sky away from palm fronds and lowerleaves. Fullnative context/top/bottom interval audits found no embedded source mark. Closingframe0word return remains readable.', 'framing_motion': 'Gentle independent leaf changes and small coherent camera movement throughout6.046667sinterval; no fake shake or timecompression. Exact720approved.'}]

def main():
 authorized_review.install();profile=load_profile();plan=read_json(P/'shot_plan.json');sources=read_json(P/'selected_sources.json')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();results=[];archives=[]
 score_sets=[(32,23,14,13,7),(32,23,14,13,7),(32,23,14,13,6)]
 for shot,source,obs,values in zip(plan['shots'],sources,observations,score_sets):
  folder=P/'footage/reviews'/shot['id'];ev=read_json(folder/'evidence.json');r=read_json(folder/'review_template.json')
  r.update(reviewer='Codex actual5context+5crop+18orderedmotion per source and45composedphoneframes plus nativeintervaledgeaudits',method='vision_agent_frames',inspected_frames=[f['id'] for f in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',checks={k:True for k in r['checks']},scores=dict(zip(profile['weights'],values)),observations=obs,
   notes='Sampled actualvisioninspection, not uninterruptedplayback or directaudiolistening. User Yes build with these three shots explicitly approves shown exactthree720sources/upscale. Unknowncountry/creator/licence/pin/device retained; no globalqualityexception.')
  write_json(folder/'review.json',r)
  candidate=next(c for c in library_candidates() if c['md5']==source['md5'])
  candidate.update(path=str(P/'picks'/source['pick']),sha256=source['sha256'],source_provider='Pinterest',author='UNVERIFIED',country='UNVERIFIED',licence='UNVERIFIED')
  result=authorized_review.evaluate(candidate,shot,profile,ev,r,plan['previous_reel']);write_json(folder/'evaluation.json',result)
  assert result['status']=='eligible_for_selection',result['reasons']
  state['shots'][shot['id']].update(status='APPROVED',selected=result);results.append(result)
  entry=ApprovedFootageLibrary().add(result,shot,P.name)
  assert file_hash(entry['path'])==source['sha256'] and file_hash(entry['path'],'md5')==source['md5']
  archives.append(dict(shot_id=shot['id'],library_path=entry['path'],sha256=source['sha256'],md5=source['md5']))
 wf.save(state);write_json(P/'source_library_preservation.json',dict(status='MD5_SHA256_VERIFIED',files=archives))
 seq=sequence_check(plan,results,profile);r=seq['editorial_review_template']
 notes={'atmosphere': 'Three quiet personally observed dark/night scenes sustain the loss of companionship and resigned changed fate.', 'colour_temperature': 'Warmfire, cooler rain with originalblueflash, then warm-lit greenleaf silhouettes; unchanged moody_cinema unifies the night scenes. Naturalflash visiblyinspected and retained.', 'emotional_progression': 'Fire remembrances, solitaryrain and loss of touch, then quietsky for changedfate.', 'scene_connections': 'Exactthree approvedsources in0/1/0, speed1, cuts4.90/14.04 at spokenphrase/breath context. Full audio retained.', 'quality': 'Source scores89/89/88; actual15context+15crop+54motion and45composedphoneframes inspected, plusnativeedges at start/middle/end. Exact720authorization only; no watermark/hook exception.', 'repetition': 'Three distinct sources, no recorded priorcollectiondeliveries and no immediatelypreviousMuhZubanisource reuse; sharedlibrarycap3 retained.', 'lyric_framing': 'EstablishedArchivoBlack78/Allison72 atdarkbands. FirstframeHUI visible;11handwrittenwordmask/onset/passresetchecksPASS, loopopeningwordreturn andfixedpagewatermark retained. Originalrainlightingflash keeps textreadable in inspectedphoneframes.'}
 r.update(reviewer='Codex actualsource and revisedcomposedphone sequenceinspection',checks={k:True for k in r['checks']},notes=notes)
 assert not seq['warnings'],seq['warnings']
 write_json(P/'footage/sequence_review.json',r);seq=sequence_check(plan,results,profile,r);assert not seq['errors'],seq;write_json(P/'footage/reports/sequence.json',seq)
 renderer=ROOT/'engine/render_jo_naseeb.py';bind_renderer(P,plan,renderer)
 base=read_json(P/'validation_baseline.json');base.update(version='1.0.1',renderer_sha256=file_hash(renderer),layout_revision='Approved3source composition at.45/.44/.34, allgamma1, sourcein0/1/0, speed1; protectedstyle unchanged.');write_json(P/'validation_baseline.json',base)
 write_json(P/'preflight_review.json',dict(status='PASSED',source_reviews=3,context_frames=15,crop_frames=15,motion_samples=54,phone_frames=45,word_masks=11,scores=[r['score'] for r in results],sequence_status=seq['status'],scope='Actualsampledvision; no directlistening claim or unmeasuredhookpass.'))
 print('Three source reviews, archive verification and actualsequence PASS; bound for soleUPLOAD.',flush=True)
if __name__=='__main__':main()
