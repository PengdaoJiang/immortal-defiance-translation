import json
import sys
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
if (JOB / 'handoff-locks.json').exists():
    raise SystemExit('本job已冻结；禁止改写。')
rows = [json.loads(line) for line in (ROOT / 'build/manifests/paragraphs.jsonl').read_text('utf-8').splitlines()]
label, *specs = sys.argv[1:]
selected = []
for spec in specs:
    unit, span = spec.split(':')
    first, last = map(int, span.split('-'))
    selected.extend(p for p in rows if p['source_unit_id'] == f'SU-{int(unit):06}' and first <= p['ordinal'] <= last)
(JOB / 'evidence').mkdir(exist_ok=True)
(JOB / 'evidence' / (label + '.json')).write_text(json.dumps(selected, ensure_ascii=False, indent=2) + '\n', 'utf-8')
for row in selected:
    print(row['paragraph_id'], row['zh_critical'])
