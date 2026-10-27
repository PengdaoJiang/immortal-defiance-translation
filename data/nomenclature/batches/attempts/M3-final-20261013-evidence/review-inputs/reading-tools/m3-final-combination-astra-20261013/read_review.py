"""Read-only, bounded display of the frozen P and exact old carriers."""
from pathlib import Path
import json
import sys

ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-05'
D = json.loads((P / 'precise-delta.json').read_text('utf-8-sig'))
S = [json.loads(x) for x in (P / 'local-source-lock.jsonl').read_text('utf-8-sig').splitlines()]

if len(sys.argv) > 1 and sys.argv[1] == 'source':
    lo, hi = map(int, sys.argv[2:4])
    for i in range(lo, hi + 1):
        x = S[i - 1]
        print(f"[{i}] {x['paragraph_id']} {x['zh_critical']}")
elif len(sys.argv) > 1 and sys.argv[1] == 'group':
    g = next(g for g in D['deltas'] if g['review_item'] == sys.argv[2])
    for k, v in g.items():
        if k not in ('map_selectors', 'text_selectors', 'uses'):
            print(k, json.dumps(v, ensure_ascii=False))
    mode = sys.argv[3] if len(sys.argv) > 3 else 'all'
    for j, u in enumerate(g['uses'] if mode in ('all', 'uses') else [], 1):
        print('USE', j, json.dumps({k: v for k, v in u.items() if k not in ('source_lock', 'map_carriers')}, ensure_ascii=False))
        print('LOC', json.dumps(u['source_lock'], ensure_ascii=False))
        print('CARRIERS', json.dumps(u['map_carriers'], ensure_ascii=False))
    for sel in g['text_selectors'] if mode in ('all', 'texts') else []:
        lines = (ROOT / D['files'][sel['file']]).read_text('utf-8-sig').splitlines()
        print('TEXT-SELECTOR', json.dumps(sel, ensure_ascii=False))
        print('OLD-TEXT', lines[sel['expected_text']['line'] - 1])
    for sel in g['map_selectors'] if mode in ('all', 'maps') else []:
        print('MAP-REPLACE', json.dumps({k: v for k, v in sel.items() if k != 'expected_rows'}, ensure_ascii=False))
        lines = (ROOT / D['files'][sel['file']]).read_text('utf-8-sig').splitlines()
        for n in sel['lines']:
            print('OLD-MAP', sel['file'], n, lines[n - 1])
