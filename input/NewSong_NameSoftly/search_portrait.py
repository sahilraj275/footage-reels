"""Portrait-only metadata research for the user's corrected shotlist; no approval/render."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
from footage.sourcing import pixabay_search
from footage.providers.base import settings, ProviderError
from footage.providers.transport import HTTPClient
from footage.providers.coverr import CoverrProvider

P = Path(__file__).resolve().parent
queries = ['beach sunset waves', 'shore waves dusk', 'sea wet sand sunset',
           'seaside promenade evening', 'couple walking beach sunset', 'seafront walking dusk']
rows = []
for query in queries:
    try:
        hits = pixabay_search(query, 30)
        portrait = []
        for hit in hits:
            options = [(name, item) for name, item in hit.get('videos', {}).items()
                       if item.get('width', 0) >= 1080 and item.get('height', 0) > item.get('width', 0)
                       and abs(item['width'] / item['height'] - 9 / 16) < .025]
            if options and hit.get('isAiGenerated') is not True:
                portrait.append(hit)
        rows.append(dict(provider='pixabay', query=query, total=len(hits), portrait_hits=portrait))
        print(query + ': ' + str(len(portrait)) + ' portrait candidates', flush=True)
    except Exception as exc:
        rows.append(dict(provider='pixabay', query=query, error=str(exc)))
(P / 'portrait_search.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')
for row in rows:
    for hit in row.get('portrait_hits', []):
        print(json.dumps(dict(id=hit['id'], url=hit.get('pageURL'), tags=hit.get('tags'),
                              duration=hit.get('duration'), sizes=[(k, v.get('width'), v.get('height'))
                              for k, v in hit['videos'].items()]), ensure_ascii=True), flush=True)

# Keep the established provider priority; Coverr is the next source for the couple.
if not any(any('couple' in h.get('tags', '').lower() for h in r.get('portrait_hits', [])) for r in rows):
    config = settings()
    provider = CoverrProvider(HTTPClient(config), config)
    coverr = []
    for query in ['couple beach sunset', 'couple walking beach', 'seaside promenade']:
        try:
            hits = provider.search(query, attempt=0)  # portrait filter remains explicit
            selected = [h for h in hits if h.get('width', 0) >= 1080 and h.get('height', 0) > h.get('width', 0)
                        and not h.get('ai_flag') and not h.get('premium_flag')]
            coverr.append(dict(query=query, portrait_hits=selected))
            print('Coverr ' + query + ': ' + str(len(selected)) + ' portrait candidates', flush=True)
        except ProviderError as exc:
            coverr.append(dict(query=query, error=exc.record()))
            print('Coverr ' + str(exc), flush=True)
            if exc.kind in ('missing_api_key', 'authentication_failed', 'access_denied'):
                break
    (P / 'portrait_coverr_search.json').write_text(json.dumps(coverr, indent=2), encoding='utf-8')
