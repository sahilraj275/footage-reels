"""Library-first, evidence-backed footage selection. Run with --help.

These commands produce plans/reports/review evidence only; renderers are untouched.
"""
import argparse
import sys
from pathlib import Path

from footage.config import ROOT, file_hash, load_profile, read_json, write_json
from footage.metadata import library_candidates
from footage.planning import build_plan
from footage.ranking import append_log, evaluate, rank_evaluations, sequence_check
from footage.sourcing import scout_library
from footage.visual import make_evidence
from footage.shared_project import reference_path,validate_repository,validate_pipeline_configuration,configuration


def load_plan(path, profile):
    plan = read_json(path)
    rebuilt = build_plan(plan, profile)
    if plan.get('profile') != profile['name']:
        raise ValueError('Plan/profile mismatch')
    for old, new in zip(plan['shots'], rebuilt['shots']):
        if old.get('fingerprint') != new['fingerprint']:
            raise ValueError('Plan was changed; rebuild it before reviewing footage')
    return plan


def find_shot(plan, identity):
    found = next((s for s in plan['shots'] if s['id'] == identity), None)
    if found is None:
        raise ValueError('Unknown shot ID: '+identity)
    return found


def candidate_from_file(path, identity=None):
    data = read_json(path)
    if 'candidates' in data:
        if not identity:
            raise ValueError('--candidate-id is required with a candidates report')
        return next(c for c in data['candidates'] if c['candidate_id'] == identity)
    return data


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--profile', help='Reusable profile JSON; default REAL_WORLD_CINEMATIC')
    commands = cli.add_subparsers(dest='command', required=True)
    plan = commands.add_parser('plan', help='Validate song analysis and generate physical queries per shot')
    plan.add_argument('brief'); plan.add_argument('--out', required=True)
    library = commands.add_parser('library', help='Rank the existing library and create a gap-audit template')
    library.add_argument('--plan', required=True); library.add_argument('--shot', required=True); library.add_argument('--out', required=True)
    for name in ('evidence', 'benchmark'):
        evidence = commands.add_parser(name, help='Extract full context, proposed crops and ordered motion samples')
        evidence.add_argument('--plan', required=True); evidence.add_argument('--shot', required=True)
        evidence.add_argument('--clip', required=name=='evidence'); evidence.add_argument('--out', required=True)
        evidence.add_argument('--in-point', type=float, default=0.); evidence.add_argument('--speed', type=float, default=1.)
        evidence.add_argument('--crop', help='Normalized left,top,right,bottom; default centred 9:16')
    score = commands.add_parser('evaluate', help='Apply metadata hard gates, evidence checks and the visual rubric')
    score.add_argument('--plan', required=True); score.add_argument('--shot', required=True)
    source = score.add_mutually_exclusive_group(required=True)
    source.add_argument('--candidate'); source.add_argument('--library-id')
    score.add_argument('--candidate-id'); score.add_argument('--evidence'); score.add_argument('--review')
    score.add_argument('--out', required=True)
    for name in ('rank', 'sequence'):
        sequence = commands.add_parser(name, help='Rank reviewed candidates' if name=='rank' else 'Validate the whole sequence before user clip approval')
        sequence.add_argument('--plan', required=True); sequence.add_argument('--evaluations', nargs='+', required=True)
        sequence.add_argument('--review'); sequence.add_argument('--out', required=True)
    return cli


def main(argv=None):
    args = parser().parse_args(argv)
    profile = load_profile(args.profile)
    shared=validate_repository()
    if shared['errors']:raise ValueError('Shared project validation failed: '+'; '.join(shared['errors']))
    validate_pipeline_configuration(profile,configuration('providers'))
    if args.command == 'plan':
        result = build_plan(read_json(args.brief), profile)
    else:
        plan = load_plan(args.plan, profile)
        if hasattr(args, 'shot'):
            shot = find_shot(plan, args.shot)
        if args.command == 'library':
            result = scout_library(plan, shot, profile, args.out)
        elif args.command in ('evidence', 'benchmark'):
            benchmark = args.command == 'benchmark'
            clip = reference_path(profile) if benchmark else Path(args.clip)
            if benchmark and file_hash(clip) != profile['reference']['sha256']:
                raise ValueError('Benchmark reference bytes differ from the calibrated reference')
            result = make_evidence(clip, shot, args.out, profile, args.in_point, args.speed,
                [float(v) for v in args.crop.split(',')] if args.crop else None, benchmark=benchmark)
            print(f"{result['status']}: evidence.json, frames.jpg, motion.jpg and review_template.json -> {args.out}")
            return 0
        elif args.command == 'evaluate':
            candidate = (next(c for c in library_candidates() if c['candidate_id'] == args.library_id)
                         if args.library_id else candidate_from_file(args.candidate, args.candidate_id))
            result = evaluate(candidate, shot, profile, read_json(args.evidence) if args.evidence else None,
                              read_json(args.review) if args.review else None, plan.get('previous_reel'))
            append_log(Path(args.out).parent/'selection_decisions.jsonl', result)
        elif args.command in ('rank', 'sequence'):
            evaluations = [read_json(p) for p in args.evaluations]
            result = (rank_evaluations(plan, evaluations, profile) if args.command=='rank'
                      else sequence_check(plan, evaluations, profile, read_json(args.review) if args.review else None))
            append_log(Path(args.out).parent/'selection_decisions.jsonl', dict(stage=args.command, **result))
    write_json(args.out, result)
    print(f"{result.get('status', 'report ready')} -> {args.out}")
    if result.get('status') in ('rejected', 'unverified', 'blocked', 'gaps_require_better_footage'):
        return 2
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, StopIteration, OSError) as error:
        print(f'Footage selection stopped: {error}', file=sys.stderr)
        sys.exit(2)
