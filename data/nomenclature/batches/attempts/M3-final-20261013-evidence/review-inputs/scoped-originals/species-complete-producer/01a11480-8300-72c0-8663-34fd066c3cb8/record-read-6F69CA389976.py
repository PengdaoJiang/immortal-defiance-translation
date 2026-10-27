"""Bookkeeping only: record the range just fully displayed and judged in prose.
Does not infer dispositions, validate N4, or alter any input.
"""
import json
import pathlib
import sys

first, stop = map(int, sys.argv[1:3])
p = pathlib.Path('use-map.jsonl')
rows = {r['anchor']: r for r in map(json.loads, p.read_text(encoding='utf-8').splitlines())}
hits = [json.loads(s) for s in pathlib.Path('inputs/lexical-hits.jsonl').read_text(encoding='utf-8').splitlines()]
for r in hits[first:stop]:
    if r['anchor'] in rows:
        continue
    rows[r['anchor']] = {'anchor': r['anchor'], 'item_ids': sorted(r['matches']),
        'reading': f'read-sequential-{first}-{stop-1}',
        'dispositions': {i: f'See species-production.md sequential-{first}-{stop-1} and N3; no automatic entity classification' for i in r['matches']},
        'n4_complete': False}
p.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in sorted(rows.values(), key=lambda r: r['anchor'])), encoding='utf-8')
