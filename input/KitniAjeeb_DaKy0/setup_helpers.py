"""Reuse the implemented upload QA and exact-byte delivery pipeline."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
old=ROOT/'input/NaKhudSamajh_Da18X'
t=(old/'launch_build.py').read_text(encoding='utf-8').replace('qa_na_khud_four.py','qa_kitni_ajeeb_four.py');(P/'launch_build.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/qa_na_khud_four.py').read_text(encoding='utf-8').replace('NaKhudSamajh_Da18X',P.name).replace('duration=16.139274','duration=19.575828')
a=t.index('    times=');b=t.index(';frames=[]',a);t=t[:a]+'    times=[0,.5,1,1.65,2.80,2.90,3.60,4.3,5.7,6.4,7.73,7.83,8.8,9.5,11.2,11.7,12.7,14.35,14.45,15.6,17.1,17.6,18.8,19.35,(expected-1)/30]'+t[b:]
t=t.replace('[0,102,234,393]','[0,86,234,432]').replace('still_16.13.jpg','still_19.57.jpg').replace('warm-lantern-to-sunset','rooftop-crescent-to-gold-birds')
(ROOT/'engine/qa_kitni_ajeeb_four.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/deliver_na_khud_four.py').read_text(encoding='utf-8').replace('NaKhudSamajh_Da18X',P.name).replace('NaKhudSamajhSake_Unsaid','KitniAjeebHai_DifferentHearts').replace('NaKhudSamajh_cover1_sunset','KitniAjeeb_cover1_birds').replace('NaKhudSamajh_cover2_lanterns','KitniAjeeb_cover2_crescent').replace("(14.5,'KitniAjeeb_cover2_crescent.jpg')","(18.95,'KitniAjeeb_cover2_crescent.jpg')")
(ROOT/'engine/deliver_kitni_ajeeb_four.py').write_text(t,encoding='utf-8')
t=(old/'deliver_after_review.py').read_text(encoding='utf-8').replace('deliver_na_khud_four.py','deliver_kitni_ajeeb_four.py').replace('delivery:NaKhudSamajhSake_Unsaid','delivery:KitniAjeebHai_DifferentHearts');(P/'deliver_after_review.py').write_text(t,encoding='utf-8')
for name in ['verify_and_plan_cleanup.py','recycle_verified.ps1']:
 (P/name).write_text((old/name).read_text(encoding='utf-8').replace('NaKhudSamajh_Da18X',P.name),encoding='utf-8')
write_json(P/'synchronization_override.json',dict(version='1.0.0',authorization='make the text show as the lyrics go, with this same typography',user_source_answer='Use four Pinterest clips and upscale',typography='Unchanged ArchivoBlack caps and fine white Allison, sizes/colours/house grade/push/pop/loop/watermark/upload retained.',timing='Each phrase starts with the currently spoken initial word in caps. Its keyword replaces it on that keyword onset. Already-spoken context moves into small left handwriting; right handwriting reveals only already-spoken words with individual .12s opacity pops. No future phrase words revealed early.',evidence='Prompt-free hi/ur word timestamps plus vocal-band onset/level cross-check. Closing chahta/baitha wording follows Urdu agreement and grammar rather than incorrect Hindi jata/beta.'))
write_json(P/'credits.json',dict(poet='UNVERIFIED',performer='UNVERIFIED',recording_version='UNVERIFIED',source_platform='Pinterest user-confirmed library',pin_creator_country_licence='UNVERIFIED',research='Exact phrase web search did not establish reliable original attribution; do not guess Gulzar or another poet/performer.'))
(P/'Captions').mkdir(exist_ok=True)
(P/'Captions/Instagram_Reels.txt').write_text('''CAPTION
The same heart means different things to different people.

Kitni ajeeb hai na yeh duniya…
Some turn away. Someone else is still waiting.

Save this for a feeling you could never explain.

Edit: @scenebysahil

#KitniAjeebHaiNaYeDuniya #KisiKoNafratHaiMujhse #UrduPoetry #UnsaidFeelings #SceneBySahil

PINNED COMMENT
Which stays with you longer: doubt or waiting?

ALT TEXT
Four portrait evening views: birds over gold clouds and a hillside, warm street lamps with flying birds, warm string lights above a quiet street, and a rooftop crescent above wires and plants. Bold Roman words and fine white handwriting appear with the spoken recording.

PRIVATE POSTING NOTES
Complete19.575828-second supplied audio. Poet, performer, original composition, recording version and rights unverified. Pinterest creators, pin URLs, countries and licences unknown. Do not claim personal filming or Indian locations. Four native720x1280 clips upscaled with current explicit user approval. No publishing performed.
''',encoding='utf-8')
(P/'Captions/YouTube_Shorts.txt').write_text('''TITLE
Kitni Ajeeb Hai Na Ye Duniya | Kisi Ko Nafrat Hai Mujhse | Poetry Status

DESCRIPTION
The same heart means different things to different people.

Kitni Ajeeb Hai Na Ye Duniya — a reflective poetry edit about love, doubt, trust and waiting, over four quiet evening views of birds, lamps, string lights and a rooftop crescent.

Save this for a feeling you could never explain.

Edit: @scenebysahil
Poet and performer of the supplied recording remain unverified.

#KitniAjeebHaiNaYeDuniya #UrduPoetry #UnsaidFeelings

STUDIO TAGS
kitni ajeeb hai na ye duniya,kisi ko nafrat hai mujhse,koi pyar kar baitha hai,koi intezar kar baitha hai,Urdu poetry,poetry status,trust and waiting,scenebysahil

PINNED COMMENT
Which stays with you longer: doubt or waiting?

PRIVATE POSTING NOTES
Full19.575828-second recording without trimming or audio fade. Original writer, performer, version and rights unverified. Pinterest pin URLs, creators, countries and licences unknown. No invented poet, singer, filming or location credit. No publishing performed.
''',encoding='utf-8')
print('QA, captions, guarded launch and delivery helpers prepared.',flush=True)
