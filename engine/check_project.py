"""Offline validation of the canonical instructions, policy, references and saved state."""
import argparse
import sys

from footage.config import ROOT,read_json,write_json,fingerprint
from footage.shared_project import validate_repository,read_snapshot,renderer_parameters


def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--project');cli.add_argument('--out')
    args=cli.parse_args(argv);result=validate_repository()
    if args.project:
        from pathlib import Path
        if Path(args.project).name!=args.project or args.project in ('.','..'):raise ValueError('Use one project folder name')
        project=ROOT/'input'/args.project;path=project/'footage/progress.json';snapshot=read_snapshot(project)
        result['project']=dict(name=args.project,state_exists=path.exists(),snapshot_id=snapshot[0]['snapshot_id'] if snapshot else None)
        if path.exists():
            state=read_json(path);plan=read_json(state['plan_path'])
            if state['plan_fingerprint']!=fingerprint(plan):result['errors'].append('saved_shot_plan_changed')
            if snapshot and state.get('configuration_snapshot_id') not in (None,snapshot[0]['snapshot_id']):result['errors'].append('saved_configuration_snapshot_mismatch')
            result['project']['shots']={k:s['status'] for k,s in state['shots'].items()}
        else:result['project']['note']='Legacy draft: inspect intake/pitch/lyric_plan/picks manifests; do not invent approval or restart selection.'
    result['status']='failed' if result['errors'] else 'passed'
    if args.out:write_json(args.out,result)
    print(result['status']+': '+str(len(result['errors']))+' errors')
    for error in result['errors']:print(error)
    return 2 if result['errors'] else 0


if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,KeyError) as error:print('Shared project check stopped: '+str(error),file=sys.stderr);sys.exit(2)
