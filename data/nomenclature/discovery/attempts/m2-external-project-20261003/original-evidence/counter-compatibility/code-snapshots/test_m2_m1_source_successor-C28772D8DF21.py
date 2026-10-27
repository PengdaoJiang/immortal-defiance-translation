"""Bounded accepted M1 source compatibility; no M2 literary acceptance."""
import copy
import unittest
from pathlib import Path
from unittest import mock
from scripts import novel_pipeline as pipeline
from scripts import m2_recovery_successor as successor_tools
ROOT = pipeline.ROOT

class SourceSuccessorTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.evidence = pipeline.load_json(pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH)
        cls.raw = pipeline.TASK_RECEIPTS_PATH.read_bytes()
        cls.receipts = pipeline.validate_task_receipts()
        cls.gate = pipeline.load_json(pipeline.GATE_PATH)
        cls.route = pipeline.load_json(pipeline.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
        cls.prior = pipeline.load_json(pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)

    def authority(self, receipts=None, gate=None):
        return successor_tools.composite_authority(pipeline, pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH, self.receipts if receipts is None else receipts, self.gate if gate is None else gate)

    def injected(self, evidence):
        original = pipeline.load_json

        def load(path):
            return evidence if path == pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH else original(path)
        return mock.patch.object(pipeline, 'load_json', side_effect=load)

    def test_byte_exact_registry_back_through_both_successors(self):
        restored = successor_tools.restore_registry_bytes(self.raw, self.evidence['registry_transition'], expected_count=546, expected_stage='M1')
        before = ROOT / 'build/cli-construction/root-m1-merge-20261003-a/before/data/governance/task-receipts.tsv'
        self.assertEqual(restored, before.read_bytes())
        old = successor_tools.restore_registry_bytes(restored, self.route['registry_transition'])
        expected = self.prior['current_governance_prestate']['task_receipts']
        self.assertEqual(len(old), expected['length'])
        self.assertEqual(pipeline.sha256_bytes(old), expected['sha256'])

    def test_only_declared_fields_composed_and_no_m2_receipts_imported(self):
        result = self.authority()
        for field in ('frozen_recovery_plan', 'inherited_recovery_evidence', 'predecessor_incident', 'continuation_id'):
            self.assertEqual(result[field], self.prior[field])
        self.assertEqual(self.prior['current_invalid_report']['error_count'], 2190)
        self.assertEqual(result['current_invalid_report']['error_count'], 2227)
        self.assertEqual(len(result['m1_relock_authority']['accepted_batch_chains']), 182)
        appended = self.evidence['registry_transition']['appended_rows']
        self.assertTrue(all((row['stage'] == 'M1' for row in appended)))
        self.assertFalse(self.gate['editorial_decisions']['chinese_nomenclature_research_completed'])

    def test_old_entry_does_not_silently_follow_new_state(self):
        with self.assertRaisesRegex(pipeline.PipelineError, 'current boundary'):
            successor_tools.composite_authority(pipeline, pipeline.M2_RECOVERY_ROUTE_SUCCESSOR_PATH, self.receipts, self.gate)

    def test_m1_append_identity_order_and_count_are_exact(self):
        for mutation in ('task_id', 'output_sha256', 'order', 'count', 'stage'):
            with self.subTest(mutation=mutation):
                delta = copy.deepcopy(self.evidence['registry_transition'])
                rows = delta['appended_rows']
                if mutation == 'order':
                    rows.reverse()
                elif mutation == 'count':
                    rows.pop()
                else:
                    rows[0][mutation] = 'M2' if mutation == 'stage' else '0' * 64
                with self.assertRaises(ValueError):
                    successor_tools.restore_registry_bytes(self.raw, delta, expected_count=546, expected_stage='M1')

    def test_lifecycle_changes_cannot_alter_identity_or_count(self):
        for mutation in ('task_id', 'count', 'duplicate', 'status'):
            with self.subTest(mutation=mutation):
                delta = copy.deepcopy(self.evidence['registry_transition'])
                changes = delta['lifecycle_changes']
                if mutation == 'count':
                    changes.pop()
                elif mutation == 'duplicate':
                    changes[-1] = copy.deepcopy(changes[0])
                elif mutation == 'status':
                    changes[0]['after']['status'] = 'accepted'
                else:
                    changes[0]['before']['task_id'] = '0' * 64
                with self.assertRaises(ValueError):
                    successor_tools.restore_registry_bytes(self.raw, delta, expected_count=546, expected_stage='M1')

    def test_undeclared_historical_registry_change_rejected(self):
        evidence = copy.deepcopy(self.evidence)
        evidence['registry_transition']['lifecycle_changes'][0]['before']['notes'] += ' unauthorized'
        with self.injected(evidence), self.assertRaisesRegex(pipeline.PipelineError, 'undeclared historical registry changes'):
            self.authority()

    def test_manifest_hash_identity_and_unrecorded_path_rejected(self):
        with mock.patch.object(pipeline, 'M2_RECOVERY_M1_SOURCE_SUCCESSOR_SHA256', '0' * 64), self.assertRaisesRegex(pipeline.PipelineError, 'manifest hash'):
            self.authority()
        evidence = copy.deepcopy(self.evidence)
        evidence['new_literary_acceptance'] = True
        with self.injected(evidence), self.assertRaisesRegex(pipeline.PipelineError, 'identity differs'):
            self.authority()
        with self.assertRaisesRegex(pipeline.PipelineError, 'path differs'):
            successor_tools.composite_authority(pipeline, ROOT / 'unknown.json', self.receipts, self.gate)

    def test_missing_evidence_rejected(self):
        original = Path.is_file

        def exists(path):
            return False if path == pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH else original(path)
        with mock.patch.object(Path, 'is_file', exists), self.assertRaisesRegex(pipeline.PipelineError, 'manifest hash'):
            self.authority()

    def test_real_receipt_identity_edges_and_status_cannot_be_overridden(self):
        rid = self.evidence['registry_transition']['appended_rows'][0]['receipt_id']
        for field in ('task_id', 'status', 'input_sha256', 'review_of_receipt_id'):
            with self.subTest(field=field):
                receipts = copy.deepcopy(self.receipts)
                receipts['by_id'][rid][field] = 'forbidden'
                with self.assertRaisesRegex(pipeline.PipelineError, 'receipt identity or lock differs'):
                    self.authority(receipts=receipts)

    def test_unrelated_gate_or_silent_m1_relock_rejected(self):
        for kind in ('decision', 'lock'):
            gate = copy.deepcopy(self.gate)
            if kind == 'decision':
                gate['editorial_decisions']['chinese_nomenclature_research_completed'] = True
            else:
                gate['artifact_locks']['full_text_alignment_completed'][0]['sha256'] = '0' * 64
            with self.assertRaisesRegex(pipeline.PipelineError, 'current gate differs'):
                self.authority(gate=gate)

    def test_second_active_drift_and_m1_drift_rejected(self):
        states = {name: 'verified' for name in pipeline.REQUIRED_EDITORIAL_DECISIONS}
        for name in ('target_language_confirmed', 'full_text_alignment_completed'):
            with self.subTest(name=name):
                changed = {**states, name: 'drifted'}
                with mock.patch.object(pipeline, 'validate_gate_artifact_locks', return_value={'states': changed}), self.assertRaisesRegex(pipeline.PipelineError, 'requires verified active locks'):
                    pipeline._resolve_m2_repair_prestate({'valid': False, 'errors': []}, '0' * 64, accidental_prewrite_recovery_manifest=pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH)

    def test_source_proof_and_snapshot_boundary_rejected_on_drift(self):
        for kind in ('source', 'snapshot', 'chains', 'stale'):
            evidence = copy.deepcopy(self.evidence)
            if kind == 'source':
                evidence['historical_critical_transition']['to_sha256'] = '0' * 64
            elif kind == 'snapshot':
                evidence['current_governance_prestate']['m2_snapshot']['sha256'] = '0' * 64
            elif kind == 'chains':
                evidence['m1_relock_authority']['accepted_batch_chains'].pop()
            else:
                evidence['m1_relock_authority']['stale_predecessor_receipt_ids'].pop()
            with self.injected(evidence), self.assertRaises(pipeline.PipelineError):
                self.authority()

    def test_accepted_m1_lock_and_m0_contract_drift_rejected(self):
        original = Path.read_bytes
        for relative in ('data/editorial/patches.json', 'data/governance/schema.md'):
            target = ROOT / relative

            def read(path):
                raw = original(path)
                return raw + b' unauthorized' if path == target else raw
            with mock.patch.object(Path, 'read_bytes', read), self.assertRaises(pipeline.PipelineError):
                self.authority()

    def test_registry_cannot_be_invalid_or_contain_unknown_ids(self):
        with self.assertRaisesRegex(pipeline.PipelineError, 'valid receipt registry'):
            self.authority(receipts={**self.receipts, 'valid': False})
        changed = copy.deepcopy(self.receipts)
        changed['by_id']['unknown'] = {}
        with self.assertRaisesRegex(pipeline.PipelineError, 'receipt identity or lock differs'):
            self.authority(receipts=changed)

    def test_input_fingerprint_tracks_new_successor_evidence(self):
        config = pipeline.load_config()
        initial = pipeline.build_input_fingerprint(config)
        original = Path.read_bytes

        def changed(path):
            raw = original(path)
            return raw + b' drift' if path == pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH else raw
        with mock.patch.object(Path, 'read_bytes', changed):
            self.assertNotEqual(pipeline.build_input_fingerprint(config), initial)

    def test_unknown_current_source_and_failure_set_are_rejected(self):
        decisions = pipeline.validate_editorial_decisions(self.gate)
        locks = {'states': {name: 'verified' for name in pipeline.REQUIRED_EDITORIAL_DECISIONS}}
        report = {'valid': False, 'errors': ['unrecorded failure'], 'item_count': self.evidence['current_invalid_report']['item_count'], 'chinese_projection_sha256': self.evidence['current_invalid_report']['chinese_projection_sha256']}
        for sha, expected in (('0' * 64, 'critical transition'), (self.evidence['critical_transition']['to_sha256'], 'validation failure set')):
            with self.subTest(sha=sha), mock.patch.object(pipeline, 'validate_chinese_alignment', return_value=self.evidence['m1_relock_authority']['required_qa']):
                with self.assertRaisesRegex(pipeline.PipelineError, expected):
                    pipeline._validate_m2_accidental_prewrite_continuation(pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH, report, sha, corpus=object(), receipts=self.receipts, gate=self.gate, decisions=decisions, locks=locks)
