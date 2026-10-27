"""Read-only display of locked local adjudication inputs. No corpus generation."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(r'.')
P = ROOT / 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-01'
C = ROOT / 'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-02'

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

mode = sys.argv[1]
if mode == 'source':
    records = read_json(C / 'source-reading-register.json')['records']
    lo, hi = map(int, sys.argv[2:4])
    selected = {r['anchor']: (i, r) for i, r in enumerate(records, 1) if lo <= i <= hi}
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
        row = json.loads(line)
        key = row.get('paragraph_id')
        if key in selected:
            print(selected[key][0], key, row['zh_critical'])
elif mode == 'routes':
    lo, hi = map(int, sys.argv[2:4])
    p = [json.loads(line) for line in (P / 'actual-use-routes.jsonl').read_text('utf-8-sig').splitlines()]
    c = list(csv.DictReader((C / 'route-dispositions.tsv').open(encoding='utf-8-sig'), delimiter='\t'))
    seen = set()
    for i in range(lo - 1, hi):
        row, review = p[i], c[i]
        print('R', i + 1, row['item_id'], row['form_id'], row['anchor'], row['source_surface'], row['span_zero_based'], row['disposition'], row['nominal_base'])
        reason = (review['C_disposition'], review['C_reason'])
        if reason not in seen:
            print('C', *reason)
            seen.add(reason)
    if lo == 1:
        for field in ('grammar', 'judgment', 'nested_org'):
            print('ALL P', field, sorted(set(str(x.get(field)) for x in p)))
