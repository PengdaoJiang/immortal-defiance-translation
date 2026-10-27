"""Pilot reading over genuine temporary lock chains, never production acceptance."""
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
from tests import test_editorial_current_cli as fixture


class CurrentPilotInputsTests(unittest.TestCase):
    def setUp(self):
        self.fx = fixture.EditorialCurrentCommandTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.version = self.fx.fx
        self.base = self.version.base
        self.root = self.base.root
        self.store = self.root / "build/pilot-reader"
        self.version.store = self.store
        self.source_lines = ["第一卷 起始", "第一章 开端", "　　他说：“我听说只有他知道。”", "", "　　她没有回答。"]
        self.base.critical = self.base.write("build/zh-critical.txt", ("\r\n".join(self.source_lines) + "\r\n").encode())
        self.sample = {
            "sample_id": "PILOT-001", "category": "dialogue", "source_unit_id": "SU-000001",
            "source_paragraph_ids": ["SU-000001-P0001", "SU-000001-P0002"],
            "source_unit_critical_sha256": pipeline.sha256_text("\n".join(self.source_lines[1:])),
            "target_segments": [
                {"target_segment_id": "SU-000001-T0001", "source_paragraph_ids": ["SU-000001-P0001"],
                 "en": 'He said, "I heard that only he knew."'},
                {"target_segment_id": "SU-000001-T0002", "source_paragraph_ids": ["SU-000001-P0002"],
                 "en": "She did not answer."}],
            "notes": "Retain hearsay and its speaker; do not turn it into narrator certainty.", "status": "approved",
        }
        self.base.fx.documents["pilot"]["samples"] = [copy.deepcopy(self.sample)]
        self.base.sync_controls()
        self.base.manifest["source_critical_sha256"] = self.base.critical["sha256"]
        self.base.sync_project()
        self.version.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                                  for path in self.root.rglob("*") if path.is_file()}
        self.version.initialize()
        self.proposal = {
            "document": "data/editorial/pilot-approval.json",
            "before_raw_sha256": delta._sha(self.base.fx.paths["pilot"].read_bytes()),
            "scope": "Only the two exact fields below, not a new full-pilot acceptance.",
            "operations": [
                {"pointer": "/samples/0/target_segments/0/en", "before": self.sample["target_segments"][0]["en"],
                 "after": 'He said, "I was told that only he knew."'},
                {"pointer": "/samples/0/notes", "before": self.sample["notes"],
                 "after": self.sample["notes"] + " The source remains hearsay."}],
        }
        fields, carriers = self.version.second_rows()
        chain = self.version.separate_chain(fields, carriers, label="pilot",
            extra_outputs={"m4-impact-proposal.json": delta._encoded(self.proposal)})
        pointer = delta.read_editorial_pointer(self.root, self.store)
        self.version.advance(chain, pointer)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def read(self, ids=("PILOT-001",), **kwargs):
        return pipeline.read_current_pilot_inputs(self.loaded, list(ids), **kwargs)

    def change_current(self, mutate):
        def change(manifest, files):
            name = "data/editorial/pilot-approval.json"
            pilot = json.loads(files[name])
            mutate(pilot)
            files[name] = delta._encoded(pilot)
        self.version.seal_invalid_test_version(change)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def invoke(self, *, default=False, extra=()):
        args = ["editorial-current-read", "--sample", "PILOT-001", *extra]
        if default:
            self.base.write_json("project.json", {"editorial_store": self.store.relative_to(self.root).as_posix()})
        else:
            args += ["--editorial-store", self.store.relative_to(self.root).as_posix()]
        output, error = io.StringIO(), io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "read_current_literary_inputs", side_effect=AssertionError("must not expand full-book uses")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main(args)
        return code, json.loads(output.getvalue()) if output.getvalue() else None, error.getvalue()

    def test_complete_source_current_original_and_real_local_responsibility_without_full_book_uses(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = self.read()
        sample = result["samples"][0]
        self.assertEqual(sample["original"], self.sample)
        self.assertEqual([row["zh_critical"] for row in sample["source_paragraphs"]],
                         [self.source_lines[2], self.source_lines[4]])
        self.assertEqual(sample["current"]["target_segments"][0]["en"], self.proposal["operations"][0]["after"])
        self.assertEqual(sample["current"]["target_segments"][1], self.sample["target_segments"][1])
        self.assertEqual(result["change_coverage"], {"all_current_pilot_changes_explained": True, "explained_fields": 2})
        successor = result["reviewed_pilot_successors"][0]
        self.assertEqual(successor["proposals"][0]["proposal"], self.proposal)
        self.assertEqual(len(set(successor["recorded_task_ids"])), 3)
        self.assertEqual(len(result["evidence_documents"]), 3)
        self.assertTrue(all(row["text"] for row in result["evidence_documents"]))
        self.assertEqual(len(result["historical_control_responsibilities"]), 4)
        self.assertEqual(len(result["current_naming_context"]), 1)
        self.assertFalse(result["current_naming_context"][0]["full_book_use_bodies_inlined"])
        self.assertNotIn("actual_uses", result["current_naming_context"][0])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["style_applicability"]["current_style_fragment_map_proven"])
        self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_default_and_explicit_cli_match_and_full_text_only_expands_documents(self):
        code, explicit, error = self.invoke()
        other_code, default, other_error = self.invoke(default=True)
        self.assertEqual((code, other_code, error, other_error), (0, 0, "", ""))
        explicit.pop("content_source"); default.pop("content_source")
        self.assertEqual(explicit, default)
        full = self.read(include_document_text=True)
        for field in ("samples", "reviewed_pilot_successors", "current_naming_context", "evidence_documents"):
            self.assertEqual(full[field], explicit[field])
        self.assertTrue(all("text" not in ref for ref in explicit["current_documents"]))
        self.assertTrue(all("text" in ref for ref in full["current_documents"]))

    def test_unexplained_field_or_wrong_after_rejects(self):
        self.change_current(lambda pilot: pilot["samples"][0]["target_segments"][1].update(en="Unreviewed certainty."))
        with self.assertRaisesRegex(pipeline.PipelineError, "unexplained field drift"):
            self.read()

    def test_changed_reviewed_after_rejects(self):
        self.change_current(lambda pilot: pilot["samples"][0]["target_segments"][0].update(en="Different after."))
        with self.assertRaisesRegex(pipeline.PipelineError, "after differs"):
            self.read()

    def test_current_guide_does_not_replace_historical_background_or_gain_style_acceptance(self):
        name = "docs/editorial/translation-style-guide.md"
        original = self.loaded["evidence_view"].read_text(name)
        self.version.seal_invalid_test_version(
            lambda manifest, files: files.update({name: b"Unreviewed new style instruction.\n"}))
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)
        result = self.read(include_document_text=True)
        background = {row["path"]: row["text"] for row in result["baseline_style_documents"]}
        self.assertEqual(background[name], original)
        self.assertFalse(result["style_applicability"]["current_background_matches_accepted_original"][name])
        self.assertFalse(result["style_applicability"]["current_style_fragment_map_proven"])
        self.assertFalse(result["formal_acceptance"])

    def test_missing_reviewed_proposal_cannot_fall_back_to_original_path(self):
        name = next(ref["path"] for ref in
                    self.loaded["inputs"]["effective_items"]["local_successors"][-1]["current_payloads"]
                    if ref["kind"] == "pilot_field_deltas")
        self.assertTrue((self.root / name).is_file())
        view = self.loaded["current_view"]
        self.loaded["current_view"] = delta.PinnedEditorialView(self.root, [
            {"path": path, "storage_path": storage, "sha256": digest}
            for path, (storage, digest) in view._entries.items() if path != name])
        self.loaded["version_id"] = self.loaded["current_view"].version_id
        with self.assertRaisesRegex(pipeline.PipelineError, "missing frozen literary input"):
            self.read()

    def test_current_only_rehashed_proposal_does_not_inherit_old_review(self):
        def change(manifest, files):
            name = next(path for path in files if path.endswith("m4-impact-proposal.json"))
            proposal = json.loads(files[name]); proposal["scope"] = "Unreviewed change"
            files[name] = delta._encoded(proposal)
            effective = json.loads(files["data/editorial/effective-items.json"])
            for successor in effective["local_successors"]:
                for ref in successor.get("current_payloads", []):
                    if ref["path"] == name:
                        ref.update(sha256=delta._sha(files[name]), bytes=len(files[name]))
            files["data/editorial/effective-items.json"] = delta._encoded(effective)
        self.version.seal_invalid_test_version(change)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)
        with self.assertRaisesRegex(pipeline.PipelineError, "locked producer output"):
            self.read()

    def test_source_selection_rejects_bad_hash_id_or_coverage_without_config_or_index(self):
        pilot = self.loaded["current_view"].read_json("data/editorial/pilot-approval.json")
        for mutate, message in (
            (lambda sample: sample.update(source_unit_critical_sha256="F" * 64), "unit hash"),
            (lambda sample: sample.update(source_paragraph_ids=["SU-000001-P9999"]), "absent or out of order"),
            (lambda sample: sample["target_segments"].pop(), "coverage"),
        ):
            sample = copy.deepcopy(pilot["samples"][0]); mutate(sample)
            with self.subTest(message=message), self.assertRaisesRegex(pipeline.PipelineError, message):
                pipeline._current_pilot_sources(self.loaded["current_view"], pilot, [sample])

    def test_frozen_reader_never_reads_source_sqlite_or_live_evidence_paths(self):
        target = self.root / "build/frozen-pilot-reader"
        delta.freeze_editorial_version(self.root, self.store, target)
        self.loaded = delta.load_editorial_version_inputs(self.root, target)
        allowed = {(self.root / storage).resolve() for view in
                   (self.loaded["current_view"], self.loaded["evidence_view"])
                   for storage, _ in view._entries.values()}
        allowed.add((target / "current.json").resolve())
        allowed.add((self.root / self.loaded["publication"]["manifest_ref"]["manifest_path"]).resolve())
        read_bytes = Path.read_bytes
        def guarded(path):
            self.assertIn(path.resolve(), allowed, f"external read: {path}")
            return read_bytes(path)
        with mock.patch.object(Path, "read_bytes", guarded):
            self.assertEqual(len(self.read()["samples"][0]["source_paragraphs"]), 2)

    def test_old_pointer_unknown_and_duplicate_samples_reject(self):
        for ids in ([], ["PILOT-UNKNOWN"], ["PILOT-001", "PILOT-001"]):
            with self.subTest(ids=ids), self.assertRaises(pipeline.PipelineError):
                self.read(ids)
        self.version.seal_invalid_test_version(lambda manifest, files: manifest.update(test_pointer_drift=True))
        with self.assertRaisesRegex(pipeline.PipelineError, "current pointer changed"):
            self.read()

    def test_source_read_pointer_drift_rejects_before_stdout(self):
        original = pipeline._current_pilot_sources
        def drift(*args, **kwargs):
            result = original(*args, **kwargs)
            pointer = self.store / "current.json"; pointer.write_bytes(pointer.read_bytes() + b" ")
            return result
        with mock.patch.object(pipeline, "_current_pilot_sources", side_effect=drift):
            code, result, error = self.invoke()
        self.assertEqual(code, 2); self.assertIsNone(result)
        self.assertIn("current pointer changed", error)


if __name__ == "__main__":
    unittest.main()
