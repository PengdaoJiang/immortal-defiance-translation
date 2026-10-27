"""Bounded unit tests; every M2 validator here is an explicit test double."""

from __future__ import annotations

import json
import ast
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m3_m2_validation_reuse as reuse  # noqa: E402

ROOT = HERE.parents[3]
PIPELINE_SOURCE = (ROOT / "scripts" / "novel_pipeline.py").read_text(encoding="utf-8")
PIPELINE_PATCH = (HERE / "m3-entry-reuse.patch").read_text(encoding="utf-8")


def _function_text(name):
    tree = ast.parse(PIPELINE_SOURCE)
    node = next(
        item for item in tree.body
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == name
    )
    lines = PIPELINE_SOURCE.splitlines()
    return "\n".join(lines[node.lineno - 1 : node.end_lineno])


class M3IntegrationContractTests(unittest.TestCase):
    def test_reuse_is_minted_once_before_the_package_loop_and_forwarded(self):
        self.assertIn("if external_route and not _chinese_only and m3_batches:", PIPELINE_PATCH)
        self.assertIn("+            proof = capture_m3_m2_acceptance_reuse(\n+                require_m2_external_acceptance_for_m3,", PIPELINE_PATCH)
        self.assertIn("for batch in m3_batches:", PIPELINE_PATCH)
        self.assertIn("_m2_acceptance_reuse=m3_m2_reuse", PIPELINE_PATCH)
        self.assertIn("+                require_m2_external_acceptance_for_m3,\n+                proof=proof,", PIPELINE_PATCH)

    def test_formal_assembly_keeps_real_m2_entry_and_complete_m3_checks(self):
        assembly = _function_text("assemble_m3_naming_system")
        self.assertIn("require_m2_external_acceptance_for_m3", assembly)
        self.assertIn("validate_nomenclature(", assembly)
        self.assertIn('candidate_report["english_naming_complete"]', assembly)
        self.assertIn('candidate_report["accepted_m3_batches"]', assembly)
        self.assertIn('candidate_report["m3_batch_total"]', assembly)
        self.assertIn("_atomic_replace_file_set(payloads, verify=verify_formal_projection)", assembly)
        self.assertIn("validate_m3_n2n4_batch_artifacts(", PIPELINE_SOURCE)
        self.assertNotIn("assemble_m3_naming_system", PIPELINE_PATCH)

    def test_manifest_hash_payload_and_protocol_are_untouched(self):
        manifest = _function_text("m3_n2n4_batch_input_manifest_sha256")
        for token in (
            '"schema_version": 1',
            '"stage": "M3"',
            '"batch_id": batch_id',
            '"m2_snapshot_sha256"',
            '"m2_chinese_projection_sha256"',
            '"item_inputs"',
            '"m2_item_subject_sha256"',
            "return canonical_payload_sha256(",
        ):
            self.assertIn(token, manifest)
        removed = [line[1:] for line in PIPELINE_PATCH.splitlines() if line.startswith("-")]
        self.assertFalse(any('"schema_version": 1' in line for line in removed))
        self.assertFalse(any('"item_inputs"' in line for line in removed))


class M3M2ReuseProofTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="m3-m2-reuse-")
        self.root = Path(self.temp.name)
        self.snapshot = self.root / "snapshot.json"
        self.pipeline = self.root / "novel_pipeline.py"
        self.pipeline.write_text("pipeline-code-v1\n", encoding="utf-8")
        self._write_snapshot("A" * 64)
        self.inputs = {"items": [{"item_id": "NOM-TEST", "zh_form": "测试"}]}
        self.scope = object()
        self.report = {
            "valid": True,
            "chinese_research_complete": True,
            "chinese_projection_sha256": "A" * 64,
        }

    def tearDown(self):
        self.temp.cleanup()

    def _write_snapshot(self, projection):
        self.snapshot.write_text(
            json.dumps(
                {
                    "schema_version": 2,
                    "status": "captured",
                    "chinese_projection_sha256": projection,
                }
            ),
            encoding="utf-8",
        )

    def _validator(self, report=None):
        return mock.Mock(return_value=report or self.report)

    def _capture(self, validator):
        return reuse.capture_m3_m2_acceptance_reuse(
            validator,
            snapshot_path=self.snapshot,
            pipeline_path=self.pipeline,
            critical_sha256="C" * 64,
            input_projection=self.inputs,
            scope=self.scope,
        )

    def _reuse(self, validator, proof, *, scope=None):
        return reuse.require_or_reuse_m3_m2_acceptance(
            validator,
            proof=proof,
            scope=self.scope if scope is None else scope,
            snapshot_path=self.snapshot,
            pipeline_path=self.pipeline,
            critical_sha256="C" * 64,
            input_projection=self.inputs,
        )

    def test_default_path_calls_current_validator(self):
        validator = self._validator()
        returned = reuse.require_or_reuse_m3_m2_acceptance(
            validator,
            proof=None,
            scope=None,
            snapshot_path=self.snapshot,
            pipeline_path=self.pipeline,
            critical_sha256="C" * 64,
            input_projection=self.inputs,
        )
        self.assertIs(returned, self.report)
        validator.assert_called_once_with(self.snapshot)

    def test_one_successful_validation_serves_multiple_packages_in_same_scope(self):
        validator = self._validator()
        proof = self._capture(validator)
        validator.reset_mock()
        for _package in range(4):
            self.assertIsNone(self._reuse(validator, proof))
        validator.assert_not_called()

    def test_proof_from_another_call_is_rejected(self):
        proof = self._capture(self._validator())
        with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "another validation call"):
            self._reuse(self._validator(), proof, scope=object())

    def test_input_change_cannot_reuse(self):
        proof = self._capture(self._validator())
        self.inputs["items"][0]["zh_form"] = "改动"
        with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "input projection"):
            self._reuse(self._validator(), proof)

    def test_upstream_snapshot_or_projection_change_cannot_reuse(self):
        proof = self._capture(self._validator())
        self._write_snapshot("B" * 64)
        with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "snapshot"):
            self._reuse(self._validator(), proof)

    def test_pipeline_code_change_cannot_reuse(self):
        proof = self._capture(self._validator())
        self.pipeline.write_text("pipeline-code-v2\n", encoding="utf-8")
        with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "code has drifted"):
            self._reuse(self._validator(), proof)

    def test_critical_text_change_cannot_reuse(self):
        proof = self._capture(self._validator())
        with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "critical text"):
            reuse.require_or_reuse_m3_m2_acceptance(
                self._validator(),
                proof=proof,
                scope=self.scope,
                snapshot_path=self.snapshot,
                pipeline_path=self.pipeline,
                critical_sha256="D" * 64,
                input_projection=self.inputs,
            )

    def test_invalid_or_failed_validation_mints_no_reusable_proof(self):
        failed = self._validator(
            {
                "valid": False,
                "chinese_research_complete": False,
                "chinese_projection_sha256": "A" * 64,
            }
        )
        with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "did not pass"):
            self._capture(failed)
        failed.assert_called_once_with(self.snapshot)

        raising = mock.Mock(side_effect=RuntimeError("test validation failure"))
        with self.assertRaisesRegex(RuntimeError, "test validation failure"):
            self._capture(raising)
        raising.assert_called_once_with(self.snapshot)

    def test_self_asserted_dict_is_not_a_proof(self):
        fake = {"valid": True, "chinese_research_complete": True}
        with self.assertRaisesRegex(reuse.M3M2AcceptanceReuseError, "internally minted"):
            self._reuse(self._validator(), fake)


if __name__ == "__main__":
    unittest.main()
