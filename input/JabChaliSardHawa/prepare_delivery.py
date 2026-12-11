from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
qa=(ROOT/'engine/qa_tu_bhi_tadpe.py').read_text(encoding='utf-8').replace('TuBhiTadpe','JabChaliSardHawa').replace('duration=16.603673','duration=26.495374').replace("'frames499'","'frames795'")
qa=re.sub(r'times=\[.*?\];frames=\[\]', 'times=[0,1.5,3.5,4.6,7,8.966667,9.033333,12,14.566667,14.666667,16.7,18.966667,19.066667,21,22.8,24.5,(expected-1)/30];frames=[]',qa)
qa=re.sub(r'for base in \[.*?\]', 'for base in [0,270,439,571]',qa)
qa=qa.replace('still_16.57.jpg','still_26.47.jpg').replace('sunset-boat to bonfire','Ganges boat to leafy lamp street')
(ROOT/'engine/qa_jab_chali_sard_hawa.py').write_text(qa,encoding='utf-8')
fix=(ROOT/'engine/fix_mohabbat_ki_raahon_colour_tags.py').read_text(encoding='utf-8').replace('MohabbatKiRaahon','JabChaliSardHawa')
(ROOT/'engine/fix_jab_chali_sard_hawa_colour_tags.py').write_text(fix,encoding='utf-8')
delivery=(ROOT/'engine/deliver_mohabbat_ki_raahon.py').read_text(encoding='utf-8').replace('MohabbatKiRaahon','JabChaliSardHawa').replace('mohabbat_ki_raahon','jab_chali_sard_hawa').replace('NightFlame','SardHawa').replace('mohabbat_2pass','sard_hawa_2pass').replace("(18.5,'JabChaliSardHawa_cover2_ganga_DILLAGI.jpg')","(22.8,'JabChaliSardHawa_cover2_ganges.jpg')").replace('cover1_diyas','cover1_lamps')
(ROOT/'engine/deliver_jab_chali_sard_hawa.py').write_text(delivery,encoding='utf-8')
cap=P/'Captions';cap.mkdir(exist_ok=True)
credit='Poetry: Josh Malihabadi. Downloaded recording performer/version: unverified.\nFootage via Pexels: Raaj Ugar, Thanzeena Husain, TheLadOfAlps and Gaurav Rajit Maurya.\nVideo edit: @scenebysahil'
ig='Kuch yaadein hawa ke saath laut aati hain.\n\nJab chali sard hawa, main ne tujhe yaad kiya.\n\nWarm street lamps, a rainy night and quiet boats carry a memory that stays. Save this for an evening when someone comes to mind.\n\n'+credit+'\n\n#JabChaliSardHawa #UrduPoetry #GhazalLyrics #JoshMalihabadi #NightAesthetic'
(cap/'Instagram_Reels.txt').write_text('CAPTION — COPY THIS BLOCK\n'+ig+'\nEND CAPTION\n\nPINNED COMMENT\nWhat brings a memory back for you: a place, a song, or the weather?\n\nALT TEXT\nPortrait lyric video with red Roman words and white Urdu: leafy street lamps, rain outside a lit cafe, a shikara at Dal Lake and a distant boat on the Ganges. Fixed @scenebysahil watermark.\n\nPOSTING NOTES — DO NOT PASTE\nRecording singer and version remain unverified. Match the audio credit when posting. Stock footage is credited; no editor-camera claim. Five caption hashtags included.\n',encoding='utf-8')
yt_title='Jab Chali Sard Hawa | Urdu Poetry Lyrics | @scenebysahil'
yt_desc='An evening breeze can bring an old memory back. Jab Chali Sard Hawa with red Roman lyrics and white Urdu, across warm street lamps, night rain and quiet boats. Save this for a reflective evening.\n\n'+credit+'\n\n#JabChaliSardHawa #UrduPoetry #GhazalLyrics'
(cap/'YouTube_Shorts.txt').write_text('TITLE\n'+yt_title+'\n\nDESCRIPTION — COPY THIS BLOCK\n'+yt_desc+'\nEND DESCRIPTION\n\nSTUDIO TAGS\njab chali sard hawa, jab chali sard hava, Urdu poetry, ghazal lyrics, Josh Malihabadi, scenebysahil\n\nPINNED COMMENT\nWhich place reminds you of someone?\n\nPOSTING NOTES — DO NOT PASTE\nRecording performer/version unverified. Select the matching audio credit; do not infer the singer from filename hashtags.\n',encoding='utf-8')
assert len(yt_title)<=100 and len(ig)<=2200 and len(yt_desc)<=5000
assert len(re.findall(r'#\w+',ig))==5 and len(re.findall(r'#\w+',yt_desc))==3
print('QA/delivery adapted with unchanged checks; caption limits validated.')
