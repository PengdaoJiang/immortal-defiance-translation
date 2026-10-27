"""Resume only snapshot capture after receipt assembly already committed.

The earlier assembly return was lost to reporting serialization. The complete
unmodified prior package-install report is reused with independently checked
unchanged inputs; it is not represented as the lost same-call return.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as p

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def encode_datetime(value):
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f'Unsupported report value: {type(value).__name__}')

def save(record, path):
    p.atomic_write_text(path, json.dumps(record, ensure_ascii=False, indent=2,
                                       default=encode_datetime) + '\n')

out = ROOT / 'build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m3-project-closeout-20261024.json'
record = p.load_json(out)
prior = ROOT / 'build/native-construction/root-cultural-transfer-correction-20261018/m5-eight-source-m3-standard-install-20261023-attempt3.json'
assert digest(prior) == '3BB2CE65E8388CF5B37D724BFF3CE86CB0F3FED90A87C788BED730671F667F7D'
assert digest(ROOT / 'scripts/novel_pipeline.py') == '8C3ADC8CC4E3CFA53156A652F93C1064C046410BB6EB50967A4F1EA2A18E2F4B'
previous = p.load_json(prior)
expected = dict(previous['formal_after'])
expected['data/governance/task-receipts.tsv'] = 'C1C036282EAC5BA94CDE5DA36ED273AD62A600000C259561827D7A0CA3D4829C'
assert len(expected) == 21
for path, sha in expected.items():
    assert digest(ROOT / path) == sha, path
full_report = previous['result']
critical = 'B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0'
assert p.m3_naming_snapshot_subject_sha256(full_report, critical) == '88064C8B3076D0CB18FE6CAD016A538D19A5AE158FA893855CA5AA01C648FE19'
record['kind'] = 'actual M3 receipt assembly followed by separately resumed standard snapshot capture'
record['assembly_outcome'] = {
    'receipt_write_completed': True,
    'registry_sha256': expected['data/governance/task-receipts.tsv'],
    'receipt_ids': ['RCP-20261024-7651', 'RCP-20261024-7652', 'RCP-20261024-7653'],
    'reporting_failure': 'TypeError: Object of type datetime is not JSON serializable',
    'lost_return': True,
    'capture_not_invoked_in_original_process': True,
    'explanation': 'Assembly completed; full returned report could not be persisted because by_id contained datetime. Process exited before capture. Receipt assembly is not rerun.'
}
record['capture_input_provenance'] = {
    'path': prior.relative_to(ROOT).as_posix(), 'sha256': digest(prior),
    'member': 'result', 'complete_report_unmodified': True,
    'same_call_assembly_return': False,
    'checked_formal_inputs': 21,
    'only_difference_from_prior_formal_after': 'actual three-row PROJECT registry increment',
    'independent_read_only_check': '/root/m3_final_delivery_verification_sol',
    'source_critical_sha256': critical,
}
record['capture_resume_started_at_utc'] = datetime.now(timezone.utc).isoformat()
record['status'] = 'receipt assembly committed; snapshot-only continuation starting'
save(record, out)
try:
    result = p.capture_m3_naming_snapshot(full_report, critical, replace_stale=True)
    record['capture_result'] = result
    record['status'] = 'receipt assembly committed; resumed standard capture succeeded'
    record['capture_completed_at_utc'] = datetime.now(timezone.utc).isoformat()
    record['formal_after'] = {path: digest(ROOT / path) for path in expected}
    save(record, out)
    print(json.dumps({'valid': result.get('valid'), 'complete': result.get('complete'),
                      'snapshot_sha256': digest(p.M3_NAMING_SNAPSHOT_PATH),
                      'report_sha256': digest(out)}, ensure_ascii=False))
except Exception as exc:
    record['status'] = 'snapshot continuation raised; inspect actual state before retry'
    record['capture_error'] = f'{type(exc).__name__}: {exc}'
    record['formal_after'] = {path: digest(ROOT / path) for path in expected}
    save(record, out)
    raise
