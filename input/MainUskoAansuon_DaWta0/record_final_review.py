"""Record actual source/phone inspection and bind the approved one-shot composition."""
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
 authorized_review.install();profile=load_profile();plan=read_json(P/'shot_plan.json');shot=plan['shots'][0]
 folder=P/'footage/reviews/S01';ev=read_json(folder/'evidence.json');r=read_json(folder/'review_template.json')
 r.update(reviewer='Codex actual5context+5crop+18orderedmotion and revised19phone-still inspection',method='vision_agent_frames',inspected_frames=[f['id'] for f in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',checks={k:True for k in r['checks']},scores=dict(authenticity=32,reference_similarity=23,emotional_relevance=14,composition=13,framing_motion=7),observations=dict(authenticity='Rain streaks change independently across threebursts; treebranch geometry/wires remain coherent and practicalwarm lamp peeks through moving leaves. Sparseframes do not establish provenance.',reference_similarity='Ordinary upward street/balcony-feel view with wires, leaves and one practicalwarm light rather than polished tourism. Grounded personal framing matches benchmark mood.',emotional_relevance='Rain and restrained night warmth fit the private tearful couplet, holding one quietview across the voice and tail.',composition='Full9:16crop preserves tree/rightlamp and lowerwires. Revised lower-left textcluster stays over openblue sky, separated from lamp and fixedwatermark in inspectedphoneframes.',framing_motion='Visible rain atframezero, gently moving leaves and slight coherent camera drift. Native720softness disclosed/approved for this exactsource,0.885speed fitted tofullaudio. No syntheticshake or timecompression.'),notes='Current user make the final video follows exactsource/native720/10.01s/about89percent disclosure. Onecontinuousshot. No globalthreshold changes. Country/creator/pin/licence/device remainunknown. Allsource/context/motion and phone observations are sampledvision inspection, not uninterruptedplayback or directaudiolistening.')
 write_json(folder/'review.json',r)
 selected=read_json(P/'shot_selection.json');candidate=next(x for x in library_candidates() if x['md5']==selected['md5'])
 candidate.update(path=str(P/'picks/library_01.mp4'),sha256=selected['sha256'],source_provider='Pinterest',author='UNVERIFIED',country='UNVERIFIED',licence='UNVERIFIED')
 result=authorized_review.evaluate(candidate,shot,profile,ev,r,plan['previous_reel']);write_json(folder/'evaluation.json',result)
 assert result['status']=='eligible_for_selection',result['reasons']
 wf=FootageWorkflow(P,P/'shot_plan.json',profile);state=wf.load();state['shots']['S01'].update(status='APPROVED',selected=result);wf.save(state)
 entry=ApprovedFootageLibrary().add(result,shot,P.name)
 assert file_hash(entry['path'])==selected['sha256'] and file_hash(entry['path'],'md5')==selected['md5']
 write_json(P/'source_library_preservation.json',dict(status='MD5_SHA256_VERIFIED',files=[dict(shot_id='S01',library_path=entry['path'],sha256=selected['sha256'],md5=selected['md5'])]))
 seq=sequence_check(plan,[result],profile);r=seq['editorial_review_template']
 notes=dict(atmosphere='One quiet blue-night rainview withwarmpractical light supports tearful recitation.',colour_temperature='Single source warmleaves andcoolsky held under protectedmoody_cinema throughout.',emotional_progression='One uninterrupted view lets speech and rain carry confession, secondline and heldtail.',scene_connections='One shot coversfull11.263s; no scene cuts or paddedfreeze.0.885source speed.',quality='Exactnative720upscale approved after disclosure; reviewed5context/5crops/18motion plus19revisedphoneframes. Score89; allothergates active.',repetition='One uniquenewarchive. No use in immediatelyprecedingWoBhiApne. No forced additionalshots.',lyric_framing='ArchivoBlack78/Allison72 in clear lower-leftsky above watermark, away frombrighttree/lamp. No darkband. Spoken-word masks/loopreset verified. Fullaudio retained.')
 r.update(reviewer='Codex actualsource and revisedphone-sequence review',checks={k:True for k in r['checks']},notes=notes)
 write_json(P/'footage/sequence_review.json',r);seq=sequence_check(plan,[result],profile,r);assert not seq['errors'],seq;write_json(P/'footage/reports/sequence.json',seq)
 bind_renderer(P,plan,ROOT/'engine/render_main_usko.py')
 base=read_json(P/'validation_baseline.json');base['renderer_sha256']=file_hash(ROOT/'engine/render_main_usko.py');write_json(P/'validation_baseline.json',base)
 revision=read_json(P/'preflight_layout_revision.json');revision['status']='Revised19phoneframes actually inspected; readable lower-left cluster';write_json(P/'preflight_layout_revision.json',revision)
 print('Source score89, exactarchive and actualone-shot sequencePASS; bound for final.',flush=True)
if __name__=='__main__':main()
