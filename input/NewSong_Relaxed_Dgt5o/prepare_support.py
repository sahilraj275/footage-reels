from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
q=(ROOT/'engine/qa_tum_se_hi.py').read_text(encoding='utf-8').replace('TumSeHi_Dgpj',P.name).replace('Tum Se Hi','Kya Yeh Mumkin Hai').replace('duration=35.783356','duration=29.653288')
a=q.index('    times=');b=q.index(';frames=[]',a)
q=q[:a]+"    times=[0,.5,1.9,3,3.8,3.85,5.8,7.45,7.55,9,11.4,11.45,13,15.03,15.13,17,18.85,21,22.59,22.69,25,26.45,28.4,29.333333,(expected-1)/30]"+q[b:]
q=q.replace('[0,118,219,534]','[0,225,453,680]').replace('still_35.77.jpg','still_29.63.jpg').replace('Intentional shore-to-street hard cut','Intentional sea-to-birds hard cut')
(ROOT/'engine/qa_kya_yeh_mumkin.py').write_text(q,encoding='utf-8')
d=(ROOT/'engine/deliver_tum_se_hi.py').read_text(encoding='utf-8').replace('TumSeHi_Dgpj',P.name).replace('TumSeHi_EveningMemories','KyaYehMumkinHai_SunsetHope').replace('TumSeHi','KyaYehMumkinHai').replace('night.jpg','birds.jpg').replace('shore.jpg','sea.jpg').replace('25.8','25.8').replace('2026-12-09','2026-12-10')
(ROOT/'engine/deliver_kya_yeh_mumkin.py').write_text(d,encoding='utf-8')
cap=P/'Captions';cap.mkdir(exist_ok=True)
credit='Original song: Phir Na Aisi Raat Aayegi, Laal Singh Chaddha. Original vocals: Arijit Singh; music: Pritam; lyrics: Amitabh Bhattacharya; label: T-Series.\nFootage via Pexels: Shubh Agrawal, Shrey Vartak, Loveena Lopes and Sphotoedit.\nVideo edit: @scenebysahil'
ig='Kabhi kisi ki nazar mein apne liye wahi mohabbat dhoondi hai?\n\nKya yeh mumkin hai kabhi…\n\nWarm skies, birds over the river and quiet sea reflections for a hopeful heart. Save this for a peaceful evening.\n\n'+credit+'\n\n#PhirNaAisiRaatAayegi #KyaYehMumkinHai #HindiLyrics #UrduLyrics #SunsetReels'
title='Kya Yeh Mumkin Hai | Phir Na Aisi Raat Aayegi | Hindi Urdu Lyrics'
desc='Kya Yeh Mumkin Hai — a hopeful verse from Phir Na Aisi Raat Aayegi, with Hindi words in Roman and Urdu over river birds, a Mumbai passenger sunset and gentle sea reflections. Save it for a quiet evening.\n\n'+credit+'\n\n#PhirNaAisiRaatAayegi #HindiLyrics #UrduLyrics'
notes='Original-composition credits verified separately; the supplied excerpt performer/remix/version remains unverified. Match platform audio credit when posting. Licensed stock footage; no claim that @scenebysahil filmed these clips. No social publishing performed.'
(cap/'Instagram_Reels.txt').write_text('CAPTION — COPY THIS BLOCK\n'+ig+'\nEND CAPTION\n\nPINNED COMMENT\nWhich feels calmer to you: birds over a river or waves at sunset?\n\nALT TEXT\nPortrait lyric reel with red Roman words and white Urdu over birds flying above a sunlit river, a sunset through a passenger-side railing, shimmering shore waves and an open sea horizon. Fixed @scenebysahil watermark.\n\nPOSTING NOTES — DO NOT PASTE\n'+notes+'\n',encoding='utf-8')
(cap/'YouTube_Shorts.txt').write_text('TITLE\n'+title+'\n\nDESCRIPTION — COPY THIS BLOCK\n'+desc+'\nEND DESCRIPTION\n\nSTUDIO TAGS\nkya yeh mumkin hai, kya ye mumkin hai kabhi, phir na aisi raat aayegi, Hindi lyrics, Urdu lyrics, sunset lyrics, scenebysahil\n\nPINNED COMMENT\nWhich feels calmer to you: birds over a river or waves at sunset?\n\nPOSTING NOTES — DO NOT PASTE\n'+notes+'\n',encoding='utf-8')
checks=dict(ig_length=len(ig)<=2200,ig_5_hashtags=len(re.findall(r'#\w+',ig))==5,yt_title_length=len(title)<=100,yt_description_length=len(desc)<=5000,yt_3_hashtags=len(re.findall(r'#\w+',desc))==3)
assert all(checks.values())
(P/'caption_validation.json').write_text(json.dumps(dict(checks=checks,original_song_source='https://www.youtube.com/watch?v=OXu6dgbUx1s',lyric_crosscheck='https://www.raagabox.com/lyrics/?lid=1014341',recording_version='UNVERIFIED',date='2026-12-10'),indent=2),encoding='utf-8')
print('QA, direct-copy delivery and caption pack ready.')
