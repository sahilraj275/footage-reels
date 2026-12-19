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

observations=[
 dict(authenticity='Independent rain streaks, stable basket/flowers/wires and practical lamps; a brief blue lightning flash appears in middleburst. No impossible object changes in inspectedframes. Provenance unknown.',reference_similarity='Personal upward view with everyday wires and warm lamps; imperfect natural night exposure matches the intimate benchmark.',emotional_relevance='Rain and warm nocturnal light support returning memories without literal illustrations.',composition='Fullportrait preserves basket atleft, rain and rightdarkspace. Caps/rightcluster at.56 remains readable; whitehandwriting briefly crosses the naturalflash but recovers immediately, no addedlighting.',framing_motion='Continuously changing rain, mildcoherent handhelddrift and briefnaturallightning. Native720softness disclosed and approved; no syntheticshake or timecompression.'),
 dict(authenticity='Bench, curb, car, lamps and branches retain coherent geometry during upward camera movement; natural shadows and depth, no synthesis signs in sampledinterval.',reference_similarity='Ordinary empty lamplit park seen at humanheight; unpolished handheld view with a tree filling moreframe over time.',emotional_relevance='An empty sharedplace evokes conversations now absent.',composition='Fullportrait preserves initial bench and lamps; tree entersmiddle/right during approvedupwarddrift. Center.43text readable over darkleaf/sky gaps, finewhite script stays distinct in inspectedphoneframes.',framing_motion='Genuine smooth upward camera drift shows changing bench/tree framing, no abruptcut or artificialshake. Native720 accepted exactsource.'),
 dict(authenticity='Plausiblecrescent, irregular cloud contours and everyday roof silhouettes remain coherent through fivecontextsamples and18motionframes.',reference_similarity='Personal rooftop dusk framed by ordinarytrees/roofs; restrainednatural landscape rather than glossytravel.',emotional_relevance='Brief fadingday transition matches the daypassing line.',composition='Uppermiddlesky .37 providescleartext area away from lowamberhorizon and crescentupperleft. Fullportraitcrop retained.',framing_motion='Subtlecoherent cloud/camera changes in2.9second approvedinterval; no acceleratedmovement observed. Native720 accepted exactsource.'),
 dict(authenticity='Fireflickers independently while farshore and moon remain stable; reflection moves withwater. No implausiblegeometry in inspectedcontext/motion.',reference_similarity='Ground-level shoreview with a smallpracticalfire, imperfectnight exposure and everyday distantbuildings.',emotional_relevance='Warmembers against a broadnight scene supportloneliness and lingeringmemory through audioend.',composition='Fullportrait keepsmoon/reflection upperright and firelowerleft. Revisedtext at.56 occupiesdarkwaterbelowreflection, abovefire/watermark. No text overbrightreflection in revisedphoneframes.',framing_motion='Changingembers and waterreflection with coherentminor handheldmotion throughoutselected5.15415s. Native720 accepted exactsource.')]

def main():
 authorized_review.install();profile=load_profile();plan=read_json(P/'shot_plan.json');sources=read_json(P/'selected_sources.json')
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();results=[];archives=[]
 score_sets=[(32,23,14,13,7),(32,23,14,12,6),(32,23,14,13,6),(32,23,14,13,7)]
 for shot,source,obs,values in zip(plan['shots'],sources,observations,score_sets):
  folder=P/'footage/reviews'/shot['id'];ev=read_json(folder/'evidence.json');r=read_json(folder/'review_template.json')
  r.update(reviewer='Codex actual5context+5crop+18orderedmotion per source and29composedphoneframes including revisedfirelayout',method='vision_agent_frames',inspected_frames=[f['id'] for f in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',checks={k:True for k in r['checks']},scores=dict(zip(profile['weights'],values)),observations=obs,
   notes='Sampled actualvisioninspection, not uninterruptedplayback or directaudiolistening. Currentfinalrequest follows exactfourshotpreview/native720disclosure. Unknowncountry/creator/licence/pin/device retained; no globalqualityexception.')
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
 notes=dict(atmosphere='Four quiet personallyobserved night/dusk scenes supportremembrance.',colour_temperature='Warmrain/lamplight, briefdusk, thenwarmfire; existingmoody_cinema unifies. Naturalrainlightning retained.',emotional_progression='Rainmemories, emptyconversationplace, passingday, difficultnight andheldending.',scene_connections='Approvedorder/sourcein0/0/1/0, speed1, hardcuts6.2/10.5/13.4 atspokenphrasecontext.',quality='Source scores89/87/88/89, allcontext/crop/motionsamples inspected; exact720authorization only. Revisedfiretext avoidsthereflection.',repetition='Fourdistinctsources withnorecordedpriorcollectiondeliveries, no immediatepreviousreelreuse; all4Pinterest explicitlyrequested.',lyric_framing='ArchivoBlack78/Allison72 atper-shot darkspace; framezeroYA ADEIN, wordmasks/loopreset checked, fixedwatermarkclear.29composedphoneframes inspected.')
 r.update(reviewer='Codex actualsource and revisedcomposedphone sequenceinspection',checks={k:True for k in r['checks']},notes=notes)
 assert not seq['warnings'],seq['warnings']
 write_json(P/'footage/sequence_review.json',r);seq=sequence_check(plan,results,profile,r);assert not seq['errors'],seq;write_json(P/'footage/reports/sequence.json',seq)
 renderer=ROOT/'engine/render_yaadein_pagal.py';bind_renderer(P,plan,renderer)
 base=read_json(P/'validation_baseline.json');base.update(version='1.0.1',renderer_sha256=file_hash(renderer),layout_revision='Firetext loweredfrom.46to.56 afteractualphoneinspection toavoidbrightmoonreflection; source/styleunchanged.');write_json(P/'validation_baseline.json',base)
 write_json(P/'preflight_review.json',dict(status='PASSED',source_reviews=4,context_frames=20,crop_frames=20,motion_samples=72,phone_frames=29,word_masks=11,scores=[r['score'] for r in results],sequence_status=seq['status'],scope='Actualsampledvision; no directlistening claim or unmeasuredhookpass.'))
 print('Four source reviews, archive verification and actualsequence PASS; bound for soleUPLOAD.',flush=True)
if __name__=='__main__':main()
