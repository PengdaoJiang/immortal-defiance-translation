"""Read the accepted M1 delta; write only this job's bounded candidate evidence."""
import csv
import io
import json
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

def lock(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'length': len(raw), 'sha256': p.sha256_bytes(raw)}

def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8')), delimiter='\t'))

def main():
    merge = ROOT / 'build/cli-construction/root-m1-merge-20261003-a'
    plan = p.load_json(merge / 'merge-plan.json')
    assert lock(merge / 'merge-plan.json')['sha256'] == '52D0E4482E11A2D2F31846AFCF46A1B11DB064394DA94615CFD2A8DB059C1692'
    old = rows((merge / 'before/data/governance/task-receipts.tsv').read_bytes())
    new = rows(p.TASK_RECEIPTS_PATH.read_bytes())
    changes = []
    assert len(old) == 1737 and len(new) == 2283
    for before, after in zip(old, new[:len(old)], strict=True):
        if before != after:
            assert before['stage'] == after['stage'] == 'M1'
            assert all(before[k] == after[k] for k in before if k not in {'status', 'notes'})
            assert after['status'] == 'stale'
            changes.append({'receipt_id': before['receipt_id'], 'before': {k: before[k] for k in ('status', 'notes')}, 'after': {k: after[k] for k in ('status', 'notes')}})
    assert len(changes) == 546
    appended = new[len(old):]
    assert all(row['stage'] == 'M1' for row in appended)
    chains = []
    scope_ids = list(dict.fromkeys(row['scope_id'] for row in appended))
    assert len(scope_ids) == 182
    for scope in scope_ids:
        triad = sorted((row for row in appended if row['scope_id'] == scope), key=lambda row: ('producer','counter-reviewer','adjudicator').index(row['role']))
        assert len(triad) == 3
        chains.append({'scope_id': triad[0]['scope_id'], 'receipt_ids': [row['receipt_id'] for row in triad]})
    print('Reading current corpus and standard validators', flush=True)
    _, _, _, _, corpus, critical = p._current_corpus_for_assembly()
    report = p.validate_nomenclature(corpus, critical)
    alignment = p.validate_chinese_alignment(corpus)
    qa_keys = ('valid', 'complete_for_translation', 'scope_total', 'final_scope_count', 'batch_total', 'final_batch_count')
    qa = {key: alignment[key] for key in qa_keys}
    assert qa == {'valid': True, 'complete_for_translation': True, 'scope_total': 2093, 'final_scope_count': 2093, 'batch_total': 182, 'final_batch_count': 182}, qa
    prior = p.load_json(p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)
    gate = p.load_json(p.GATE_PATH)
    invalid = {'must_be_invalid': True, 'item_count': report['item_count'], 'chinese_projection_sha256': report['chinese_projection_sha256'], 'error_count': len(report['errors']), 'sorted_errors_sha256': p.sha256_text('\n'.join(sorted(report['errors'])))}
    evidence = {
        'schema_version': 1,
        'successor_id': 'M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003',
        'new_literary_acceptance': False,
        'predecessor': lock(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH),
        'merge_plan': lock(merge / 'merge-plan.json'),
        'formal_result': lock(merge / 'formal-result.json'),
        'before_gate': lock(merge / 'before/data/editorial/gate.json'),
        'historical_critical_transition': prior['critical_transition'],
        'critical_transition': {**prior['critical_transition'], 'to_sha256': critical, 'authority_path': 'build/cli-construction/root-m1-merge-20261003-a/merge-plan.json', 'authority_sha256': lock(merge / 'merge-plan.json')['sha256']},
        'current_governance_prestate': {key: lock(path) for key,path in [('task_receipts',p.TASK_RECEIPTS_PATH),('gate',p.GATE_PATH),('m2_snapshot',p.M2_NOMENCLATURE_SNAPSHOT_PATH)]},
        'registry_transition': {'before_row_count': len(old), 'after_row_count': len(new), 'lifecycle_changes': changes, 'appended_rows': appended},
        'm1_relock_authority': {
            'decision': 'full_text_alignment_completed', 'allowed_active_lock_drift': [], 'required_qa': qa,
            'artifact_lock_transitions': [{'path': row['path'], 'from_sha256': row['sha256'], 'to_sha256': row['sha256']} for row in gate['artifact_locks']['full_text_alignment_completed']],
            'accepted_batch_chains': chains, 'stale_predecessor_receipt_ids': [row['receipt_id'] for row in changes]
        },
        'current_invalid_report': invalid,
    }
    (JOB / 'M2-RECOVERY-M1-SOURCE-SUCCESSOR-20261003.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
    summary = {'critical_sha256': critical, 'm1': qa, 'm2_current_invalid_report': invalid, 'merge_plan_sha256': evidence['merge_plan']['sha256'], 'registry_before_sha256': plan['registry_before'], 'registry_after_sha256': plan['registry_after']}
    (JOB / 'captured-state.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary), flush=True)

if __name__ == '__main__':
    main()
