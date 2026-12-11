"""Project-local evaluator injection for the user's one-clip timelapse exception.

Shared profile, thresholds and implementations remain untouched. Actual review
continues to say no_drone_timelapse=False. Only the exact approved bytes/shot may
waive that check during evaluation; every other metadata/visual gate still runs.
Use resume_authorized.py for this project so a default CLI cannot lose the waiver.
"""
from pathlib import Path
import json,copy,hashlib
import footage.ranking as ranking
ORIGINAL_EVALUATE=ranking.evaluate
P=Path(__file__).resolve().parent

def evaluate(candidate,shot,profile,evidence=None,review=None,previous_reel=None,verify_files=True):
    result=ORIGINAL_EVALUATE(candidate,shot,profile,evidence,review,previous_reel,verify_files)
    if result['status']=='eligible_for_selection' or not evidence or not review:return result
    path=P/'sunset_exception.json'
    if not path.exists():return result
    waiver=json.loads(path.read_text(encoding='utf-8'))
    if not (waiver.get('approved') is True and shot['id']==waiver['shot_id']
            and shot['fingerprint']==waiver['shot_fingerprint']
            and evidence['clip_sha256']==waiver['source_sha256']
            and Path(evidence['clip_path']).resolve().is_relative_to(P)
            and review.get('checks',{}).get('no_drone_timelapse') is False
            and review.get('violations')==['source_time_compression']):return result
    proxy=copy.deepcopy(review);proxy['checks']['no_drone_timelapse']=True;proxy['violations']=[]
    allowed=ORIGINAL_EVALUATE(candidate,shot,profile,evidence,proxy,previous_reel,verify_files)
    if allowed['status']=='eligible_for_selection':
        allowed['review']=review
        allowed['authorized_exception']=dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),scope='Only source_time_compression/no_drone_timelapse for exact S01bytes and frozen shot',user_answer=waiver['user_answer'])
        allowed['reasons'].append('explicit_user_override_source_time_compression_S01_only')
        return allowed
    return result

def install():
    # sequence_check uses this module-level evaluation function. This injection
    # lives only in this project runner process; there is no shared-file edit.
    ranking.evaluate=evaluate
