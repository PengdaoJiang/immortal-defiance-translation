"""The retained V01 producer representation is read, never rewritten or signed."""
from __future__ import annotations

from collections import Counter
import copy
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from scripts import pipeline_governance as governance
from tests.receipt_helpers import ReceiptWorkspace


_ABSENT = object()


class FrozenVolumeSubjectTests(unittest.TestCase):
    def setUp(self):
        # Use the exact retained P bytes as the representation fixture. All
        # mutations, receipt rows, and output reads below live in a temp root.
        fixture = Path(__file__).resolve().parents[1] / (
            "data/editorial/m6/v01/volume-producer-20261109/output-locks.json"
        )
        self.frozen_raw = fixture.read_bytes()
        self.assertEqual(governance._sha256_bytes(self.frozen_raw),
            "988DAB8C2A3FE7A1F52FCF156223564CF3EE0094446CF441BB6280F8E65E0987")
        self.document = json.loads(self.frozen_raw)
        self.subject = self.document["candidate_subject_sha256"]
        temporary = tempfile.TemporaryDirectory(prefix="frozen-volume-subject-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.workspace = ReceiptWorkspace(SimpleNamespace(
            sha256_bytes=governance._sha256_bytes,
            TASK_RECEIPT_HEADER=governance.TASK_RECEIPT_HEADER,
        ), self.root)
        chain = self.workspace.add_accepted_chain(
            stage="M6", scope_id="TR-V01", subject_sha256=self.subject,
            label="synthetic_volume")
        self.rows = self.workspace._rows
        self.registry = self.workspace.registry_path
        self.rows[0]["task_id"] = self.document["producer_task_id"]
        self.output = (self.root / chain.dossier_path).with_suffix(".json")
        self.rows[0]["output_path"] = self.output.relative_to(self.root).as_posix()
        self.artifact = {**chain.artifact_fields(), "dossier_path": self.rows[0]["output_path"]}
        self.write_producer(self.frozen_raw)

    def write_producer(self, raw):
        self.output.write_bytes(raw)
        identity = governance._sha256_bytes(raw)
        self.rows[0]["output_sha256"] = identity
        self.rows[1]["input_sha256"] = identity
        self.workspace._write_registry()

    def selected(self):
        return governance.validate_selected_task_receipts(
            [row["receipt_id"] for row in self.rows[:3]], self.registry,
            workspace_root=self.root, include_review_ancestors=False)

    def artifact_report(self, receipts, **overrides):
        return governance.validate_codex_artifact_receipts(
            self.artifact, receipts, **{
                "stage": "M6", "scope_id": "TR-V01",
                "producer_required": True, "review_required": True,
                "acceptance_required": True, "validate_references": True,
                "subject_sha256": self.subject, **overrides,
            })

    def parse(self, document, **options):
        return governance._parse_dossier_subject_sha256(
            json.dumps(document), suffix=".json", **options)

    def test_exact_frozen_root_standalone_and_receipt_paths(self):
        self.assertEqual(governance.read_dossier_subject_sha256(self.output), self.subject)
        self.assertEqual(self.parse(self.document), self.subject)
        self.assertEqual(self.parse(self.document,
            expected_producer_task_id=self.rows[0]["task_id"]), self.subject)
        for report in (self.selected(), governance.validate_task_receipts(
                self.registry, workspace_root=self.root)):
            self.assertTrue(report["valid"], report["errors"])
            artifact = self.artifact_report(report)
            self.assertTrue(artifact["receipt_chain_accepted"], artifact["errors"])
        self.assertEqual(self.output.read_bytes(), self.frozen_raw)

    def test_equal_canonical_declaration_preserves_new_shape_and_binding(self):
        document = {**self.document, "subject_sha256": self.subject}
        self.assertEqual(self.parse(document), self.subject)
        self.assertIsNone(self.parse(document, expected_producer_task_id="/root/another_producer"))
        for canonical in ("B" * 64, "a" * 64, "A" * 63, None, 42):
            with self.subTest(canonical=canonical):
                self.assertIsNone(self.parse({**document, "subject_sha256": canonical}))
        document["producer_confirmation"] = {}
        self.assertIsNone(self.parse(document))
        self.assertIsNone(self.parse({"subject_sha256": self.subject,
                                     "candidate_subject_sha256": self.subject}))

    def test_explicit_whole_volume_role_cannot_fall_back_to_canonical_only(self):
        document = copy.deepcopy(self.document)
        document["subject_sha256"] = document.pop("candidate_subject_sha256")
        for expected in (None, self.rows[0]["task_id"], "/root/another_producer"):
            with self.subTest(expected=expected):
                self.assertIsNone(self.parse(document, expected_producer_task_id=expected))
        self.write_producer(json.dumps(document).encode())
        self.assertIsNone(governance.read_dossier_subject_sha256(self.output))
        for receipt_task in (self.document["producer_task_id"], "/root/another_producer"):
            with self.subTest(receipt_task=receipt_task):
                self.rows[0]["task_id"] = receipt_task
                self.workspace._write_registry()
                for report in (self.selected(), governance.validate_task_receipts(
                        self.registry, workspace_root=self.root)):
                    self.assertFalse(report["valid"])
                    self.assertFalse(self.artifact_report(report)["valid"])
        # The new role is the boundary, not the presence of legacy task labels.
        document["role"] = "legacy producer"
        self.assertEqual(self.parse(document, expected_producer_task_id="/root/receipt"), self.subject)

    def test_duplicate_role_cannot_downgrade_whole_volume_to_legacy_shape(self):
        for with_candidate in (False, True):
            for with_canonical in (False, True):
                with self.subTest(candidate=with_candidate, canonical=with_canonical):
                    document = copy.deepcopy(self.document)
                    if not with_candidate:
                        del document["candidate_subject_sha256"]
                    if with_canonical:
                        document["subject_sha256"] = self.subject
                    raw = json.dumps(document)[:-1] + (
                        ', "role": "producer", "frozen": true, '
                        '"producer_confirmation": "Legacy-looking confirmation."}'
                    )
                    self.assertIsNone(governance._parse_dossier_subject_sha256(
                        raw, suffix=".json", expected_producer_task_id="/root/wrong_owner"))
                    self.write_producer(raw.encode())
                    self.assertIsNone(governance.read_dossier_subject_sha256(self.output))
                    self.rows[0]["task_id"] = "/root/wrong_owner"
                    self.workspace._write_registry()
                    for report in (self.selected(), governance.validate_task_receipts(
                            self.registry, workspace_root=self.root)):
                        self.assertFalse(report["valid"])
                        self.assertFalse(self.artifact_report(report)["valid"])

    def test_duplicate_subject_keys_never_fall_back(self):
        documents = (self.document, {**self.document, "subject_sha256": self.subject},
                     {"subject_sha256": self.subject})
        for document in documents:
            for key in ("candidate_subject_sha256", "subject_sha256"):
                if key not in document:
                    continue
                for value in (self.subject, None):
                    with self.subTest(keys=list(document), duplicate=key, value=value):
                        raw = json.dumps(document)[:-1] + f', "{key}": {json.dumps(value)}}}'
                        self.assertIsNone(governance._parse_dossier_subject_sha256(raw, suffix=".json"))

    def test_new_shape_rejects_duplicate_root_and_nested_object_keys(self):
        document = {**self.document, "subject_sha256": self.subject}
        cases = (
            (document, "role", "counter-reviewer"),
            (document, "producer_task_id", "/root/another_producer"),
            (document, "producer_confirmation", {"confirmed_by": "/root/another_producer"}),
            (document, "scope", {"scope_id": "TR-V02"}),
            (document["producer_confirmation"], "confirmed_by", "/root/another_producer"),
            (document["producer_confirmation"], "statement", ""),
            (document["producer_confirmation"], "complete_own_four_files_read_back_before_first_freeze", False),
            (document["scope"], "scope_id", "TR-V02"),
            (document["scope"], "volume_id", "V02"),
            (document["outputs"][0], "path", "../outside.md"),
            (document["outputs"][0], "sha256", "A" * 64),
        )
        for obj, key, conflict in cases:
            for value in (obj[key], conflict):
                for duplicate_first in (False, True):
                    with self.subTest(key=key, value=value, duplicate_first=duplicate_first):
                        # Replace exactly this object's serialization so the
                        # test distinguishes root from nested duplicate keys.
                        original = json.dumps(obj)
                        duplicate = f'"{key}": {json.dumps(value)}'
                        replaced = ("{" + duplicate + ", " + original[1:] if duplicate_first
                                    else original[:-1] + ", " + duplicate + "}")
                        raw = json.dumps(document).replace(original, replaced, 1)
                        self.assertNotEqual(raw, json.dumps(document))
                        self.assertIsNone(governance._parse_dossier_subject_sha256(
                            raw, suffix=".json", expected_producer_task_id=self.rows[0]["task_id"]))
                        self.write_producer(raw.encode())
                        report = self.selected()
                        self.assertFalse(report["valid"])
                        self.assertFalse(self.artifact_report(report)["valid"])

        # Duplicate non-subject keys in legacy representations keep their
        # existing JSON behavior; only the new controlled form is tightened.
        canonical_raw = '{"role": "old", "role": "legacy", "subject_sha256": "' + self.subject + '"}'
        self.assertEqual(governance._parse_dossier_subject_sha256(canonical_raw, suffix=".json"), self.subject)
        old = {"stage": "M6", "scope_id": "TR-META", "role": "producer", "frozen": True,
               "producer_confirmation": "I confirm.", "candidate_subject_sha256": self.subject,
               "outputs": [{"path": "data/old.md", "sha256": "A" * 64}]}
        old_raw = json.dumps(old)[:-1] + ', "role": "producer"}'
        self.assertEqual(governance._parse_dossier_subject_sha256(old_raw, suffix=".json"), self.subject)

    def test_canonical_only_and_older_frozen_forms_keep_their_contract(self):
        # Neither canonical-only nor the older frozen form acquires the new
        # schema, task-confirmation, scope-object, or timestamp requirements.
        canonical = {"subject_sha256": "A" * 64, "producer_task_id": "legacy label"}
        self.assertEqual(self.parse(canonical, expected_producer_task_id="/root/receipt"), "A" * 64)
        self.assertEqual(governance._parse_dossier_subject_sha256(
            "subject_sha256: `" + "A" * 64 + "`\r\n", suffix=".md",
            expected_producer_task_id="/root/receipt"), "A" * 64)
        for scope in ("TR-META", "TR-V01", "TR-V13"):
            for with_canonical in (False, True):
                with self.subTest(scope=scope, with_canonical=with_canonical):
                    document = {"stage": "M6", "scope_id": scope, "role": "producer",
                        "frozen": True, "producer_confirmation": "I confirm these frozen outputs.",
                        "candidate_subject_sha256": "A" * 64,
                        "outputs": [{"path": "data/old.md", "sha256": "B" * 64, "bytes": 1}]}
                    if with_canonical:
                        document["subject_sha256"] = "A" * 64
                    self.assertEqual(self.parse(document,
                        expected_producer_task_id="/root/receipt"), "A" * 64)
        for volume in ("V01", "V13"):
            document = copy.deepcopy(self.document)
            document["scope_id"] = document["scope"]["scope_id"] = f"TR-{volume}"
            document["scope"]["volume_id"] = volume
            self.assertEqual(self.parse(document), self.subject)

    def test_new_shape_rejects_malformed_fields_through_selected_reader(self):
        cases = (
            (("candidate_subject_sha256",), _ABSENT),
            *(((("candidate_subject_sha256",), value) for value in (None, "a" * 64, "A" * 63, 42))),
            *(((("schema_version",), value) for value in (_ABSENT, True, 1.0, 2))),
            (("stage",), "M5"),
            *(((("role",), value) for value in ("producer", "counter-reviewer", "adjudicator", "literary producer"))),
            *(((("scope_id",), value) for value in ("TR-V00", "TR-V14", "TR-META", "PROJECT", None))),
            *(((("status",), value) for value in (_ABSENT, "", "completed", "first-frozen"))),
            *(((("first_frozen_at_utc",), value) for value in (_ABSENT, None, "not-a-date", "2026-11-09T13:12:21", "2026-02-30T13:12:21Z"))),
            *(((("producer_task_id",), value) for value in (_ABSENT, "", " /root/producer", "/root/Producer", 42))),
            (("producer_confirmation",), "I confirm"),
            (("producer_confirmation", "confirmed_by"), "/root/another_producer"),
            *(((("producer_confirmation", "statement"), value) for value in (_ABSENT, None, 42, " "))),
            *(((("producer_confirmation", "complete_own_four_files_read_back_before_first_freeze"), value)
               for value in (_ABSENT, False, 1, "true"))),
            (("scope",), None), (("scope", "scope_id"), "TR-V02"),
            (("scope", "kind"), "metadata"), (("scope", "volume_id"), "V02"),
            *(((("outputs",), value) for value in (_ABSENT, [], "data/output.md", [{}],
                [{"path": "data/output.md", "sha256": "bad"}],
                [{"path": "../outside.md", "sha256": "A" * 64}],
                [{"path": "/outside.md", "sha256": "A" * 64}],
                [{"path": "data/output.md", "sha256": "A" * 64, "bytes": True}]))),
        )
        for path, value in cases:
            with self.subTest(path=path, value=value):
                document = copy.deepcopy(self.document)
                parent = document
                for key in path[:-1]:
                    parent = parent[key]
                if value is _ABSENT:
                    del parent[path[-1]]
                else:
                    parent[path[-1]] = value
                self.assertIsNone(self.parse(document))
                self.write_producer(json.dumps(document).encode())
                report = self.selected()
                self.assertFalse(report["valid"])
                self.assertIn("exactly one subject_sha256", "\n".join(report["errors"]))
                self.assertFalse(self.artifact_report(report)["valid"])
        for document in ([self.document], {}, None):
            self.assertIsNone(self.parse(document))
        self.assertIsNone(governance._parse_dossier_subject_sha256(
            f"The candidate_subject_sha256 is {self.subject}.", suffix=".md"))

    def test_output_duplicate_and_conflicting_aliases_are_rejected(self):
        document = copy.deepcopy(self.document)
        document["output_files"] = copy.deepcopy(document["outputs"])
        self.assertEqual(self.parse(document), self.subject)
        document["output_files"][0]["sha256"] = "A" * 64
        self.assertIsNone(self.parse(document))
        document = copy.deepcopy(self.document)
        document["outputs"].append(copy.deepcopy(document["outputs"][0]))
        self.assertIsNone(self.parse(document))

    def test_selected_receipt_task_binding_cannot_be_bypassed_by_canonical_key(self):
        for canonical in (False, True):
            with self.subTest(canonical=canonical):
                document = copy.deepcopy(self.document)
                if canonical:
                    document["subject_sha256"] = self.subject
                self.write_producer(json.dumps(document).encode())
                self.rows[0]["task_id"] = "/root/another_producer"
                self.workspace._write_registry()
                self.assertEqual(governance.read_dossier_subject_sha256(self.output), self.subject)
                for report in (self.selected(), governance.validate_task_receipts(
                        self.registry, workspace_root=self.root)):
                    self.assertFalse(report["valid"])
                    self.assertIn("exactly one subject_sha256", "\n".join(report["errors"]))
                    self.assertFalse(self.artifact_report(report)["valid"])

    def test_selected_chain_constraints_and_output_drift_still_reject(self):
        original = copy.deepcopy(self.rows)
        cases = (
            (1, "input_sha256", "0" * 64, "breaks the chain"),
            (2, "input_sha256", "0" * 64, "breaks the chain"),
            (1, "review_of_receipt_id", original[2]["receipt_id"], "wrong role"),
            (2, "review_of_receipt_id", original[0]["receipt_id"], "wrong role"),
            (1, "task_id", original[0]["task_id"], "distinct Codex tasks"),
            (2, "task_id", original[0]["task_id"], "distinct Codex tasks"),
            (1, "role", "producer", "producer cannot review"),
            (1, "stage", "M5", "changes stage or scope"),
            (2, "scope_id", "TR-V02", "changes stage or scope"),
            (2, "output_path", original[0]["output_path"], "already owned"),
            (2, "context_policy", "isolated-context", "full-context"),
        )
        for index, field, value, message in cases:
            with self.subTest(field=field, value=value):
                self.rows[:] = copy.deepcopy(original)
                self.rows[index][field] = value
                self.workspace._write_registry()
                report = self.selected()
                artifact = self.artifact_report(report)
                self.assertFalse(artifact["receipt_chain_accepted"])
                self.assertIn(message, "\n".join(report["errors"] + artifact["errors"]))
        self.rows[:] = original
        self.workspace._write_registry()
        valid = self.selected()
        for options in ({"subject_sha256": "B" * 64}, {"stage": "M5"}, {"scope_id": "TR-V02"}):
            self.assertFalse(self.artifact_report(valid, **options)["valid"])
        self.output.write_bytes(self.frozen_raw + b" ")
        report = self.selected()
        self.assertIn("has drifted", "\n".join(report["errors"]))
        self.assertNotIn(self.rows[0]["receipt_id"], report["validated_output_receipt_ids"])
        self.assertFalse(self.artifact_report(report)["valid"])

    def test_same_byte_selected_reads_are_bounded_and_registry_structure_is_global(self):
        old = self.root / "data/old-producer.md"
        outside_target = self.root / "translation/en/units/SU-999999.json"
        old.write_bytes(b"unselected old output")
        outside_target.parent.mkdir(parents=True)
        outside_target.write_bytes(b"unselected target")
        self.rows.append({**self.rows[0], "receipt_id": "RCP-20260809-9999",
            "task_id": "/root/unselected_producer", "scope_id": "OLD",
            "output_path": old.relative_to(self.root).as_posix(),
            "output_sha256": governance._sha256_bytes(b"unselected old output")})
        self.workspace._write_registry()
        counts = Counter()
        original_read = Path.read_bytes

        def read(path):
            if path in (old, outside_target):
                raise AssertionError(f"unselected read: {path}")
            counts[path] += 1
            return original_read(path)

        with mock.patch.object(Path, "read_bytes", read), mock.patch.object(
                Path, "read_text", side_effect=AssertionError("separate text read")):
            report = self.selected()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["validated_output_receipt_ids"], sorted(
            row["receipt_id"] for row in self.rows[:3]))
        self.assertEqual(counts, Counter({self.registry: 1, **{
            self.root / row["output_path"]: 1 for row in self.rows[:3]}}))
        self.rows[-1]["task_id"] = "invented label"
        self.workspace._write_registry()
        with mock.patch.object(Path, "read_bytes", read):
            report = self.selected()
        self.assertFalse(report["valid"])
        self.assertIn("canonical", "\n".join(report["errors"]))

    def test_mid_read_drift_cannot_mix_subject_identity_or_hash_versions(self):
        original_read = Path.read_bytes
        counts = Counter()

        def read(path):
            raw = original_read(path)
            counts[path] += 1
            if path == self.output:
                self.output.write_bytes(b"different producer bytes")
            return raw

        with mock.patch.object(Path, "read_bytes", read):
            report = self.selected()
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["by_id"][self.rows[0]["receipt_id"]]["_subject_sha256"], self.subject)
        self.assertEqual(counts[self.output], 1)
        fresh = self.selected()
        self.assertFalse(fresh["valid"])
        self.assertIn("has drifted", "\n".join(fresh["errors"]))


if __name__ == "__main__":
    unittest.main()
