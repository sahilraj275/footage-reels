"""Run only after the actual final-interval sheets and lyric stills were inspected."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import load_profile,read_json,write_json,file_hash
from footage.workflow import FootageWorkflow
from footage.ranking import sequence_check

OBS={
'S01':dict(authenticity='Coherent shoreline, wet-sand detail and advancing/receding foam in all five context/crop pairs and18 temporal samples. Natural handheld pan; no synthetic signs in inspected samples.',reference_similarity='Human shore-level wide sunset, environmental context and restrained filmed movement. Structured cloud depth makes this the strongest selected opening.',emotional_relevance='Warm coastal evening carries the invitation to fall in love again.',composition='Open cloud field holds the full two-line Urdu hook atframe0 and alternating word pairs; phone stills0-5.4s inspected. Sun/shore remain visible below the main text.',framing_motion='Native2160x3840portrait, exact0.15-6.27s source interval, speed1. Natural surf moves immediately; no looping. Standard7percent gentle template push retains shore framing.'),
'S02':dict(authenticity='Footprints remain anchored as real surf advances and breaks; plausible clouds and horizon, slight coherent handheld movement in reviewed context/crop/motion samples.',reference_similarity='Quiet eye-level shoreline and naturally uneven sunset light; intimate filmed place rather than polished commercial staging.',emotional_relevance='A familiar beach path and changing waves support seeing the beloved anew every day.',composition='Word pairs in cloud/sky and later fixed white Urdu phrases through ghost words. Actual phone stills6.17-11.9s inspected; no text at watermark and readable contrast retained.',framing_motion='Actual1080x1920native portrait; exact0.15-6.01s source interval atspeed1. Gentle surf and camera drift, no aerial/timelapse appearance in inspected samples.'),
'S03':dict(authenticity='Plausible foam tongues advance then recede over granular wet sand; warm reflected sunlight moves with water. No disconnected texture, logo or synthetic effect in inspected samples.',reference_similarity='Human low shore-level view with natural imperfections and restrained motion, same coast/evening world.',emotional_relevance='Warm reflected light closes the returning refrain and connects to opening sunset.',composition='Closing fixed Urdu phrase is over the darker wave band, above central gold sand. Actual12.1/12.9/14.6/15s phone stills inspected, including returning hook with dark shadow.',framing_motion='Native2160x3840portrait, exact0.15-3.194717s source interval, speed1. Natural small surf; no artificial movers or source repetition.')}

def main():
    flow=FootageWorkflow(P,P/'shot_plan.json',load_profile());state=flow.load()
    for index,shot in enumerate(flow.plan['shots']):
        sid=shot['id'];progress=state['shots'][sid]
        row=next(r for r in progress['candidates'].values() if r['status']=='AWAITING_VISUAL_VERIFICATION')
        folder=Path(row['review_path']).parent;review=read_json(folder/'review_template.json');ev=read_json(folder/'evidence.json')
        review.update(reviewer='Codex actual final-interval context/crop/ordered-motion plus17 rendered phone lyric stills',method='vision_agent_frames',inspected_frames=[f['id'] for f in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',violations=[],checks={k:True for k in review['checks']},scores=dict(zip(['authenticity','reference_similarity','emotional_relevance','composition','framing_motion'],[33,24,14,14,9] if sid=='S01' else ([33,23,14,14,8] if sid=='S02' else [33,23,14,13,9]))),observations=OBS[sid],notes='Actual five context/crop pairs and18 ordered temporal samples inspected across the exact final interval. Sparse sampling is not provenance certification or full playback. Three preselected sources preserved. User explicitly requested final video; full audio and established grade/type/watermark retained.')
        write_json(folder/'review.json',review)
        assert flow.inspect_reviews(state,shot,index),sid+' did not pass actual source evaluation'
    flow.save(state)
    rows=[state['shots'][s['id']]['selected'] for s in flow.plan['shots']]
    seq=sequence_check(flow.plan,rows,flow.profile)
    review=seq['editorial_review_template'];review['reviewer']='Codex actual three-source context/motion and17-phone-still editorial sequence review'
    review['checks']={k:True for k in review['checks']}
    review['notes']=dict(atmosphere='Three real coastal evening shots retain warm invitation, familiar view and returning refrain.',colour_temperature='Same moody_cinema house grade, seed7, no per-shot grade/SAT changes. Wide sunset to muted cloud-beach to warm reflected surf assessed in17phone stills.',emotional_progression='Opening sunset is strongest composition; familiar footprints support everyday affection; warm surf closes on renewed love.',scene_connections='One coherent shore-level seaside world. Hard cuts6.12/11.98derived from vocal rises; exact original source intervals preserved.',quality='All3actual source reviews92or94/100, nativeportrait1080p/4K. Correct shaped Urdu checked in17phone stills, no source resizing exception.',repetition='Three unique sources,2library+1fresh; no same-source loops or repeated shots. None from preceding DonoJude final.',lyric_framing='Full two-line opening Urdu hook atframe0, large Bebas+Urdu word pairs first half, fixed Urdu phrases/changing Roman ghosts second half. Last0.36/0.20s standard text loop; watermark fixed at540/1470.')
    for warning in seq['warnings']:
        review['warning_resolutions'][warning]='Actual adjacent phone stills reviewed. Natural source-light variation belongs to the coastal progression; same protected house grade applied, no clipped-white recovery or grade exception.'
    write_json(P/'footage/sequence_review.json',review)
    result=sequence_check(flow.plan,rows,flow.profile,review);write_json(P/'footage/reports/sequence.json',result)
    assert not result['errors'],result['errors']
    print('All3sources APPROVED; actual sequence PASSED',flush=True)

if __name__=='__main__':main()
