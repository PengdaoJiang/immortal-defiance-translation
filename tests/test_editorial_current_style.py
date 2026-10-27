"""Exact read-only style projection over real temporary accepted lock chains."""
from __future__ import annotations

import contextlib
import copy
import io
import json
from pathlib import Path
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_document_principles as rules_fixture
from tests import test_editorial_effective_version as version_fixture


class CurrentStyleInputsTests(unittest.TestCase):
    def setUp(self):
        self.fx = version_fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store, base = self.fx.root, self.fx.store, self.fx.base
        self.guide, self.taste = rules_fixture.EditorialDocumentPrinciplesTests.TARGETS[3:]
        self.originals = {
            self.guide: ("# Guide\r\n\r\nKeep this complete shared condition.\r\n"
                         "## Voice\r\n原句 10; preserve its voice.\r\n"
                         "### Exceptions\r\n原句 11; preserve its voice.\r\n"
                         "## Conditions\r\n原句 12; preserve its voice.\r\n"
                         "原句 13; preserve its voice.\r\n").encode(),
            self.taste: ("# Taste\n\nKeep deliberate ambiguity.\n" +
                         "\n".join(f"原句 {n}; preserve its voice." for n in range(14, 18)) + "\n").encode(),
        }
        base.guide = base.write(self.guide, self.originals[self.guide])
        base.taste = base.write(self.taste, self.originals[self.taste])
        base.sync_controls()
        base.sync_project()
        self.fx.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                             for path in self.root.rglob("*") if path.is_file()}
        self.fx.initialize()
        self.rules = rules_fixture.EditorialDocumentPrinciplesTests(methodName="runTest")
        self.rules.setUp()
        self.addCleanup(self.rules.doCleanups)

        def rule_inputs(label, document):
            if label.endswith("-delta"):
                for n, row in enumerate(document["operations"]):
                    row["path"] = self.rules.TARGETS[0 if n < 2 else 1 if n < 4 else 2 if n < 10 else 3 if n < 14 else 4]
                    if n >= 10:
                        row["before"] = f"原句 {n}; preserve its voice."
                        row["after"] = f"修订 {n}; preserve its voice, conditions and exception.\nNo new name approved."
            if label.endswith("-p-input"):
                for row in document["files"]:
                    if row["path"] in self.originals:
                        row.update(sha256=delta._sha(self.originals[row["path"]]),
                                   bytes=len(self.originals[row["path"]]))
        self.rules.build(rule_inputs)
        for source in self.rules.root.rglob("*"):
            if source.is_file():
                target = self.root / source.relative_to(self.rules.root)
                self.assertFalse(target.exists())
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read_bytes())
        delta.bind_document_principles(
            self.root, self.store, *self.rules.refs,
            expected_pointer_sha256=delta.read_editorial_pointer(self.root, self.store)["pointer_sha256"])
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def read(self):
        return pipeline.read_current_style_inputs(self.loaded)

    def invoke_style(self, *options):
        output, error = io.StringIO(), io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "_atomic_replace_file_set", side_effect=AssertionError("must not install")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main(["editorial-current-read", "--editorial-store",
                                  self.store.relative_to(self.root).as_posix(), "--style", *options])
        return code, output.getvalue(), error.getvalue()

    def test_style_cli_default_retains_complete_text_and_responsibility(self):
        expected = self.read()
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        code, stdout, error = self.invoke_style()
        self.assertEqual((code, error), (0, ""))
        actual = json.loads(stdout)
        self.assertEqual(actual.pop("content_source"), "explicit-store")
        self.assertEqual(actual, expected)
        self.assertTrue(all("text" in document for document in actual["documents"]))
        self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_style_cli_exact_sections_preserve_subsections_bytes_and_responsibility(self):
        expected = self.read()
        full = next(row for row in expected["documents"] if row["path"] == self.guide)
        raw = full["text"].encode()
        first, second = raw.index(b"## Voice"), raw.index(b"## Conditions")
        pointer = (self.store / "current.json").read_bytes()
        code, stdout, error = self.invoke_style("--style-section", self.guide, "## Voice")
        self.assertEqual((code, error), (0, ""))
        actual = json.loads(stdout)
        selected = next(row for row in actual["documents"] if row["path"] == self.guide)
        self.assertNotIn("text", selected)
        self.assertEqual({key: selected[key] for key in full if key != "text"},
                         {key: value for key, value in full.items() if key != "text"})
        self.assertEqual(selected["text_scope"], "selected-sections")
        self.assertEqual(selected["preamble"], {"text": raw[:first].decode(),
            "sha256": delta._sha(raw[:first]), "start_byte": 0, "end_byte": first})
        self.assertEqual(selected["selected_sections"], [{"heading": "## Voice",
            "text": raw[first:second].decode(), "sha256": delta._sha(raw[first:second]),
            "start_byte": first, "end_byte": second}])
        self.assertIn("### Exceptions", selected["selected_sections"][0]["text"])
        self.assertIn("conditions and exception", selected["selected_sections"][0]["text"])
        self.assertEqual(selected["omitted_sections"], [{"heading": "## Conditions",
            "sha256": delta._sha(raw[second:]), "start_byte": second, "end_byte": len(raw)}])
        for key in ("document_principles", "historical_control", "version_id", "pointer_sha256"):
            self.assertEqual(actual[key], expected[key])
        self.assertFalse(actual["formal_acceptance"])
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)

        code, stdout, error = self.invoke_style("--style-section", self.guide, "## Voice",
                                                "--style-section", self.guide, "## Conditions")
        self.assertEqual((code, error), (0, ""))
        repeated = next(row for row in json.loads(stdout)["documents"] if row["path"] == self.guide)
        self.assertEqual([row["heading"] for row in repeated["selected_sections"]],
                         ["## Voice", "## Conditions"])
        self.assertEqual(repeated["omitted_sections"], [])
        self.assertEqual(repeated["preamble"]["text"] + "".join(
            row["text"] for row in repeated["selected_sections"]), full["text"])

    def test_style_cli_inexact_heading_rejects_without_output_or_pointer_change(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        code, stdout, error = self.invoke_style("--style-section", self.guide, "## voice")
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", error)
        self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_complete_eight_exact_edits_preserve_other_bytes_and_real_responsibility(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        packet = self.read()
        self.assertEqual(packet["exact_principle_operations_projected"], 8)
        self.assertEqual(packet["pointer_sha256"], self.loaded["publication"]["pointer_sha256"])
        for document in packet["documents"]:
            expected = self.originals[document["path"]]
            for op in packet["document_principles"]["operations"]:
                if op["path"] == document["path"]:
                    expected = expected.replace(op["before"].encode(), op["after"].encode())
            self.assertEqual(document["text"].encode(), expected)
            self.assertEqual(document["sha256"], delta._sha(expected))
            self.assertEqual(document["bytes"], len(expected))
            self.assertTrue(document["current_stored_matches_baseline"])
        self.assertEqual([row["applied_operation_indices"] for row in packet["documents"]],
                         [[11, 12, 13, 14], [15, 16, 17, 18]])
        self.assertEqual(len(packet["historical_control"]["responsibility"]["receipts"]), 3)
        self.assertEqual(packet["document_principles"]["review_generations"][1]["reported_disposition"],
                         "rework-required")
        self.assertFalse(packet["formal_acceptance"])
        self.assertFalse(packet["documents_installed"])
        self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_unreviewed_current_guide_cannot_replace_accepted_background(self):
        expected = self.read()["documents"][0]["text"]
        self.fx.seal_invalid_test_version(
            lambda manifest, files: files.update({self.guide: b"Unreviewed current style.\n"}))
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)
        actual = self.read()["documents"][0]
        self.assertEqual(actual["text"], expected)
        self.assertFalse(actual["current_stored_matches_baseline"])

    def test_absent_declared_principles_does_not_infer_them_from_present_evidence(self):
        self.fx.seal_invalid_test_version(lambda manifest, files: manifest.pop("document_principles"))
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)
        packet = self.read()
        self.assertIsNone(packet["document_principles"])
        self.assertEqual(packet["exact_principle_operations_projected"], 0)
        self.assertEqual({doc["path"]: doc["text"].encode() for doc in packet["documents"]}, self.originals)

    def test_returned_text_and_caller_manifest_mutations_do_not_rewrite_pinned_inputs(self):
        expected = self.read()
        changed = self.read()
        changed["documents"][0]["text"] = "Caller text"
        changed["document_principles"]["operations"][10]["after"] = "Caller operation"
        self.loaded["publication"]["manifest"].pop("document_principles")
        self.assertEqual(self.read(), expected)

    def test_old_style_bytes_are_readable_as_evidence_not_competing_current_guidance(self):
        arguments = {"path": self.guide, "sha256": delta._sha(self.originals[self.guide]),
                     "version_id": self.loaded["version_id"],
                     "pointer_sha256": self.loaded["publication"]["pointer_sha256"]}
        with self.assertRaisesRegex(pipeline.PipelineError, "historical baseline"):
            pipeline.read_current_literary_document(self.loaded, source="current", **arguments)
        result = pipeline.read_current_literary_document(self.loaded, source="evidence", **arguments)
        self.assertEqual(result["document"]["text"].encode(), self.originals[self.guide])
        self.assertFalse(result["formal_acceptance"])

    def test_without_principles_unreviewed_physical_style_is_not_current_guidance(self):
        def mutate(manifest, files):
            manifest.pop("document_principles")
            files[self.guide] = b"Unreviewed physical guidance.\n"
        self.fx.seal_invalid_test_version(mutate)
        loaded = delta.load_editorial_version_inputs(self.root, self.store)
        request = {"path": self.guide, "version_id": loaded["version_id"],
                   "pointer_sha256": loaded["publication"]["pointer_sha256"]}
        with self.assertRaisesRegex(pipeline.PipelineError, "historical baseline"):
            pipeline.read_current_literary_document(loaded, source="current",
                sha256=delta._sha(loaded["current_view"].read_bytes(self.guide)), **request)
        original = pipeline.read_current_literary_document(loaded, source="evidence",
            sha256=delta._sha(self.originals[self.guide]), **request)
        self.assertEqual(original["document"]["text"].encode(), self.originals[self.guide])

    def test_exact_materialized_principle_text_is_readable_without_inventing_native_acceptance(self):
        effective = next(row for row in self.read()["documents"] if row["path"] == self.guide)
        self.fx.seal_invalid_test_version(
            lambda manifest, files: files.update({self.guide: effective["text"].encode()}))
        loaded = delta.load_editorial_version_inputs(self.root, self.store)
        body = pipeline.read_current_literary_document(loaded, source="current", path=self.guide,
            sha256=effective["sha256"], version_id=loaded["version_id"],
            pointer_sha256=loaded["publication"]["pointer_sha256"])
        self.assertEqual(body["document"]["text"], effective["text"])
        self.assertFalse(body["formal_acceptance"])

    def test_anchor_ambiguity_overlap_and_wrong_baseline_reject(self):
        accepted = delta.read_accepted_editorial_controls(self.root, evidence_view=self.loaded["evidence_view"])
        principles = delta.read_current_document_principles(self.loaded)
        for defect in ("missing", "ambiguous", "overlap", "wrong-target"):
            altered = copy.deepcopy(principles)
            if defect == "missing":
                altered["operations"][10]["before"] = "Missing original sentence"
            elif defect == "ambiguous":
                altered["operations"][10]["before"] = "preserve its voice."
            elif defect == "overlap":
                altered["operations"][11]["before"] = altered["operations"][10]["before"]
            else:
                next(row for row in altered["target_documents"] if row["path"] == self.guide)["sha256"] = "F" * 64
            with self.subTest(defect=defect), self.assertRaises(pipeline.PipelineError):
                pipeline._current_style_context(self.loaded, accepted, altered)

    def test_frozen_read_never_opens_original_targets_or_rules_paths(self):
        original_read = Path.read_bytes
        def guard(path):
            self.assertIn(path.resolve(), allowed)
            return original_read(path)
        # The initial migration can retain unchanged current bindings at their
        # original paths. Freeze to eliminate those before asserting isolation.
        frozen = self.root / "build/frozen-style"
        delta.freeze_editorial_version(self.root, self.store, frozen)
        self.store = frozen
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)
        allowed = {(self.root / storage).resolve() for view in
                   (self.loaded["current_view"], self.loaded["evidence_view"])
                   for storage, _ in view._entries.values()}
        allowed.update({(self.store / "current.json").resolve(),
                        (self.root / self.loaded["publication"]["manifest_ref"]["manifest_path"]).resolve()})
        with mock.patch.object(Path, "read_bytes", guard):
            self.assertEqual(self.read()["exact_principle_operations_projected"], 8)

    def test_pointer_change_during_projection_is_rejected(self):
        project = pipeline._current_style_context
        def drift(*args, **kwargs):
            result = project(*args, **kwargs)
            pointer = self.store / "current.json"
            pointer.write_bytes(pointer.read_bytes() + b" ")
            return result
        with mock.patch.object(pipeline, "_current_style_context", side_effect=drift):
            with self.assertRaisesRegex(pipeline.PipelineError, "pointer changed"):
                self.read()


if __name__ == "__main__":
    unittest.main()
