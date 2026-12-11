"""Metadata can reject or prioritize. It can never establish visual acceptance."""
import csv
import re
from pathlib import Path

from .config import ROOT, finite_number
from .planning import words


def truth(value):
    if value is True or str(value).lower() in ('true', '1', 'yes'):
        return True
    if value is False or str(value).lower() in ('false', '0', 'no'):
        return False
    return None


def ai_generated_flag(raw):
    values = [truth(raw.get(name)) for name in ('ai_flag', 'isAiGenerated', 'is_ai_generated', 'aiGenerated')]
    return True if True in values else False if False in values else None


def source_id(url, fallback=''):
    for provider, pattern in [('pixabay', r'pixabay\.com/videos/(?:id-)?[^/?]*?(\d+)/?(?:\?|$)'),
                              ('pexels', r'pexels\.com/video/[^/?]*?(\d+)/?(?:\?|$)')]:
        match = re.search(pattern, url or '')
        if match:
            return f'{provider}:{match.group(1)}'
    return fallback


def best_rendition(hit):
    variants = [v for v in hit.get('videos', {}).values()
                if v and v.get('url') and v.get('width', 0) > 0 and v.get('height', 0) > 0]
    return max(variants, key=lambda v: min(v['width'], v['height'] * 9/16), default=None)


def normalize_pixabay(hit):
    video = best_rendition(hit) or {}
    tags = hit.get('tags') or ''
    if isinstance(tags, list):
        tags = ', '.join(map(str, tags))
    return dict(candidate_id=f"pixabay:{hit['id']}", source_id=f"pixabay:{hit['id']}", provider='pixabay',
                width=video.get('width', 0), height=video.get('height', 0), duration=float(hit.get('duration', 0)),
                tags=tags, description=hit.get('description') or hit.get('title') or '',
                ai_flag=ai_generated_flag(hit),
                watermarked=truth(hit.get('watermarked')), source_url=hit.get('pageURL', ''),
                author=hit.get('user', ''), licence='Pixabay Content License', prior_reels=[],
                download_url=video.get('url', ''))


def library_candidates(catalog=None):
    catalog = Path(catalog or ROOT / 'library/catalog.csv')
    with catalog.open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    candidates = []
    for row in rows:
        size = re.fullmatch(r'(\d+)x(\d+)', row.get('size', ''))
        identity = source_id(row.get('source'), f"md5:{row['md5']}")
        candidates.append(dict(candidate_id=identity, source_id=identity, provider='library',
            path=str((catalog.parent / row['file']).resolve()), md5=row['md5'],
            width=int(size[1]) if size else 0, height=int(size[2]) if size else 0,
            duration=float(row.get('seconds') or 0), tags=row.get('tags', ''),
            description=row.get('what', '').replace('_', ' '), ai_flag=None, watermarked=None,
            source_url=row.get('source', ''), author=row.get('author', ''), licence=row.get('licence', ''),
            prior_reels=[part.split(' #')[0].strip() for part in row.get('used_in', '').split(';') if part.strip()],
            catalog_status=row.get('status'), legacy_search=row.get('search', '')))
    from .approved_library import ApprovedFootageLibrary
    for approved in ApprovedFootageLibrary(catalog.parent/'approved').candidates():
        prior = next((c for c in candidates if c['source_id']==approved['source_id'] or c.get('md5')==approved.get('md5')),None)
        if prior:
            prior.update(approved,prior_reels=sorted(set(prior['prior_reels']+approved['prior_reels'])))
        else:candidates.append(approved)
    return candidates


def filter_metadata(candidate, shot, profile, previous_reel=None, seen_ids=(), seen_hashes=(), source_options=None):
    reasons, warnings = [], []
    text = ' '.join(str(candidate.get(field) or '') for field in ('tags', 'description')).lower()
    if ai_generated_flag(candidate) is True:
        reasons.append('provider_ai_generated_flag')
    if truth(candidate.get('watermarked')) is True:
        reasons.append('provider_watermark_flag')
    if truth(candidate.get('premium_flag')) is True:
        reasons.append('premium_footage_not_available_on_free_access')
    if candidate.get('rejection_reason'):
        reasons.append(str(candidate['rejection_reason']))
    for category, patterns in profile['hard_reject_patterns'].items():
        matches = [p for p in patterns if re.search(p, text)]
        if matches:
            reasons.append(f'prohibited_metadata:{category}')
    def number(field):
        try:
            value = float(candidate.get(field, 0))
        except (ValueError, TypeError):
            value = 0
        return value if finite_number(value) and value >= 0 else 0
    w, h = number('width'), number('height')
    crop_width = min(w, h * 9/16)
    if crop_width < profile['minimum_crop_width']:
        reasons.append('insufficient_native_9:16_resolution')
    options = source_options or {}
    start, speed = options.get('in_point', 0.), options.get('speed', 1.)
    if not finite_number(start) or not finite_number(speed) or start < 0 or speed <= 0:
        reasons.append('invalid_source_interval')
    elif number('duration') + .001 < start + shot['required_duration'] * speed:
        reasons.append('insufficient_duration')
    if previous_reel and previous_reel in candidate.get('prior_reels', []):
        reasons.append('used_in_immediately_previous_reel')
    if candidate['source_id'] in seen_ids or candidate.get('md5') in seen_hashes:
        reasons.append('duplicate_source_or_bytes')
    tokens = set(words(text))
    query_tokens = set(words(' '.join(shot['search_queries']))) - set(profile['query_stopwords'])
    matches = sorted(tokens & query_tokens)
    if not matches:
        warnings.append('no_physical_scene_metadata_match; inspect content before considering')
    if candidate.get('ai_flag') is None:
        warnings.append('authenticity_unknown; visual_review_required')
    personal = sorted(tokens & set(profile['personal_context_terms']))
    # Retrieval priority is deliberately separate from the 100-point VISUAL rubric.
    uses=candidate.get('published_use_count',0)
    if uses>=3:warnings.append(f'frequently_reused_clip:{uses}_published_uses; prefer a fresh equivalent')
    priority = len(matches)*4 + len(personal)*2 + min(crop_width/1080, 2) - min(12,uses*3)
    return dict(status='rejected' if reasons else 'eligible_unverified', reasons=reasons, warnings=warnings,
                crop_width=round(crop_width, 1), query_matches=matches, personal_context=personal,
                retrieval_priority=round(priority, 3), visual_score=None)
