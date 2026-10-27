"""Read-only C boundary tests. All generated evidence stays in this job."""
from __future__ import annotations

import ast
import copy
import csv
import hashlib
import importlib.util
import io
import json
import os
import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
PJOB = ROOT / 'build/cli-construction/m2-authorized-helper-limit-compat-producer-20261007-r/job-01'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
READS = set()
WRITES = set()


def audit_io(event, args):
    if event != 'open' or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    path = Path(os.fsdecode(args[0])).resolve()
    mode, flags = args[1], args[2]
    writing = (isinstance(mode, str) and any(x in mode for x in 'wax+')) or (
        isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)))
    if writing:
        if not path.is_relative_to(JOB):
            raise RuntimeError('Test attempted an out-of-job write: ' + str(path))
        WRITES.add(path)
    elif path.is_relative_to(ROOT) and path.is_file():
        READS.add(path)


sys.addaudithook(audit_io)
from scripts import novel_pipeline as p


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


m = load_module('counter_candidate', PJOB / 'candidate/m2_recovery_successor.py')
original = load_module('counter_original', ROOT / 'scripts/m2_recovery_successor.py')
sha = lambda raw: hashlib.sha256(raw).hexdigest().upper()
PARENT = ROOT / 'data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json'
EVIDENCE = json.loads(PARENT.read_bytes())
AGENTS = ROOT / 'AGENTS.md'
REVIEWED_PATH = ROOT / EVIDENCE['file_transitions'][0]['candidate_copy']
REVIEWED = REVIEWED_PATH.read_bytes()
LIVE = AGENTS.read_bytes()
MILESTONES = ROOT / 'data/editorial/milestones.json'
MILESTONES_REVIEWED = (ROOT / EVIDENCE['file_transitions'][2]['candidate_copy']).read_bytes()
ACTUAL_READ_BYTES = Path.read_bytes
ACTUAL_READ_TEXT = Path.read_text

# Only the three real inherited M0 rows are relevant to this boundary. Validate
# their exact unmodified values and actual dossier files with the real validator.
recovery = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
authority_ids = recovery['m0_authority']['receipt_ids']
with p.TASK_RECEIPTS_PATH.open(encoding='utf-8', newline='') as f:
    all_rows = list(csv.DictReader(f, delimiter='\t'))
by_id = {row['receipt_id']: row for row in all_rows}
fixture_path = JOB / 'm0-receipt-fixture.tsv'
with fixture_path.open('w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=p.TASK_RECEIPT_HEADER, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(by_id[rid] for rid in authority_ids)
RECEIPTS = p.validate_task_receipts(fixture_path)
assert RECEIPTS['valid'], RECEIPTS['errors']

# A locked existing audit supplies stable M0 topology, not current M1 text.
# m0_foundation_payload deliberately excludes the critical text digest.
AUDIT = p.load_json(ROOT / 'build/reports/source-audit.json')
assert AUDIT['source']['sha256'] == sha((ROOT / '仙逆.txt').read_bytes())
assert AUDIT['structure']['coverage']['topology_signature_sha256'] == EVIDENCE['current_payload']['actual_topology']['ordered_topology_sha256']


@contextmanager
def override_bytes(changes):
    changes = {Path(k).resolve(): v for k, v in changes.items()}
    def rb(path):
        key = path.resolve()
        return changes[key] if key in changes else ACTUAL_READ_BYTES(path)
    def rt(path, *args, **kwargs):
        key = path.resolve()
        if key in changes:
            return changes[key].decode(kwargs.get('encoding') or (args[0] if args else 'utf-8'))
        return ACTUAL_READ_TEXT(path, *args, **kwargs)
    with mock.patch.object(Path, 'read_bytes', rb), mock.patch.object(Path, 'read_text', rt):
        yield


def validate():
    return m.m0_external_route_compatibility(p, AUDIT, RECEIPTS)


class CompatibilityBoundaryTests(unittest.TestCase):
    def test_01_exact_old_and_authorized_bytes(self):
        self.assertEqual(sha(REVIEWED), '8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5')
        self.assertEqual(sha(LIVE), '6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F')
        self.assertEqual(m._legacy_authorized_agents_operational_successor(REVIEWED), LIVE)
        for raw in (REVIEWED, LIVE):
            with self.subTest(sha256=sha(raw)):
                self.assertTrue(m._legacy_live_target_matches('AGENTS.md', REVIEWED, raw))

    def test_02_nonunique_or_absent_old_phrase_and_already_new_rejected(self):
        old = m._LEGACY_AUTHORIZED_AGENTS_OPERATIONAL_OLD
        new = m._LEGACY_AUTHORIZED_AGENTS_OPERATIONAL_NEW
        for raw in (REVIEWED.replace(old, b'', 1), REVIEWED + old, REVIEWED + new, LIVE):
            with self.subTest(sha256=sha(raw)):
                self.assertIsNone(m._legacy_authorized_agents_operational_successor(raw))

    def test_03_other_paths_and_extra_live_drift_rejected(self):
        for path in ('./AGENTS.md', 'agents.md', 'docs/AGENTS.md', 'docs/editorial/codex-governance.md'):
            with self.subTest(path=path):
                self.assertFalse(m._legacy_live_target_matches(path, REVIEWED, LIVE))
        for raw in (LIVE+b'\n', LIVE.replace(b'sixteen', b'seventeen', 1), LIVE.replace(b'English', b'French', 1)):
            with self.subTest(sha256=sha(raw)):
                self.assertNotEqual(raw, LIVE)
                self.assertFalse(m._legacy_live_target_matches('AGENTS.md', REVIEWED, raw))

    def test_04_actual_route_positive_and_unchanged_m0_chain(self):
        result = validate()
        self.assertTrue(result['valid'])
        self.assertEqual(result['binding'], 'exact-seven-reviewed-legacy-asset-transition-and-three-M3-list-deletions')
        self.assertEqual(result['adjudication_receipt_id'], authority_ids[2])
        for key in ('new_literary_acceptance', 'm1_re_signed', 'receipt_input_rewritten'):
            self.assertIs(result[key], False)
        self.assertEqual(result['current_subject_sha256'], '09E5B87FEE9A4D1B0E8438672D62F14DE5B2D9E54D27794C43F7B52D2BBEC7CC')
        self.assertEqual(result['accepted_historical_subject_sha256'], '45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7')

    def test_05_old_route_still_works_original_fails_only_new_agents(self):
        with self.assertRaisesRegex(p.PipelineError, 'live target.*AGENTS.md'):
            original.m0_external_route_compatibility(p, AUDIT, RECEIPTS)
        with override_bytes({AGENTS: REVIEWED}):
            self.assertTrue(validate()['valid'])
            self.assertTrue(original.m0_external_route_compatibility(p, AUDIT, RECEIPTS)['valid'])

    def test_06_real_entry_forces_verify_live(self):
        with mock.patch.object(m, 'validate_legacy_asset_successor', return_value={'probe': True}) as call:
            self.assertEqual(validate(), {'probe': True})
            self.assertIs(call.call_args.kwargs['verify_live'], True)

    def test_07_actual_live_extra_drift_and_missing_agents_rejected(self):
        with override_bytes({AGENTS: LIVE+b'\n'}), self.assertRaisesRegex(p.PipelineError, 'live target.*AGENTS.md'):
            validate()
        actual_is_file = Path.is_file
        with mock.patch.object(Path, 'is_file', lambda path: False if path.resolve() == AGENTS else actual_is_file(path)):
            with self.assertRaisesRegex(p.PipelineError, 'live target.*AGENTS.md'):
                validate()

    def test_08_before_and_after_witness_drift_fail_before_new_matcher(self):
        for path in (ROOT / EVIDENCE['file_transitions'][0]['before_copy'], REVIEWED_PATH):
            with self.subTest(path=str(path)), override_bytes({path: path.read_bytes()+b'\n'}):
                with mock.patch.object(m, '_legacy_live_target_matches', wraps=m._legacy_live_target_matches) as matcher:
                    with self.assertRaisesRegex(p.PipelineError, 'before/after byte witness'):
                        validate()
                    matcher.assert_not_called()

    def test_09_self_rehashed_arbitrary_after_fails_rebuild_before_matcher(self):
        arbitrary = REVIEWED+b'\n'
        changed = copy.deepcopy(EVIDENCE)
        changed['file_transitions'][0]['after_sha256'] = sha(arbitrary)
        with override_bytes({REVIEWED_PATH: arbitrary, PARENT: json.dumps(changed).encode(), AGENTS: LIVE+b'\n'}):
            with mock.patch.object(m, '_legacy_live_target_matches', wraps=m._legacy_live_target_matches) as matcher:
                with self.assertRaisesRegex(p.PipelineError, 'unreviewed byte change: AGENTS.md'):
                    validate()
                matcher.assert_not_called()

    def test_10_predecessor_path_and_transition_scope_rejected(self):
        cases = []
        changed = copy.deepcopy(EVIDENCE)
        changed['predecessor']['sha256'] = '0'*64
        cases.append((changed, 'predecessor differs'))
        changed = copy.deepcopy(EVIDENCE)
        changed['file_transitions'][0]['path'] = 'docs/AGENTS.md'
        cases.append((changed, 'transition path boundary'))
        changed = copy.deepcopy(EVIDENCE)
        changed['file_transitions'][0]['candidate_copy'] = '../outside-AGENTS.md'
        cases.append((changed, 'byte witness escapes'))
        for changed, error in cases:
            with self.subTest(error=error), override_bytes({PARENT: json.dumps(changed).encode()}):
                with self.assertRaisesRegex(p.PipelineError, error):
                    validate()

    def test_11_m3_list_exact_old_and_new_only(self):
        after = m._legacy_m3_list_after(p, ROOT, PARENT, MILESTONES_REVIEWED)
        self.assertEqual(after, MILESTONES.read_bytes())
        self.assertEqual(sha(after), '431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72')
        with override_bytes({MILESTONES: MILESTONES_REVIEWED}):
            self.assertEqual(validate()['binding'], 'exact-seven-reviewed-legacy-asset-transition')
        with override_bytes({MILESTONES: after+b'\r\n'}), self.assertRaisesRegex(p.PipelineError, 'live target.*milestones.json'):
            validate()

    def test_12_inherited_receipt_identity_and_technical_review_not_bypassed(self):
        changed = copy.deepcopy(RECEIPTS)
        changed['by_id'][authority_ids[1]]['task_id'] = changed['by_id'][authority_ids[0]]['task_id']
        with self.assertRaisesRegex(p.PipelineError, 'inherited M0 chain differs'):
            m.m0_external_route_compatibility(p, AUDIT, changed)
        changed = copy.deepcopy(EVIDENCE)
        changed['technical_evidence'] = []
        with override_bytes({PARENT: json.dumps(changed).encode(), MILESTONES: MILESTONES_REVIEWED}):
            with self.assertRaisesRegex(p.PipelineError, 'awaits two real technical evidence records'):
                validate()

    def test_13_live_target_language_and_foundation_drift_rejected(self):
        config_path = ROOT / 'project.json'
        config = json.loads(config_path.read_bytes())
        config['target_language'] = 'fr'
        with override_bytes({config_path: json.dumps(config).encode()}):
            with self.assertRaisesRegex(p.PipelineError, 'live foundation differs'):
                validate()

    def test_14_unchanged_functions_ast_and_only_two_new_helpers(self):
        def functions(path):
            return {x.name: ast.dump(x, include_attributes=False) for x in ast.parse(path.read_text(encoding='utf-8')).body if isinstance(x, ast.FunctionDef)}
        before = functions(ROOT / 'scripts/m2_recovery_successor.py')
        after = functions(PJOB / 'candidate/m2_recovery_successor.py')
        self.assertEqual(set(after)-set(before), {'_legacy_authorized_agents_operational_successor', '_legacy_live_target_matches'})
        self.assertEqual(set(before)-set(after), set())
        self.assertEqual([name for name in before if before[name] != after[name]], ['validate_legacy_asset_successor'])


if __name__ == '__main__':
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CompatibilityBoundaryTests))
    output = stream.getvalue()
    (JOB / 'independent-tests.txt').write_text(output, encoding='utf-8')
    # Disable set growth while sealing the observed read-set. Host stdout is
    # consumed by the code only as its stable first thread.started event.
    recorded = sorted(READS)
    locks = []
    for path in recorded:
        raw = path.read_bytes()
        scope = 'first-line-excluding-newline' if path.name == 'stdout.jsonl' else 'whole-file'
        if scope != 'whole-file':
            raw = raw.splitlines()[0]
        locks.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(raw), 'bytes': len(raw), 'scope': scope})
    (JOB / 'test-read-locks.json').write_text(json.dumps({'inputs': locks, 'write_paths': [x.relative_to(JOB).as_posix() for x in sorted(WRITES)], 'tests_run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors), 'audit_critical_sha256_not_used_for_M1': AUDIT['critical']['sha256'], 'M0_audit_scope': 'immutable baseline and topology only; no current M1/M2 acceptance asserted', 'receipt_fixture_scope': authority_ids}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(output)
    raise SystemExit(not result.wasSuccessful())
