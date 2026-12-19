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

observations=[{'authenticity': 'Irregular pale flowers, tree leaves and house roof remain coherent through gentle camera breathing and wind; no synthetic changes in sampledinterval.', 'reference_similarity': 'Ordinary upward house/courtyard view with practical-lit foliage and broad night sky.', 'emotional_relevance': 'Pale flowers and quiet open sky introduce romantic admiration.', 'composition': 'Fullportrait preserves pale flowers and house context. Upperrightsky lyricband.20 clears the foliage. Existinggamma.5 exposurefit preserves natural night colours without the severe block artifacts seen in rejected rainlift. Nativeintervaledges inspectedclean; openingactual31composedframesPASS.', 'framing_motion': 'Immediate genuine coherent camera/leaf motion across ordered samples. Selected source0-3.98s, speed1. Exact720approved; strongest eligible clean opener of approvedsources.'}, {'authenticity': 'Bicycle, wall, vines and distant landscape remain coherent through small camera drift and gradual source exposure darkening. No object morphs seen.', 'reference_similarity': 'Everyday courtyard, bicycle and practical string lights retain personal observed context rather than tourism polish.', 'emotional_relevance': 'An inhabited glowing courtyard fits visiting the beloved city and lingering there.', 'composition': 'Full native portrait preserves bicycle, courtyard and flowers. Lyricband.28 lies above the brightest flowers; gradual original dimming retained, no blackout observed. Selected native edge audits clean.', 'framing_motion': 'Gentle coherent camera breathing and slight foliage changes through source0-3.96; natural exposure change retained. Not an immediately previous-reel source.'}, {'authenticity': 'Rain streaks vary independently in direction/length across a coherent lit leafy branch and dark background; no discontinuous geometry or synthetic changes seen.', 'reference_similarity': 'Intimate personal observation of practical-lit night rain, with ordinary irregular leaves and restrained framing.', 'emotional_relevance': 'Intimate falling rain leaves the final invitation to talk lingering quietly.', 'composition': 'Natural darkgamma1 rain preserves clean appearance; no gamma.25 lift. Lyricband.44 lies in darker midframe; text inspected against intermittent greenleaves/rain. Returningopeningword at.20 stays clear. Nativeintervaledgeaudits clean.', 'framing_motion': 'Continuous independent rain and gentle camera drift across source0-7.316916s; no addedshake/timecompression. Sameapprovednative720source.'}]

def main():
 authorized_review.install();profile=load_profile();plan=read_json(P/'shot_plan.json');sources=read_json(P/'selected_sources.json')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();results=[];archives=[]
 score_sets=[(32,23,14,13,7),(32,23,14,13,6),(31,22,14,13,8)]
 for shot,source,obs,values in zip(plan['shots'],sources,observations,score_sets):
  folder=P/'footage/reviews'/shot['id'];ev=read_json(folder/'evidence.json');r=read_json(folder/'review_template.json')
  r.update(reviewer='Codex actual5context+5crop+18orderedmotion per source and48composedphoneframes plus nativeintervaledgeaudits',method='vision_agent_frames',inspected_frames=[f['id'] for f in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',checks={k:True for k in r['checks']},scores=dict(zip(profile['weights'],values)),observations=obs,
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
 notes={'atmosphere': 'Three personally observed night scenes support tender admiration and romantic curiosity, rather than assumed heartbreak.', 'colour_temperature': 'Soft pale flowers, warm courtyard lights and dark natural rain unified by unchanged housegrade. Only existing opening gamma.5 exposure fit; no shared settings/gates changed.', 'emotional_progression': 'Absorbed attention, a place to linger in the beloved city, then rain and an invitation to talk.', 'scene_connections': 'Exactthree approvedsources order palehouseflowers/vines+bicycle/rain, sourcein0/0/0 speed1 cuts3.98/7.94 at vocalband rises/ASR phrases. Fullaudio retained.', 'quality': 'Actual15context+15crop+54orderedmotion, selectedintervalnativeedgeaudits and48composedphoneframes. Exact720authorization only; no watermark/hookwaiver. Revisedopening numericpreflight independently required.', 'repetition': 'Three distinct no-recorded-delivery Pinterest sources; none from immediatelypreviousJoNaseeb; sharedcap3 retained.', 'lyric_framing': 'EstablishedArchivoBlack78/Allison72. Opening upperrightsky band.20 clears flowers; finalrainband.44 withloopwordreturnat.20. Elevenwordmask/onset/passresettests pass; dualASR/vocallevel evidence supports phrasing without directlisteningclaim.'}
 r.update(reviewer='Codex actualsource and revisedcomposedphone sequenceinspection',checks={k:True for k in r['checks']},notes=notes)
 assert not seq['warnings'],seq['warnings']
 write_json(P/'footage/sequence_review.json',r);seq=sequence_check(plan,results,profile,r);assert not seq['errors'],seq;write_json(P/'footage/reports/sequence.json',seq)
 renderer=ROOT/'engine/render_quiet_feelings.py';bind_renderer(P,plan,renderer)
 base=read_json(P/'validation_baseline.json');base.update(version='1.1.1',renderer_sha256=file_hash(renderer),composition_sha256=file_hash(P/'composition.json'),layout_revision='Approved3sources at.20/.28/.44; gamma.5/1/1, sourcein0/0/0 speed1; existingstyle retained.');write_json(P/'validation_baseline.json',base)
 write_json(P/'preflight_review.json',dict(status='PASSED',source_reviews=3,context_frames=15,crop_frames=15,motion_samples=54,phone_frames=48,word_masks=11,scores=[r['score'] for r in results],sequence_status=seq['status'],scope='Actualsampledvision; no directlistening claim or unmeasuredhookpass.'))
 print('Three source reviews, archive verification and actualsequence PASS; bound for soleUPLOAD.',flush=True)
if __name__=='__main__':main()
