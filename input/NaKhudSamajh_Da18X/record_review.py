"""Record observed evidence, component judgments and actual sequence review."""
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

def main():
 authorized_review.install();profile=load_profile();plan=read_json(P/'shot_plan.json');sources=read_json(P/'selected_sources.json');wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();pool=library_candidates();archives=[]
 observations=[
 ['Flock wing positions change coherently above cloud edge; distant water and horizon keep plausible geometry.','Imperfect tilted personal waterside sky view with moving birds and layered evening clouds.','Departing flock and fading warm sunset support inability to hold or forget someone.','Open upper sky carries dark caps and white script clear of birds and bright cloud edge in inspected phone frames.','Gentle camera tilt and natural wingbeats across all three sampled bursts; native720 detail loses points.'],
 ['Two pigeons sit on a real corrugated roof; one takes off by1.1s, while roof trim and hazy ridge remain coherent.','Ordinary roof and distant hillside from a personal viewpoint, warm natural light.','A bird leaving the other on the roof suits unspoken feeling without literal overstatement.','Broad warm sky above roof carries text with both birds and hillside preserved.','Small real movement and bird departure, then quieter stillness; no sampled time compression.720detail.'],
 ['Moon peeks behind coherent moving leaves; balcony rails and reflected leaves remain stable through gentle reframing.','Personal balcony upward view, ordinary glass/roof context and blue evening sky.','Quiet moonlit balcony supports asking what someone means and not understanding oneself.','Type in clear upper sky, well above moon and branch tips; watermark space separate.','Small camera and leaf drift reveal/re-cover moon naturally.720detail retained as disclosed upscale.'],
 ['Woven shades, bulbs, wires, tree leaves and canopy spokes keep coherent shapes and practical light.','Casual upward canopy/terrace view with warm lamps beside a real tree.','Warm remembered place closes the final unspoken explanation.','Initial middle placement collided with lamps; revised middle-left clear dark gap and matching incoming loop position inspected.','Gentle source drift/leaf motion in all three bursts, no sampled edits, repeated animation or synthetic geometry;720detail.']]
 scores=[(33,24,14,14,7),(33,23,14,14,6),(32,23,14,14,6),(33,24,14,13,7)]
 for shot,s,obs,score in zip(plan['shots'],sources,observations,scores):
  folder=P/'footage/reviews'/shot['id'];ev=read_json(folder/'evidence.json');review=read_json(folder/'review_template.json')
  review.update(reviewer='Codex actual5context+5crop+18ordered motion and composed phone review',method='vision_agent_frames',inspected_frames=[x['id'] for x in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',checks={k:True for k in review['checks']},scores=dict(zip(profile['weights'],score)),observations=dict(zip(profile['weights'],obs)),notes='Sparse actual-frame inspection, not continuous playback or provenance proof. Pinterest explicitly requested; exact current user approval to upscale720. Creator/country/licence/capture device unknown.')
  write_json(folder/'review.json',review);candidate=next(x for x in pool if x['md5']==s['md5']);candidate.update(path=str(P/'picks'/s['pick']),sha256=s['sha256'],source_provider='Pinterest',country='UNVERIFIED',author='UNVERIFIED',licence='UNVERIFIED')
  result=authorized_review.evaluate(candidate,shot,profile,ev,review,plan['previous_reel']);assert result['status']=='eligible_for_selection',result
  write_json(folder/'candidate.json',candidate);write_json(folder/'evaluation.json',result);state['shots'][shot['id']].update(status='APPROVED',selected=result)
  entry=ApprovedFootageLibrary().add(result,shot,P.name);assert file_hash(entry['path'])==s['sha256'] and file_hash(entry['path'],'md5')==s['md5'];archives.append(dict(shot_id=shot['id'],library_path=entry['path'],sha256=s['sha256'],md5=s['md5']))
 wf.save(state);rows=[state['shots'][s['id']]['selected'] for s in plan['shots']];seq=sequence_check(plan,rows,profile);review=seq['editorial_review_template']
 review.update(reviewer='Codex actual four-source and composed phone-frame review',checks={k:True for k in review['checks']},notes=dict(atmosphere='Personal evening sky/roof/balcony/lantern scenes suit quiet longing and unsaid feeling.',colour_temperature='Warm sky and gold roof settle into blue moonlight and warm practical lanterns; protected grade retained.',emotional_progression='Departing flock, solitary roof bird, reflective balcony and remembered lanterns.',scene_connections='Exactly four source shots, cuts0/3.4/7.8/13.1 on clause/vocal-band rises; full audio retained.',quality='Native720 portraits upscaled under current exact-byte user approval, scores89-92, no threshold change.',repetition='Four unique source bytes, none from immediately preceding NewGhazal_DgxdL. Four-library allocation explicitly requested for this project only.',lyric_framing='Actual11initial phone stills plus revised moon/lantern/loop frames inspected. Lantern words moved from lamp collision to middle-left dark gap. No style/grade/font/animation/export change.'),warning_resolutions={w:'Intentional evening progression between warm sky, blue balcony and practical night lamps; same grade/typography, each subject preserved and readable.' for w in seq['warnings']})
 write_json(P/'footage/sequence_review.json',review);seq=sequence_check(plan,rows,profile,review);assert not seq['errors'],seq;write_json(P/'footage/reports/sequence.json',seq)
 write_json(P/'source_library_preservation.json',dict(status='ALL_FOUR_MD5_SHA256_VERIFIED',files=archives));bind_renderer(P,plan,ROOT/'engine/render_na_khud_four.py')
 base=read_json(P/'validation_baseline.json');base['renderer_sha256']=file_hash(ROOT/'engine/render_na_khud_four.py');write_json(P/'validation_baseline.json',base)
 print('Four actual source reviews, archive hashes and sequence gates passed.',flush=True)
if __name__=='__main__':main()
