"""Validate editorial song analysis and derive physical, shot-specific queries.

Language understanding belongs to the editor/agent, not a misleading keyword-to-emotion table.
Unanalysed lyrics cannot silently generate a finished shot plan.
"""
import re

from .config import finite_number, fingerprint
from .shared_project import project_configuration

ANALYSIS_FIELDS = ('meaning', 'lyrical_context', 'emotional_progression', 'musical_intensity',
                   'nostalgia', 'romantic_melancholic_atmosphere', 'story')
SHOT_FIELDS = ('id', 'lyrics', 'emotional_intent', 'scene', 'lighting', 'palette', 'perspective', 'movement')


def words(value):
    return re.findall(r"[a-z0-9]+", str(value).lower())


def search_queries(shot, profile,policy=None):
    """Scene phrases are authored for THIS song, with varied physical context."""
    seeds = shot.get('search_queries') or [
        shot['scene'],
        f"{shot['search_subject']} {shot['lighting']}",
        f"{shot['search_subject']} {shot['perspective']}",
        f"{shot['search_subject']} {shot['search_location']}",
        f"{shot['search_location']} {shot['lighting']}"
    ]
    queries = []
    restrictions=(policy or project_configuration())['search'];abstract=set(restrictions['abstract_terms'])
    for seed in seeds:
        tokens = words(seed)
        if (not tokens or len(tokens) > restrictions['max_query_words'] or abstract.intersection(tokens)
                or any(phrase in ' '.join(tokens) for phrase in restrictions['abstract_phrases'])):
            raise ValueError(f"{shot['id']}: search queries need concise physical scenes, not abstract emotions: {seed}")
        query = ' '.join(tokens)
        if query not in queries:
            queries.append(query)
    if not restrictions['min_variations'] <= len(queries) <= restrictions['max_variations']:
        raise ValueError(f"{shot['id']}: supply 3-5 distinct search variations")
    for query in queries:
        for patterns in profile['hard_reject_patterns'].values():
            if any(re.search(pattern, query) for pattern in patterns):
                raise ValueError(f"Prohibited search query: {query}")
    return queries


def build_plan(brief, profile,policy=None):
    from .source_mix import library_slots
    purpose = brief.get('purpose', 'reel')
    if purpose not in ('benchmark', 'validation') and not str(brief.get('previous_reel') or '').strip():
        raise ValueError('Record previous_reel so consecutive-reel reuse can be checked')
    for name in ANALYSIS_FIELDS:
        if not str(brief.get('analysis', {}).get(name, '')).strip():
            raise ValueError(f'Missing song analysis: {name}')
    shots = brief.get('shots', [])
    if not shots or not finite_number(brief.get('duration')) or brief['duration'] <= 0:
        raise ValueError('A duration and editorial shots are required')
    previous, ids = 0., set()
    output = []
    for original in shots:
        shot = dict(original)
        if shot.get('source_preference','auto') not in ('auto','library','online'):
            raise ValueError('source_preference must be library, online, or auto')
        for name in SHOT_FIELDS:
            if not isinstance(shot.get(name), str) or not shot[name].strip():
                raise ValueError(f'Missing shot field: {name}')
        if shot['id'] in ids:
            raise ValueError('Shot IDs must be unique')
        ids.add(shot['id'])
        start, end = shot.get('start'), shot.get('end')
        if not finite_number(start) or not finite_number(end) or abs(start - previous) > .001 or end <= start:
            raise ValueError('Shot timeline must be contiguous, finite and increasing from zero')
        shot['required_duration'] = round(end - start, 6)
        shot['search_queries'] = search_queries(shot, profile,policy)
        box = shot.get('lyric_region', [0.08, 0.12, 0.92, 0.64])
        if (len(box) != 4 or not all(finite_number(v) and 0 <= v <= 1 for v in box)
                or box[0] >= box[2] or box[1] >= box[3]):
            raise ValueError('Lyric region must be a normalized [left, top, right, bottom] box')
        if box[1] <= .766 <= box[3]:
            raise ValueError('Reserve the fixed watermark at y=0.766 when planning lyric space')
        shot['lyric_region'] = box
        shot['fingerprint'] = fingerprint({k: v for k, v in shot.items() if k != 'fingerprint'})
        output.append(shot)
        previous = end
    if abs(previous - brief['duration']) > .001:
        raise ValueError('Shots must cover the complete audio duration')
    library_slots(dict(shots=output),policy or project_configuration())
    return dict(schema_version=1, profile=profile['name'], purpose=purpose, title=brief.get('title', ''), duration=brief['duration'],
                analysis=brief['analysis'], previous_reel=brief.get('previous_reel'), shots=output,
                status='editorial plan; source clips require actual visual and sequence approval')
