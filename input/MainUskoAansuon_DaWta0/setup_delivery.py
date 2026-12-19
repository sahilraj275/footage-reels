"""Prepare delivery maintenance scripts, retaining proven scope and safeguards."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
old=ROOT/'input/TujheSochen_DgIvB'
for name in ['verify_and_plan_cleanup.py','recycle_verified.ps1']:
 (P/name).write_text((old/name).read_text(encoding='utf-8').replace('TujheSochen_DgIvB',P.name),encoding='utf-8')
t=(old/'deliver_after_review.py').read_text(encoding='utf-8').replace('deliver_tujhe_sochen.py','deliver_main_usko.py').replace('delivery:TujheSochen_SleeplessNights:2026-12-12','delivery:MainUskoAansuon_RainMemories:2026-12-12')
(P/'deliver_after_review.py').write_text(t,encoding='utf-8')
ig=(P/'Captions/Instagram_Reels.txt').read_text(encoding='utf-8');yt=(P/'Captions/YouTube_Shorts.txt').read_text(encoding='utf-8')
caption=ig.split('CAPTION\n',1)[1].split('\nPINNED COMMENT',1)[0]
title=yt.split('TITLE\n',1)[1].split('\n\n',1)[0]
description=yt.split('DESCRIPTION\n',1)[1].split('\nSTUDIO TAGS',1)[0]
tags=yt.split('STUDIO TAGS\n',1)[1].split('\n\n',1)[0]
assert len(caption)<=2200 and len(title)<=100 and len(description)<=5000 and len(tags)<=400
assert sum(w.startswith('#') for w in caption.split())==5
assert sum(w.startswith('#') for w in description.split())==3
assert '@scenebysahil' in caption and '@scenebysahil' in description
write_json(P/'caption_validation.json',dict(status='PASSED',instagram_hashtags=5,youtube_hashtags=3,title_characters=len(title),performer_claim='UNVERIFIED; no invented artist attribution',footage_notes='Pinterest provenance/location unknown retained'))
print('Delivery maintenance and captions validated.')
