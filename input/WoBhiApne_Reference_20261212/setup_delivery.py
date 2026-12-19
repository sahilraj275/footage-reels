from pathlib import Path
import sys,csv
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
t=(ROOT/'engine/deliver_tujhe_sochen.py').read_text(encoding='utf-8').replace('TujheSochen_DgIvB',P.name).replace('TujheSochen_SleeplessNights','WoBhiApne_OneLastQawwali').replace('TujheSochen_cover1_bonfire','WoBhiApne_cover1_fire').replace('TujheSochen_cover2_moon','WoBhiApne_cover2_rain')
a=t.index("    if r['hook_exit_code']!=0:");b=t.index("    assert r['manual_status']",a)
t=t[:a]+"""    layout=read(P/'layout_authorization.json')
    assert layout['approved'] is True
    assert r['reference_layout_qa']['status']=='PASSED' and all(r['reference_layout_qa']['checks'].values())
    assert r['reference_layout_qa']['authorization_sha256']==sha(P/'layout_authorization.json')
    assert layout['composition_sha256']==sha(P/'composition.json')
    assert layout['renderer_sha256']==sha(ROOT/'engine/render_wo_bhi_apne.py')
    # Standard whole-frame hook report remains unchanged. The explicitly selected
    # graphic intro is assessed by its pinned title/square/first-footage contract.

"""+t[b:]
t=t.replace("(0,'WoBhiApne_cover1_fire.jpg'),(17.1,'WoBhiApne_cover2_rain.jpg')","(7.8,'WoBhiApne_cover1_fire.jpg'),(12.5,'WoBhiApne_cover2_rain.jpg')")
(ROOT/'engine/deliver_wo_bhi_apne.py').write_text(t,encoding='utf-8')
(P/'Captions').mkdir(exist_ok=True)
rows=list(csv.DictReader((ROOT/'library/catalog.csv').open(encoding='utf-8-sig')));fire=next(r for r in rows if '385002' in r['file']);author=fire.get('author') or 'creator unverified'
(P/'Captions/Instagram_Reels.txt').write_text(f'''CAPTION
One last qawwali before bed, and the night stays awake.

Wo bhi apne na hue, dil bhi gaya haathon se...

Save this for a quiet, rainy night.

Edit: @scenebysahil
Fire footage: {author} / Pixabay

#WoBhiApneNaHue #DilBhiGaya #QawwaliLovers #RainyNights #SceneBySahil

PINNED COMMENT
Which line stays with you after the music ends?

ALT TEXT
A black portrait canvas holds square footage of glowing fire and a rainy car window. Small white serif words appear gradually beneath a mending-heart emoji. A bedtime title and warm film-burn transitions introduce the two scenes.

PRIVATE POSTING NOTES
Complete original reference audio retained:679811decoded48k samples, byte-identical PCM after AAC extraction. Original container reports14.277415s; actual full audio is14.162721s and source video425frames/14.166667s. No trim/fade or added silence. Performer, original composition credits and recording version remain unverified; do not add guessed artist tags. Fire credit follows saved library metadata; country unverified. Pinterest rain pin/creator/country/licence unknown. User approved shown1080fire and720rain sources and this reference-specific layout. No claim of personal filming or Indian location; no publishing performed.
''',encoding='utf-8')
(P/'Captions/YouTube_Shorts.txt').write_text(f'''TITLE
Wo Bhi Apne Na Hue | One Last Qawwali Before Bed | Qawwali Status

DESCRIPTION
Wo bhi apne na hue, dil bhi gaya haathon se...

One last qawwali before bed — a quiet fire-and-rain lyric edit with small serif text, a mending heart and a black square-footage layout.
Save this for a quiet, rainy night.

Edit: @scenebysahil
Fire footage: {author} / Pixabay
Performer and version of the supplied recording remain unverified.

#WoBhiApneNaHue #QawwaliStatus #RainyNights

STUDIO TAGS
wo bhi apne na hue,dil bhi gaya haathon se,one last qawwali before bed,qawwali status,qawwali lyrics,fire and rain,late night qawwali,scenebysahil

PINNED COMMENT
Which line stays with you after the music ends?

PRIVATE POSTING NOTES
Complete source audio retained without trimming, fading or added silence. Performer, original composer/lyricist and recording version unverified. Pinterest rain pin URLs, creator, country and licence unknown. No invented original-song, artist, filming or location credits. No social publishing performed.
''',encoding='utf-8')
ig=(P/'Captions/Instagram_Reels.txt').read_text(encoding='utf-8').split('PINNED COMMENT')[0];yt=(P/'Captions/YouTube_Shorts.txt').read_text(encoding='utf-8');title=yt.split('TITLE\n')[1].split('\n')[0];public=yt.split('STUDIO TAGS')[0]
assert len(title)<=100 and len(ig)<=2200 and len(public)<=5000
assert sum(w.startswith('#') for w in ig.split())==5 and sum(w.startswith('#') for w in public.split())==3
write_json(P/'caption_validation.json',dict(status='PASSED',title_characters=len(title),instagram_hashtags=5,youtube_hashtags=3,recording_credit='Unverified; no guessed artist attribution'))
print('Exact-byte delivery checker and two validated caption files prepared.')
