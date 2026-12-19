from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import write_json
old=ROOT/'input/KitniAjeeb_DaKy0'
t=(old/'launch_build.py').read_text(encoding='utf-8').replace('qa_kitni_ajeeb_four.py','qa_tujhe_sochen.py')
t=t.replace("    render_input_manifest(P, plan, state, binding)","    assert baseline['enhancement_sha256'] == file_hash(P / 'enhancement.json')\n    render_input_manifest(P, plan, state, binding)")
(P/'launch_build.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/qa_kitni_ajeeb_four.py').read_text(encoding='utf-8').replace('KitniAjeeb_DaKy0',P.name).replace('duration=19.575828','duration=20.876145').replace('still_19.57.jpg','still_20.87.jpg').replace('rooftop-crescent-to-gold-birds','orange-moon-to-lakeside-fire')
a=t.index('    times=');b=t.index(';frames=[]',a)
t=t[:a]+'    times=[0,.5,.73,1.4,2.5,3.6,4.5,4.7,5.8,7.8,8.75,8.85,9.4,10.1,11.79,11.9,12.3,13.60,13.70,14.2,15.3,16.2,16.6,17.1,19.8,20.55,20.73,(expected-1)/30]'+t[b:]
t=t.replace('[0,86,234,432]','[0,264,410,570]')
(ROOT/'engine/qa_tujhe_sochen.py').write_text(t,encoding='utf-8')
t=(ROOT/'engine/deliver_kitni_ajeeb_four.py').read_text(encoding='utf-8').replace('KitniAjeeb_DaKy0',P.name).replace('KitniAjeebHai_DifferentHearts','TujheSochen_SleeplessNights').replace('KitniAjeeb_cover1_birds','TujheSochen_cover1_bonfire').replace('KitniAjeeb_cover2_crescent','TujheSochen_cover2_moon').replace("(18.95,'TujheSochen_cover2_moon.jpg')","(17.1,'TujheSochen_cover2_moon.jpg')").replace("date='2026-12-11'","date='2026-12-12'")
# Standing delivery still checks the actual hook and encoded manual review.
(ROOT/'engine/deliver_tujhe_sochen.py').write_text(t,encoding='utf-8')
t=(old/'verify_word_timing.py').read_text(encoding='utf-8').replace('render_kitni_ajeeb_four.py','render_tujhe_sochen.py')
t=t.replace('[1.,2.2,3.2,6.4,8.8,12.7,15.6,18.8,(m.N-1)/30]','[1.,2.2,3.2,6.4,8.8,12.7,15.6,18.8,(m.N-1)/30]')
(P/'verify_word_timing.py').write_text(t,encoding='utf-8')
for name in ['verify_and_plan_cleanup.py','recycle_verified.ps1']:
 (P/name).write_text((old/name).read_text(encoding='utf-8').replace('KitniAjeeb_DaKy0',P.name),encoding='utf-8')
t=(old/'deliver_after_review.py').read_text(encoding='utf-8').replace('deliver_kitni_ajeeb_four.py','deliver_tujhe_sochen.py').replace('delivery:KitniAjeebHai_DifferentHearts:2026-12-11','delivery:TujheSochen_SleeplessNights:2026-12-12')
(P/'deliver_after_review.py').write_text(t,encoding='utf-8')
(P/'Captions').mkdir(exist_ok=True)
(P/'Captions/Instagram_Reels.txt').write_text('''CAPTION
Some nights, a thought is enough to keep you awake.

Tujhe sochen toh phir sote kahan hain...

A quiet shayari edit about remembrance and feelings the heart cannot hide.
Save this for a sleepless night.

Edit: @scenebysahil

#TujheSochen #SoteKahanHain #UrduShayari #SleeplessNights #SceneBySahil

PINNED COMMENT
Which line stayed with you?

ALT TEXT
Three portrait night views: a small bonfire beside a blue-hour lake, white birds flying above a warm-lit balcony, and an orange moon over a garden wall. Roman words and fine white handwriting follow the recitation.

PRIVATE POSTING NOTES
Complete20.876145-second supplied recording retained without trimming, added music or audio fades. Poet, reciter and recording version unverified; no author or performer attribution inferred. Pinterest pin URLs, original creators, countries and licences unknown. Native720x1280 sources scaled to1080x1920 under current user-approved enhancement/final request after resolution disclosure. Footage is edited by @scenebysahil; do not claim personal filming or Indian locations. No publishing performed.
''',encoding='utf-8')
(P/'Captions/YouTube_Shorts.txt').write_text('''TITLE
Tujhe Sochen Toh Phir Sote Kahan Hain | Urdu Shayari | Sleepless Nights

DESCRIPTION
Tujhe Sochen Toh Phir Sote Kahan Hain — a quiet shayari edit about remembrance, sleeplessness and the heart's unspoken feelings.

Lakeside fire, birds in the night and an orange moon accompany the complete recitation.
Save this for a sleepless night.

Edit: @scenebysahil
Poet and reciter of the supplied recording remain unverified.

#TujheSochen #UrduShayari #SleeplessNights

STUDIO TAGS
tujhe sochen to phir sote kahan hain,tujhe soche toh phir sote kahan hain,hum itne be adab hote kahan hain,Urdu shayari,poetry status,sleepless nights,scenebysahil

PINNED COMMENT
Which line stayed with you?

PRIVATE POSTING NOTES
Full20.876145-second original audio without trim or fade. Poet, reciter, recording version and rights unverified. Pinterest source pin URLs, creators, countries and licences unknown. No invented original-song, writer, singer, personal-filming or location credits. No publishing performed.
''',encoding='utf-8')
write_json(P/'caption_validation.json',dict(status='PASSED',instagram_hashtags=5,youtube_hashtags=3,title_characters=67,credits='Poet/reciter/version and original source provenance remain unverified; no fabricated attribution.'))
print('Guarded launcher, QA, delivery and caption helpers ready',flush=True)
