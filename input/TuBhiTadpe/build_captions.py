"""Generate this reel's two caption files using the shared validated format (copy of the Saiyaara builder)."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from build_caption_pack import render,suggest
row=dict(folder='TuBhiTadpe_NightLights',project=P.name,primary_keyword='Tu Bhi Tadpe',
 hook='kuch raatein sirf ek roshni ke sahare guzarti hain.',
 ig_search='Tu bhi tadpe lyrics — tera dil na lage 🤍',
 feeling='Meaning: may you ache the way I ache; may your heart find no rest. A bonfire, rain under a street lamp, a lamp through leaves, fairy lights, a night street and a lone boat at sunset carry the longing.',
 cta='Save this for a night when one light is all that is left.',
 credit='Song title, singer and composer: unverified (audio supplied by the user from an Instagram clip). Add the correct original-audio credit when posting.\nBonfire, rain-lamp, fairy-light, night-street and sunset-boat footage via Pexels. Lamp-and-leaves footage: NickyPe / Pixabay.',
 ig_hashtags=['#TuBhiTadpe','#UrduLyrics','#PunjabiLyrics','#NightAesthetic','#SadSongs'],
 yt_hashtags=['#TuBhiTadpe','#UrduLyrics','#NightAesthetic'],
 yt_open='Tu bhi tadpe, jive main tadpan — red Roman lyrics and fine white Urdu over night lights, rain and a sunset boat.',
 title='Tu Bhi Tadpe Lyrics | Tera Dil Na Lage 🤍',
 tags=['tu bhi tadpe lyrics','tera dil na lage','jive main tadpan','urdu lyrics reel','night aesthetic lyrics','sad punjabi lyrics','main mar jaan lyrics'],
 pin='Who does this song remind you of? One word 👇🤍',
 alt='Vertical lyric reel: a bonfire throwing sparks at night; heavy rain under a street lamp seen from a balcony; a lamp glowing behind orange leaves; palm trees wrapped in fairy lights at dusk; an Indian night street with auto-rickshaws; a lone boat on a lake at sunset. Large red Roman words with a white Urdu line and a fixed @scenebysahil watermark.',
 notes='Full user-supplied audio retained. Song identity, performer and version are UNVERIFIED; do not invent a credit. On Instagram, attach the matching original audio from the library if available. Post the same reel to Instagram and YouTube Shorts on the same day. Pin the supplied comment after publishing. Stock footage is credited as stock; no claim that the editor filmed it.',
 sources=['https://www.pexels.com/video/vibrant-outdoor-bonfire-under-night-sky-32271707/','https://www.pexels.com/video/heavy-rainfall-on-city-street-at-night-35675329/','https://pixabay.com/videos/id-191441/','https://www.pexels.com/video/palm-trees-decorated-with-twinkling-lights-at-dusk-34658520/','https://www.pexels.com/video/bustling-night-street-in-urban-india-34759747/','https://www.pexels.com/video/tranquil-lake-boat-at-sunset-35403119/'])
research=[suggest((row['folder'],q,service)) for q in ('tu bhi tadpe','tera dil na lage lyrics') for service in ('youtube','google')]
(P/'caption_research.json').write_text(json.dumps(dict(date='2026-12-09',footage_sources=row['sources'],autocomplete=research,recording_artist_version='Unverified',song_identity='Unverified'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(P/'caption_metadata.json').write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files,validation=render(row);d=P/'Captions';d.mkdir(exist_ok=True)
for name,text in files.items():
 (d/name).write_text(text,encoding='utf-8')
 assert '�' not in text
(P/'caption_validation.json').write_text(json.dumps(validation,indent=2)+'\n',encoding='utf-8')
print('Validated two caption files; song identity unverified.',flush=True)
