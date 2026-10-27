"""Exact transition checks, not literary acceptance or blanket drift waivers."""
from __future__ import annotations

import copy
import unittest
from unittest import mock

from scripts import novel_pipeline as pipeline
from scripts import m2_recovery_successor as successor_module
from scripts.m2_recovery_successor import composite_authority, restore_registry_bytes


class M2RecoverySuccessorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.path = pipeline.M2_RECOVERY_ROUTE_SUCCESSOR_PATH
        cls.successor = pipeline.load_json(cls.path)
        cls.prior = pipeline.load_json(pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH)
        cls.raw = pipeline.TASK_RECEIPTS_PATH.read_bytes()
        cls.receipts = pipeline.validate_task_receipts()
        cls.gate = pipeline.load_json(pipeline.GATE_PATH)

    def authority(self, *, receipts=None, gate=None):
        return composite_authority(
            pipeline, self.path,
            self.receipts if receipts is None else receipts,
            self.gate if gate is None else gate,
        )

    def test_exact_prior_registry_bytes_reconstructed(self):
        restored = restore_registry_bytes(self.raw, self.successor["registry_transition"])
        expected = self.prior["current_governance_prestate"]["task_receipts"]
        self.assertEqual(len(restored), expected["length"])
        self.assertEqual(pipeline.sha256_bytes(restored), expected["sha256"])

    def test_only_governance_prestate_is_composed(self):
        result = self.authority()
        expected = copy.deepcopy(self.prior)
        expected["current_governance_prestate"] = self.successor["current_governance_prestate"]
        self.assertEqual(result, expected)
        for field in ("current_invalid_report", "m1_relock_authority", "frozen_recovery_plan", "inherited_recovery_evidence"):
            self.assertEqual(result[field], self.prior[field])
        self.assertEqual(pipeline.sha256_bytes(self.path.read_bytes()), pipeline.M2_RECOVERY_ROUTE_SUCCESSOR_SHA256)
        self.assertEqual(pipeline.sha256_bytes(pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.read_bytes()), pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256)

    def test_unrecorded_path_rejected(self):
        with self.assertRaisesRegex(pipeline.PipelineError, "path differs"):
            composite_authority(pipeline, self.path.with_name("unrecorded.json"), self.receipts, self.gate)

    def test_manifest_digest_drift_rejected(self):
        with mock.patch.object(pipeline, "M2_RECOVERY_ROUTE_SUCCESSOR_SHA256", "0" * 64):
            with self.assertRaisesRegex(pipeline.PipelineError, "manifest hash"):
                self.authority()

    def test_prior_digest_drift_rejected(self):
        with mock.patch.object(pipeline, "M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256", "0" * 64):
            with self.assertRaisesRegex(pipeline.PipelineError, "predecessor"):
                self.authority()

    def test_append_identity_or_order_change_rejected(self):
        for field, value in (("task_id", "/root/not_the_recorded_task"), ("output_sha256", "0" * 64)):
            with self.subTest(field=field):
                transition = copy.deepcopy(self.successor["registry_transition"])
                transition["appended_rows"][0][field] = value
                with self.assertRaisesRegex(ValueError, "append boundary"):
                    restore_registry_bytes(self.raw, transition)
        transition = copy.deepcopy(self.successor["registry_transition"])
        transition["appended_rows"].reverse()
        with self.assertRaisesRegex(ValueError, "append boundary"):
            restore_registry_bytes(self.raw, transition)

    def test_lifecycle_cannot_alter_provenance(self):
        transition = copy.deepcopy(self.successor["registry_transition"])
        transition["lifecycle_changes"][0]["before"]["task_id"] = "/root/forbidden_reassignment"
        with self.assertRaisesRegex(ValueError, "provenance change"):
            restore_registry_bytes(self.raw, transition)

    def test_missing_lifecycle_or_append_rejected(self):
        for field in ("lifecycle_changes", "appended_rows"):
            with self.subTest(field=field):
                transition = copy.deepcopy(self.successor["registry_transition"])
                transition[field].pop()
                with self.assertRaisesRegex(ValueError, "exactly three"):
                    restore_registry_bytes(self.raw, transition)

    def test_lifecycle_value_mismatch_rejected(self):
        transition = copy.deepcopy(self.successor["registry_transition"])
        transition["lifecycle_changes"][0]["after"]["status"] = "completed"
        with self.assertRaisesRegex(ValueError, "current values differ"):
            restore_registry_bytes(self.raw, transition)

    def test_invalid_receipts_rejected(self):
        invalid = {**self.receipts, "valid": False}
        with self.assertRaisesRegex(pipeline.PipelineError, "valid receipt registry"):
            self.authority(receipts=invalid)

    def test_nonindependent_or_wrong_status_chain_rejected(self):
        ids = self.successor["m0_authority"]["receipt_ids"]
        for field, value in (("task_id", self.receipts["by_id"][ids[0]]["task_id"]), ("status", "completed"), ("input_sha256", "0" * 64)):
            with self.subTest(field=field):
                changed = copy.deepcopy(self.receipts)
                changed["by_id"][ids[2]][field] = value
                with self.assertRaisesRegex(pipeline.PipelineError, "accepted M0 chain differs"):
                    self.authority(receipts=changed)

    def test_silent_m1_relock_rejected(self):
        gate = copy.deepcopy(self.gate)
        gate["artifact_locks"]["full_text_alignment_completed"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(pipeline.PipelineError, "silently relocks M1"):
            self.authority(gate=gate)

    def test_second_active_drift_still_rejected(self):
        states = {name: "verified" for name in pipeline.REQUIRED_EDITORIAL_DECISIONS}
        states["full_text_alignment_completed"] = "drifted"
        states["target_language_confirmed"] = "drifted"
        with mock.patch.object(pipeline, "validate_gate_artifact_locks", return_value={"states": states}):
            with self.assertRaisesRegex(pipeline.PipelineError, "only the exact active M1 lock drift"):
                pipeline._resolve_m2_repair_prestate(
                    {"valid": False, "errors": []}, "0" * 64,
                    accidental_prewrite_recovery_manifest=self.path,
                )

    def test_undeclared_historical_registry_change_rejected(self):
        original_loader = pipeline.load_json
        changed = copy.deepcopy(self.successor)
        changed["registry_transition"]["lifecycle_changes"][0]["before"]["notes"] += " unauthorized"
        def loader(path):
            return changed if path == self.path else original_loader(path)
        # Unit-inject a purported transition after byte validation to exercise
        # the independent reconstruction check; no repository file is changed.
        with mock.patch.object(pipeline, "load_json", side_effect=loader):
            with self.assertRaisesRegex(pipeline.PipelineError, "undeclared historical registry changes"):
                self.authority()

    def test_m0_evidence_and_snapshot_remain_bound(self):
        original_loader = pipeline.load_json
        for target in ("snapshot", "evidence"):
            with self.subTest(target=target):
                changed = copy.deepcopy(self.successor)
                if target == "snapshot":
                    changed["current_governance_prestate"]["m2_snapshot"]["sha256"] = "0" * 64
                    expected = "current boundary"
                else:
                    changed["m0_authority"]["locked_files"][0]["sha256"] = "0" * 64
                    expected = "M0 evidence"
                def loader(path):
                    return changed if path == self.path else original_loader(path)
                with mock.patch.object(pipeline, "load_json", side_effect=loader):
                    with self.assertRaisesRegex(pipeline.PipelineError, expected):
                        self.authority()


class AuthorizedM4RouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        evidence = pipeline.load_json(pipeline.ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json")
        transition = next(row for row in evidence["file_transitions"] if row["path"] == "AGENTS.md")
        cls.reviewed = (pipeline.ROOT / transition["candidate_copy"]).read_bytes()
        cls.live = (pipeline.ROOT / "AGENTS.md").read_bytes()

    def test_exact_authorized_route_and_prior_versions(self):
        self.assertEqual(pipeline.sha256_bytes(self.live), "F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A")
        versions = (
            self.reviewed,
            successor_module._legacy_authorized_agents_operational_successor(self.reviewed),
            successor_module._legacy_authorized_agents_dispatch_successor(self.reviewed),
            self.live,
        )
        for version in versions:
            with self.subTest(sha=pipeline.sha256_bytes(version)):
                self.assertTrue(successor_module._legacy_live_target_matches("AGENTS.md", self.reviewed, version))

    def test_extra_edits_or_unrelated_path_rejected(self):
        for changed in (self.live + b"\n", self.live.replace(b"Stop after M4.", b"Stop after M5."), self.live.replace(b"Never edit", b"May edit")):
            with self.subTest(sha=pipeline.sha256_bytes(changed)):
                self.assertNotEqual(changed, self.live)
                self.assertFalse(successor_module._legacy_live_target_matches("AGENTS.md", self.reviewed, changed))
        self.assertFalse(successor_module._legacy_live_target_matches("docs/editorial/codex-governance.md", self.reviewed, self.live))

    def test_drifted_predecessor_rejected(self):
        self.assertFalse(successor_module._legacy_live_target_matches("AGENTS.md", self.reviewed + b"\n", self.live))


if __name__ == "__main__":
    unittest.main()
