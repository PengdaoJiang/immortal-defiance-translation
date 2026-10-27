"""Bounded read-only source display and exact-span QA. No project assembly."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-06'

def sha(b):
    return hashlib.sha256(b).hexdigest().upper()

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def main():
    if sys.argv[1] == 'source':
        units = set(map(int, sys.argv[2:]))
        scope = read(P / 'source-read-scope.json')
        selected = {x['anchor'] for x in scope['paragraphs'] if int(x['anchor'].split('-')[1]) in units}
        count = 0
        for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
            p = json.loads(line)
            if p['paragraph_id'] in selected:
                print(p['paragraph_id'] + ' ' + p['zh_critical'])
                count += 1
        print('FULL PARAGRAPHS DISPLAYED:', count)
    elif sys.argv[1] == 'document':
        path = ROOT / sys.argv[2]
        start, stop = map(int, sys.argv[3:5])
        lines = path.read_text(encoding='utf-8-sig').splitlines()
        for i in range(start - 1, min(stop, len(lines))):
            print(f'{i+1}: {lines[i]}')
    else:
        raise ValueError('Unknown read operation')

if __name__ == '__main__':
    main()
