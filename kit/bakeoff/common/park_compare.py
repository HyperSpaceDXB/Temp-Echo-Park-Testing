"""Score completed park runs against the same dancers and poses as job 0009."""
import argparse
import json

from compare import dancers, report, roster, score
from measure import CLIPS, validate
from park_measure import RESULTS, completed, park_root


def references(clip):
    def read(name):
        return validate(RESULTS/'anchors'/name/clip, overlay=False)[1]

    slots = roster(clip, read('maxine/bpe-contact'))
    targets = {key: dancers(read(name), slots)[0] for key, name in
               [('rtmw', 'rtmw3d/rtmw-x-2d'), ('sam', 'sam3dbody')]}
    return slots, targets


def values(row):
    return dict(missing=row['presence']['missing'],
                false_person_frames=row['presence']['false_person_frames'],
                sam_alignment=row['alignment']['sam']['mean'], jitter=row['jitter']['mean'],
                frame_ms=row['frame_ms'], pose_ms=row['pose_ms'], detector_ms=row['detector_ms'])


def paired(laptop, park):
    left, right = values(laptop), values(park)
    count = park['presence']['expected_person_frames']
    limits = dict(missing=.01*count, false_person_frames=.01*count,
                  sam_alignment=.005, jitter=.10*(left['jitter'] or 0))
    flags = []
    for key, limit in limits.items():
        a, b = left[key], right[key]
        if (a is None) != (b is None) or (a is not None and abs(a-b) > limit):
            flags.append(key)
    return dict(laptop=left, park=right, flags=flags)


def compare_park(root):
    baseline = json.loads((RESULTS/'final/comparison.json').read_text(encoding='utf8'))['variants']
    results, table = {}, {}
    for clip in CLIPS:
        folders = list(completed(root, clip))
        if not folders:
            continue
        slots, targets = references(clip)
        for folder in folders:
            label = folder.parent.name
            try:
                row = score(folder, slots, targets, overlay=False)
            except (OSError, ValueError, KeyError, IndexError, TypeError, AssertionError) as exc:
                print('SKIP invalid', folder, exc)
                continue
            results.setdefault(label, {})[clip] = row
            laptop = baseline.get(label, {}).get(clip)
            if laptop is not None:
                pair = paired(laptop, row)
                table.setdefault(label, {})[clip] = pair
                if pair['flags']:
                    print('CHECK POSES', label, clip, *pair['flags'])

    data = report(results)
    data['method']['laptop_vs_park'] = (
        'Flag absolute changes above 1% of expected person-frames for either count, '
        '0.005 reference box heights for SAM alignment, or 10% of laptop jitter. '
        'Also flag loss or gain of a measurable value. Times are not flagged.')
    data['laptop_vs_park'] = table
    root.mkdir(parents=True, exist_ok=True)
    dest = root/'comparison_park.json'
    # Retain the full per-frame detail within the return link's 2 MB limit.
    dest.write_text(json.dumps(data, separators=(',', ':'), allow_nan=False)+'\n', encoding='utf8')
    print('Compared', sum(map(len, results.values())), 'runs,', sum(map(len, table.values())),
          'pairs,', dest, dest.stat().st_size, 'bytes')
    if dest.stat().st_size >= 2_000_000:
        print('WARNING comparison exceeds sync limit. Include the table in RESULTS_PARK.md.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', help='use final_parktest only')
    compare_park(park_root(parser.parse_args().test))
