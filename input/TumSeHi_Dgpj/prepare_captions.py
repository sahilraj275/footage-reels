from pathlib import Path
import json,re
P=Path(__file__).parent;cap=P/'Captions';cap.mkdir(exist_ok=True)
credit='Original song: Tum Se Hi, Jab We Met. Original vocals: Mohit Chauhan; music: Pritam; lyrics: Irshad Kamil; label: T-Series.\nFootage via Pexels: Raaj Ugar, Souhityo Das, Sphotoedit and Deepti Parmar.\nVideo edit: @scenebysahil'
ig='Kuch log shor mein bhi sukoon ban jaate hain.\n\nShor mein khamoshi hai — Tum Se Hi.\n\nAn evening of tree-lined streets, hanging lights and quiet Mumbai waves. Save this for the person who makes everything feel a little calmer.\n\n'+credit+'\n\n#TumSeHi #JabWeMet #HindiLyrics #RomanticLyrics #EveningMemories'
title='Tum Se Hi | Shor Mein Khamoshi Hai | Hindi Lyrics | @scenebysahil'
desc='Tum Se Hi — Shor Mein Khamoshi Hai, with red Roman lyrics and white Urdu over an Indian night street, Kolkata lights and quiet Mumbai waterfront views. Save this for a calm evening and someone you remember.\n\n'+credit+'\n\n#TumSeHi #JabWeMet #HindiLyrics'
notes='Downloaded recording performer/remix/version remains unverified. Credits above identify the original song, not this excerpt\'s recording. Match the platform audio credit when posting. Footage is licensed stock; no claim that the editor filmed it. No publishing performed.'
(cap/'Instagram_Reels.txt').write_text('CAPTION — COPY THIS BLOCK\n'+ig+'\nEND CAPTION\n\nPINNED COMMENT\nWho makes a noisy day feel quiet for you?\n\nALT TEXT\nPortrait lyric video with deep-red Roman words and fine white Urdu over a tree-lined Indian street with auto-rickshaws, hanging festive lights in Kolkata, a hazy Mumbai sunset and gentle waves below the skyline. Fixed @scenebysahil watermark.\n\nPOSTING NOTES — DO NOT PASTE\n'+notes+'\n',encoding='utf-8')
(cap/'YouTube_Shorts.txt').write_text('TITLE\n'+title+'\n\nDESCRIPTION — COPY THIS BLOCK\n'+desc+'\nEND DESCRIPTION\n\nSTUDIO TAGS\ntum se hi, tumsehi, shor mein khamoshi hai, thodi si behoshi hai, Jab We Met, Hindi lyrics, Roman Urdu lyrics, scenebysahil\n\nPINNED COMMENT\nWhich memory does Tum Se Hi bring back?\n\nPOSTING NOTES — DO NOT PASTE\n'+notes+'\n',encoding='utf-8')
checks=dict(ig_length=len(ig)<=2200,ig_5_hashtags=len(re.findall(r'#\w+',ig))==5,yt_title_length=len(title)<=100,yt_description_length=len(desc)<=5000,yt_3_hashtags=len(re.findall(r'#\w+',desc))==3)
assert all(checks.values())
(P/'caption_validation.json').write_text(json.dumps(dict(checks=checks,original_song_source='https://www.tseries.com/videos/tseries/PL9bw4S5ePsEElQF-B9PCiGIIRvE_-LFhM/mt9xg0mmt28',recording_version='UNVERIFIED',public_credit_scope='original song only',date='2026-12-09'),indent=2)+'\n',encoding='utf-8')
print(checks)
