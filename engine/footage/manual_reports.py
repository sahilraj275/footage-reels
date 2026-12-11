import html
import shutil
from pathlib import Path
from urllib.parse import quote

from .config import write_json
from .shared_project import project_configuration,manual_filename


def clock_time(seconds):
    return f'{int(seconds)//60:02}:{seconds%60:05.2f}'


def reports(plan,state,directory,manual_directory,policy=None):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    missing,awaiting,library_pending=[],[],[]
    totals=dict(total_required_shots=len(plan['shots']),pixabay=0,coverr=0,manual=0,library=0,
                approved=0,rejected_candidates=0,missing_shots=0,awaiting_visual_verification=0)
    for i,shot in enumerate(plan['shots']):
        progress=state['shots'][shot['id']]
        totals['rejected_candidates']+=sum(c['status']=='REJECTED' for c in progress['candidates'].values())
        if progress['status']=='APPROVED':
            totals['approved']+=1;provider=progress['selected']['candidate']['provider']
            totals[provider]=totals.get(provider,0)+1
        if progress['status']=='AWAITING_VISUAL_VERIFICATION':awaiting.append(shot['id'])
        if progress['status']=='PENDING':library_pending.append(dict(shot_id=shot['id'],reason=progress.get('library_review_needed','Library review required')))
        if progress['status'] not in ('MISSING_FOOTAGE','REJECTED'):continue
        policy=policy or project_configuration()
        manual_rules=policy['manual_fallback'];queries=shot['search_queries'][:manual_rules['queries_per_missing_shot']]
        reasons=[]
        for provider in state.get('provider_order',('pixabay','coverr')):
            attempts=progress['attempts'].get(provider,[])
            errors=[a['error']['kind'] for a in attempts if a.get('error')]
            errors.extend(c['technical_error']['kind'] for c in progress['candidates'].values() if c.get('technical_error') and c['search_provider']==provider)
            rejected=sum(c['status']=='REJECTED' and c['candidate']['provider']==provider for c in progress['candidates'].values())
            rejection_reasons=sorted({r for c in progress['candidates'].values() if c['status']=='REJECTED' and c['search_provider']==provider for r in c.get('reasons',[])})
            empty=sum(a.get('result_count')==0 and not a.get('error') for a in attempts)
            reasons.append(f'{provider}: {len(attempts)} search attempts, {rejected} rejected candidates'+
                           ('; technical failures: '+', '.join(sorted(set(errors))) if errors else '; no verified suitable candidate')+
                           (f'; {empty} successful empty searches' if empty else '')+
                           ('; rejection reasons: '+'; '.join(rejection_reasons[:5]) if rejection_reasons else ''))
        if progress.get('manual_failure'):reasons.append(progress['manual_failure'])
        missing.append(dict(shot_number=i+1,shot_id=shot['id'],status='MISSING_FOOTAGE',start=shot['start'],end=shot['end'],
            lyrics=shot['lyrics'],required_duration=shot['required_duration'],emotional_intent=shot['emotional_intent'],
            scene=shot['scene'],lighting=shot['lighting'],palette=shot['palette'],perspective=shot['perspective'],movement=shot['movement'],
            requirements='Vertical preferred, native 9:16 crop at least 1080x1920; landscape normally needs 4K. No AI, drone, time-lapse, embedded text/logos or distracting motion.',
            searches=[dict(query=q,url=manual_rules['search_base_url']+quote(q,safe='')+'/') for q in queries],
            expected_filename=manual_filename(i+1,policy),place_in=str(Path(manual_directory).resolve()),
            source_manifest=str((Path(manual_directory)/manual_rules['manifest']).resolve()),reason=' | '.join(reasons)))
    totals['missing_shots']=len(missing);totals['awaiting_visual_verification']=len(awaiting)
    totals['pending_library_reviews']=len(library_pending)
    totals['pending_provider_requests']=sum(p['status'] in ('SEARCHING_PIXABAY','SEARCHING_COVERR') for p in state['shots'].values())
    totals['completion_percentage']=round(totals['approved']/max(1,totals['total_required_shots'])*100,1)
    payload=dict(summary=totals,missing=missing,awaiting_visual_verification=awaiting,library_review_required=library_pending,render=state.get('render',{}))
    write_json(directory/'summary.json',payload);write_json(directory/'missing_footage.json',missing)
    lines=[f"Footage progress: {totals['approved']}/{totals['total_required_shots']} approved ({totals['completion_percentage']}%)",
           f'Place manual downloads in: {Path(manual_directory).resolve()}',
           'Add each original Pexels video URL and optional creator name to sources.csv. Then run resume.',
           'Awaiting visual verification: '+(', '.join(awaiting) or 'none'),'']
    sections=[]
    for item in missing:
        title=f"SHOT {item['shot_number']:02} — MISSING FOOTAGE ({item['shot_id']})"
        detail=[title,f"Timeline: {clock_time(item['start'])}–{clock_time(item['end'])}",f"Lyrics: {item['lyrics']}",
            f"Duration: {item['required_duration']:.3f} seconds",f"Emotion: {item['emotional_intent']}",f"Visual: {item['scene']}",
            f"Lighting: {item['lighting']}",f"Palette: {item['palette']}",f"Perspective: {item['perspective']}",
            f"Movement: {item['movement']}",f"Orientation/resolution: {item['requirements']}",
            f"Save as: {item['expected_filename']}",f"Reason: {item['reason']}"]
        lines.extend(detail)
        for n,search in enumerate(item['searches'],1):lines.append(f"{n}. {search['query']}\n   {search['url']}")
        lines.append('')
        links=''.join(f'<li><a href="{html.escape(s["url"],quote=True)}">{html.escape(s["query"])}</a></li>' for s in item['searches'])
        sections.append('<section><h2>'+html.escape(title)+'</h2>'+''.join('<p>'+html.escape(s)+'</p>' for s in detail[1:])+'<ol>'+links+'</ol></section>')
    (directory/'missing_footage.txt').write_text('\n'.join(lines),encoding='utf-8')
    logo=Path(__file__).with_name('assets')/'coverr-logo-white.svg'
    logo_url='https://storage.googleapis.com/coverr-public/logos/logo-white.svg'
    if logo.exists():
        (directory/'assets').mkdir(exist_ok=True);shutil.copy2(logo,directory/'assets/coverr-logo-white.svg');logo_url='assets/coverr-logo-white.svg'
    attribution='<p>Footage search providers: <a href="https://pixabay.com">Pixabay</a> · <a href="https://coverr.co"><img alt="Coverr" width="94" src="'+logo_url+'"></a></p>'
    page='<!doctype html><meta charset="utf-8"><title>Missing footage</title><style>body{font:17px Segoe UI,sans-serif;background:#171b20;color:#eee;max-width:1000px;margin:32px auto;padding:20px}a{color:#a5d6fa}section{border-top:1px solid #555;margin-top:30px;padding-top:12px}img{vertical-align:middle}</style>'
    page+='<h1>Footage progress</h1>'+''.join('<p>'+html.escape(s)+'</p>' for s in lines[:4])+''.join(sections)+attribution
    (directory/'missing_footage.html').write_text(page,encoding='utf-8')
    return payload
