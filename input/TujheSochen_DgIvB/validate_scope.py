from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,load_profile,file_hash
import authorized_review
plan=read_json(P/'shot_plan.json');profile=load_profile();results=[]
for shot in plan['shots']:
 folder=P/'footage/reviews'/shot['id'];candidate=read_json(folder/'candidate.json');ev=read_json(folder/'evidence.json');review=read_json(folder/'review.json')
 original=authorized_review.ORIGINAL_EVALUATE(candidate,shot,profile,ev,review,plan['previous_reel'])
 authorized=authorized_review.evaluate(candidate,shot,profile,ev,review,plan['previous_reel'])
 assert original['status']=='rejected' and authorized['status']=='eligible_for_selection'
 changed=dict(ev,clip_sha256='0'*64)
 assert authorized_review.evaluate(candidate,shot,profile,changed,review,plan['previous_reel'])['status']!='eligible_for_selection'
 bad=dict(review,checks=dict(review['checks'],no_embedded_text_logos=False))
 assert authorized_review.evaluate(candidate,shot,profile,ev,bad,plan['previous_reel'])['status']!='eligible_for_selection'
 results.append(dict(shot=shot['id'],native720_exception_exact_hash=True,other_visual_checks_enforced=True,original_reasons=original['reasons']))
ig=(P/'Captions/Instagram_Reels.txt').read_text(encoding='utf-8');yt=(P/'Captions/YouTube_Shorts.txt').read_text(encoding='utf-8')
title=yt.split('TITLE\n',1)[1].split('\n',1)[0];pubig=ig.split('PINNED COMMENT')[0];pubyt=yt.split('STUDIO TAGS')[0]
assert len(title)<=100 and len(pubig)<=2200 and len(pubyt)<=5000
assert len([w for w in pubig.split() if w.startswith('#')])==5
assert len([w for w in pubyt.split() if w.startswith('#')])==3
write_json(P/'caption_validation.json',dict(status='PASSED',instagram_hashtags=5,youtube_hashtags=3,title_characters=len(title),instagram_caption_characters=len(pubig),youtube_public_characters=len(pubyt),credits='Unknown poet/reciter/version and original footage provenance retained honestly.'))
write_json(P/'source_exception_checks.json',dict(status='PASSED',checks=results,global_profile_sha256=file_hash(ROOT/'engine/footage/profiles/REAL_WORLD_CINEMATIC.json')))
print('PASS: exact3native-resolution scopes, unchanged other gates and actual caption lengths/hashtags.')
