"""Run p08 from a kit. Use common's Python. See PARK_MEASURE.md."""
import argparse
from contextlib import contextmanager, nullcontext
import json
from pathlib import Path
import shutil
import tempfile

from measure import BASE, CLIPS, GROUP, MAIN, jobs, measure

RESULTS = BASE / 'results'


def park_root(test):
    return RESULTS / ('final_parktest' if test else 'final_park')


def completed(root, clip):
    """A failed retry can leave metrics and even an overlay behind."""
    for path in sorted(root.glob(f'*/*/{clip}/run.json')):
        try:
            if json.loads(path.read_text(encoding='utf8'))[-1].get('valid'):
                yield path.parent
            else:
                print('SKIP failed or unfinished', path.parent.relative_to(root))
        except (OSError, ValueError, IndexError, KeyError, AttributeError, TypeError) as exc:
            print('SKIP unreadable', path, exc)


@contextmanager
def single_engines(variant):
    """Expose FAB's original detector and batch-one engine through FAB_ENGINES."""
    source = BASE/'fab/models/engines'
    cache = BASE/'_cache'
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache, prefix='fab_single_') as tmp:
        for pattern in ('*/detector.engine*', f'*/{variant}/body-m1.engine*'):
            for src in source.glob(pattern):
                dest = Path(tmp)/src.relative_to(source)
                dest.parent.mkdir(parents=True, exist_ok=True)
                try:
                    dest.hardlink_to(src)
                except OSError:
                    shutil.copy2(src, dest)
        yield tmp


def plan(phase, single):
    if single:
        for v in MAIN['fab']:
            yield 'fab', v, v+'-single', GROUP, []
        yield 'gemx', 'gemx-body-single', 'gemx-body-single', GROUP, []
    else:
        yield from jobs(phase)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phases', nargs='*', metavar='PHASE', help='A, B, C, D or S (solo controls) in execution order')
    parser.add_argument('--ready', action='store_true', help='only list readiness, without using the GPU')
    parser.add_argument('--candidate', choices=MAIN)
    parser.add_argument('--single', action='store_true', help='A only: FAB and GEM-X serial group controls')
    parser.add_argument('--label', help='output label, e.g. medium, fab-s-torch or medium-d10')
    parser.add_argument('--clip', choices=CLIPS)
    parser.add_argument('--test', action='store_true', help='use JOB0017_TEST.txt and final_parktest only')
    args = parser.parse_args()
    if args.ready == bool(args.phases) or any(p not in list('ABCDS') for p in args.phases):
        parser.error('choose --ready or one or more phases A, B, C, D, S')
    if args.single and args.phases != ['A']:
        parser.error('--single requires phase A alone')

    marker = 'JOB0017_TEST.txt' if args.test else 'PARK_READY.txt'
    ready = {c for c in MAIN if (BASE/c/marker).is_file()}
    for c in MAIN:
        print('READY' if c in ready else 'SKIP not set up tonight', c, flush=True)
    if args.ready:
        return

    matched = False
    for phase in args.phases:
        for c, variant, label, clips, extra in plan(phase, args.single):
            if (args.candidate and c != args.candidate) or (args.label and label != args.label):
                continue
            if args.clip and args.clip not in clips:
                continue
            matched = True
            if c not in ready:
                continue
            if c == 'maxine' and variant != 'legacy34' and not args.label:
                print('SKIP optional Maxine', label, '(select explicitly if installed)')
                continue
            engines = single_engines(variant) if args.single and c == 'fab' else nullcontext()
            with engines as folder:
                for clip in clips:
                    if not args.clip or clip == args.clip:
                        measure(c, variant, label, clip, extra, False,
                                root=park_root(args.test), fab_engines=folder)
    if not matched:
        parser.error('no such candidate, label and clip in the selected phases')


if __name__ == '__main__':
    main()
