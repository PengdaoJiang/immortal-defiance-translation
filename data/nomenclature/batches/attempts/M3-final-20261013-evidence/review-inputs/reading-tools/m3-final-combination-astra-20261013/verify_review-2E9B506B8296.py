"""Bounded, read-only input verification; writes only this job before freezing."""
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01'
assert not (JOB / 'handoff-locks.json').exists(), 'Review is frozen'

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def rows(p):
    with p.open(encoding='utf-8-sig') as f:
        for line in f:
            if line.strip():
                yield json.loads(line)

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest().upper()

expected = '953ED91D5584FF3CACC81D9C1C64253A0409D63BB1B9C7F6DF4C7C63EB3C8311'
assert sha(P / 'handoff-locks.json') == expected
handoff = read(P / 'handoff-locks.json')
drift = []
for base, group in [(ROOT, 'inputs'), (P, 'outputs')]:
    for r in handoff[group]:
        if sha(base / r['path']) != r['sha256']:
            drift.append(str(base / r['path']))
assert not drift, drift

events = []
for role, directory in [('counter-reviewer', JOB), ('producer', P)]:
    with (directory / 'stdout.jsonl').open('rb') as f:
        raw = f.readline()
    event = json.loads(raw.decode('utf-8-sig'))
    assert event['type'] == 'thread.started'
    events.append({'role': role, 'host_log': str((directory / 'stdout.jsonl').relative_to(ROOT)),
                   'event_ordinal': 1, 'event': event,
                   'event_line_sha256': hashlib.sha256(raw).hexdigest().upper()})
assert events[0]['event']['thread_id'] == '01a114ab-51ed-76d3-b993-74c4fb490c26'
assert events[1]['event']['thread_id'] == handoff['task_id']
assert events[0]['event']['thread_id'] != events[1]['event']['thread_id']
(JOB / 'identity-events.json').write_text(json.dumps(events, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

current = {r['paragraph_id']: r for r in rows(ROOT / 'build/manifests/paragraphs.jsonl')}
read_ids = set()
extract_checks = []
for path in [P / 'local-source-extracts.jsonl', JOB / 'additional-source-inputs.jsonl', JOB / 'specific-followup-inputs.jsonl']:
    data = list(rows(path))
    assert all(current[r['paragraph_id']] == r for r in data)
    ids = {r['paragraph_id'] for r in data}
    read_ids.update(ids)
    extract_checks.append({'path': str(path.relative_to(ROOT)), 'records': len(data), 'distinct_paragraphs': len(ids)})
lumo = [r for r in current.values() if '戮默' in r['zh_critical']]
assert all(r['paragraph_id'] in read_ids for r in lumo)
headings = [r for r in rows(ROOT / 'build/manifests/source-units.jsonl') if '戮默' in r['title_zh']]
assert headings == read(P / 'new-heading-inputs.json')

coverage = read(P / 'coverage-inspection.json')
cp_path = ROOT / 'build/cli-construction/m3-wanglin-safe-checkpoint-20261006-s/wanglin-use-map.jsonl'
candidate_ids = set()
covered = set()
for r in rows(cp_path):
    candidate_ids.add(r['candidate_id'])
    if r['read_state'] in {'read-in-current-job', 'inherited-reviewed-context', 'title-context-read-in-current-job'}:
        covered.add(r['candidate_id'])
for m in coverage['maps']:
    for r in rows(ROOT / m['path']):
        if r.get('candidate_id') in candidate_ids:
            covered.add(r['candidate_id'])
assert covered == candidate_ids

selected = read(P / 'selected-chinese-inputs.json')
assert len(selected['item_ids']) == len(set(selected['item_ids'])) == 15
assert len(selected['tables']['forms.tsv']) == 5
report = {
    'status': 'bounded deterministic checks passed; no semantic approval or formal M3 acceptance',
    'producer_handoff_sha256': expected,
    'producer_inputs_checked': len(handoff['inputs']), 'producer_outputs_checked': len(handoff['outputs']),
    'input_or_output_drift': drift, 'distinct_real_P_C_ids': True,
    'scope_items': selected['item_ids'], 'forms_count': 5,
    'inherited_candidate_union': len(covered),
    'candidate_union_is_not_C_read_count': True,
    'direct_C_read_extract_checks': extract_checks,
    'direct_C_read_distinct_paragraphs': len(read_ids),
    'direct_C_read_paragraph_ids': sorted(read_ids),
    'lumo_literal_body_paragraphs': len(lumo),
    'lumo_literal_occurrences': sum(r['zh_critical'].count('戮默') for r in lumo),
    'lumo_headings': len(headings),
    'current_paragraph_manifest_sha256': sha(ROOT / 'build/manifests/paragraphs.jsonl'),
    'limits': 'Direct reading is attested by the C dossier and actual tool displays; code checks only exact inputs, anchors, identities and sets. It does not validate meaning, N2/N3/N4 or a future projection.'
}
(JOB / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k != 'direct_C_read_paragraph_ids'}, ensure_ascii=False))
