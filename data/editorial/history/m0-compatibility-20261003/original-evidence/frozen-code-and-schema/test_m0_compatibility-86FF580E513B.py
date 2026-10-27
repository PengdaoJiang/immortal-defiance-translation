"""Real frozen inputs plus deliberate drift, all writes confined to this job."""
from pathlib import Path
import copy
import json
import sys
import unittest
from unittest import mock

JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(JOB / 'delivery'))
from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as recovery

class M0CompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = p.load_json(p.ROOT / 'build/reports/source-audit.json')
        cls.receipts = p.validate_task_receipts()
        cls.evidence = p.load_json(p.M0_OPERATIONAL_COMPATIBILITY_PATH)
        cls.successor = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
        cls.gate = p.load_json(p.GATE_PATH)
        cls.compatibility = staticmethod(recovery.m0_operational_compatibility)

    def binding(self, audit=None, receipts=None):
        return self.compatibility(p, self.audit if audit is None else audit,
                                  self.receipts if receipts is None else receipts)

    def changed_bytes(self, target):
        original = Path.read_bytes
        def read(path):
            raw = original(path)
            return raw + b' unauthorized change' if path.resolve() == target.resolve() else raw
        return mock.patch.object(Path, 'read_bytes', read)

    def test_exact_historical_inheritance_and_explicit_current_binding(self):
        self.assertTrue(self.receipts['valid'])
        strict = p.resolve_accepted_receipt_scope(self.receipts, stage='M0', scope_id='PROJECT',
                subject_sha256=p.m0_foundation_subject_sha256(self.audit))
        self.assertFalse(strict['valid'])
        inherited = p.resolve_m0_foundation_chain(self.audit, self.receipts)
        self.assertTrue(inherited['valid'], inherited)
        self.assertEqual(inherited['accepted_historical_subject_sha256'], '45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7')
        self.assertEqual(inherited['current_subject_sha256'], 'EA9B798DD1FDF8255B6945F080F1BD1FEA99157CB3E7247FEBB5EFEB4482B9AC')
        self.assertFalse(inherited['new_literary_acceptance'])
        self.assertFalse(inherited['historical_schema_bytes_recovered'])
        self.assertFalse(inherited['receipt_input_rewritten'])

    def test_ordinary_current_subject_resolution_stays_ordinary(self):
        strict = {'valid': True, 'adjudication_receipt_id': 'ordinary-test-result', 'errors': []}
        # Isolates dispatch only; it does not create an accepted receipt.
        with mock.patch.object(p, 'resolve_accepted_receipt_scope', return_value=strict), \
             mock.patch.object(recovery, 'm0_operational_compatibility', side_effect=AssertionError('unexpected compatibility')):
            self.assertEqual(p.resolve_m0_foundation_chain(self.audit, self.receipts), strict)

    def test_missing_wrong_path_or_changed_candidate_is_rejected(self):
        with mock.patch.object(p, 'M0_OPERATIONAL_COMPATIBILITY_PATH', p.M0_OPERATIONAL_COMPATIBILITY_PATH.with_name('unrecorded.json')):
            with self.assertRaisesRegex(p.PipelineError, 'path differs'):
                self.binding()
        with mock.patch.object(p, 'M0_OPERATIONAL_COMPATIBILITY_SHA256', '0' * 64):
            with self.assertRaisesRegex(p.PipelineError, 'evidence hash'):
                self.binding()
        with self.changed_bytes(p.M0_OPERATIONAL_COMPATIBILITY_PATH):
            self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])
        original = Path.is_file
        def is_file(path):
            return False if path == p.M0_OPERATIONAL_COMPATIBILITY_PATH else original(path)
        with mock.patch.object(Path, 'is_file', is_file):
            self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])

    def test_future_schema_route_basis_or_authorization_changes_fail(self):
        for rel in ('data/governance/schema.md', 'docs/workflow/route-revision-20260919.md',
                    'docs/workflow/m0-operational-compatibility-20261003.md', 'AGENTS.md'):
            with self.subTest(path=rel), self.changed_bytes(p.ROOT / rel):
                with self.assertRaisesRegex(p.PipelineError, 'current file has drifted'):
                    self.binding()
                self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])

    def test_source_policy_governance_and_milestone_principles_fail(self):
        for rel in ('docs/editorial/source-policy.md', 'docs/editorial/codex-governance.md', 'data/editorial/milestones.json'):
            with self.subTest(path=rel), self.changed_bytes(p.ROOT / rel):
                self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])

    def test_baseline_or_actual_topology_change_fails(self):
        for target in ('baseline', 'topology', 'range', 'volume_counts'):
            audit = copy.deepcopy(self.audit)
            if target == 'baseline':
                audit['source']['sha256'] = '0' * 64
            elif target == 'topology':
                audit['structure']['coverage']['topology_signature_sha256'] = '0' * 64
            elif target == 'range':
                audit['structure']['range_units'][0]['declared_range'][1] += 1
            else:
                audit['structure']['volume_unit_counts']['V01'] += 1
            with self.subTest(target=target):
                self.assertFalse(p.resolve_m0_foundation_chain(audit, self.receipts)['valid'])

    def test_project_language_expected_topology_or_use_scope_change_fails(self):
        for field in ('project_id', 'source_language', 'target_language', 'expected_structure'):
            config = copy.deepcopy(p.load_config())
            if field == 'expected_structure':
                config[field]['volumes'] += 1
            else:
                config[field] = 'unauthorized'
            with self.subTest(field=field), mock.patch.object(p, 'load_config', return_value=config):
                self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])
        original_loader = p.load_json
        def loader(path):
            doc = original_loader(path)
            if path == p.ROOT / 'data/editorial/use-scope.json':
                return {**doc, 'scope': 'unauthorized-publication'}
            return doc
        with mock.patch.object(p, 'load_json', side_effect=loader):
            self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])

    def test_stable_volume_contract_change_fails(self):
        with mock.patch.object(p, 'translation_volume_plan_contract_sha256', return_value='0' * 64):
            self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])

    def test_m1_wording_and_derived_statistics_do_not_change_m0(self):
        audit = copy.deepcopy(self.audit)
        audit['critical']['sha256'] = '0' * 64
        audit['critical']['bytes'] += 1
        audit['structure']['range_units'][0]['characters'] += 1
        audit['structure']['range_units'][0]['paragraphs'] += 1
        self.assertEqual(p.m0_foundation_subject_sha256(audit), p.m0_foundation_subject_sha256(self.audit))
        self.assertTrue(self.binding(audit=audit)['valid'])

    def test_immutable_incident_continuation_successor_and_dossier_locks(self):
        paths = [p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH, p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH,
                 p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH]
        paths += [p.ROOT / row['path'] for row in self.successor['m0_authority']['locked_files']
                  if '/dossiers/' in row['path']]
        for path in paths:
            with self.subTest(path=str(path)), self.changed_bytes(path):
                self.assertFalse(p.resolve_m0_foundation_chain(self.audit, self.receipts)['valid'])

    def test_every_original_m0_column_remains_bound(self):
        receipt_id = self.successor['m0_authority']['receipt_ids'][0]
        for column in p.TASK_RECEIPT_HEADER:
            receipts = copy.deepcopy(self.receipts)
            receipts['by_id'][receipt_id][column] += ' changed'
            with self.subTest(column=column):
                self.assertFalse(p.resolve_m0_foundation_chain(self.audit, receipts)['valid'])

    def test_invalid_registry_nonindependence_and_extra_accepted_chain_fail(self):
        invalid = {**self.receipts, 'valid': False}
        self.assertFalse(p.resolve_m0_foundation_chain(self.audit, invalid)['valid'])
        ids = self.successor['m0_authority']['receipt_ids']
        duplicate_identity = copy.deepcopy(self.receipts)
        duplicate_identity['by_id'][ids[2]]['task_id'] = duplicate_identity['by_id'][ids[0]]['task_id']
        self.assertFalse(p.resolve_m0_foundation_chain(self.audit, duplicate_identity)['valid'])
        duplicate_chain = copy.deepcopy(self.receipts)
        duplicate_chain['by_id']['unit-only-extra'] = dict(duplicate_chain['by_id'][ids[2]], receipt_id='unit-only-extra')
        self.assertFalse(p.resolve_m0_foundation_chain(self.audit, duplicate_chain)['valid'])

    def test_composite_preserves_every_historical_field(self):
        with mock.patch.object(recovery, 'm0_operational_compatibility',
                               side_effect=lambda pipeline, audit, receipts: self.compatibility(pipeline, self.audit, receipts)):
            result = recovery.composite_authority(p, p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH, self.receipts, self.gate)
        expected = p.load_json(p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)
        expected['current_governance_prestate'] = self.successor['current_governance_prestate']
        self.assertEqual(result, expected)
        restored = recovery.restore_registry_bytes(p.TASK_RECEIPTS_PATH.read_bytes(), self.successor['registry_transition'])
        prior = p.load_json(p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)['current_governance_prestate']['task_receipts']
        self.assertEqual(len(restored), prior['length'])
        self.assertEqual(p.sha256_bytes(restored), prior['sha256'])

    def test_legacy_three_three_boundary_is_not_extended(self):
        for field in ('appended_rows', 'lifecycle_changes'):
            change = copy.deepcopy(self.successor['registry_transition'])
            fourth = copy.deepcopy(change[field][0])
            fourth['receipt_id'] = 'test-only-fourth-row'
            change[field].append(fourth)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'exactly three'):
                recovery.restore_registry_bytes(p.TASK_RECEIPTS_PATH.read_bytes(), change)

    def test_legacy_no_drift_dispatch_does_not_use_new_compatibility(self):
        original_sha = p.sha256_bytes
        substitutions = {row['current_sha256']: row['historical_sha256']
                         for row in self.evidence['known_operational_deltas']}
        # Dispatch unit test only. These substituted digests are not recovered bytes.
        def digest(raw):
            value = original_sha(raw)
            return substitutions.get(value, value)
        with mock.patch.object(p, 'sha256_bytes', side_effect=digest), \
             mock.patch.object(recovery, 'm0_operational_compatibility', side_effect=AssertionError('legacy branch changed')):
            result = recovery.composite_authority(p, p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH, self.receipts, self.gate)
        self.assertEqual(result['current_governance_prestate'], self.successor['current_governance_prestate'])

    def test_changed_source_still_cannot_consume_old_full_recovery_boundary(self):
        _, _, _, _, corpus, critical = p._current_corpus_for_assembly()
        report = p.load_json(p.ROOT / 'build/reports/nomenclature-qa.json')
        with mock.patch.object(recovery, 'm0_operational_compatibility',
                               side_effect=lambda pipeline, audit, receipts: self.compatibility(pipeline, self.audit, receipts)):
            with self.assertRaisesRegex(p.PipelineError, 'critical transition has drifted'):
                p._resolve_m2_repair_prestate(report, critical, corpus=corpus,
                    accidental_prewrite_recovery_manifest=p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)

    def test_build_accepts_only_m0_while_strict_termbase_and_gate_fail(self):
        report = p.load_json(p.ROOT / 'build/reports/milestones.json')
        milestones = {row['milestone_id']: row for row in report['milestones']}
        self.assertEqual(milestones['M0']['state'], 'accepted')
        self.assertEqual(milestones['M1']['state'], 'stale')
        self.assertNotEqual(milestones['M2']['state'], 'accepted')
        self.assertNotEqual(milestones['M3']['state'], 'accepted')
        self.assertIn('machine:termbase_valid', milestones['M3']['blockers'])
        termbase = p.load_json(p.ROOT / 'build/reports/termbase-audit.json')
        self.assertFalse(termbase['valid'])
        self.assertTrue(termbase['foundation_valid'])
        gate = p.load_json(p.ROOT / 'build/reports/pretranslation-gate.json')
        self.assertFalse(gate['ready_for_full_translation'])
        self.assertIn('termbase_valid', gate['blockers'])

    def test_build_fingerprint_tracks_all_consumed_compatibility_evidence(self):
        config = p.load_config()
        before = p.build_input_fingerprint(config)
        for path in (p.M0_OPERATIONAL_COMPATIBILITY_PATH, p.ROOT / 'AGENTS.md',
                     p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH,
                     p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH,
                     p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH,
                     p.ROOT / 'docs/workflow/route-revision-20260919.md',
                     p.ROOT / 'docs/workflow/m0-operational-compatibility-20261003.md',
                     p.ROOT / 'scripts/m2_recovery_successor.py'):
            with self.subTest(path=str(path)), self.changed_bytes(path):
                self.assertNotEqual(p.build_input_fingerprint(config), before)

if __name__ == '__main__':
    unittest.main(verbosity=2)
