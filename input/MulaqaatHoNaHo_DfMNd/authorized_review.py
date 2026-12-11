"""Exact-byte native-resolution exception; all other implemented gates remain active.

The user selected local files, so provenance is recorded as unknown. This adapter
uses the existing evidence/ranking/sequence/binding pipeline without inventing
Pexels URLs or invoking source searches for an explicit three-file edit.
"""
from pathlib import Path
import copy
from footage.config import read_json, file_hash
import footage.ranking as ranking

P = Path(__file__).resolve().parent
ORIGINAL_EVALUATE = ranking.evaluate

def evaluate(candidate, shot, profile, evidence=None, review=None,
             previous_reel=None, verify_files=True):
    original = ORIGINAL_EVALUATE(candidate, shot, profile, evidence, review,
                                 previous_reel, verify_files)
    waiver = read_json(P / 'source_authorization.json')
    allowed = waiver.get('scope', {}).get(shot['id'], {})
    if not (waiver.get('approved') is True and evidence
            and allowed.get('sha256') == evidence.get('clip_sha256')
            and allowed.get('shot_fingerprint') == shot.get('fingerprint')
            and Path(evidence['clip_path']).resolve().is_relative_to(P)
            and file_hash(evidence['clip_path']) == allowed['sha256']):
        return original
    effective = copy.deepcopy(profile)
    effective['minimum_crop_width'] = allowed['native_width']
    effective_previous = None if allowed.get('allow_previous_reel_reuse') else previous_reel
    result = ORIGINAL_EVALUATE(candidate, shot, effective, evidence, review,
                               effective_previous, verify_files)
    result['original_shared_evaluation'] = {
        'status': original['status'], 'reasons': original['reasons']}
    result['authorized_exception'] = {
        'path': str(P / 'source_authorization.json'),
        'sha256': file_hash(P / 'source_authorization.json'),
        'scope': 'Native720resolution; onlyS04explicitcurrentuserrequestedpreviousreelreuse; exactsourceSHAandfrozen shot',
        'user_answer': waiver['user_answer']}
    return result

def install():
    ranking.evaluate = evaluate
