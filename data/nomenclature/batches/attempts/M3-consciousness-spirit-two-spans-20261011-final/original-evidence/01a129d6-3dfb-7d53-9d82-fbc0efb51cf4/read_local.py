"""Read-only range display for the two assigned literary constructions."""
from pathlib import Path
import argparse
import json

ROOT = Path('.')

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='mode', required=True)
    p = sub.add_parser('lines')
    p.add_argument('path')
    p.add_argument('ranges', nargs='+')
    p = sub.add_parser('source')
    p.add_argument('windows', nargs='+', help='source unit:first-last, or source unit:all')
    args = parser.parse_args()
    if args.mode == 'lines':
        lines = (ROOT / args.path).read_text(encoding='utf-8-sig').splitlines()
        for bounds in args.ranges:
            lo, hi = map(int, bounds.split('-'))
            for n in range(lo, hi + 1):
                print(f'{n}: {lines[n-1]}')
    else:
        windows = []
        for spec in args.windows:
            unit, span = spec.split(':')
            lo, hi = (1, 100000) if span == 'all' else map(int, span.split('-'))
            windows.append((f'SU-{int(unit):06}', lo, hi))
        count = 0
        with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as handle:
            for line in handle:
                row = json.loads(line)
                if any(row['source_unit_id'] == unit and lo <= row['ordinal'] <= hi for unit, lo, hi in windows):
                    print(row['paragraph_id'] + ' ' + row['zh_critical'])
                    count += 1
        print(f'Displayed {count} complete paragraphs.')

if __name__ == '__main__':
    main()
