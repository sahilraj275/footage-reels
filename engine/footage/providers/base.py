import os
import re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from ..config import ROOT, read_json


class ProviderError(Exception):
    """Only sanitized, structured details cross the provider boundary."""
    def __init__(self, provider, kind, status=None, retry_at=None):
        self.provider, self.kind, self.status, self.retry_at = provider, kind, status, retry_at
        super().__init__(f'{provider}: {kind}' + (f' (HTTP {status})' if status else ''))

    def record(self):
        return dict(provider=self.provider, kind=self.kind, http_status=self.status, retry_at=self.retry_at)


def settings(path=None):
    value = read_json(path or Path(__file__).parents[1]/'provider_settings.json')
    if value['provider_order'][:2] != ['pixabay', 'coverr'] or len(set(value['provider_order']))!=len(value['provider_order']):
        raise ValueError('Automated provider order must be Pixabay, then Coverr')
    if not all(re.fullmatch(r'[a-z][a-z0-9_]*',name) for name in value['provider_order']):raise ValueError('Invalid provider name')
    for name in value['provider_order']:
        if not 1 <= value['search_attempts'][name] <= 5:
            raise ValueError('Search attempts must be 1-5 per provider')
    if not 2 <= value['candidates_per_search'] <= 5 or not 3 <= value['results_per_search'] <= 200:
        raise ValueError('Invalid candidate/result limit')
    if value['pixabay_cache_seconds'] < 86400 or not 1 <= value['coverr_cache_seconds'] <= 3600:
        raise ValueError('Respect Pixabay 24h caching and bounded Coverr URL caching')
    if not 0 <= value['max_retries'] <= 3 or not 0 < value['request_timeout_seconds'] <= 120:
        raise ValueError('Invalid timeout/retry configuration')
    if value['limits']['coverr']['requests'] > 50 or value['limits']['coverr']['window_seconds'] < 3600:
        raise ValueError('Coverr demo budget is at most 50 requests per hour')
    return value


def api_key(name, *aliases):
    for key in (name, *aliases):
        if os.environ.get(key, '').strip():
            return os.environ[key].strip()
    # Keep existing project-local .env working for both agents, without exporting,
    # printing, copying, or persisting secret values anywhere else.
    path = ROOT/'.env'
    if path.exists():
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            key, separator, value = line.partition('=')
            if separator and key.strip() in (name, *aliases) and value.strip():
                return value.strip().strip('\"\'')
    raise ProviderError(name.split('_')[0].lower(), 'missing_api_key')


def safe_id(value):
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,100}', str(value)):
        raise ValueError('Invalid provider footage ID')
    return str(value)


def safe_url(url):
    """Public reports/logs never expose keyed or signed query parameters."""
    if not url:
        return ''
    parsed = urlsplit(str(url))
    query = [(k, v if k.lower() in ('download','filename','width','height') else '[REDACTED]')
             for k,v in parse_qsl(parsed.query, keep_blank_values=True)]
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path, urlencode(query), ''))


def public_record(value):
    if isinstance(value, dict):
        return {k: ('[REDACTED]' if k.lower() in ('key','api_key','authorization','x-api-key') else public_record(v)) for k,v in value.items()}
    if isinstance(value, list):
        return [public_record(v) for v in value]
    if isinstance(value, str) and value.startswith(('https://','http://')):
        return safe_url(value)
    return value


def common_candidate(provider, footage_id, **data):
    identity = f'{provider}:{safe_id(footage_id)}'
    defaults = dict(candidate_id=identity, source_id=identity, provider=provider, footage_id=str(footage_id),
        title='', description='', tags='', preview_url='', download_url='', source_url='', duration=0.,
        width=0, height=0, orientation='unknown', author='', creator={}, licence='', license_info={},
        attribution_requirements={}, visual_verification_status='unverified', quality_score=None,
        acceptance_reason=None, rejection_reason=None, ai_flag=None, watermarked=None, prior_reels=[])
    defaults.update(data)
    import math
    for field in ('width','height','duration'):
        try:
            value=float(defaults[field]);value=value if math.isfinite(value) and value>=0 else 0
        except (ValueError,TypeError):value=0
        defaults[field]=value if field=='duration' else int(value)
    if defaults['width'] and defaults['height']:
        defaults['orientation'] = 'vertical' if defaults['height'] > defaults['width'] else 'horizontal'
    return defaults
