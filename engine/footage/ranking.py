"""Hard gates precede weighted visual scores and sequence-level editorial approval."""
from .config import file_hash, fingerprint, write_json
from .metadata import filter_metadata, library_candidates
from .visual import validate_review
from .shared_project import rank_key


def evaluate(candidate, shot, profile, evidence=None, review=None, previous_reel=None, verify_files=True):
    candidate = dict(candidate)
    if previous_reel:
        # Manual downloads must not bypass the consecutive-reel rule by omitting
        # prior_reels. Cross-check both provider ID and actual file bytes.
        digest = file_hash(candidate['path'], 'md5') if candidate.get('path') else candidate.get('md5')
        prior = set(candidate.get('prior_reels', []))
        for held in library_candidates():
            if held['source_id'] == candidate['source_id'] or (digest and held['md5'] == digest):
                prior.update(held['prior_reels'])
        candidate['prior_reels'] = sorted(prior)
    options = {k: evidence[k] for k in ('in_point', 'speed')} if evidence else None
    metadata = filter_metadata(candidate, shot, profile, previous_reel, source_options=options)
    result = dict(candidate_id=candidate['candidate_id'], source_id=candidate['source_id'], shot_id=shot['id'],
        shot_fingerprint=shot['fingerprint'], candidate=candidate, metadata=metadata, score=None,
        status='rejected' if metadata['reasons'] else 'unverified', reasons=list(metadata['reasons']),
        profile_fingerprint=fingerprint(profile), threshold=profile['acceptance_threshold'])
    if evidence:
        result['evidence'] = evidence
    if review:
        result['review'] = review
    if metadata['reasons']:
        return result
    if not evidence or not review:
        result['reasons'].append('actual_visual_review_required')
        return result
    if evidence.get('status') == 'benchmark_only':
        result.update(status='rejected', reasons=['benchmark_media_is_not_a_source_candidate'])
        return result
    errors = validate_review(evidence, review, shot, profile, verify_files)
    failed_visual = any(v is False for v in review.get('checks', {}).values()) or review.get('authenticity') == 'rejected'
    if review.get('violations') or failed_visual:
        result.update(status='rejected', reasons=['strict_visual_violation:'+str(v) for v in review.get('violations', [])] + errors)
        structural = [e for e in errors if e != 'authenticity_uncertain_or_rejected' and not e.startswith('visual_check_failed_or_missing:')]
        if not structural:
            result['score'] = round(sum(review['scores'].values()), 2)
            result['scores'] = review['scores']
        return result
    if errors:
        result['reasons'] = errors
        return result
    if candidate.get('path') and file_hash(candidate['path']) != evidence['clip_sha256']:
        result['reasons'] = ['candidate_bytes_do_not_match_reviewed_clip']
        return result
    native = evidence['source_info']
    if (evidence['native_crop_width'] < profile['minimum_crop_width']
            or evidence['in_point'] + shot['required_duration'] * evidence['speed'] > native['duration'] + .001):
        result.update(status='rejected', reasons=['actual_media_resolution_or_duration_failed'])
        return result
    result['score'] = round(sum(review['scores'].values()), 2)
    result['scores'] = review['scores']
    result['status'] = 'eligible_for_selection' if result['score'] >= profile['acceptance_threshold'] else 'rejected'
    result['reasons'] = ['visually_reviewed_above_threshold'] if result['status'] == 'eligible_for_selection' else ['below_visual_threshold']
    return result


def rank_evaluations(plan, evaluations, profile):
    """Rank reviewed content, not API position, likes, or keyword retrieval priority."""
    decisions, ranked = [], {s['id']: [] for s in plan['shots']}
    shots = {s['id']: s for s in plan['shots']}
    seen, hashes = set(), set()
    for row in evaluations:
        if row['shot_id'] not in shots:
            raise ValueError('Evaluation belongs to another plan')
        result = evaluate(row['candidate'], shots[row['shot_id']], profile,
                          row.get('evidence'), row.get('review'), plan.get('previous_reel'))
        key = (result['shot_id'], result['source_id'])
        digest = result.get('evidence', {}).get('clip_sha256')
        hash_key = (result['shot_id'], digest)
        if key in seen or (digest and hash_key in hashes):
            result.update(status='rejected', reasons=['duplicate_candidate_evaluation'])
        seen.add(key)
        if digest:
            hashes.add(hash_key)
        decisions.append(result)
        if result['status'] == 'eligible_for_selection':
            ranked[result['shot_id']].append(result)
    for values in ranked.values():
        values.sort(key=lambda row: rank_key(row['score'], row['candidate_id']))
    gaps = [identity for identity, options in ranked.items() if not options]
    return dict(status='gaps_require_better_footage' if gaps else 'ranked_for_editorial_sequence_review',
                ranked=ranked, gaps=gaps, decisions=decisions,
                note='No automatic picks; never relax the threshold to fill a gap.')


def sequence_check(plan, evaluations, profile, editorial_review=None):
    errors, warnings, ordered = [], [], []
    by_shot = {}
    for evaluation in evaluations:
        by_shot.setdefault(evaluation['shot_id'], []).append(evaluation)
    if set(by_shot) - {s['id'] for s in plan['shots']}:
        errors.append('unknown_shot_in_sequence')
    for shot in plan['shots']:
        rows = by_shot.get(shot['id'], [])
        if len(rows) != 1:
            errors.append('exactly_one_reviewed_candidate_required:'+shot['id'])
            continue
        row = rows[0]
        # Re-evaluate; editing an old result's status/score cannot bypass its gates.
        current = evaluate(row['candidate'], shot, profile, row.get('evidence'), row.get('review'), plan.get('previous_reel'))
        if current['status'] != 'eligible_for_selection':
            errors.append('candidate_not_eligible:'+shot['id'])
        ordered.append(current)
    identity = fingerprint(dict(plan=plan, selections=[dict(shot_id=e['shot_id'], source_id=e['source_id'],
        evidence_id=e.get('evidence', {}).get('evidence_id'), review=e.get('review')) for e in ordered], profile=profile))
    seen = {}
    settings = profile['sequence']
    for index, item in enumerate(ordered):
        ev = item.get('evidence', {})
        keys = [item['source_id'], ev.get('clip_sha256')]
        duplicate = next((key for key in keys if key and key in seen), None)
        if duplicate:
            warnings.append('repeated_clip_requires_story_reason:'+item['shot_id'])
        for key in keys:
            if key:
                seen[key] = index
        if index:
            previous = ordered[index-1]
            a, b = previous.get('evidence', {}).get('statistics', {}), ev.get('statistics', {})
            for field, limit in [('luminance', 'max_luminance_jump'), ('temperature', 'max_temperature_jump')]:
                if field in a and field in b and abs(a[field]-b[field]) > settings[limit]:
                    warnings.append(f'{field}_jump:{previous["shot_id"]}->{item["shot_id"]}')
            if previous.get('score') is not None and item.get('score') is not None and previous['score']-item['score'] > settings['max_quality_score_drop']:
                warnings.append('quality_drop:'+item['shot_id'])
    required = ('atmosphere', 'colour_temperature', 'emotional_progression', 'scene_connections', 'quality', 'repetition', 'lyric_framing')
    review = editorial_review or {}
    if settings['require_editorial_review']:
        if review.get('sequence_id') != identity or not str(review.get('reviewer', '')).strip():
            errors.append('current_sequence_editorial_review_required')
        for name in required:
            if review.get('checks', {}).get(name) is not True or not str(review.get('notes', {}).get(name, '')).strip():
                errors.append('sequence_check_missing_or_failed:'+name)
        for warning in warnings:
            if not str(review.get('warning_resolutions', {}).get(warning, '')).strip():
                errors.append('unresolved_sequence_warning:'+warning)
    return dict(sequence_id=identity, status='ready_for_user_clip_approval' if not errors else 'blocked',
        errors=errors, warnings=warnings, selected=[dict(shot_id=e['shot_id'], candidate_id=e['candidate_id'],
        score=e['score']) for e in ordered],
        editorial_review_template=dict(sequence_id=identity, reviewer='', checks={k: None for k in required},
            notes={k: '' for k in required}, warning_resolutions={w: '' for w in warnings}),
        note='Selection report only. Does not modify picks, render, deliver, or imply user approval.')


def append_log(path, record):
    """Append-only decision history, including rejects and unverified candidates."""
    import json
    from datetime import datetime, timezone
    from pathlib import Path
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(), **record), ensure_ascii=False, allow_nan=False)+'\n')
