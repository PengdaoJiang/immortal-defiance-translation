import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('ranges', nargs='+', help='source-unit:first-last')
    args = parser.parse_args()
    windows = []
    for value in args.ranges:
        unit, span = value.split(':')
        first, last = map(int, span.split('-'))
        windows.append((int(unit), first, last))
    path = ROOT / 'build/manifests/paragraphs.jsonl'
    evidence = JOB / 'source-windows.jsonl'
    seen = {}
    if evidence.exists():
        seen = {r['paragraph_id']: r for r in map(json.loads, evidence.read_text(encoding='utf-8').splitlines())}
    count = 0
    for line in path.read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        unit = int(row['source_unit_id'][3:])
        if any(unit == u and first <= row['ordinal'] <= last for u, first, last in windows):
            text = row['zh_critical']
            assert sha(text.encode('utf-8')) == row['critical_sha256']
            print(row['paragraph_id'], text.strip())
            seen[row['paragraph_id']] = row
            count += 1
    evidence.write_text(''.join(json.dumps(seen[k], ensure_ascii=False) + '\n' for k in sorted(seen)), encoding='utf-8')
    print('DISPLAYED', count, 'paragraphs; extraction is not a literary reading certificate')

if __name__ == '__main__':
    main()
