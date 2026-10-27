"""Read-only bounded display of locked evidence; no assembly or literary decisions."""
import json
import sys
from pathlib import Path

ROOT = Path('.')
FIXED = ROOT / 'build/cli-construction/root-m3-read-source-20261007-a'
W = ROOT / 'build/cli-construction/m3-0079-bounded-rework-producer-20261006-w/job-01'
routes = [json.loads(s) for s in (W / 'derived-use-routing.jsonl').read_text(encoding='utf-8').splitlines()]
mode = sys.argv[1]
selected = []
if mode == 'anchors':
    anchors = sys.argv[2:]
else:
    selected = [r for r in routes if r.get('overlay_id', '').startswith(mode)]
    if mode == 'layers':
        selected = [r for r in routes if r.get('src') == 'd1' and r.get('r') == 'CL']
    start, end = map(int, sys.argv[2:4])
    selected = selected[start:end]
    anchors = list(dict.fromkeys(r.get('source_anchor', r.get('anchor', r.get('a'))) for r in selected))
found = {}
for line in (FIXED / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
    p = json.loads(line)
    if p['paragraph_id'] in anchors:
        found[p['paragraph_id']] = p
for anchor in anchors:
    p = found.get(anchor)
    if p:
        print(anchor, p['critical_sha256'], p['zh_critical'])
    else:
        print(anchor, '[heading or absent; inspect source unit separately]')
    for r in selected:
        if r.get('source_anchor', r.get('anchor', r.get('a'))) == anchor:
            print(json.dumps({k:v for k,v in r.items() if k in ('overlay_id','n','x','s','source_span','expanded_source_unit','english_unit','target_item_ids','to','construction_code','preserve','truth_status')}, ensure_ascii=False))
print('DISPLAYED', len(found), 'complete paragraphs;', len(selected), 'route records')
