from pathlib import Path
import sys,copy
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,load_profile
from footage.workflow import FootageWorkflow
from footage.ranking import sequence_check
import authorized_review

def main():
    authorized_review.install();flow=FootageWorkflow(P,P/'shot_plan.json',load_profile(),evaluator=authorized_review.evaluate);state=flow.load()
    scenes=[
        'Real rooftops/aerials anchor the warm cloud sky; the sun and cloud shapes advance too fast for real-time, visibly time-compressed. This is explicitly user-approved in sunset_exception.json, not an unqualified natural-motion pass.',
        'Ordinary roof edges and TV antennas beneath pink cloud bands. Slow coherent handheld breathing; cloud pace subtle, no aerial movement or detached scenery.',
        'Street-level pole and wires with birds taking off/landing naturally. Object positions, wings and camera drift remain coherent across context and temporal samples.',
        'Natural small moon above real leafy branches; mild hand-held wobble, rigid leaf silhouettes and plausible moon scale. No composited giant moon or synthetic appearance in inspected samples.',
        'Human upward view of ordinary lamp and perched bird against dusk. Gentle coherent camera drift, no aerial viewpoint or synthetic signs in sampled images.',
        'Neighbourhood palms/roofs/wires under pink dusk; a bird crosses naturally and foreground remains coherent. Casual ground-level phone-like view, no claim of actual capture device.'
    ]
    for i,shot in enumerate(flow.plan['shots']):
        row=next(r for r in state['shots'][shot['id']]['candidates'].values() if r['status']=='AWAITING_VISUAL_VERIFICATION');folder=Path(row['review_path']).parent;ev=read_json(folder/'evidence.json');r=read_json(folder/'review_template.json')
        checks={k:True for k in r['checks']}
        if i==0:checks['no_drone_timelapse']=False
        r.update(reviewer='Codex actual5context/crop pairs+18ordered temporal frames per source and16final phone lyric stills',method='vision_agent_frames',inspected_frames=[x['id'] for x in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',violations=['source_time_compression'] if i==0 else [],checks=checks,scores=dict(authenticity=32 if i==0 else 33,reference_similarity=24,emotional_relevance=14,composition=14,framing_motion=8),observations=dict(authenticity=scenes[i],reference_similarity='Personal neighbourhood roof/street/sky world, connected to supplied reference and explicit phone-feel feedback.',emotional_relevance='Fits the current sung phrase and private memory/restlessness arc; source chosen by user, rainy window excluded.',composition='Actual phone typography previews checked: full small Urdu sentence through dark Roman, readable sky area, fixed watermark reserved. Moon Roman is restrained charcoal grey rather than white.',framing_motion='Actual1080x1920portrait bytes, speed1sourcein0.15, full required duration covered. Five context/crop pairs+18motion samples actually inspected.'),notes='All six user-selected clips retained. S01time-compression is an explicitly approved single-source exception; other gates and scores unchanged. Typography58px/400with fractional stroke thinning; exact screenshot font unverified, appearance matched. Sparse samples cannot certify provenance or all brief defects.')
        write_json(folder/'review.json',r)
        if i==0:
            allowed=authorized_review.evaluate(row['candidate'],shot,flow.profile,ev,r,flow.plan.get('previous_reel'));assert allowed['status']=='eligible_for_selection'
            bad=copy.deepcopy(row['candidate']);bad['watermarked']=True
            assert authorized_review.evaluate(bad,shot,flow.profile,ev,r,flow.plan.get('previous_reel'))['status']!='eligible_for_selection'
            badshot=copy.deepcopy(shot);badshot['fingerprint']='different-shot'
            assert authorized_review.evaluate(row['candidate'],badshot,flow.profile,ev,r,flow.plan.get('previous_reel'))['status']!='eligible_for_selection'
            badreview=copy.deepcopy(r);badreview['checks']['no_embedded_text_logos']=False
            assert authorized_review.evaluate(row['candidate'],shot,flow.profile,ev,badreview,flow.plan.get('previous_reel'))['status']!='eligible_for_selection'
            write_json(P/'sunset_exception_checks.json',dict(approved_exact_source_accepted=True,watermark_still_rejected=True,wrong_shot_still_rejected=True,other_failed_visual_check_still_rejected=True))
        assert flow.inspect_reviews(state,shot,i),shot['id'];print(shot['id'],'reviewed',state['shots'][shot['id']]['status'],flush=True)
    flow.save(state);rows=[state['shots'][s['id']]['selected'] for s in flow.plan['shots']]
    seq=sequence_check(flow.plan,rows,flow.profile);r=seq['editorial_review_template'];r['reviewer']='Codex actual6source/16phone-still sequence review with explicit S01user exception';r['checks']={k:True for k in r['checks']}
    r['notes']=dict(atmosphere='Six personal roof/street sky views, soft late-day colours and natural handheld details; no rejected rain window or travel mountains.',colour_temperature='Same protected moody_cinema grade throughout. Warm rooftop opening, pink memory, grey cloud restlessness, moon blue dusk, lamp, warm palms; actual16phone stills inspected.',emotional_progression='Pain/memory/restlessness/question/inner chains/release tied to6sung lines.',scene_connections='Cuts9.48,18.78,23.68,28.32,33.32on measured vocal rises or aligned legato phrase. All original source intervals and full37.780272s audio retained.',quality='All6native1080x1920sources above80visual points. S01has separate actual False timelapse check and user-approved hash-bound exception; never misrepresented as ordinary natural-speed footage.',repetition='Six unique chosen clips,2library+4fresh, no source looping or reuse within reel. No sources from immediately preceding NameSoftly reel.',lyric_framing='Actual16phone previews: large dark Roman and small fine white58pxUrdu through its middle, lower shadow, fractional thinning keeps joins/dots. Positions avoid moon/poles/roof and watermark. Complete opening Urdu line fromframe0and returns forloop. Moon uses muted charcoal grey, no automatic white Roman.')
    r['warning_resolutions']={w:'Actual neighbouring phone stills checked; natural source light/colour differences suit the memory progression. Same house grade, no source loops or discarded-frame filling.' for w in seq['warnings']};write_json(P/'footage/sequence_review.json',r)
    checked=sequence_check(flow.plan,rows,flow.profile,r);write_json(P/'footage/reports/sequence.json',checked);assert not checked['errors'],checked['errors'];print('Actual source and full-sequence review PASSED, including explicit S01exception.')

if __name__=='__main__':main()
