"""Adapt existing QA and delivery helpers for the exact one-shot reel."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json
old=ROOT/'input/TujheSochen_DgIvB'
t=(ROOT/'engine/qa_tujhe_sochen.py').read_text(encoding='utf-8').replace('TujheSochen_DgIvB',P.name).replace('duration=20.876145','duration=11.263').replace('still_20.87.jpg','still_11.23.jpg')
a=t.index('    times=');b=t.index(';frames=[]',a)
t=t[:a]+'    times=[0,.2,.5,1.4,2.23,2.30,3.36,3.43,3.77,3.83,4.20,4.27,4.57,4.63,6.27,6.33,6.43,6.50,6.97,7.03,7.40,7.47,8.,8.07,8.40,8.47,8.57,8.63,9.8,10.85,11.,11.1,(expected-1)/30]'+t[b:]
t=t.replace('[0,264,410,570]','[0,90,180,270]').replace('Intentional orange-moon-to-lakeside-fire hard cut; opening words return during final.20s','One continuous rainshot, no scene cuts; opening words return during final.20s')
(ROOT/'engine/qa_main_usko.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/deliver_tujhe_sochen.py').read_text(encoding='utf-8').replace('TujheSochen_DgIvB',P.name).replace('TujheSochen_SleeplessNights','MainUskoAansuon_RainMemories').replace('TujheSochen_cover1_bonfire','MainUsko_cover1_rain').replace('TujheSochen_cover2_moon','MainUsko_cover2_lamplight').replace("(17.1,'MainUsko_cover2_lamplight.jpg')","(8.63,'MainUsko_cover2_lamplight.jpg')")
(ROOT/'engine/deliver_main_usko.py').write_text(t,encoding='utf-8')
t=(old/'verify_word_timing.py').read_text(encoding='utf-8').replace('render_tujhe_sochen.py','render_main_usko.py').replace('[1.,2.2,3.2,6.4,8.8,12.7,15.6,18.8,(m.N-1)/30]','[1.,2.2,3.2,4.4,6.4,7.4,8.8,10.8,(m.N-1)/30]')
(P/'verify_word_timing.py').write_text(t,encoding='utf-8')
(P/'Captions').mkdir(exist_ok=True)
notes='Full supplied recording retained. Poetry by Waseem Barelvi, cross-checked with Rekhta/Mera Kiya p165: https://www.rekhta.org/couplets/main-us-ko-aansuon-se-likh-rahaa-huun-waseem-barelvi-couplets?lang=ur . Recording reciter/version and background music unverified. Footage from user-selected Pinterest library; pin URL, creator, location and licence unverified. Do not claim personal filming or Indian location. Single720x1280source upscaled to1080x1920 at0.885playback speed under current finalapproval after disclosure. No publishing performed.'
(P/'Captions/Instagram_Reels.txt').write_text('''CAPTION
Some feelings can only be written in tears.

Main usko aansuon se likh raha hoon...

A quiet Waseem Barelvi shayari edit, held in the rain.
Save this for a rainy night.

Poetry: Waseem Barelvi
Edit: @scenebysahil

#MainUskoAansuonSe #WaseemBarelvi #UrduShayari #RainyNight #SceneBySahil

PINNED COMMENT
What does this rain remind you of?

ALT TEXT
One uninterrupted night view of falling rain beside a warmly lit tree, with overhead wires below a blue sky. Roman words and white handwriting follow the recitation.

PRIVATE POSTING NOTES
'''+notes+'\n',encoding='utf-8')
(P/'Captions/YouTube_Shorts.txt').write_text('''TITLE
Main Usko Aansuon Se Likh Raha Hoon | Waseem Barelvi Shayari

DESCRIPTION
Some feelings can only be written in tears.

A quiet edit of Waseem Barelvi's shayari, with a single warm-lit night-rain scene and words following the recitation.
Save this for a rainy night.

Poetry: Waseem Barelvi
Edit: @scenebysahil

#WaseemBarelvi #UrduShayari #MainUskoAansuonSe

STUDIO TAGS
main usko aansuon se likh raha hoon,waseem barelvi shayari,ke mere baad koi padh na paye,urdu poetry,rain shayari,scene by sahil

PINNED COMMENT
What does this rain remind you of?

PRIVATE POSTING NOTES
'''+notes+'\n',encoding='utf-8')
write_json(P/'credits.json',dict(poet='Waseem Barelvi',poetry_source='https://www.rekhta.org/couplets/main-us-ko-aansuon-se-likh-rahaa-huun-waseem-barelvi-couplets?lang=ur',reciter='UNVERIFIED',recording_version='UNVERIFIED',background_music='UNVERIFIED',footage_platform='User-confirmed Pinterest',creator='UNVERIFIED',country='UNVERIFIED',licence='UNVERIFIED',editor='@scenebysahil'))
print('QA, delivery, word timing and caption helpers ready.')
