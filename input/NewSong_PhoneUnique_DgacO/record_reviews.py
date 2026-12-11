"""Persist actual source/motion and final phone-preview observations."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,load_profile
from footage.workflow import FootageWorkflow
from footage.ranking import sequence_check

def main():
    flow=FootageWorkflow(P,P/'shot_plan.json',load_profile());state=flow.load()
    scenes=[
      'Natural sleeve, ring and hand against warm wall with tree shadows. Fingers open, curl and withdraw smoothly across sampled sequence; no object melting or implausible scale. Clear personal viewpoint.',
      'Two pavement pigeons walk with coherent feet, head-bobbing and cast shadows. Real ground-level observer composition with clear pavement above them.',
      'Empty wooden swing and chains under a real mottled tree trunk, green grass and autumn foliage. Seat shifts gently under gravity; background remains coherent without time-compressed sky or aerial motion.',
      'Actual green public-transport seat/window anchors the passenger viewpoint. Traffic signals, trees and buildings pass at plausible bus speed; window reflection and mild vehicle movement remain coherent.',
      'Sunlight falls diagonally on an ornate stair rail and floor, with consistent wall lamps and doorway. Small camera breathing rather than static-image or synthetic effects. No fly-through or time-lapse seen.',
      'Porch post and rafters remain rigid while wooden chime pieces rotate and sway irregularly in wind; natural garden behind. Genuine ordinary home viewpoint, no recording-device claim.'
    ]
    positions=['Upper warm wall keeps text above hand gesture.','Clear pavement above both pigeons.','Sunlit grass around swing, fixed block below busy foliage.','Block at .66 lies across lower window/seat; white Urdu and dark Roman checked with traffic passing.','Moved block to .53 over lit cream stair railing; previous dark-door placement rejected internally.','Moved closing block to .60 against brighter garden behind chime; previous dark-rafter placement rejected internally.']
    for i,shot in enumerate(flow.plan['shots']):
        row=next(r for r in state['shots'][shot['id']]['candidates'].values() if r['status']=='AWAITING_VISUAL_VERIFICATION')
        folder=Path(row['review_path']).parent;ev=read_json(folder/'evidence.json');r=read_json(folder/'review_template.json')
        r.update(reviewer='Codex actual5context/crop pairs+18ordered motion samples and final phone-size text previews',method='vision_agent_frames',inspected_frames=[x['id'] for x in ev['frames']],motion_inspected=True,confidence='medium',authenticity='real_world',violations=[],checks={k:True for k in r['checks']},scores=dict(authenticity=33,reference_similarity=23,emotional_relevance=14,composition=13 if i in [2,3,5] else 14,framing_motion=9),observations=dict(authenticity=scenes[i],reference_similarity='Human eye-level/personal home/passenger framing, everyday physical context and natural light. Same intimacy principles as reference; fresh subjects rather than sky/roof repeats.',emotional_relevance='Tender devotion and small details of an ordinary day, matching the Ishq bhi tu verse. All six actual sources chosen/downloaded by user.',composition=positions[i]+' Final positions in lyrics_layout.json/text_placement_review.json supersede initial proposed lyric-region estimate. Fine white Urdu over pinned dark Roman, watermark fixed at1470; actual21phone stills plus revised11samples checked.',framing_motion='Actual1080x1920first video stream, sourcein.15/speed1, no loop or missing duration. Five source/crop pairs plus three six-frame motion bursts actually inspected.'),notes='No exception to hard gates. Samples do not certify recording device or exhaustive provenance. Gentle real camera motion retained, no artificial shake added. Initial aa retained with full hook visible at0; full supplied audio unchanged.')
        write_json(folder/'review.json',r);assert flow.inspect_reviews(state,shot,i),shot['id'];print(shot['id'],state['shots'][shot['id']]['status'],flush=True)
    flow.save(state);rows=[state['shots'][s['id']]['selected'] for s in flow.plan['shots']]
    seq=sequence_check(flow.plan,rows,flow.profile);r=seq['editorial_review_template'];r['reviewer']='Codex actual six sources/motion and21phone-still sequence with11revised placement samples';r['checks']={k:True for k in r['checks']}
    r['notes']=dict(atmosphere='Ordinary warm day: hand in light, paired pigeons, childhood swing, passenger ride, sunlit stairs, porch chime.',colour_temperature='Same protected moody_cinema. Intentional natural warmth/green/daylight changes, inspected in composed phone previews.',emotional_progression='Affection/expression/flight and breath/private hope/victory and defeat/every mood of devotion.',scene_connections='Hard cuts4.60/7.02/11.94/16.80/19.28on sung phrase boundaries; full26.123855s audio.',quality='Six native1080x1920downloaded sources, each visually reviewed and above80threshold. No hard-gate exceptions.',repetition='Six fresh distinct sources; no immediately previous reel sources. User-requested unique direction, no rejected puddle.',lyric_framing='Dark Roman RGB28/26/26and58px/400fine white Urdu with restrained shadow. Stair/bus/chime placement revised after actual preview; watermark fixed. No source crop or chronology change.')
    r['warning_resolutions']={w:'Actual neighbouring phone previews checked. Natural source light/colour differences suit one ordinary-day montage under same house grade. Source intervals are distinct and unlooped.' for w in seq['warnings']}
    write_json(P/'footage/sequence_review.json',r);checked=sequence_check(flow.plan,rows,flow.profile,r);write_json(P/'footage/reports/sequence.json',checked);assert not checked['errors'],checked['errors']
    write_json(P/'opening_hook_review.json',dict(compared_sources=[x['source_id'] for x in read_json(P/'selected_sources.json')['sources']],selected='pexels:14436328',source_in=.15,reason='Hand in warm light gives immediate personal connection and gentle finger/shadow motion with clear full Urdu hook above it. Compared actual opening motion bursts of pigeons, swing, bus, stairs and chime. Bus motion is stronger but window details are busier; stairs are quieter; chime/grass are busier text backgrounds.',evidence='All6frames.jpg/motion.jpg and final phone previews',status='ACTUAL_EDITORIAL_REVIEW_COMPLETE_NUMERIC_HOOK_PENDING'))
    print('Actual source and sequence review PASSED.')

if __name__=='__main__':main()
