"""Scoped shortlist research through the existing shared provider clients."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.providers.base import settings, ProviderError
from footage.providers.transport import HTTPClient
from footage.providers.pixabay import PixabayProvider
from footage.providers.coverr import CoverrProvider

out = Path(__file__).parent / 'search'
out.mkdir(exist_ok=True)
cfg = settings()
client = HTTPClient(cfg)
queries = ['india sunset birds sky', 'india orange clouds rooftop', 'india sunset water reflection', 'india birds tree evening', 'india clouds village sunset', 'india sunset river sky']
rows = []
for provider in [PixabayProvider(client, cfg), CoverrProvider(client, cfg)]:
    for i, query in enumerate(queries):
        row = dict(provider=provider.name, query=query)
        try:
            row['candidates'] = provider.search(query, i % 3)
            print(provider.name, query, len(row['candidates']), flush=True)
        except ProviderError as exc:
            row['error'] = exc.record()
            print(provider.name, query, exc.kind, flush=True)
        rows.append(row)
        (out / 'provider_search.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
        if row.get('error', {}).get('kind') in ('rate_limited', 'local_quota_exhausted', 'missing_api_key'):
            break
print('done', flush=True)
