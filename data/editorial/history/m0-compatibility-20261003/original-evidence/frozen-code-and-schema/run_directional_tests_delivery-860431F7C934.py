from pathlib import Path
import io
import json
import os
import sys
import time
import unittest
from unittest import mock

JOB = Path(__file__).resolve().parent
TEMP_ROOT = JOB / 'test-temp-delivery'
TEMP_ROOT.mkdir(exist_ok=False)
os.environ['TEMP'] = str(TEMP_ROOT)
os.environ['TMP'] = str(TEMP_ROOT)
sys.path.insert(0, str(JOB / 'delivery'))
import test_m0_compatibility
from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as recovery

loader = unittest.TestLoader()
stream = io.StringIO()
started = time.monotonic()
suite = loader.loadTestsFromModule(test_m0_compatibility)
own = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
existing = unittest.TestSuite()
for name in (
    'tests.test_m2_recovery_successor',
    'tests.test_gate_projections',
    'tests.test_milestones.MilestoneTests.test_m0_subject_ignores_m1_writing_level_changes',
    'tests.test_milestones.MilestoneTests.test_m0_subject_drifts_for_baseline_topology_and_contract_changes',
    'tests.test_milestones.MilestoneTests.test_m0_ordered_topology_signature_ignores_wording_only',
    'tests.test_codex_governance.CodexGovernanceTests.test_canonical_task_id_accepts_paths_and_lowercase_runtime_uuids',
    'tests.test_codex_governance.CodexGovernanceTests.test_canonical_task_id_rejects_malformed_case_and_whitespace',
    'tests.test_codex_governance.CodexGovernanceTests.test_uuid_and_mixed_identity_chains_keep_existing_hash_contract',
    'tests.test_codex_governance.CodexGovernanceTests.test_duplicate_uuid_cannot_fill_any_two_chain_roles',
):
    existing.addTests(loader.loadTestsFromName(name))
original = recovery.m0_operational_compatibility
audit = p.load_json(p.ROOT / 'build/reports/source-audit.json')
# Reuse the actual final build audit for old helper unit calls; the standalone
# full recovery control separately exercises audit=None and real source reading.
with mock.patch.object(recovery, 'm0_operational_compatibility',
                       side_effect=lambda pipeline, incoming, receipts: original(pipeline, audit if incoming is None else incoming, receipts)):
    regression = unittest.TextTestRunner(stream=stream, verbosity=2).run(existing)
with (JOB / 'directional-tests-delivery.log').open('x', encoding='utf-8', newline='\n') as out:
    out.write(stream.getvalue())
summary = {'new_tests': own.testsRun, 'new_success': own.wasSuccessful(),
           'existing_tests': regression.testsRun, 'existing_success': regression.wasSuccessful(),
           'failures': [str(test) for test, _ in own.failures + regression.failures],
           'errors': [str(test) for test, _ in own.errors + regression.errors],
           'seconds': round(time.monotonic()-started, 3),
           'cached_audit_for_existing_helper_units': True}
with (JOB / 'test-results-delivery.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump(summary, out, ensure_ascii=False, indent=2)
print(json.dumps(summary, ensure_ascii=False))
if not own.wasSuccessful() or not regression.wasSuccessful():
    print(stream.getvalue())
    raise SystemExit(1)
