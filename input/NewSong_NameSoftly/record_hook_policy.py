"""Record the explicitly requested editorial hook policy and matching baseline."""
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.config import fingerprint

project_path = ROOT / 'config/PROJECT.json'
baseline_path = ROOT / 'config/generation_baseline.json'
before = ROOT / 'reports/hook_policy_20261208/before'
before.mkdir(parents=True, exist_ok=True)
for path in (project_path, baseline_path):
    if not (before / path.name).exists():
        shutil.copy2(path, before / path.name)
project = json.loads(project_path.read_text(encoding='utf-8'))
project['configuration_version'] = '2026-12-08.1'
project['selection']['opening_hook_review'] = dict(
    required=True, review_type='editorial_actual_source_comparison',
    policy='Place the strongest eligible visual moment at frame0with readable lyrics and immediate natural movement.',
    criteria=['composition at phone size', 'lyric and emotional fit', 'immediate real motion',
              'clear lyric space', 'natural light and sharp native source detail'],
    record=['compared sources and intervals', 'selected source and in-point', 'selection reason'],
    numeric_weights_and_thresholds='unchanged', outcome_guarantee=False,
    existing_projects='preserve frozen snapshots and approved selections')
project_path.write_text(json.dumps(project, indent=2) + '\n', encoding='utf-8')
baseline = json.loads(baseline_path.read_text(encoding='utf-8'))
baseline['version'] = '1.0.2'
baseline['configuration_fingerprints']['project'] = fingerprint(project)
change = dict(date='2026-12-08', configuration_version='2026-12-08.1',
    authorization='User: use our best shots as the hook so people cannot swipe.',
    scope='Editorial actual-source opening comparison and strongest eligible shot first. Numeric visual/provider/generation standards and protected render files unchanged. No guarantee of retention; saved project snapshots preserved.')
if change not in baseline['approved_changes']:
    baseline['approved_changes'].append(change)
baseline_path.write_text(json.dumps(baseline, indent=2) + '\n', encoding='utf-8')
print('Hook policy2026-12-08.1and baseline1.0.2recorded; protected media/generation settings unchanged.')
