from pathlib import Path
import csv
import hashlib
import json

JOB = Path(__file__).resolve().parent
ROOT = JOB / 'delivery'
def load(path):
    return json.loads(path.read_text(encoding='utf-8'))
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
input_locks = load(JOB / 'input-locks.json')
protected = [{'path': row['path'], 'expected_sha256': row['sha256'],
              'actual_sha256': sha(Path(row['path']))} for row in input_locks['protected_inputs']]
assert all(row['expected_sha256'] == row['actual_sha256'] for row in protected)
owned_deltas = []
for row in input_locks['copied_files']:
    target = ROOT / row['path']
    if sha(target) != row['sha256']:
        owned_deltas.append(row['path'])
assert owned_deltas == ['scripts/m2_recovery_successor.py', 'scripts/novel_pipeline.py'] or set(owned_deltas) == {'scripts/m2_recovery_successor.py', 'scripts/novel_pipeline.py'}
locks = load(JOB / 'accepted-delivery-byte-locks.candidate.json')
with (JOB / 'delivery-byte-locks.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump(locks, out, ensure_ascii=False, indent=2)
for rel, expected in locks['files'].items():
    actual = JOB / rel if rel.endswith('.patch') else ROOT / rel
    assert sha(actual) == expected, rel
audit = load(ROOT / 'build/reports/source-audit.json')
milestones = load(ROOT / 'build/reports/milestones.json')
gate = load(ROOT / 'build/reports/pretranslation-gate.json')
termbase = load(ROOT / 'build/reports/termbase-audit.json')
plan = list(csv.DictReader((ROOT / 'data/editorial/translation-volume-plan.tsv').open(encoding='utf-8', newline=''), delimiter='\t'))
control_pipeline = (JOB / 'formal-source-control/scripts/novel_pipeline.py').read_text(encoding='utf-8')
delivery_pipeline = (ROOT / 'scripts/novel_pipeline.py').read_text(encoding='utf-8')
cache_addition = '        M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH,\n        M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH,\n        M2_RECOVERY_ROUTE_SUCCESSOR_PATH,\n'
assert delivery_pipeline.replace(cache_addition, '', 1) == control_pipeline
assert sha(JOB / 'formal-source-control/scripts/m2_recovery_successor.py') == sha(ROOT / 'scripts/m2_recovery_successor.py')
reports = ('source-audit.json', 'termbase-audit.json', 'chinese-alignment-qa.json',
           'nomenclature-qa.json', 'milestones.json', 'pretranslation-gate.json')
summary = {
    'formal_acceptance': False, 'standard_build_exit_code': 0,
    'critical_sha256': audit['critical']['sha256'],
    'current_m0_subject_sha256': audit['task_receipts']['m0_subject_sha256'],
    'm0_chain': audit['task_receipts']['m0_project_chain'],
    'milestones': [{k: row[k] for k in ('milestone_id', 'state', 'blockers')} for row in milestones['milestones']],
    'receipt_registry': {k: audit['task_receipts'][k] for k in ('valid', 'receipt_count', 'accepted_chains', 'errors')},
    'termbase': {k: termbase[k] for k in ('valid', 'foundation_valid', 'errors', 'foundation_errors')},
    'gate_ready': gate['ready_for_full_translation'], 'gate_blockers': gate['blockers'],
    'v12_characters_reference': next(row['zh_characters_reference'] for row in plan if row['volume_id'] == 'V12'),
    'protected_inputs_unchanged': True, 'protected_input_results': protected,
    'inherited_input_deltas': owned_deltas,
    'full_recovery_control_code_relation': '最终 recovery helper raw hash 相同；pipeline 仅添加三个 cache 依赖路径，恢复函数及锁／诊断判断全相同。',
    'recovery_control_results': load(JOB / 'recovery-control-results.json'),
    'report_byte_locks': {f'delivery/build/reports/{name}': sha(ROOT / 'build/reports' / name) for name in reports},
    'source_unit_counts': {k: audit['structure'][k] for k in ('volumes', 'source_units', 'paragraphs')},
}
with (JOB / 'verification-summary.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump(summary, out, ensure_ascii=False, indent=2)
print(json.dumps({k: summary[k] for k in ('critical_sha256', 'm0_chain', 'milestones', 'termbase', 'gate_ready', 'protected_inputs_unchanged', 'inherited_input_deltas')}, ensure_ascii=False, indent=2))
