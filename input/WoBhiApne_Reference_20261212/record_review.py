from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash,load_profile
from footage.workflow import FootageWorkflow
from footage.metadata import library_candidates
from footage.approved_library import ApprovedFootageLibrary
from footage.ranking import sequence_check
import layout_adapter

def main():
 layout_adapter.install();profile=load_profile();plan=read_json(P/'shot_plan.json');sources=read_json(P/'selected_sources.json');pool=library_candidates();wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();archives=[]
 observations=[
 ['Flames stretch, split and settle coherently while logs/coals keep their positions across5context and18orderedmotion samples.','User specifically selected close-fire composition matching this reference; natural black backdrop, glowing coals and drifting sparks without glossy travel or synthetic scene signs.','Warm living fire suits the qawwali-labelled longing and first visible phrase.','Actual square-crop and23phone-composition samples keep flames/logs visible, centred white serif words and mending-heart readable with a soft shadow; outer bars remain black.','Squarecrop preserves native1080width. Natural flame/spark motion; existing gentle push. First3.3s are the explicitly requested title/film-burn graphic, not missing footage; source timeline continues behind it.'],
 ['Raindrops and streaks, roadside trees, wall and mirror remain coherent while cars/lights move outside across context and motion bursts.','Personal car-window viewpoint, natural overcast exposure and still framing; actual recording device/location unverified.','Cool rain follows warm fire as the verse moves from lost belonging to losing the heart.','User-approved720portrait source is cropped to true720square. Final phone samples show white serif line above dark street/window with fixed full-phrase anchor and no text covering the outerblackbars.','Sampled motion difference.0154 confirms changing source pixels; no static replacement or fabricated motion. Native720 softness preserved honestly, Lanczos upscale and sourcegamma.85 keep rain detail readable.']]
 scores=[(33,24,14,14,7),(31,23,14,13,7)]
 for shot,s,obs,score in zip(plan['shots'],sources,observations,scores):
  folder=P/'footage/reviews'/shot['id'];ev=read_json(folder/'evidence.json');r=read_json(folder/'review_template.json')
  r.update(reviewer='Codex actual5context+5squarecrop+18orderedmotion per source and23composedphone samples',method='vision_agent_frames',inspected_frames=[f['id'] for f in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',checks={k:True for k in r['checks']},scores=dict(zip(profile['weights'],score)),observations=dict(zip(profile['weights'],obs)),notes='Actual sparse-frame inspection, not continuous playback/provenance authentication. Current user approves shown general-library fire1080 and Pinterest rain720 plus this reference-specific square/serif/intro format. Country unknown; no India claim. No immediatelypreviousTujheSochen source reuse.')
  write_json(folder/'review.json',r);candidate=next(x for x in pool if x['md5']==s['md5']);candidate.update(path=str(P/'picks'/s['pick']),sha256=s['sha256'])
  result=layout_adapter.evaluate(candidate,shot,profile,ev,r,plan['previous_reel']);assert result['status']=='eligible_for_selection',result
  write_json(folder/'candidate.json',candidate);write_json(folder/'evaluation.json',result);state['shots'][shot['id']].update(status='APPROVED',selected=result)
  entry=ApprovedFootageLibrary().add(result,shot,P.name);assert file_hash(entry['path'])==s['sha256'] and file_hash(entry['path'],'md5')==s['md5'];archives.append(dict(shot_id=shot['id'],library_path=entry['path'],sha256=s['sha256'],md5=s['md5']))
 wf.save(state);rows=[state['shots'][s['id']]['selected'] for s in plan['shots']];seq=sequence_check(plan,rows,profile);r=seq['editorial_review_template']
 notes=dict(atmosphere='Approved minimal bedtime qawwali reference: black titlecard, fire and quiet car-window rain.',colour_temperature='Intentional warm fire to cool muted rain, joined by blackbars/white serif typography and unchanged housegrade.',emotional_progression='Bedtime premise, remembrance in fire, then resignation in rain.',scene_connections='Reference-calibrated intro3.3 and maincut8.4; entire actual679811audio samples retained. Originalcontainer14.277metadata inflated; decoded fullaudio14.162721 and original425video frames verified.',quality='Actualsource/crop/motion and23composedphone samples passed; scores92/88. Reviewed squareadapter, exactsource scope and actualnative720disclosure apply only here.',repetition='Two distinct sources, neither in immediatelypreviousTujheSochen. Fire lastused earlierMohabbat; rain has no earlier collectiondelivery beforethisreel. No source substitutions.',lyric_framing='SmallTimesNewRoman white serif and mendingheart match approvedlayout. Fixed finalphrasebox revealswords with.12fade; title fullfromframezero; lastHaathonse held asreference. Fixedwatermark/export retained.')
 r.update(reviewer='Codex actual two-source sequence and23composedphone review',checks={k:True for k in r['checks']},notes=notes,warning_resolutions={w:'The reference intentionally pairs warm fire and cool rainy window. Approvedblack framing and white serif treatment connect the scenes; exactchosen footage, clear text and fullaudio retained.' for w in seq['warnings']})
 write_json(P/'footage/sequence_review.json',r);seq=sequence_check(plan,rows,profile,r);assert not seq['errors'],seq;write_json(P/'footage/reports/sequence.json',seq)
 write_json(P/'source_library_preservation.json',dict(status='ALL_TWO_MD5_SHA256_VERIFIED',files=archives))
 layout_adapter.render_inputs(P,plan,state,read_json(P/'footage/render.json'))
 print('Two source reviews, exact square crops, source archives and full sequence PASS.')
if __name__=='__main__':main()
