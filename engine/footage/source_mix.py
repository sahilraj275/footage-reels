"""Frozen per-project library allocation; fresh online slots cannot reuse old media."""
from .config import fingerprint


def identities(candidate):
    from .metadata import source_id
    return {str(v) for v in (candidate.get('source_id'), candidate.get('candidate_id'),
                             source_id(candidate.get('source_url', ''))) if v}


def library_slots(plan, policy):
    rules = policy.get('selection', {}).get('source_mix')
    if not rules:
        return None
    supported=dict(remaining_shots='new_online_footage',count_unit='shot',
                   freshness_baseline='library_at_project_initialization',apply_to='new_projects',
                   require_relevant_match=True,preserve_existing_saved_selections=True)
    if any(rules.get(k)!=v for k,v in supported.items()):
        raise ValueError('Unsupported source-mix policy; record an explicit implementation/migration')
    limit = rules['max_library_shots']
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
        raise ValueError('Invalid shared library-shot limit')
    minimum=rules['preferred_library_shots_min']
    if not isinstance(minimum,int) or isinstance(minimum,bool) or not 0<=minimum<=limit:
        raise ValueError('Invalid preferred library-shot minimum')
    explicit = [s['id'] for s in plan['shots'] if s.get('source_preference') == 'library']
    if len(explicit) > limit:
        raise ValueError(f'Plan allocates {len(explicit)} library shots; maximum is {limit}')
    automatic = [s['id'] for s in plan['shots'] if s.get('source_preference', 'auto') == 'auto']
    selected = set(explicit + automatic[:max(0, limit-len(explicit))])
    return [s['id'] for s in plan['shots'] if s['id'] in selected]


def freeze_source_mix(plan, policy, candidates):
    slots = library_slots(plan, policy)
    if slots is None:
        return None
    inventory = {key: sorted({str(c.get(key)) for c in candidates if c.get(key)})
                 for key in ('source_id', 'md5', 'sha256')}
    inventory['source_id'] = sorted({identity for c in candidates for identity in identities(c)})
    return dict(version=1, max_library_shots=policy['selection']['source_mix']['max_library_shots'],
                library_shot_ids=slots, initial_library=inventory,
                inventory_fingerprint=fingerprint(inventory))


def existing_at_start(state, candidate):
    mix = state.get('source_mix')
    if not mix:
        return False
    return bool(identities(candidate).intersection(mix['initial_library']['source_id'])) or any(
        candidate.get(key) and str(candidate[key]) in mix['initial_library'][key]
        for key in ('md5', 'sha256'))


def online_only(state, shot):
    mix = state.get('source_mix')
    return bool(mix and shot['id'] not in mix['library_shot_ids'])


def source_mix_rejection(state, shot, candidate):
    if online_only(state, shot) and existing_at_start(state, candidate):
        return 'fresh_online_source_required; already_in_project_start_library'
    return None


def validate_source_mix(plan, state, policy):
    mix = state.get('source_mix')
    # Projects saved before the new rule keep their existing approved selections.
    if not mix:
        return
    slots = library_slots(plan, policy)
    if slots is None or mix['library_shot_ids'] != slots or mix['max_library_shots'] != policy['selection']['source_mix']['max_library_shots']:
        raise ValueError('Saved source allocation differs from the frozen plan/configuration')
    if fingerprint(mix['initial_library']) != mix['inventory_fingerprint']:
        raise ValueError('Initial library inventory changed; do not reset source freshness on resume')
    reused = 0
    for shot in plan['shots']:
        selected = state['shots'][shot['id']].get('selected')
        if not selected:
            continue
        candidate = selected['candidate']
        if source_mix_rejection(state, shot, candidate):
            raise ValueError('Online shot uses pre-existing footage: '+shot['id'])
        reused += int(existing_at_start(state, candidate))
    if reused > mix['max_library_shots']:
        raise ValueError('Selected footage exceeds the existing-library shot limit')
