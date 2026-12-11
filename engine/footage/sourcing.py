"""Library-first scout/audit, cached provider retrieval, and safe candidate downloads."""
import json
import re
import shutil
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .config import ROOT, file_hash, fingerprint, read_json, write_json
from .metadata import filter_metadata, library_candidates, normalize_pixabay
from .ranking import append_log
from .visual import probe


def scout_library(plan, shot, profile, out, shortlist=8):
    catalog = ROOT/'library/catalog.csv'
    rows = []
    for candidate in library_candidates(catalog):
        decision = filter_metadata(candidate, shot, profile, plan.get('previous_reel'))
        rows.append(dict(candidate=candidate, **decision))
    ordered = sorted([r for r in rows if not r['reasons'] and r['query_matches']],
                     key=lambda r: (-r['retrieval_priority'], r['candidate']['candidate_id']))[:shortlist]
    theme_paths = {Path(r['candidate']['path']).parent.name for r in ordered}
    if not theme_paths:
        theme_paths = {p.stem for p in (ROOT/'library/sheets').glob('*.jpg')}
    sheets = [dict(path=str(ROOT/'library/sheets'/f'{theme}.jpg'),
                   sha256=file_hash(ROOT/'library/sheets'/f'{theme}.jpg')) for theme in sorted(theme_paths)
              if (ROOT/'library/sheets'/f'{theme}.jpg').exists()]
    template = dict(shot_id=shot['id'], shot_fingerprint=shot['fingerprint'],
        catalog_sha256=file_hash(catalog), profile_fingerprint=fingerprint(profile), reviewer='',
        approved_index_fingerprint=file_hash(ROOT/'library/approved/index.json') if (ROOT/'library/approved/index.json').exists() else 'absent',
        inspected_sheets=[], required_sheets=sheets, candidates_reviewed={},
        required_candidate_ids=[r['candidate']['candidate_id'] for r in ordered],
        library_sufficient=None, gap_reason='',
        note='Inspect relevant sheets, then multiple frames/in-points of promising clips. Fill real observations; never auto-complete this audit.')
    report = dict(shot_id=shot['id'], catalog_sha256=template['catalog_sha256'],
                  shortlist=ordered, decisions=rows, audit_template=template)
    write_json(out, report)
    return report


def validate_library_gap(audit, plan, shot, profile, online_required=False):
    # Recompute the shortlist and bind the review to this exact catalog and shot.
    import tempfile
    with tempfile.TemporaryDirectory(prefix='footage_scout_') as temp:
        current = scout_library(plan, shot, profile, Path(temp)/'scout.json')['audit_template']
    for key in ('shot_id', 'shot_fingerprint', 'catalog_sha256', 'profile_fingerprint', 'approved_index_fingerprint'):
        if audit.get(key) != current.get(key):
            raise ValueError('Library audit is stale or for another plan/profile: '+key)
    sufficient=audit.get('library_sufficient')
    if not str(audit.get('reviewer', '')).strip() or (sufficient is not False and not (online_required and sufficient is True)) or not str(audit.get('gap_reason', '')).strip():
        raise ValueError('Review the library and record a specific remaining gap before online search')
    inspected = set(audit.get('inspected_sheets', []))
    if not {s['sha256'] for s in current['required_sheets']}.issubset(inspected):
        raise ValueError('Relevant library contact sheets have not been recorded as inspected')
    for identity in current['required_candidate_ids']:
        if not str(audit.get('candidates_reviewed', {}).get(identity, '')).strip():
            raise ValueError('Missing library candidate observation: '+identity)


def pixabay_key():
    from .providers.base import api_key
    return api_key('PIXABAY_KEY','PIXABAY_API_KEY')


def pixabay_search(query, per=30, cache_dir=None):
    if not 3 <= per <= 200:
        raise ValueError('Provider result count must be between 3 and 200')
    parameters = dict(q=query, per_page=per, safesearch='true', order='popular', video_type='film')
    cache = Path(cache_dir or ROOT/'reports/footage_intelligence/cache/pixabay') / (fingerprint(parameters)+'.json')
    # Read fresh legacy cache entries; new requests use shared quota-aware transport.
    import time
    if cache.exists() and time.time()-cache.stat().st_mtime<86400:
        return read_json(cache)['hits']
    from .providers.transport import HTTPClient
    from .providers.base import settings,ProviderError
    client=HTTPClient(settings(),Path(cache_dir)/'providers.sqlite3' if cache_dir else None)
    try:
        data=client.get_json('pixabay','https://pixabay.com/api/videos/',dict(key=pixabay_key(),**parameters))
    except ProviderError as error:
        raise ValueError(str(error)) from None
    write_json(cache, dict(query=query, parameters=parameters, hits=data.get('hits', [])))
    return data.get('hits', [])


def candidate_url_allowed(url):
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or '').lower()
    return parsed.scheme == 'https' and (host == 'pixabay.com' or host.endswith('.pixabay.com'))


def fetch_candidates(plan, shot, profile, audit, queries, per, get, out):
    validate_library_gap(audit, plan, shot, profile)
    if any(query not in shot['search_queries'] for query in queries):
        raise ValueError('Search queries must come from the reviewed physical shot plan')
    out = Path(out); clips = out/'clips'; clips.mkdir(parents=True, exist_ok=True)
    log = out/'footage_decisions.jsonl'
    # Deduplicate across all variations AND existing library before any download.
    library = library_candidates()
    existing = {c['source_id']: c for c in library}
    existing_hashes = {c['md5']: c for c in library}
    seen, ranked = set(), []
    credits_path = out/'credits.json'
    credits = read_json(credits_path) if credits_path.exists() else {}
    # Existing project candidates are reused across query wording and reruns.
    project_sources = {}
    from .metadata import source_id
    for name, credit in credits.items():
        held = clips/name
        if held.exists():
            project_sources[source_id(credit.get('source', ''))] = held
    for query in queries:
        for hit in pixabay_search(query, per):
            try:
                candidate = normalize_pixabay(hit)
            except (KeyError, ValueError, TypeError):
                append_log(log, dict(stage='metadata', query=query, candidate_id=str(hit.get('id', 'unknown')),
                                     status='rejected', reasons=['malformed_provider_metadata']))
                continue
            decision = filter_metadata(candidate, shot, profile, plan.get('previous_reel'), seen)
            duplicate = candidate['source_id'] in existing
            if duplicate:
                decision['status'] = 'existing_library_clip'
                decision['reasons'].append('already_held_in_library; review_local_source')
            append_log(log, dict(stage='metadata', query=query, candidate={k:v for k,v in candidate.items() if k!='download_url'}, **decision))
            seen.add(candidate['source_id'])
            if not decision['reasons'] and decision['query_matches']:
                ranked.append((decision['retrieval_priority'], candidate, query))
    ranked.sort(key=lambda item: (-item[0], item[1]['candidate_id']))
    downloaded = []
    for _, candidate, query in ranked:
        if len(downloaded) >= get:
            break
        url = candidate.pop('download_url')
        if not candidate_url_allowed(url):
            append_log(log, dict(stage='download', candidate_id=candidate['candidate_id'], status='rejected', reasons=['untrusted_media_url']))
            continue
        name = re.sub(r'[^a-z0-9]+', '_', query.lower())[:45]+'_'+candidate['source_id'].split(':')[-1]+'.mp4'
        target = project_sources.get(candidate['source_id'], clips/name)
        name = target.name
        temporary = target.with_suffix('.mp4.part')
        try:
            if not target.exists():
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'footage-reels/1.0'}), timeout=120) as response, temporary.open('wb') as handle:
                    shutil.copyfileobj(response, handle, length=1024*1024)
                # Probe the downloaded bytes, not the API's claimed size or filename.
                info = probe(temporary)
                temporary.replace(target)
            else:
                info = probe(target)
            candidate.update(path=str(target.resolve()), width=info['width'], height=info['height'], duration=info['duration'], md5=file_hash(target,'md5'))
            actual = filter_metadata(candidate, shot, profile, plan.get('previous_reel'))
            if candidate['md5'] in existing_hashes:
                actual['reasons'].append('duplicate_library_bytes; reuse_library_file')
            append_log(log, dict(stage='actual_download', candidate=candidate, status='rejected' if actual['reasons'] else 'unverified', reasons=actual['reasons']))
            credits[name] = dict(query=query, source=candidate['source_url'], author=candidate['author'], licence=candidate['licence'],
                duration=info['duration'], size=f"{info['width']}x{info['height']}", tags=candidate['tags'],
                is_ai_generated=candidate['ai_flag'], md5=candidate['md5'], profile=profile['name'],
                status='rejected' if actual['reasons'] else 'unverified; requires visual review', score=None)
            write_json(credits_path, credits)
            if not actual['reasons']:
                downloaded.append(candidate)
                project_sources[candidate['source_id']] = target
        except Exception as error:
            # Failed downloads remain .part for diagnosis; no library/source deletion.
            append_log(log, dict(stage='download', candidate_id=candidate['candidate_id'], status='failed', error_type=type(error).__name__))
    report = dict(shot_id=shot['id'], candidates=downloaded, status='unverified',
        gap_remaining=not downloaded, note='Downloads are candidates, never approved picks. Review actual frames and motion.')
    write_json(out/f'candidates_{shot["id"]}.json', report)
    return report
