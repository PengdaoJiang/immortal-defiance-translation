"""Read-only checks of this literary delivery; no English generation or formal QA.

Writes only verification.json in this job before handoff. Frozen deliveries are
never rewritten. Run with Python's standard library in this directory.
"""
import csv
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
assert not (JOB / 'handoff-locks.json').exists(), 'delivery is frozen'

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def rows(p):
    return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines() if s]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

locks = read(JOB / 'input-locks.json')['inputs']
drift = [x['path'] for x in locks if sha(ROOT / x['path']) != x['sha256']]
assert not drift, drift
selected = read(JOB / 'selected-chinese-inputs.json')
assert len(selected['item_ids']) == len(set(selected['item_ids'])) == 15
assert len(selected['tables']['forms.tsv']) == 5
for x in selected['locks']:
    assert sha(ROOT / x['path']) == x['sha256'], x['path']
for item in selected['item_ids']:
    assert ('| ' + item + ' ') in (JOB / 'choices.md').read_text(encoding='utf-8')

cp = rows(ROOT / 'build/cli-construction/m3-wanglin-safe-checkpoint-20261006-s/wanglin-use-map.jsonl')
base = {x['candidate_id']: x for x in cp}
covered = {x['candidate_id'] for x in cp if x['read_state'] in
           {'read-in-current-job', 'inherited-reviewed-context', 'title-context-read-in-current-job'}}
coverage = read(JOB / 'coverage-inspection.json')
for x in coverage['maps']:
    data = rows(ROOT / x['path'])
    assert sha(ROOT / x['path']) == x['sha256']
    covered.update(v['candidate_id'] for v in data if v.get('candidate_id') in base)
assert covered == set(base)
body_count = len({x['paragraph_id'] for x in cp if x['source_kind'] == 'critical-paragraph'})
assert body_count == coverage['body_target_paragraphs'] == 52887

current = {x['paragraph_id']: x for x in rows(ROOT / 'build/manifests/paragraphs.jsonl')}
new = rows(JOB / 'local-source-extracts.jsonl')
assert len(new) == len({x['paragraph_id'] for x in new})
assert all(current[x['paragraph_id']] == x for x in new)
new_ids = {x['paragraph_id'] for x in new}
lumo = [x for x in current.values() if '戮默' in x['zh_critical']]
assert all(x['paragraph_id'] in new_ids for x in lumo)
units = rows(ROOT / 'build/manifests/source-units.jsonl')
lumo_headings = [x for x in units if '戮默' in x['title_zh']]
assert lumo_headings == read(JOB / 'new-heading-inputs.json')
display = read(JOB / 'shard12-display-audit.json')
assert display['targets'] == len(display['displayed']) == 4032 and not display['missing']
assert display['log_sha256'] == sha(ROOT / 'build/cli-construction/m3-resume-readers-assembly-20261007-b/job-06/stdout.jsonl')

report = {
    'status': 'local mechanical checks passed; not literary counter-review or formal M3 acceptance',
    'input_locks_checked': len(locks), 'input_drift': drift,
    'items': len(selected['item_ids']), 'current_forms': 5,
    'original_candidate_ids_covered': len(covered),
    'original_target_body_paragraphs': body_count,
    'original_heading_candidates': sum(x['source_kind'] == 'source-unit-heading' for x in cp),
    'original_paratext_candidates': sum(x['source_kind'] == 'paratext-paragraph' for x in cp),
    'new_producer_read_paragraphs': len(new),
    'lumo_literal_body_paragraphs': len(lumo),
    'lumo_literal_body_occurrences': sum(x['zh_critical'].count('戮默') for x in lumo),
    'lumo_headings': len(lumo_headings),
    'shard12_full_text_display_targets': 4032,
    'limits': 'Set membership and exact text display never constitute semantic reading. Inheritance and new judgments are described in producer.md; no formal IDs, receipts, gate changes or assembled M3 acceptance produced.'
}
(JOB / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
