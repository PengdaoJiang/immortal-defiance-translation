"""Bounded receipt semantics check; never edits formal artifacts or decisions."""
import csv
import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
import pipeline_governance as governance

TASK = '/root/m3_final_delivery_verification_sol'
A_TASK = '01a133ff-110d-78f1-9523-b5369f87ddd5'
A_DIR = ROOT / 'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-adjudication'
JOB = ROOT / 'build/cli-construction/m3-final-abilities-adjudication-astra-20261013/job-01'
REGISTRY = ROOT / 'data/governance/task-receipts.tsv'
STAGED = ROOT / 'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v4.tsv'
P = ROOT / 'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
C = ROOT / 'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-counter/counter-review.json'
NOTE = ('Registry full-context records actual visibility and reconciliation of project context, exact P/C and upstream arguments. '
        'Locked A self-label isolated-context describes its fresh independent CLI session; original bytes and self-report retained. '
        'Actual A closes E397/F2D2 with rework-required: 168 item dispositions adopted, 036/066/2695 rework; not package acceptance.')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, data):
    raw = (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode('utf-8')
    if path.exists():
        assert path.read_bytes() == raw, f'frozen/local result differs: {path}'
    else:
        path.write_bytes(raw)


def entry(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}


def main():
    protected = [REGISTRY, ROOT / 'scripts/novel_pipeline.py', ROOT / 'scripts/pipeline_governance.py', A_DIR / 'adjudication.json', STAGED]
    before = {str(path): sha(path) for path in protected}
    inputs = {}
    def include(path):
        inputs[path.relative_to(ROOT).as_posix()] = entry(path)
    for record in load(A_DIR / 'input-locks.json')['inputs']:
        path = ROOT / record['path']
        assert sha(path) == record['sha256'], path
        include(path)
    outputs = load(A_DIR / 'output-locks.json')['outputs']
    for record in outputs:
        path = A_DIR / record['path']
        assert sha(path) == record['sha256'], path
        include(path)
    a = load(A_DIR / 'adjudication.json')
    p, c = load(P), load(C)
    identity = load(A_DIR / 'identity-witness.json')
    with JOB.joinpath('stdout.jsonl').open('rb') as handle:
        first_line = handle.readline()
    event = json.loads(first_line)
    assert event == {'type': 'thread.started', 'thread_id': A_TASK}
    assert identity['event'] == event and identity['task_id'] == A_TASK
    assert hashlib.sha256(first_line).hexdigest().upper() == identity['first_line_sha256']
    assert len(first_line) == identity['first_line_bytes']
    assert a['adjudicator_task_id'] == A_TASK
    assert a['producer_output_sha256'] == sha(P) == 'E3970E9CAB0DC5AE655DD35799744412AE0E53E72760122D9403EE966139E161'
    assert a['review_output_sha256'] == sha(C) == 'F2D2F199FDFB5D783ECEDC61B732E633526AD6C22EED56966F6DDE5DFBC41A13'
    assert len({a['producer_task_id'], a['counter_reviewer_task_id'], a['adjudicator_task_id']}) == 3
    assert a['context_policy'] == identity['context_policy'] == load(A_DIR / 'receipt-candidate.json')['context_policy'] == 'isolated-context'
    assert a['disposition'] == 'rework-required'
    records = a['item_adjudications']
    assert len(records) == 171 and len({r['item_id'] for r in records}) == 171
    assert [r['item_id'] for r in records] == [r['item_id'] for r in p['item_records']] == [r['item_id'] for r in c['item_reviews']]
    assert all(r['reason'].strip() for r in records)
    counts = {status: sum(r['disposition'] == status for r in records) for status in ('accepted', 'rework-required', 'unresolved')}
    assert counts == {'accepted': 168, 'rework-required': 3, 'unresolved': 0}
    assert [r['item_id'] for r in records if r['disposition'] == 'rework-required'] == ['NOM-000036', 'NOM-000066', 'NOM-002695']
    with REGISTRY.open(encoding='utf-8', newline='') as handle:
        formal = list(csv.DictReader(handle, delimiter='\t'))
    assert not any(r['receipt_id'] == 'RCP-20261013-6012' or r['task_id'] == A_TASK for r in formal)
    original = governance.validate_task_receipts(STAGED, workspace_root=ROOT)
    assert len(original['errors']) == 1 and original['errors'][0].endswith('adjudicator must reconcile with full-context'), original['errors']
    with STAGED.open(encoding='utf-8', newline='') as handle:
        staged_rows = list(csv.DictReader(handle, delimiter='\t'))
    changed = [r.copy() for r in staged_rows]
    target = next(r for r in changed if r['receipt_id'] == 'RCP-20261013-6012')
    assert target['task_id'] == A_TASK and target['context_policy'] == 'isolated-context' and target['status'] == 'rework-required'
    assert target['output_sha256'] == sha(A_DIR / 'adjudication.json')
    target['context_policy'] = 'full-context'
    target['notes'] = NOTE
    fixture = OUT / 'full-context-registry-fixture.tsv'
    if fixture.exists():
        with fixture.open(encoding='utf-8', newline='') as handle:
            assert list(csv.DictReader(handle, delimiter='\t')) == changed
    else:
        with fixture.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=governance.TASK_RECEIPT_HEADER, delimiter='\t', lineterminator='\n')
            writer.writeheader()
            writer.writerows(changed)
    differences = [(old['receipt_id'], field) for old, new in zip(staged_rows, changed, strict=True)
                   for field in governance.TASK_RECEIPT_HEADER if old[field] != new[field]]
    assert differences == [('RCP-20261013-6012', 'context_policy'), ('RCP-20261013-6012', 'notes')]
    controlled = governance.validate_task_receipts(fixture, workspace_root=ROOT)
    assert controlled['valid'] and controlled['errors'] == [], controlled['errors']
    chain_errors = governance.validate_receipt_chain(controlled,
        producer_receipt_id='RCP-20261013-6010', review_receipt_id='RCP-20261013-6011', adjudication_receipt_id='RCP-20261013-6012',
        stage='M3', scope_id='M3-N2N4-20261011-ABILITIES', dossier_path=P.relative_to(ROOT).as_posix(),
        adjudication_status='rework-required', subject_sha256=a['subject_sha256'])
    assert chain_errors == [], chain_errors
    assert controlled['accepted_chains'] == original['accepted_chains']
    after = {str(path): sha(path) for path in protected}
    assert before == after
    for path in [ROOT / 'AGENTS.md', ROOT / 'data/governance/schema.md', ROOT / 'docs/editorial/codex-governance.md',
                 ROOT / 'scripts/pipeline_governance.py', ROOT / 'scripts/novel_pipeline.py', REGISTRY, STAGED,
                 A_DIR / 'input-locks.json', A_DIR / 'output-locks.json', P, C, JOB / 'prompt.txt']:
        include(path)
    save(OUT / 'input-locks.json', {'canonical_task_id': TASK, 'files': [inputs[key] for key in sorted(inputs)],
         'reading_boundary': 'Full governance/schema, applicable receipt validator blocks, A prompt/adjudication.md/reading-scope.md and metadata read; A item reasons were not re-adjudicated. Input/output byte checking is not literary reading.'})
    save(OUT / 'checks.json', {'canonical_task_id': TASK, 'a_task_id': A_TASK,
         'a_input_entries_verified': len(load(A_DIR / 'input-locks.json')['inputs']), 'a_output_entries_verified': len(outputs),
         'a_original_self_report_retained': 'isolated-context', 'a_item_dispositions_structurally_present': counts,
         'upstream_hashes_equal_to_exact_P_C': True, 'formal_receipt_not_yet_registered': True,
         'actual_thread_started_witness_equal': True, 'staged_original_errors': original['errors'],
         'controlled_fixture_errors': controlled['errors'], 'controlled_fixture_differences': differences,
         'rework_chain_errors': chain_errors, 'accepted_chain_count_unchanged': True,
         'protected_before_after': before, 'protected_files_unchanged': True,
         'no_literary_acceptance_or_formal_mutation': True, 'proposed_receipt_note': NOTE})
    print(json.dumps({'input_entries': len(inputs), 'A_inputs': len(load(A_DIR / 'input-locks.json')['inputs']),
                     'A_outputs': len(outputs), 'original_errors': original['errors'], 'controlled_errors': controlled['errors'],
                     'chain_errors': chain_errors, 'formal_unchanged': True}, ensure_ascii=False))


if __name__ == '__main__':
    main()
