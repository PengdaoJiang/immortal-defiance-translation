"""Final read-only input verification and one-time sealing of this C job."""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m2-authorized-helper-limit-compat-producer-20261007-r/job-01'
HOST_FILES = {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
assert not (JOB / 'handoff-locks.json').exists(), 'Already frozen; do not overwrite'
sha = lambda raw: hashlib.sha256(raw).hexdigest().upper()
inputs = {}


def lock(path, expected=None, scope='whole-file'):
    path = path.resolve()
    raw = path.read_bytes()
    if scope == 'first-line-excluding-newline':
        raw = raw.splitlines()[0]
    digest = sha(raw)
    if expected is not None:
        assert digest == expected, str(path)
    if not path.is_relative_to(JOB) or path.name in HOST_FILES:
        key = path.relative_to(ROOT).as_posix()
        value = {'path': key, 'sha256': digest, 'bytes': len(raw), 'scope': scope}
        assert key not in inputs or inputs[key] == value, key
        inputs[key] = value
    return digest


producer_manifest_sha = lock(PJOB / 'handoff-locks.json', '11320B9C06FFFAC84025B97B4FC205B19FFB62BED665C1FEBD0CE9ECAD753B41')
producer = json.loads((PJOB / 'handoff-locks.json').read_bytes())
initial = json.loads((JOB / 'initial-verification.json').read_bytes())
for row in initial['producer_artifacts']:
    lock(ROOT / row['path'], row['sha256'])
for row in json.loads((JOB / 'test-read-locks.json').read_bytes())['inputs']:
    lock(ROOT / row['path'], row['sha256'], row['scope'])
for rel in ('tests/test_m2_external_foundation.py', 'tests/test_m2_external_route.py'):
    lock(ROOT / rel)
formal = {rel: lock(ROOT / rel, digest) for rel, digest in initial['formal_targets_sha256_at_review_start'].items()}
assert formal == producer['verification']['formal_targets_sha256_before'] == producer['verification']['formal_targets_sha256_after']
lock(JOB / 'prompt.txt')
identity_lock = lock(JOB / 'stdout.jsonl', scope='first-line-excluding-newline')
identity = json.loads((JOB / 'stdout.jsonl').read_bytes().splitlines()[0])
identity_evidence = json.loads((JOB / 'identity-evidence.json').read_bytes())
assert identity == identity_evidence['record'] and identity_lock == identity_evidence['record_sha256']
assert identity['type'] == 'thread.started'
assert identity['thread_id'] != producer['producer']['task_id']
snapshot = json.loads((ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes())
gate = json.loads((ROOT / 'data/editorial/gate.json').read_bytes())
assert snapshot['status'] == 'stale'
assert gate['editorial_decisions']['chinese_nomenclature_research_completed'] is False
assert gate['editorial_decisions']['english_naming_system_approved'] is False
final = {
    'checked_at_utc': datetime.now(timezone.utc).isoformat(),
    'counter_reviewer_task_id': identity['thread_id'],
    'producer_inputs_verified': 29, 'producer_outputs_verified': 6,
    'test_read_set_unchanged': True,
    'formal_targets_sha256_at_start': initial['formal_targets_sha256_at_review_start'],
    'formal_targets_sha256_at_freeze': formal, 'formal_targets_unchanged': True,
    'root_original_module_unchanged': True, 'root_agents_unchanged': True,
    'q_candidate_unchanged': True, 'producer_artifacts_unchanged': True,
    'formal_m2_snapshot_status': snapshot['status'],
    'formal_chinese_nomenclature_research_completed': False,
    'formal_english_naming_system_approved': False,
    'formal_installation_performed_by_C': False,
}
(JOB / 'final-verification.json').write_text(json.dumps(final, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
outputs = []
for path in sorted(JOB.rglob('*')):
    if not path.is_file() or path.name in HOST_FILES or path.name.endswith('.tmp') or path.name == 'handoff-locks.json':
        continue
    raw = path.read_bytes()
    outputs.append({'path': path.relative_to(JOB).as_posix(), 'sha256': sha(raw), 'bytes': len(raw)})
handoff = {
    'schema_version': 1,
    'path_bases': {'inputs': ROOT.as_posix(), 'outputs': JOB.as_posix()},
    'counter_reviewer': {'task_id': identity['thread_id'], 'identity_source': 'this job stdout.jsonl first thread.started record', 'identity_record_sha256': identity_lock, 'assigned_model': 'GPT-6 Astra/xhigh', 'role': 'independent technical counter-reviewer'},
    'reviewed_producer': {'task_id': producer['producer']['task_id'], 'handoff_locks_sha256': producer_manifest_sha, 'candidate_module_sha256': 'F7300FB538C155D726B8F3F18BE54FEB87FCF3199CC8F7D751BD50E5B3C3D6D0'},
    'review_state': {'status': 'frozen-awaiting-root-adjudication', 'technical_opinion': 'mergeable-no-blocking-findings', 'repair_requests': [], 'adjudicator_task_id': None, 'formal_installation_performed': False, 'literary_acceptance': False, 'formal_M2_acceptance': False},
    'inputs': [inputs[key] for key in sorted(inputs)], 'outputs': outputs,
    'verification': {'independent_tests_passed': 14, 'independent_tests_failed': 0, 'independent_tests_errors': 0, 'P_existing_tests_not_rerun': [3, 7, 29], 'P_dry_run_report_inspected': True, 'full_assembly_rerun': False, 'formal_targets_unchanged': True},
    'limits': ['Technical C only; authorization facts inherited from the root-verified task brief.', 'Test M0 audit uses stable topology and baseline only; D758 critical digest is not current M1/M2 evidence.', 'Historical and current host stdout inputs are locked only at their stable first event.', 'No new Chinese/English literary review, adjudication, installation or QA waiver.'],
    'environment': {'python': sys.version, 'test_command': 'python -B independent-tests.py', 'dry_run_inspection_command': 'python -B check-dry-run-evidence.py'},
    'manifest_self_hash': 'omitted to avoid a self-referential digest; hash reported to host at freeze',
}
raw = (json.dumps(handoff, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
(JOB / 'handoff-locks.json').write_bytes(raw)
print(json.dumps({'task_id': identity['thread_id'], 'input_locks': len(inputs), 'output_locks': len(outputs), 'handoff_locks_sha256': sha(raw), 'formal_targets_unchanged': True, 'status': handoff['review_state']['status']}, indent=2))
