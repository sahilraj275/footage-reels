"""Persistent footage selection: library -> Pixabay -> Coverr -> manual Pexels.

python engine/footage_fetch.py init Song --plan input/Song/shot_plan.json
python engine/footage_fetch.py resume Song
"""
import argparse
import sys
from pathlib import Path

from footage.config import ROOT,load_profile,read_json,write_json
from footage.providers.base import settings
from footage.workflow import FootageWorkflow
from footage.render_handoff import bind_renderer
from footage.sourcing import scout_library,pixabay_search
from footage.locking import file_lock
from footage.shared_project import cli_configurations,validate_repository


def search(q,per):
    return pixabay_search(q,per)


def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('command',choices=['init','run','resume','status','bind-renderer','use-library','inspect','record-use','retry-render'])
    cli.add_argument('project')
    cli.add_argument('--plan');cli.add_argument('--profile');cli.add_argument('--settings')
    cli.add_argument('--renderer');cli.add_argument('--shot');cli.add_argument('--candidate-id');cli.add_argument('--library-id')
    cli.add_argument('--in-point',type=float);cli.add_argument('--speed',type=float);cli.add_argument('--crop')
    cli.add_argument('--publication-id')
    args=cli.parse_args(argv)
    if Path(args.project).name!=args.project or args.project in ('.','..'):cli.error('project must be one folder name')
    project=ROOT/'input'/args.project
    progress=project/'footage/progress.json'
    plan_path=Path(args.plan) if args.plan else (Path(read_json(progress)['plan_path']) if progress.exists() else project/'shot_plan.json')
    if not plan_path.exists():cli.error('Supply the existing validated --plan; lyrics/shot plans are never recreated on resume')
    shared_check=validate_repository()
    if shared_check['errors']:raise ValueError('Shared project validation failed: '+'; '.join(shared_check['errors']))
    profile,config=cli_configurations(project,args.profile,args.settings)
    flow=FootageWorkflow(project,plan_path,profile,config)
    if args.command=='init':
        with file_lock(flow.directory/'progress.lock'):
            state=flow.load()
            for shot in flow.plan['shots']:
                report=scout_library(flow.plan,shot,profile,flow.directory/'library_reports'/(shot['id']+'.json'))
                audit_path=flow.directory/'library_audits'/(shot['id']+'.json')
                if not audit_path.exists():write_json(audit_path,report['audit_template'])
            if args.renderer:bind_renderer(project,flow.plan,args.renderer)
            flow.save(state)
        print('Initialized. Inspect the library reports and fill actual gap audits under '+str(flow.directory/'library_audits'))
        return 0
    if args.command=='bind-renderer':
        if not args.renderer:cli.error('--renderer is required')
        bind_renderer(project,flow.plan,args.renderer);print('Bound existing renderer; no renderer code changed.');return 0
    if args.command=='status':
        state=flow.load()
        for shot in flow.plan['shots']:print(shot['id'],state['shots'][shot['id']]['status'])
        print('Render:',state['render']['status']);return 0
    if args.command=='record-use':
        if not args.publication_id:cli.error('--publication-id is required after actual delivery/publication')
        selected={s['selected']['evidence']['clip_sha256'] for s in flow.load()['shots'].values() if s.get('selected')}
        flow.library.record_use(project.name,args.publication_id,selected)
        print('Recorded publication use.');return 0
    if args.command=='retry-render':
        with file_lock(flow.directory/'progress.lock'):
            state=flow.load()
            if state['render'].get('status') not in ('FAILED_RENDER','BLOCKED_RENDER_CONTRACT','WAITING_FOR_OTHER_RENDER'):
                raise ValueError('Only retry a failed or blocked render; a running/finished render is preserved')
            state['render']['status']='NOT_STARTED';flow.save(state)
    options={}
    if args.in_point is not None:options['in_point']=args.in_point
    if args.speed is not None:options['speed']=args.speed
    if args.crop:options['crop']=[float(v) for v in args.crop.split(',')]
    if args.command=='use-library':
        if not args.shot or not args.library_id:cli.error('--shot and --library-id are required')
        candidate=next(c for c in flow.legacy+flow.library.candidates() if c['candidate_id']==args.library_id)
        flow.add_library_candidate(args.shot,candidate,options)
        print('Library evidence prepared; actual visual review required.');return 0
    if args.command=='inspect':
        if not args.shot or not args.candidate_id:cli.error('--shot and --candidate-id are required')
        with file_lock(flow.directory/'progress.lock'):
            state=flow.load();shot=next(s for s in flow.plan['shots'] if s['id']==args.shot)
            progress=state['shots'][args.shot];row=progress['candidates'][args.candidate_id]
            if row.get('evidence_path'):
                ev=read_json(row['evidence_path']);row['source_options']={k:ev[k] for k in ('in_point','speed','crop')}
            row.setdefault('source_options',{}).update(options);row['status']='SHORTLISTED'
            progress.update(status='AWAITING_VISUAL_VERIFICATION',selected=None)
            flow.materialize(state,shot,row,flow.plan['shots'].index(shot));flow.save(state)
        print('Evidence updated. Previous review must match the new evidence.');return 0
    state,summary=flow.run();s=summary['summary']
    print(f"Shots {s['approved']}/{s['total_required_shots']} approved ({s['completion_percentage']}%). Pixabay {s['pixabay']}, Coverr {s['coverr']}, manual {s['manual']}, library {s['library']}.")
    print(f"Rejected candidates {s['rejected_candidates']}; missing {s['missing_shots']}; awaiting visual review {s['awaiting_visual_verification']}.")
    if s['pending_library_reviews']:print('Library review required: '+str(flow.directory/'library_audits'))
    if s['pending_provider_requests']:print('A shared provider request is in progress; resume after it finishes. No duplicate request was sent.')
    if s['missing_shots']:
        print('Find clips using '+str(flow.directory/'reports/missing_footage.html'))
        print('Place the expected shot_XX.mp4 files in '+str(flow.manual.directory)+' and fill sources.csv, then resume.')
    print('Render:',state['render']['status'])
    return 0 if s['approved']==s['total_required_shots'] else 2


if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,KeyError,StopIteration) as error:
        print('Footage workflow stopped: '+str(error),file=sys.stderr);sys.exit(2)
