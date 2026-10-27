"""Real temporary registries exercise the bounded control-evidence reader.

Mocks below replace only file-read boundaries to simulate concurrent drift;
they never replace validation results or supply an accepted/valid boolean.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from scripts import pipeline_governance as governance
from tests.receipt_helpers import ReceiptWorkspace


class AcceptedEditorialControlsTests(unittest.TestCase):
    SPECS = (
        ("m2", "M2", "PROJECT", "m2-chinese-nomenclature-snapshot.json", "captured"),
        ("m3", "M3", "PROJECT", "m3-english-naming-snapshot.json", "captured"),
        ("pilot", "M4", "PROJECT-M4-PILOT", "pilot-approval.json", "approved"),
        ("style", "M4", "PROJECT-M4-STYLE", "style-freeze.json", "frozen"),
    )

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="accepted-controls-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve() / "original"
        self.root.mkdir()
        self.workspace = ReceiptWorkspace(SimpleNamespace(
            sha256_bytes=governance._sha256_bytes,
            TASK_RECEIPT_HEADER=governance.TASK_RECEIPT_HEADER,
        ), self.root)
        self.paths, self.documents, self.chains = {}, {}, {}
        for label, stage, scope, name, status in self.SPECS:
            path = self.root / "data/editorial" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            self.paths[label] = path
            document = {"schema_version": 1, "status": status, "notes": "Synthetic locked control"}
            if label != "style":
                document["source_critical_sha256"] = "1" * 64
            if label == "m2":
                document.update(chinese_projection_sha256="2" * 64, scope_count=1, item_count=1,
                                captured_at="2026-08-09T00:03:00Z")
            elif label == "m3":
                document.update(m2_snapshot_sha256=self.digest(self.paths["m2"]),
                                english_projection_sha256="3" * 64, item_count=1, batch_count=1,
                                approved_rendering_count=1, canonical_promotion_count=1,
                                captured_at="2026-08-09T00:03:00Z")
            elif label == "pilot":
                document.update(nomenclature_manifest_sha256="4" * 64, style_guide_sha256="5" * 64,
                                required_categories=["dialogue"], samples=[{"sample_id": "PILOT-001",
                                    "status": "approved", "target_segments": [{"en": "Synthetic text."}]}],
                                updated_at="2026-08-09T00:03:00Z")
            else:
                document.update(pilot_approval_sha256=self.digest(self.paths["pilot"]),
                                nomenclature_manifest_sha256="4" * 64, style_guide_sha256="5" * 64,
                                termbase_manifest_sha256="6" * 64, taste_profile_sha256="7" * 64,
                                updated_at="2026-08-09T00:03:00Z")
            chain = self.workspace.add_accepted_chain(
                stage=stage, scope_id=scope, subject_sha256=pipeline.governed_subject_sha256(document),
                label=label,
            )
            self.chains[label] = chain
            document.update(chain.artifact_fields())
            self.documents[label] = document
            self.write_document(label)
        self.registry = self.workspace.registry_path

    @staticmethod
    def digest(path):
        return governance._sha256_bytes(path.read_bytes())

    def write_document(self, label):
        self.paths[label].write_bytes(json.dumps(self.documents[label], ensure_ascii=False).encode())

    def resign_fixture(self, label):
        """Update the synthetic chain consistently, never production history."""
        self.write_document(label)
        chain = self.chains[label]
        producer = next(row for row in self.workspace._rows if row["receipt_id"] == chain.producer_receipt_id)
        reviewer = next(row for row in self.workspace._rows if row["receipt_id"] == chain.review_receipt_id)
        raw = f"subject_sha256: {pipeline.governed_subject_sha256(self.documents[label])}\nFixture.\n".encode()
        (self.root / producer["output_path"]).write_bytes(raw)
        producer["output_sha256"] = reviewer["input_sha256"] = governance._sha256_bytes(raw)
        self.workspace._write_registry()

    def read(self):
        return delta.read_accepted_editorial_controls(self.root)

    def test_four_real_chains_are_bound_without_granting_new_acceptance(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = self.read()
        self.assertTrue(result["chain_accepted"])
        self.assertFalse(result["new_acceptance"])
        self.assertFalse(result["publishable"])
        self.assertEqual(len(result["bindings"]), 17)
        self.assertEqual(len(result["chains"]), 4)
        self.assertIn("current semantic table bindings", result["pending"])
        for label, stage, scope, name, _ in self.SPECS:
            key = "data/editorial/" + name
            chain = result["chains"][key]
            self.assertEqual((chain["stage"], chain["scope_id"]), (stage, scope))
            self.assertEqual(chain["subject_sha256"], pipeline.governed_subject_sha256(self.documents[label]))
            self.assertEqual(len({row["task_id"] for row in chain["receipts"]}), 3)
        self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_relocation_preserves_version_and_does_not_read_original(self):
        first = self.read()
        clone = self.root.with_name("different-host-root")
        shutil.copytree(self.root, clone)
        shutil.rmtree(self.root)
        second = delta.read_accepted_editorial_controls(clone)
        self.assertEqual(first["version_id"], second["version_id"])
        self.assertEqual(first["controls"], second["controls"])
        self.assertFalse(self.root.exists())

    def test_returned_mutable_documents_do_not_poison_pinned_evidence(self):
        result = self.read()
        key = self.paths["pilot"].relative_to(self.root).as_posix()
        result["controls"][key]["samples"][0]["target_segments"][0]["en"] = "Mutation"
        result["chains"][key]["receipts"][0]["task_id"] = "/root/not_the_original"
        result["bindings"][0]["sha256"] = "0" * 64
        self.assertEqual(result["evidence_view"].read_json(key), self.documents["pilot"])
        result["evidence_view"].verify()

    def test_missing_control_or_dossier_rejects(self):
        for label in self.paths:
            path = self.paths[label]
            raw = path.read_bytes()
            path.unlink()
            with self.subTest(label=label), self.assertRaises((delta.EditorialDeltaError, FileNotFoundError)):
                self.read()
            path.write_bytes(raw)
        dossier = self.root / self.workspace._rows[0]["output_path"]
        dossier.unlink()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "registry"):
            self.read()

    def test_wrong_control_state_rejects_even_when_subject_excludes_status(self):
        for label in self.paths:
            prior = self.documents[label]["status"]
            self.documents[label]["status"] = "stale"
            self.write_document(label)
            with self.subTest(label=label), self.assertRaisesRegex(delta.EditorialDeltaError, "accepted state"):
                self.read()
            self.documents[label]["status"] = prior
            self.write_document(label)

    def test_wrong_subject_is_not_accepted_by_valid_registry(self):
        self.documents["pilot"]["samples"][0]["target_segments"][0]["en"] = "Unreviewed change"
        self.write_document("pilot")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "governed payload"):
            self.read()

    def test_missing_or_duplicate_links_rejects(self):
        original = copy.deepcopy(self.documents["m2"])
        for value in (None, self.documents["m2"]["producer_receipt_id"]):
            self.documents["m2"]["review_receipt_id"] = value
            self.write_document("m2")
            with self.assertRaisesRegex(delta.EditorialDeltaError, "exact P/C/A links"):
                self.read()
        self.documents["m2"] = original

    def test_same_task_wrong_scope_or_rejected_adjudication_rejects(self):
        original = copy.deepcopy(self.workspace._rows)
        mutations = (("task", "distinct Codex tasks"), ("scope", "stage or scope"),
                     ("status", "disposition must be accepted"))
        for mutation, message in mutations:
            self.workspace._rows[:] = copy.deepcopy(original)
            if mutation == "task":
                self.workspace._rows[2]["task_id"] = self.workspace._rows[0]["task_id"]
            elif mutation == "scope":
                for row in self.workspace._rows[:3]:
                    row["scope_id"] = "OTHER"
            else:
                self.workspace._rows[2]["status"] = "rework-required"
            self.workspace._write_registry()
            with self.subTest(mutation=mutation), self.assertRaisesRegex(delta.EditorialDeltaError, message):
                self.read()

    def test_wrong_dependency_rejects_even_with_real_consistent_subject_chain(self):
        original_files = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        original_rows, original_documents = copy.deepcopy(self.workspace._rows), copy.deepcopy(self.documents)
        cases = (("m3", "m2_snapshot_sha256", "M3 -> M2"),
                 ("style", "pilot_approval_sha256", "style -> pilot"),
                 ("m3", "source_critical_sha256", "pilot -> source"),
                 ("m2", "source_critical_sha256", "M2/M3 source"),
                 ("style", "nomenclature_manifest_sha256", "style/pilot naming"),
                 ("style", "style_guide_sha256", "style/pilot guide"))
        for label, field, message in cases:
            for path, raw in original_files.items():
                path.write_bytes(raw)
            self.workspace._rows[:] = copy.deepcopy(original_rows)
            self.documents = copy.deepcopy(original_documents)
            self.documents[label][field] = "F" * 64
            self.resign_fixture(label)
            if label == "m2":
                self.documents["m3"]["m2_snapshot_sha256"] = self.digest(self.paths["m2"])
                self.resign_fixture("m3")
            with self.subTest(field=field), self.assertRaisesRegex(delta.EditorialDeltaError, message):
                self.read()

    def test_every_selected_role_hash_drift_rejects(self):
        for row in self.workspace._rows:
            path = self.root / row["output_path"]
            raw = path.read_bytes()
            path.write_bytes(raw + b"drift")
            with self.subTest(receipt=row["receipt_id"]), self.assertRaisesRegex(delta.EditorialDeltaError, "registry"):
                self.read()
            path.write_bytes(raw)

    def test_duplicate_control_json_key_rejects(self):
        path = self.paths["m2"]
        raw = path.read_bytes().decode()
        path.write_bytes((raw[:-1] + ', "status": "captured"}').encode())
        with self.assertRaisesRegex(delta.EditorialDeltaError, "duplicate JSON key"):
            self.read()

    def test_late_persistent_drift_of_already_read_control_rejects(self):
        original = Path.read_bytes
        last_dossier = self.root / self.workspace._rows[-1]["output_path"]
        seen = 0

        def drift(path):
            nonlocal seen
            raw = original(path)
            if path == last_dossier:
                seen += 1
                if seen == 2:  # Governance has read it; the reader now captures it.
                    self.paths["m2"].write_bytes(original(self.paths["m2"]) + b" ")
            return raw

        with mock.patch.object(Path, "read_bytes", drift):
            with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
                self.read()

    def test_transient_registry_second_read_cannot_bind_different_identity(self):
        original = Path.read_bytes
        registry_raw = original(self.registry)
        original_task = self.workspace._rows[0]["task_id"].encode()
        transient_raw = registry_raw.replace(original_task, b"/root/transient_registry_identity", 1)
        seen = 0

        def transient(path):
            nonlocal seen
            raw = original(path)
            if path == self.registry:
                seen += 1
                if seen == 2:
                    # Model A -> B -> A at the read boundary. All real validators
                    # execute on a syntactically valid, internally coherent TSV.
                    return transient_raw
            return raw

        with mock.patch.object(Path, "read_bytes", transient):
            with self.assertRaises(delta.EditorialDeltaError):
                self.read()


if __name__ == "__main__":
    unittest.main()
