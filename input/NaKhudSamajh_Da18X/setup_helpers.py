"""Adapt existing QA/delivery helpers for this composition without altering house style."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
old=ROOT/'input/NewGhazal_DgxdL'
t=(old/'launch_build.py').read_text(encoding='utf-8').replace('qa_new_ghazal_library8.py','qa_na_khud_four.py');(P/'launch_build.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/qa_new_ghazal_library8.py').read_text(encoding='utf-8').replace('NewGhazal_DgxdL',P.name).replace('duration=36.805034','duration=16.139274')
a=t.index('    times=');b=t.index(';frames=[]',a)
t=t[:a]+'    times=[0,.5,1,1.35,3.35,3.45,5.35,7.75,7.85,10.1,13.05,13.15,14.5,15.9,(expected-1)/30]'+t[b:]
t=t.replace('[0,90,270,420,570,698,840,933]','[0,102,234,393]').replace('tile=6x8','tile=6x4').replace('still_36.80.jpg','still_16.13.jpg').replace('Intentional courtyard-to-gold-cloud-birds hard cut','Intentional warm-lantern-to-sunset hard cut')
(ROOT/'engine/qa_na_khud_four.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/deliver_new_ghazal_library8.py').read_text(encoding='utf-8').replace('NewGhazal_DgxdL',P.name).replace('JabChaliSardHawa_HumkoGham','NaKhudSamajhSake_Unsaid').replace('JabChaliSardHawa_cover1_birds','NaKhudSamajh_cover1_sunset').replace('HumkoKiskeGham_cover2_courtyard','NaKhudSamajh_cover2_lanterns').replace("(34.5,'NaKhudSamajh_cover2_lanterns.jpg')","(14.5,'NaKhudSamajh_cover2_lanterns.jpg')")
(ROOT/'engine/deliver_na_khud_four.py').write_text(t,encoding='utf-8')
t=(old/'deliver_after_review.py').read_text(encoding='utf-8').replace('deliver_new_ghazal_library8.py','deliver_na_khud_four.py').replace('delivery:JabChaliSardHawa_HumkoGham','delivery:NaKhudSamajhSake_Unsaid');(P/'deliver_after_review.py').write_text(t,encoding='utf-8')
for name in ['verify_and_plan_cleanup.py','recycle_verified.ps1']:
 (P/name).write_text((old/name).read_text(encoding='utf-8').replace('NewGhazal_DgxdL',P.name),encoding='utf-8')
write_json(P/'credits.json',dict(recording_performer='UNVERIFIED',poet='UNVERIFIED',composition='UNVERIFIED',version='UNVERIFIED',source_platform='Pinterest user-confirmed library',pin_urls='UNVERIFIED',country='UNVERIFIED',licence='UNVERIFIED',research='Exact Roman phrase web search returned no reliable attribution. Do not credit a guessed poet or singer.'))
(P/'Captions').mkdir(exist_ok=True)
(P/'Captions/Instagram_Reels.txt').write_text('''CAPTION
Some feelings never find the right words.

Na khud samajh sake… na tujhe samjha sake.
An evening of birds, fading skies and quiet lights.

Save this for the words you could never say.

Edit: @scenebysahil

#NaKhudSamajhSake #UnsaidFeelings #UrduPoetry #HeartbreakPoetry #SceneBySahil

PINNED COMMENT
Which is harder: understanding a feeling or putting it into words?

ALT TEXT
Four portrait views: birds crossing a crimson sunset over water, pigeons on an everyday roof beneath hazy hills, a moon beside a glass balcony, and warm canopy lanterns with green trees. Bold Roman words are paired with fine white handwriting.

PRIVATE POSTING NOTES
Complete16.14-second supplied recording. Poet, performer, composition, recording version and rights status unverified. Pinterest pin URLs, original creators, locations and licences unknown. No claim of filming these scenes or an Indian location. Native720x1280 sources upscaled with explicit current user approval. No publishing performed.
''',encoding='utf-8')
(P/'Captions/YouTube_Shorts.txt').write_text('''TITLE
Na Khud Samajh Sake | Unsaid Feelings | Poetry Status

DESCRIPTION
Some feelings never find the right words.

Na Khud Samajh Sake — a quiet poetry edit over birds at sunset, an everyday roof, a moonlit balcony and warm evening lanterns.

Save this for the words you could never say.

Edit: @scenebysahil
Poet and performer of the supplied recording remain unverified.

#NaKhudSamajhSake #UrduPoetry #UnsaidFeelings

STUDIO TAGS
na khud samajh sake,na tujhe samjha sake,na pa sake na bhula sake,unsaid feelings,poetry status,Urdu poetry,heartbreak poetry,scenebysahil

PINNED COMMENT
Which is harder: understanding a feeling or putting it into words?

PRIVATE POSTING NOTES
Full16.139274-second audio without trim or fade. Recording version, poet, performer and rights unverified. Pinterest source creators, pin URLs, countries and licences unknown. Do not invent music or filming credits. No publishing performed.
''',encoding='utf-8')
print('QA, guarded launch, captions and exact-byte delivery helpers ready.')
