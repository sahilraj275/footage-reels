import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROFILE = Path(__file__).with_name('profiles') / 'REAL_WORLD_CINEMATIC.json'


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')
    temporary.replace(path)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def file_hash(path, algorithm='sha256'):
    digest = hashlib.new(algorithm)
    with Path(path).open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def load_profile(path=None):
    profile = read_json(path or DEFAULT_PROFILE)
    expected = {'authenticity', 'reference_similarity', 'emotional_relevance', 'composition', 'framing_motion'}
    if set(profile['weights']) != expected or any(not finite_number(v) or v <= 0 for v in profile['weights'].values()):
        raise ValueError('Invalid scoring dimensions')
    if sum(profile['weights'].values()) != 100:
        raise ValueError('Profile scoring weights must sum to 100')
    if not finite_number(profile['acceptance_threshold']) or not 0 <= profile['acceptance_threshold'] <= 100:
        raise ValueError('Invalid acceptance threshold')
    if profile['minimum_review_frames'] < 3 or profile['minimum_crop_width'] < 1080:
        raise ValueError('Review evidence and native 1080p crop requirements cannot be weakened')
    return profile
