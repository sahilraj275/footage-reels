from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json
old=ROOT/'input/MainUskoAansuon_DaWta0'
t=(ROOT/'engine/qa_main_usko.py').read_text(encoding='utf-8').replace('MainUskoAansuon_DaWta0',P.name).replace('duration=11.263','duration=18.554150').replace('still_11.23.jpg','still_18.53.jpg')
a=t.index('    times=');b=t.index(';frames=[]',a)
t=t[:a]+'    times=[0,.2,.5,1.5,2.23,2.30,3.20,3.27,3.43,3.5,3.87,3.93,6.17,6.23,7.70,7.77,8.60,8.67,8.80,8.87,9.4,9.47,10.47,10.53,10.80,10.87,11.13,11.20,11.70,11.77,12.50,12.57,12.93,13.,13.37,13.43,14.37,14.43,14.83,14.90,14.97,15.03,15.33,15.4,16.5,18.2,18.37,(expected-1)/30]'+t[b:]
t=t.replace('[0,90,180,270]','[0,186,315,402]').replace('One continuous rainshot, no scene cuts; opening words return during final.20s','Four approvedsources/cuts6.2/10.5/13.4; opening words return during final.20s')
(ROOT/'engine/qa_yaadein_pagal.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/deliver_main_usko.py').read_text(encoding='utf-8').replace('MainUskoAansuon_DaWta0',P.name).replace('MainUskoAansuon_RainMemories','YaadeinPagal_LonelyNights').replace('MainUsko_cover1_rain','Yaadein_cover1_rain').replace('MainUsko_cover2_lamplight','Yaadein_cover2_moonlight').replace("(8.63,'Yaadein_cover2_moonlight.jpg')","(16.5,'Yaadein_cover2_moonlight.jpg')")
(ROOT/'engine/deliver_yaadein_pagal.py').write_text(t,encoding='utf-8')
t=(old/'verify_word_timing.py').read_text(encoding='utf-8').replace('render_main_usko.py','render_yaadein_pagal.py').replace('[1.,2.2,3.2,4.4,6.4,7.4,8.8,10.8,(m.N-1)/30]','[1.,3.5,6.3,9.5,10.6,12.6,13.5,15.5,18.4,(m.N-1)/30]')
(P/'verify_word_timing.py').write_text(t,encoding='utf-8')
t=(old/'launch_final.py').read_text(encoding='utf-8').replace('render_main_usko.py','render_yaadein_pagal.py').replace('qa_main_usko.py','qa_yaadein_pagal.py')
t=t.replace("assert state['shots']['S01']['status']=='APPROVED'","assert all(s['status']=='APPROVED' for s in state['shots'].values())")
t=t.replace("[state['shots']['S01']['selected']]","[state['shots'][s['id']]['selected'] for s in plan['shots']]")
(P/'launch_final.py').write_text(t,encoding='utf-8')
for name in ['verify_and_plan_cleanup.py','recycle_verified.ps1']:
 (P/name).write_text((old/name).read_text(encoding='utf-8').replace('MainUskoAansuon_DaWta0',P.name),encoding='utf-8')
t=(old/'deliver_after_review.py').read_text(encoding='utf-8').replace('deliver_main_usko.py','deliver_yaadein_pagal.py').replace('delivery:MainUskoAansuon_RainMemories:2026-12-12','delivery:YaadeinPagal_LonelyNights:2026-12-12')
(P/'deliver_after_review.py').write_text(t,encoding='utf-8')
(P/'Captions').mkdir(exist_ok=True)
url='https://www.rekhta.org/ghazals/yaaden-paagal-kar-detii-hain-noon-meem-danish-ghazals'
notes='Poetry: Noon Meem Danish, wording crosschecked with Rekhta: '+url+'. Supplied recording reciter/version/background music unverified. Four user-selected Pinterest shots; original creators, pin URLs, country and licence unknown. Do not claim personal filming or India/Islamabad location. Native720x1280sources upscaled to1080delivery after disclosed-source preview and explicitfinalapproval. Full originalaudio retained; no social publishing performed.'
(P/'Captions/Instagram_Reels.txt').write_text('''CAPTION
Some memories get louder after dark.

Yaadein pagal kar deti hain...

Rain, an empty bench and a night that holds on to every conversation.
Save this for a quiet night.

Poetry: Noon Meem Danish
Edit: @scenebysahil

#YaadeinPagalKarDetiHain #NoonMeemDanish #UrduShayari #LonelyNights #SceneBySahil

PINNED COMMENT
Which memory finds you after dark?

ALT TEXT
Warm-lit night rain gives way to an empty bench beneath street lamps, fading sunset clouds above roofs, and a small fire beside moonlit water. Roman words and fine white handwriting follow the recitation.

PRIVATE POSTING NOTES
'''+notes+'\n',encoding='utf-8')
(P/'Captions/YouTube_Shorts.txt').write_text('''TITLE
Yaadein Pagal Kar Deti Hain | Noon Meem Danish Shayari

DESCRIPTION
Some memories get louder after dark.

A quiet Urdu shayari edit about memories, old conversations and lonely nights, told through rain, an empty lamplit bench, fading skies and moonlit water.
Save this for a quiet night.

Poetry: Noon Meem Danish
Edit: @scenebysahil

#YaadeinPagalKarDetiHain #NoonMeemDanish #UrduShayari

STUDIO TAGS
yaadein pagal kar deti hain,yaaden pagal kar deti hain,baatein pagal kar deti hain,raatein pagal kar deti hain,noon meem danish,urdu shayari,lonely nights,scene by sahil

PINNED COMMENT
Which memory finds you after dark?

PRIVATE POSTING NOTES
'''+notes+'\n',encoding='utf-8')
ig=(P/'Captions/Instagram_Reels.txt').read_text(encoding='utf-8');yt=(P/'Captions/YouTube_Shorts.txt').read_text(encoding='utf-8')
caption=ig.split('CAPTION\n')[1].split('\nPINNED COMMENT')[0];title=yt.split('TITLE\n')[1].split('\n\n')[0]
desc=yt.split('DESCRIPTION\n')[1].split('\nSTUDIO TAGS')[0];tags=yt.split('STUDIO TAGS\n')[1].split('\n\n')[0]
assert len(caption)<=2200 and len(title)<=100 and len(desc)<=5000 and len(tags)<=400
assert sum(w.startswith('#') for w in caption.split())==5 and sum(w.startswith('#') for w in desc.split())==3
write_json(P/'caption_validation.json',dict(status='PASSED',instagram_hashtags=5,youtube_hashtags=3,title_characters=len(title),recording_performer='UNVERIFIED'))
write_json(P/'credits.json',dict(poet='Noon Meem Danish',poetry_source=url,reciter='UNVERIFIED',recording_version='UNVERIFIED',background_music='UNVERIFIED',footage_platform='Pinterest',creator='UNVERIFIED',country='UNVERIFIED',licence='UNVERIFIED',editor='@scenebysahil'))
subprocess=__import__('subprocess')
levels=subprocess.run([sys.executable,str(ROOT/'engine/snap_onsets.py'),str(P/'song.mp3'),'--levels','0-2','5.5-7.5','10-11.8','12.8-14.5'],capture_output=True,text=True,check=True)
(P/'vocal_levels.txt').write_text(levels.stdout,encoding='utf-8')
print('Helpers and captions ready.',flush=True)
