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
    accepted_candidate, accepted_review = candidate, review
    mark = waiver.get('visible_creator_mark_exception', {})
    mark_allowed = bool(allowed.get('allow_visible_creator_mark') and mark.get('approved')
        and mark.get('source_sha256') == allowed['sha256']
        and mark.get('renderer_sha256') == file_hash(P.parents[1] / 'engine/render_muh_zubani.py')
        and mark.get('composition_sha256') == file_hash(P / 'composition.json')
        and Path(mark.get('video', '')).is_file()
        and file_hash(mark['video']) == mark.get('video_sha256'))
    if mark_allowed:
        accepted_candidate, accepted_review = copy.deepcopy(candidate), copy.deepcopy(review)
        accepted_candidate['watermarked'] = False
        accepted_candidate['tags'] = accepted_candidate.get('tags', '').replace('visible creator watermark', '')
        accepted_review['checks']['no_embedded_text_logos'] = True
        accepted_review['violations'] = [v for v in accepted_review.get('violations', [])
                                         if v != 'embedded creator watermark']
    result = ORIGINAL_EVALUATE(accepted_candidate, shot, effective, evidence, accepted_review,
                               effective_previous, verify_files)
    if mark_allowed:
        result['reported_source_review'] = copy.deepcopy(review)
        result['waived_checks'] = ['no_embedded_text_logos: existing small visible creator mark only']
        result['visible_creator_mark_exception'] = copy.deepcopy(mark)
    result['original_shared_evaluation'] = {
        'status': original['status'], 'reasons': original['reasons']}
    result['authorized_exception'] = {
        'path': str(P / 'source_authorization.json'),
        'sha256': file_hash(P / 'source_authorization.json'),
        'scope': 'Exact four native720 sources; only S04 visible creator mark additionally allowed for the explicitly approved existing video when byte, renderer and composition hashes match. Other gates unchanged.',
        'user_answer': waiver['user_answer']}
    return result

def install():
    ranking.evaluate = evaluate
