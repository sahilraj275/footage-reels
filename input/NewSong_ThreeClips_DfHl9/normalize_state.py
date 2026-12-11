"""Expose existing exact-file edit through the shared status command.

Run only after launch_build exits: it writes the saved state on completion.
Rendering/resume uses launch_build.py and the scoped evaluator, never a new search.
"""
from pathlib import Path
import sys
P = Path(__file__).resolve().parent
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import read_json, write_json, load_profile, fingerprint
from footage.metadata import library_candidates
from footage.shared_project import read_snapshot
from footage.source_mix import freeze_source_mix, validate_source_mix

if __name__ == '__main__':
    state = read_json(P / 'footage/progress.json')
    plan = read_json(P / 'shot_plan.json')
    snapshot, values = read_snapshot(P)
    before = read_json(P / 'library_inventory_before.json')
    original_md5 = {v['md5'] for v in before.values()}
    original_inventory = [c for c in library_candidates() if c.get('md5') in original_md5]
    state.update(schema_version=1, plan_path=str(P / 'shot_plan.json'),
                 plan_fingerprint=fingerprint(plan), profile_fingerprint=fingerprint(load_profile()),
                 provider_order=values['providers']['provider_order'],
                 configuration_snapshot_id=snapshot['snapshot_id'],
                 configuration_version=snapshot['configuration_version'])
    if not state.get('source_mix'):
        state['source_mix'] = freeze_source_mix(plan, values['project'], original_inventory)
        state['source_mix']['baseline_evidence'] = 'library_inventory_before.json; exact project-start MD5 baseline, before three newly approved library additions'
    for progress in state['shots'].values():
        progress.setdefault('provider_index', 0)
        progress.setdefault('attempts', {p: [] for p in state['provider_order']})
        progress.setdefault('library_audit_verified', None)
        for candidate in progress['candidates'].values():
            candidate.setdefault('search_provider', 'user_supplied')
    validate_source_mix(plan, state, values['project'])
    write_json(P / 'footage/progress.json', state)
