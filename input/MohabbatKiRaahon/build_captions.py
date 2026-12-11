"""Generate this reel's two caption files using the shared validated format (copy of the Tu Bhi Tadpe builder)."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from build_caption_pack import render,suggest
row=dict(folder='MohabbatKiRaahon_NightFlame',project=P.name,primary_keyword='Mohabbat Ki Raahon Mein',
 hook='kuch mohabbatein diye ki tarah jalti hain — chup chaap.',
 ig_search='Mohabbat ki raahon mein aakar to dekho lyrics 🤍',
 feeling='Meaning: walk the road of love and see; I live for you, I would give my life for you; I speak and listen only to my heart, because this is love, not a game. Diyas, a balcony at sunset, rain on a night street, a firepit, a lone lamp at dusk and the Ganga at sunset carry the devotion.',
 cta='Save this for someone you would give everything for.',
 credit='Song title, singer and composer of this recording: unverified (audio supplied by the user). The lyric follows the well-known "Tumhe Dillagi" ghazal tradition; add the correct original-audio credit when posting.\nDiya, balcony, night-rain and lamp footage via Pexels. Firepit footage: asifsharif / Pixabay. Ganga sunset footage: CAPTURETHEVIBE / Pixabay.',
 ig_hashtags=['#MohabbatKiRaahon','#UrduLyrics','#UrduPoetry','#NightAesthetic','#Ishq'],
 yt_hashtags=['#MohabbatKiRaahon','#UrduLyrics','#NightAesthetic'],
 yt_open='Mohabbat ki raahon mein aakar to dekho — red Roman lyrics and fine white Urdu over diyas, night rain, fire and the Ganga at sunset.',
 title='Mohabbat Ki Raahon Mein Lyrics | Ishq Hai, Dillagi Nahi 🤍',
 tags=['mohabbat ki raahon mein lyrics','aakar to dekho','tere liye main jiyun','tujh pe hi main jaan doon','ishq hai dillagi nahi','urdu lyrics reel','night aesthetic lyrics'],
 pin='Who would you walk this road for? One name 👇🤍',
 alt='Vertical lyric reel: clay diyas glowing in the dark; a curtain moving at a balcony door at sunset; heavy rain on a night street with shop lights and an approaching car; firepit flames over embers; a lone roadside lamp with a perched bird at dusk; the Ganga at Rishikesh at sunset. Large red Roman words with a white Urdu line and a fixed @scenebysahil watermark.',
 notes='Full user-supplied audio retained. Recording performer and version are UNVERIFIED; do not invent a credit. On Instagram, attach the matching original audio from the library if available. Post the same reel to Instagram and YouTube Shorts on the same day. Pin the supplied comment after publishing. Stock footage is credited as stock; no claim that the editor filmed it.',
 sources=['https://www.pexels.com/video/34579328/','(Pexels balcony clip; page URL not yet supplied, file 12007843)','https://www.pexels.com/video/12518558/','https://pixabay.com/videos/id-385002/','https://www.pexels.com/video/serene-sunset-with-streetlight-silhouette-40818060/','https://pixabay.com/videos/id-371629/'])
research=[suggest((row['folder'],q,service)) for q in ('mohabbat ki raahon mein','ishq hai dillagi nahi lyrics') for service in ('youtube','google')]
(P/'caption_research.json').write_text(json.dumps(dict(date='2026-12-09',footage_sources=row['sources'],autocomplete=research,recording_artist_version='Unverified',song_identity='Probable Tumhe Dillagi ghazal lineage; recording unverified'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(P/'caption_metadata.json').write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files,validation=render(row);d=P/'Captions';d.mkdir(exist_ok=True)
for name,text in files.items():
 (d/name).write_text(text,encoding='utf-8')
 assert '�' not in text
(P/'caption_validation.json').write_text(json.dumps(validation,indent=2)+'\n',encoding='utf-8')
print('Validated two caption files; recording identity unverified.',flush=True)
