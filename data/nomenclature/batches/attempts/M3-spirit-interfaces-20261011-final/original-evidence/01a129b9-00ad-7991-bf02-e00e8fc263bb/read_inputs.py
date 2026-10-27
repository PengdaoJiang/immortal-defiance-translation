"""Read-only scoped evidence display. No upstream or host files are written."""
import json
import pathlib
import sys

ROOT = pathlib.Path('.')
P = ROOT / 'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02'
INPUTS = {x['key']: x for x in json.loads((P/'input-locks.json').read_text(encoding='utf-8'))['inputs']}

if sys.argv[1] == 'source':
    chapters = {int(x) for x in sys.argv[2:]}
    for line in (P/'source-windows.jsonl').read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        if int(row['source_unit_id'].split('-')[1]) in chapters:
            print(row['paragraph_id'], row['zh_critical'].strip())
elif sys.argv[1] == 'read':
    for spec in sys.argv[2:]:
        key, _, ranges = spec.partition(':')
        path = ROOT / INPUTS[key]['path']
        lines = path.read_text(encoding='utf-8').splitlines()
        indexes = set(range(1,len(lines)+1)) if not ranges else set()
        for part in ranges.split(',') if ranges else []:
            a, _, b = part.partition('-')
            indexes.update(range(int(a), int(b or a)+1))
        print('\nFILE', key, INPUTS[key]['path'])
        for i, line in enumerate(lines,1):
            if i in indexes:
                print(f'{i}: {line}')
