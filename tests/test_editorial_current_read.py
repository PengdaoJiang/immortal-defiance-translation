"""Real temporary-version reading, never a literary acceptance or installation."""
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
from tests import test_editorial_literary_inputs as literary_fixture


class EditorialCurrentReadParserTests(unittest.TestCase):
    def test_items_are_required_and_repeatable_without_a_whole_pool_default(self):
        parser = pipeline.build_parser()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            parser.parse_args(["editorial-current-read", "--editorial-store", "build/current"])
        self.assertEqual(caught.exception.code, 2)
        args = parser.parse_args(["editorial-current-read", "--item", "NOM-000002",
                                  "--item", "NOM-000001"])
        self.assertEqual(args.item, ["NOM-000002", "NOM-000001"])
        self.assertIsNone(args.editorial_store)

    def test_document_and_item_are_mutually_exclusive(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            pipeline.build_parser().parse_args([
                "editorial-current-read", "--item", "NOM-000001", "--document", "docs/report.md"])
        self.assertEqual(caught.exception.code, 2)

    def test_sample_and_tp_are_explicit_repeatable_and_exclusive_modes(self):
        parser = pipeline.build_parser()
        for flag, values in (("--sample", ["PILOT-003", "PILOT-007"]), ("--tp", ["TP-042", "TP-155"])):
            args = parser.parse_args(["editorial-current-read", flag, values[0], flag, values[1]])
            self.assertEqual(getattr(args, flag[2:]), values)
            self.assertIsNone(args.item)
            for conflicting in ("--item", "--document", "--tp" if flag == "--sample" else "--sample"):
                with self.subTest(flag=flag, conflicting=conflicting), \
                        contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    parser.parse_args(["editorial-current-read", flag, values[0], conflicting, "other"])


class EditorialCurrentReadTests(unittest.TestCase):
    def setUp(self):
        self.fx = literary_fixture.CurrentLiteraryInputsTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.version_fixture = self.fx.fx.fx
        self.store_name = self.store.relative_to(self.root).as_posix()
        self.config = self.root / "project.json"

    def configure(self, value):
        self.config.write_bytes(value if isinstance(value, bytes) else delta._encoded(value))

    def snapshot(self):
        return {path.relative_to(self.root).as_posix(): path.read_bytes()
                for path in self.root.rglob("*") if path.is_file()}

    def document_request(self, path=None, source="current"):
        path = self.fx.support if path is None else path
        view = self.fx.loaded[source + "_view"]
        return {"path": path, "document_source": source, "sha256": delta._sha(view.read_bytes(path)),
                "version_id": self.fx.loaded["version_id"],
                "pointer_sha256": self.fx.loaded["publication"]["pointer_sha256"]}

    def read_document(self, request, loaded=None):
        return pipeline.read_current_literary_document(
            self.fx.loaded if loaded is None else loaded, source=request["document_source"],
            path=request["path"], sha256=request["sha256"], version_id=request["version_id"],
            pointer_sha256=request["pointer_sha256"])

    def invoke(self, *, explicit=True, items=("NOM-000001",), full_text=False, document=None, extra=()):
        arguments = ["editorial-current-read"]
        if explicit:
            arguments += ["--editorial-store", self.store_name]
        for item in items:
            arguments += ["--item", item]
        if full_text:
            arguments.append("--full-text")
        if document is not None:
            arguments += ["--document", document["path"], "--document-source", document["document_source"],
                          "--sha256", document["sha256"], "--version-id", document["version_id"],
                          "--pointer-sha256", document["pointer_sha256"]]
        arguments += list(extra)
        output, error = io.StringIO(), io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "validate_nomenclature", side_effect=AssertionError("must not run old QA")), \
                mock.patch.object(pipeline, "_atomic_replace_file_set", side_effect=AssertionError("must not install")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main(arguments)
        return code, json.loads(output.getvalue()) if output.getvalue() else None, error.getvalue()

    def seal_primary_report_references(self, refs):
        # Reading-boundary fixture only; no new acceptance is established.
        loaded = self.fx.loaded
        effective = copy.deepcopy(loaded["inputs"]["effective_items"])
        responsibility = effective["inherited_package_responsibilities"][0]
        receipt = next(row for row in responsibility["receipts"] if row["role"] == "producer")
        owner = receipt["output_path"]
        primary = loaded["evidence_view"].read_json(owner)
        primary.update(refs)
        raw = delta._encoded(primary)
        storage = "build/current-read-fixture/locked-primary.blob"
        self.version_fixture.base.write(storage, raw)
        receipt["output_sha256"] = delta._sha(raw)

        def add_primary(manifest, files):
            files["data/editorial/effective-items.json"] = delta._encoded(effective)
            for group in ("baseline_evidence", "review_evidence"):
                for row in manifest[group]:
                    if row["path"] == owner:
                        row.update(storage_path=storage, sha256=delta._sha(raw))
        self.version_fixture.seal_invalid_test_version(add_primary)
        return owner, primary

    def test_explicit_and_default_return_the_same_complete_selected_inputs_without_writes(self):
        self.configure({"editorial_store": self.store_name})
        before = self.snapshot()
        default_code, default, default_error = self.invoke(explicit=False, items=("NOM-000002", "NOM-000001"))
        explicit_code, explicit, explicit_error = self.invoke(items=("NOM-000002", "NOM-000001"))
        self.assertEqual((default_code, explicit_code, default_error, explicit_error), (0, 0, "", ""))
        self.assertEqual(default.pop("content_source"), "project-config-store")
        self.assertEqual(explicit.pop("content_source"), "explicit-store")
        self.assertEqual(default, explicit)
        self.assertEqual(default["item_ids"], ["NOM-000002", "NOM-000001"])
        self.assertEqual(default["pointer_sha256"], self.fx.loaded["publication"]["pointer_sha256"])
        self.assertEqual(default["version_id"], self.fx.loaded["version_id"])
        self.assertEqual(len(default["items"]), 2)
        self.assertEqual(default["items"][1]["item"]["item_record"]["conditions"],
                         self.version_fixture.after_conditions)
        documents = {row["path"]: row for row in default["current_documents"]}
        self.assertEqual(documents[self.fx.support], {"path": self.fx.support,
            "sha256": delta._sha(self.fx.support_text.encode()), "bytes": len(self.fx.support_text.encode())})
        self.assertEqual(default["document_text_mode"], "references")
        self.assertTrue(default["evidence_documents"])
        for field in ("formal_acceptance", "full_literary_qa", "use_coverage_proven"):
            self.assertFalse(default[field])
        self.assertEqual(before, self.snapshot())

    def test_one_item_does_not_default_to_the_full_pool(self):
        code, report, error = self.invoke(items=("NOM-000002",))
        self.assertEqual((code, error), (0, ""))
        self.assertEqual(report["item_ids"], ["NOM-000002"])
        self.assertEqual(len(report["items"]), 1)
        self.assertEqual(report["local_successors"], [])

    def test_references_keep_all_current_payloads_without_decoding_document_text(self):
        full = self.fx.read()
        document_paths = {row["path"] for field in ("current_documents", "evidence_documents")
                          for row in full[field]}
        original = delta.PinnedEditorialView.read_text

        def guarded(view, path):
            self.assertNotIn(path, document_paths, "reference mode decoded an attachment body")
            return original(view, path)
        with mock.patch.object(delta.PinnedEditorialView, "read_text", guarded):
            compact = pipeline.read_current_literary_inputs(self.fx.loaded, ["NOM-000001"])
        for field in ("items", "inherited_package_responsibilities", "local_successors",
                      "baseline_background", "unlocked_report_references", "coverage_kind"):
            self.assertEqual(compact[field], full[field], field)
        expected_omissions = []
        for source, field in (("current", "current_documents"), ("evidence", "evidence_documents")):
            references = [{key: value for key, value in row.items() if key != "text"} for row in full[field]]
            self.assertEqual(compact[field], references)
            expected_omissions += [{"document_source": source, **ref} for ref in references]
            for row in full[field]:
                self.assertEqual(row["text"], self.fx.loaded[source + "_view"].read_text(row["path"]))
        self.assertEqual(compact["non_inlined_documents"], expected_omissions)
        self.assertEqual(full["non_inlined_documents"], [])
        self.assertEqual(full["document_text_mode"], "full-text")
        self.assertTrue(any("source_tuple/raw_source" in limit for limit in compact["limits"]))

    def test_full_text_cli_exports_the_original_complete_selected_payload(self):
        code, result, error = self.invoke(full_text=True)
        self.assertEqual((code, error), (0, ""))
        result.pop("content_source")
        self.assertEqual(result, self.fx.read())

    def test_exact_current_and_evidence_documents_are_retrievable_without_writes(self):
        self.configure({"editorial_store": self.store_name})
        before = self.snapshot()
        full = self.fx.read()
        for source, field in (("current", "current_documents"), ("evidence", "evidence_documents")):
            expected = next(row for row in full[field]
                            if source == "evidence" or row["path"] == self.fx.support)
            request = self.document_request(expected["path"], source)
            for explicit in (True, False):
                with self.subTest(source=source, explicit=explicit):
                    code, result, error = self.invoke(items=(), explicit=explicit, document=request)
                    self.assertEqual((code, error), (0, ""))
                    self.assertEqual(result["document"], expected)
                    self.assertEqual(result["document_source"], source)
                    self.assertEqual(result["version_id"], request["version_id"])
                    self.assertEqual(result["pointer_sha256"], request["pointer_sha256"])
                    self.assertFalse(result["formal_acceptance"])
        self.assertEqual(before, self.snapshot())

    def test_document_requires_all_epoch_locks_and_disallows_item_only_options(self):
        request = self.document_request()
        cases = [dict(items=(), document=request, full_text=True),
                 dict(items=(), extra=("--document", self.fx.support)),
                 dict(items=(), extra=("--tp", "TP-042"), full_text=True),
                 dict(extra=("--sha256", request["sha256"]))]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs):
                code, result, error = self.invoke(**kwargs)
                self.assertEqual(code, 2)
                self.assertIsNone(result)
                self.assertIn("ERROR:", error)

    def test_document_rejects_unknown_wrong_view_hash_and_version_without_fallback(self):
        request = self.document_request()
        self.version_fixture.base.write("docs/unbound.md", b"Unbound present-day text")
        for replacement in ({"path": "docs/unbound.md"}, {"document_source": "evidence"},
                            {"sha256": "F" * 64}, {"version_id": "F" * 64},
                            {"pointer_sha256": "F" * 64}):
            with self.subTest(replacement=replacement):
                code, result, error = self.invoke(items=(), document={**request, **replacement})
                self.assertEqual(code, 2)
                self.assertIsNone(result)
                self.assertIn("ERROR:", error)

    def test_document_request_rejects_new_publication_even_if_content_and_document_are_unchanged(self):
        request = self.document_request()
        self.version_fixture.seal_invalid_test_version(
            lambda manifest, files: manifest.update(test_only_publication_change=True))
        latest = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertEqual(latest["version_id"], request["version_id"])
        with self.assertRaisesRegex(pipeline.PipelineError, "current version/pointer"):
            self.read_document(request, latest)
        with self.assertRaisesRegex(pipeline.PipelineError, "current pointer changed"):
            self.read_document(request)

    def test_reference_and_document_modes_detect_tampering_even_after_bytes_are_cached(self):
        request = self.document_request()
        storage, _ = self.fx.loaded["current_view"]._entries[self.fx.support]
        path = self.root / storage
        path.write_bytes(path.read_bytes() + b"tampered")
        for action in (lambda: self.read_document(request),
                       lambda: pipeline.read_current_literary_inputs(self.fx.loaded, ["NOM-000001"])):
            with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
                action()

    def test_document_pointer_change_during_read_rejects_without_output(self):
        request = self.document_request()
        original = delta.PinnedEditorialView.read_text

        def drift(view, path):
            result = original(view, path)
            if path == request["path"]:
                pointer = self.store / "current.json"
                pointer.write_bytes(pointer.read_bytes() + b" ")
            return result
        with mock.patch.object(delta.PinnedEditorialView, "read_text", drift):
            code, result, error = self.invoke(items=(), document=request)
        self.assertEqual(code, 2)
        self.assertIsNone(result)
        self.assertIn("current pointer changed", error)

    def test_document_default_config_change_after_read_rejects_before_stdout(self):
        self.configure({"editorial_store": self.store_name})
        original = pipeline.read_current_literary_document

        def drift(*args, **kwargs):
            result = original(*args, **kwargs)
            self.configure({"editorial_store": "build/different-current"})
            return result
        with mock.patch.object(pipeline, "read_current_literary_document", side_effect=drift):
            code, result, error = self.invoke(items=(), explicit=False, document=self.document_request())
        self.assertEqual(code, 2)
        self.assertIsNone(result)
        self.assertIn("source configuration changed", error)

    def test_missing_or_invalid_default_never_reads_legacy_files(self):
        for config in ({}, {"editorial_store": "../outside"},
                       {"editorial_store": "build/missing-current"}):
            self.configure(config)
            with self.subTest(config=config):
                code, report, error = self.invoke(explicit=False)
                self.assertEqual(code, 2)
                self.assertIsNone(report)
                self.assertIn("ERROR:", error)

    def test_explicit_store_precedes_a_broken_default(self):
        self.configure(b"not JSON")
        code, report, error = self.invoke()
        self.assertEqual((code, error), (0, ""))
        self.assertEqual(report["content_source"], "explicit-store")

    def test_missing_frozen_evidence_rejects_even_when_original_exists(self):
        report = self.fx.loaded["inputs"]["effective_items"]["local_successors"][0]["reports"][1]
        self.assertTrue((self.root / report["path"]).is_file())

        def remove_binding(manifest, files):
            for field in ("baseline_evidence", "review_evidence"):
                manifest[field] = [row for row in manifest[field] if row["path"] != report["path"]]
        self.version_fixture.seal_invalid_test_version(remove_binding)
        code, result, error = self.invoke()
        self.assertEqual(code, 2)
        self.assertIsNone(result)
        self.assertIn("missing frozen literary input", error)

    def test_path_only_reports_are_preserved_but_never_read_or_treated_as_evidence(self):
        refs = {field: {"path": f"docs/unlocked-{field}.md", "note": "Unique claims are not validated here."}
                for field in ("report", "current_C_report")}
        owner, primary = self.seal_primary_report_references(refs)
        unbound_paths = {self.root / ref["path"] for ref in refs.values()}
        for path in unbound_paths:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Today's unbound report must not be read or hashed.", encoding="utf-8")

        original = Path.read_bytes

        def guarded(path):
            self.assertNotIn(path, unbound_paths, "path-only report was used as evidence")
            return original(path)
        with mock.patch.object(Path, "read_bytes", guarded):
            code, packet, error = self.invoke(full_text=True)
        self.assertEqual((code, error), (0, ""))
        self.assertEqual(packet["unlocked_report_references"], [
            {"owner_path": owner, "field": field, "reference": ref, "loaded_as_evidence": False}
            for field, ref in refs.items()])
        evidence = {row["path"]: row["text"] for row in packet["evidence_documents"]}
        self.assertEqual(json.loads(evidence[owner]), primary)
        self.assertTrue(all(ref["path"] not in evidence for ref in refs.values()))
        self.assertFalse(packet["formal_acceptance"])
        self.assertTrue(any("unique content remain unclosed" in limit for limit in packet["limits"]))

    def test_exact_hash_report_without_frozen_binding_still_rejects(self):
        name, raw = "docs/exact-but-unbound-report.md", b"Exact historical report bytes.\n"
        self.version_fixture.base.write(name, raw)
        self.seal_primary_report_references({"current_C_report": {"path": name, "sha256": delta._sha(raw)}})
        code, report, error = self.invoke()
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("missing frozen literary input", error)

    def test_old_session_rejects_a_new_pointer_even_when_content_version_is_unchanged(self):
        self.version_fixture.seal_invalid_test_version(
            lambda manifest, files: manifest.update(test_only_publication_change=True))
        current = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertEqual(current["version_id"], self.fx.loaded["version_id"])
        self.assertNotEqual(current["publication"]["pointer_sha256"],
                            self.fx.loaded["publication"]["pointer_sha256"])
        # Immutable old evidence remains readable, but this API must not call it current.
        self.fx.loaded["current_view"].verify()
        with self.assertRaisesRegex(pipeline.PipelineError, "current pointer changed"):
            self.fx.read()

    def test_pointer_change_during_item_read_rejects_without_output(self):
        original = pipeline.select_effective_item_uses

        def drift(*args, **kwargs):
            result = original(*args, **kwargs)
            pointer = self.store / "current.json"
            pointer.write_bytes(pointer.read_bytes() + b" ")
            return result
        with mock.patch.object(pipeline, "select_effective_item_uses", side_effect=drift):
            code, report, error = self.invoke()
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("current pointer changed", error)

    def test_pointer_change_after_packet_return_still_rejects_before_stdout(self):
        original = pipeline.read_current_literary_inputs

        def drift(*args, **kwargs):
            result = original(*args, **kwargs)
            pointer = self.store / "current.json"
            pointer.write_bytes(pointer.read_bytes() + b" ")
            return result
        with mock.patch.object(pipeline, "read_current_literary_inputs", side_effect=drift):
            code, report, error = self.invoke()
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("current pointer changed", error)

    def test_default_config_change_during_read_rejects_before_stdout(self):
        self.configure({"editorial_store": self.store_name})
        original = pipeline.select_effective_item_uses

        def drift(*args, **kwargs):
            result = original(*args, **kwargs)
            self.configure({"editorial_store": "build/different-current"})
            return result
        with mock.patch.object(pipeline, "select_effective_item_uses", side_effect=drift):
            code, report, error = self.invoke(explicit=False)
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("source configuration changed", error)

    def test_injected_publication_store_cannot_redirect_the_loaded_view(self):
        loaded = dict(self.fx.loaded)
        loaded["publication"] = copy.deepcopy(loaded["publication"])
        publication = loaded["publication"]
        digest = publication["manifest_ref"]["manifest_sha256"]
        publication["version_dir"] = f"build/unrelated/versions/{digest}"
        publication["manifest_ref"]["manifest_path"] = publication["version_dir"] + "/manifest.json"
        with self.assertRaisesRegex(pipeline.PipelineError, "not the loaded view's store"):
            pipeline.read_current_literary_inputs(loaded, ["NOM-000001"])

    def test_duplicate_and_unknown_items_reject_without_stdout(self):
        for items in (("NOM-000001", "NOM-000001"), ("NOM-UNKNOWN",)):
            with self.subTest(items=items):
                code, report, error = self.invoke(items=items)
                self.assertEqual(code, 2)
                self.assertIsNone(report)
                self.assertIn("ERROR:", error)


if __name__ == "__main__":
    unittest.main()
