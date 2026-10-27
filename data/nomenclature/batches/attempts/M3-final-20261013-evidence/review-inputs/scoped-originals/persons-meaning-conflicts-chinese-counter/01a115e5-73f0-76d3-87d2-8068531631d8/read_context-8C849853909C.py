"""只读正式段清单，抽取本次C实际阅读范围；只向本job写阅读证据。"""
import sys
sys.dont_write_bytecode = True
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
if (JOB / 'handoff-locks.json').exists():
    raise SystemExit('已冻结，拒绝写入')
paras = [json.loads(s) for s in (ROOT / 'build/manifests/paragraphs.jsonl').read_text('utf-8').splitlines()]
selected = []
for spec in sys.argv[1:]:
    unit, interval = spec.split(':')
    first, last = map(int, interval.split('-'))
    subset = [p for p in paras if p['source_unit_id'] == f'SU-{int(unit):06d}' and first <= p['ordinal'] <= last]
    assert subset, spec
    print('\nRANGE ' + spec)
    for p in subset:
        print(p['paragraph_id'] + ' L' + str(p['source_line']) + p['zh_critical'])
    selected.extend(subset)
with (JOB / 'read-ranges.jsonl').open('a', encoding='utf-8') as f:
    f.write(json.dumps({'requested_ranges': sys.argv[1:], 'paragraph_ids': [p['paragraph_id'] for p in selected]}, ensure_ascii=False) + '\n')
ep = JOB / 'read-evidence.jsonl'
existing = {p['paragraph_id']: p for p in map(json.loads, ep.read_text('utf-8').splitlines())} if ep.exists() else {}
existing.update({p['paragraph_id']: p for p in selected})
ep.write_text(''.join(json.dumps(p, ensure_ascii=False) + '\n' for p in sorted(existing.values(), key=lambda p: p['source_line'])), 'utf-8')
