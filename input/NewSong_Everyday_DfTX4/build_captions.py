"""Generate this reel's two caption files using the shared validated format."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from build_caption_pack import render,suggest
row=dict(folder='Saiyaara_YaadonKeTaare',project=P.name,primary_keyword='Saiyaara',
 hook='kuch yaadein roz ki jagahon mein reh jaati hain.',
 ig_search='Saiyaara lyrics — Yaadon ke taare tootenge kaise 🤍',
 feeling='Meaning: how do you let go of the memories and days you shared? A familiar train ride, birds by the river, rain outside a café and a warm chai stall bring it all back.',
 cta='Save this for an evening when an ordinary place brings someone to mind.',
 credit='Original composition: Saiyaara (2025). Music: Tanishk Bagchi, Faheem Abdullah and Arslan Nizami. Lyrics: Irshad Kamil.\nVaranasi river footage: Arto Suraj / Pexels. Café footage: Surya Selvi / Pexels. Additional footage via Pexels.',
 ig_hashtags=['#Saiyaara','#YaadonKeTaare','#UrduLyrics','#NostalgicSongs','#EverydayIndia'],
 yt_hashtags=['#Saiyaara','#YaadonKeTaare','#UrduLyrics'],
 yt_open='Saiyaara lyrics — Yaadon ke taare tootenge kaise, with red Roman lyrics and fine white Urdu over everyday Indian scenes.',
 title='Saiyaara Lyrics | Yaadon Ke Taare Tootenge Kaise 🤍',
 tags=['saiyaara lyrics','yaadon ke taare','yaadon ke taare tootenge kaise','saiyara lyrics','saiyaara urdu lyrics','beete dinon ki kholi kitabein','indian everyday moments'],
 pin='Which place brings someone back to mind? One word 👇🤍',
 alt='Vertical lyric reel: a moving Indian train beside green fields under clouds; birds and painted boats at Varanasi; rain outside a Mumbai café window; hands filtering steaming chai at an Indian street stall. Large red Roman words with a fine white Urdu line and a fixed @scenebysahil watermark.',
 notes='Full user-supplied audio retained. Downloaded recording performer/version is unverified; credits above identify the original composition only. Match the audible verse when adding licensed platform music. Post the same reel to Instagram and YouTube Shorts on the same day. Pin the supplied comment after publishing. Stock footage is credited as stock; no claim that the editor filmed it.',
 sources=['https://www.yashrajfilms.com/yrf-alumni/faheem-abdullah','https://www.youtube.com/watch?v=jCVjudmnByk','https://www.pexels.com/video/serene-ganges-riverboats-at-varanasi-sunset-37298724/','https://www.pexels.com/video/cozy-cafe-window-view-with-rain-in-mumbai-33741230/'])
research=[suggest((row['folder'],q,service)) for q in ('saiyaara yaadon ke taare','yaadon ke taare tootenge kaise') for service in ('youtube','google')]
(P/'caption_research.json').write_text(json.dumps(dict(date='2026-12-09',composition_sources=row['sources'],autocomplete=research,recording_artist_version='Unverified'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(P/'caption_metadata.json').write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files,validation=render(row);d=P/'Captions';d.mkdir(exist_ok=True)
for name,text in files.items():
 (d/name).write_text(text,encoding='utf-8')
 assert '\ufffd' not in text
(P/'caption_validation.json').write_text(json.dumps(validation,indent=2)+'\n',encoding='utf-8')
print('Validated two caption files, five IG hashtags, three YT hashtags; original-composition credits only.',flush=True)
