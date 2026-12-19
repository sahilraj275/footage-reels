from pathlib import Path
import sys, subprocess
P=Path(__file__).resolve().parent
marker='# First three selected after inspection:'
prefix=(P/'pinterest_preview_v3.py').read_text(encoding='utf-8').split(marker)[0]
old=(P/'pinterest_preview_v2.py').read_text(encoding='utf-8')
tail=marker+old.split(marker,1)[1]
tail=tail.replace("(1,8.8,13.65,1.,'Moon beside a balcony'),(2,13.65,20.876145,1.,'Warm garden fairy lights')", "(1,8.8,13.65,1.,'Night birds above a balcony'),(2,13.65,20.876145,1.,'Orange moon over a garden')")
tail=tail.replace('User rejected first3stockshots and explicitly requested only Pinterest library shots with new preview. Preview scope only.', 'User requests replacing only shots2and3 due repeated use. Keep exact lakeside-bonfire opener. Pinterest-only preview scope; no final render.')
tail=tail.replace('Rejected; retained in parent directory', 'PriorPinterestv2shots2and3 rejected for repeated use; preserved in siblingpinterest_v2. Shot1SHA/sourcein/speed/duration unchanged.')
tail=tail.replace('Moon/balcony offers personal framing and a restrained follow-up. Garden lights close in a warm private setting. Night birds have strong movement but an overwhelmingly black frame, so not selected.', 'Replacements chosen after actual context inspection and collection delivery-history audit. Night birds have visible flock movement over a warm-lit balcony; orange moon is a calm garden-wall closer. Both have zero recorded collection delivery uses. Dark car-window candidate not selected. Preserve original bonfire opener.')
tail=tail.replace('no final lyric overlay, grade or animation decision.', 'no final lyric overlay, grade or animation decision. Replacement scene exposure is dark and requires actual composed/encoded production review; no quality waiver inferred.')
tail=tail.replace('Actual3context samples and5firstsecond samples of4sources inspected.', 'Actual3context samples of4candidates inspected; priorv2firstsecond comparison retained for bonfire/nightbirds only.')
# Freeze the opener against the preceding preview before generating artifacts.
tail=tail.replace("audio=Path.home()/'Downloads/DgIvBUWz6xk.mp3'", "assert chosen[0] == read_json(P.parent/'pinterest_v2/shot_preview.json')['shots'][0], 'Opener must remain identical'\nassert not sources[1]['usage_history'] and not sources[2]['usage_history']\naudio=Path.home()/'Downloads/DgIvBUWz6xk.mp3'")
(P/'pinterest_preview_v3.py').write_text(prefix+tail,encoding='utf-8')
subprocess.run([sys.executable,str(P/'pinterest_preview_v3.py')],check=True)
