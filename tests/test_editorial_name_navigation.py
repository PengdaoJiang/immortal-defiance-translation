"""Exact current-name navigation over real isolated version fixtures."""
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
from tests import test_editorial_current_cli as cli_fixture


class CurrentNameNavigationTests(unittest.TestCase):
    def setUp(self):
        self.fx = cli_fixture.EditorialCurrentCommandTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        _, view, _ = self.fx.fx.pointer_view()
        errors = []
        self.tables = {name: pipeline._load_nomenclature_table(name, errors, current_view=view)
                       for name in ("items", "forms", "rendering-candidates")}
        self.assertEqual(errors, [])
        self.tables["items"][0]["zh_form"] = self.tables["items"][1]["zh_form"] = "同形"
        self.tables["items"][2]["zh_form"] = "退役原形"
        self.tables["forms"] = [
            {"form_id": "FORM-000001", "item_id": "NOM-000001", "zh_form": "别形", "source_status": "clean"},
            {"form_id": "FORM-000002", "item_id": "NOM-000001", "zh_form": "同形", "source_status": "clean"},
            {"form_id": "FORM-000003", "item_id": "NOM-000003", "zh_form": "退役异形", "source_status": "clean"},
        ]
        self.tables["rendering-candidates"].extend([
            {"rendering_id": "REND-009999", "item_id": "NOM-000001", "english_form": "Unused Candidate", "status": "provisional"},
            {"rendering_id": "REND-009998", "item_id": "NOM-000003", "english_form": "Retired English", "status": "approved"},
        ])
        self.selected_names = {row["item_id"]: row["item_record"]["exact_current_projection"]["selection"]["english_main"]
                               for row in view.read_json("data/editorial/effective-items.json")["items"]}
        self.seal()

    def seal(self, change=None):
        tables = copy.deepcopy(self.tables)
        if change:
            change(tables)

        def mutate(manifest, files):
            for name, rows in tables.items():
                files[f"data/nomenclature/{name}.tsv"] = self.fx.table_bytes(
                    pipeline.NOMENCLATURE_TABLE_SCHEMAS[name], rows)
        self.fx.fx.seal_invalid_test_version(mutate)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)

    def lookup(self, name):
        return pipeline.lookup_current_editorial_name(self.loaded, name)

    def invoke(self, name, *, explicit=True, extra=()):
        args = ["editorial-current-read", "--name", name]
        if explicit:
            args += ["--editorial-store", self.store.relative_to(self.root).as_posix()]
        output, error = io.StringIO(), io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "read_current_literary_inputs", side_effect=AssertionError("no context expansion")), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("no build")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main([*args, *extra])
        return code, json.loads(output.getvalue()) if output.getvalue() else None, error.getvalue()

    def test_homographs_return_all_ids_and_exact_fields_without_merging_or_context(self):
        packet = self.lookup("同形")
        self.assertEqual(packet["item_ids"], ["NOM-000001", "NOM-000002"])
        self.assertEqual(packet["match_count"], 2)
        first = packet["matches"][0]
        self.assertEqual([match["field"] for match in first["matches"]], ["items.zh_form", "forms.zh_form"])
        self.assertEqual(first["matches"][1]["origin"]["row_key"], {"form_id": "FORM-000002"})
        self.assertEqual(first["selected_english_main"], self.selected_names["NOM-000001"])
        self.assertEqual(packet["version_id"], self.loaded["version_id"])
        self.assertEqual(packet["pointer_sha256"], self.loaded["publication"]["pointer_sha256"])
        for flag in ("formal_acceptance", "literary_disambiguation", "context_expanded"):
            self.assertFalse(packet[flag])
        self.assertNotIn("items", packet)
        self.assertNotIn("evidence_documents", packet)

    def test_declared_form_and_selected_english_match_but_candidates_and_retired_do_not(self):
        self.assertEqual(self.lookup("别形")["item_ids"], ["NOM-000001"])
        english = self.selected_names["NOM-000001"]
        result = self.lookup(english)
        self.assertEqual(result["item_ids"], ["NOM-000001"])
        self.assertEqual(result["matches"][0]["matches"][0]["field"], "rendering-candidates.english_form")
        for name in ("Unused Candidate", "Retired English", "退役原形", "退役异形", "unknown",
                     english.lower(), " " + english, "同"):
            with self.subTest(name=name):
                packet = self.lookup(name)
                self.assertEqual((packet["match_count"], packet["item_ids"], packet["matches"]), (0, [], []))

    def test_parser_modes_are_exclusive_and_empty_or_full_text_reject_before_loading(self):
        for flag in ("--item", "--sample", "--tp", "--document"):
            with self.subTest(flag=flag), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                pipeline.build_parser().parse_args(["editorial-current-read", "--name", "同形", flag, "other"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            pipeline.build_parser().parse_args(["editorial-current-read", "--name", "同形", "--style"])
        for name in ("", "  ", "\n"):
            with self.subTest(name=name), mock.patch.object(delta, "load_editorial_version_inputs",
                                                          side_effect=AssertionError("must reject before load")):
                code, packet, error = self.invoke(name)
                self.assertEqual(code, 2)
                self.assertIsNone(packet)
                self.assertIn("nonempty", error)
        code, packet, error = self.invoke("同形", extra=["--full-text"])
        self.assertEqual(code, 2)
        self.assertIsNone(packet)
        self.assertIn("navigation only", error)
        for name in (None, [], " "):
            with self.assertRaises(pipeline.PipelineError):
                self.lookup(name)

    def test_style_flag_dispatches_existing_same_version_reader_and_rejects_full_text(self):
        args = ["editorial-current-read", "--style", "--editorial-store",
                self.store.relative_to(self.root).as_posix()]
        self.assertTrue(pipeline.build_parser().parse_args(args).style)
        expected = pipeline.read_current_style_inputs(self.loaded)
        output = io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "read_current_style_inputs", wraps=pipeline.read_current_style_inputs) as read, \
                mock.patch.object(pipeline, "read_current_literary_inputs", side_effect=AssertionError("not item mode")), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("no build")), \
                contextlib.redirect_stdout(output):
            self.assertEqual(pipeline.main(args), 0)
        read.assert_called_once()
        self.assertEqual(json.loads(output.getvalue()), {**expected, "content_source": "explicit-store"})
        error = io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(delta, "load_editorial_version_inputs", side_effect=AssertionError("reject before load")), \
                contextlib.redirect_stderr(error):
            self.assertEqual(pipeline.main([*args, "--full-text"]), 2)
        self.assertIn("already returns complete current style", error.getvalue())

    def test_default_explicit_and_zero_match_cli_are_consistent_without_writes(self):
        (self.root / "project.json").write_bytes(delta._encoded({
            "editorial_store": self.store.relative_to(self.root).as_posix()}))
        before = {path.relative_to(self.root).as_posix(): path.read_bytes()
                  for path in self.root.rglob("*") if path.is_file()}
        code, explicit, error = self.invoke("同形")
        default_code, default, default_error = self.invoke("同形", explicit=False)
        self.assertEqual((code, default_code, error, default_error), (0, 0, "", ""))
        self.assertEqual(explicit.pop("content_source"), "explicit-store")
        self.assertEqual(default.pop("content_source"), "project-config-store")
        self.assertEqual(explicit, default)
        code, result, error = self.invoke("No exact name exists")
        self.assertEqual((code, result["match_count"], error), (0, 0, ""))
        self.assertEqual(before, {path.relative_to(self.root).as_posix(): path.read_bytes()
                                 for path in self.root.rglob("*") if path.is_file()})

    def test_ambiguous_form_selected_english_drift_and_missing_effective_item_reject(self):
        changes = [lambda tables: tables["forms"].append(copy.deepcopy(tables["forms"][0])),
                   lambda tables: tables["rendering-candidates"][0].update(english_form="Wrong current value"),
                   lambda tables: tables["items"].pop(0)]
        for change in changes:
            with self.subTest(change=change):
                self.seal(change)
                with self.assertRaises(pipeline.PipelineError):
                    self.lookup("别形")

    def test_return_or_loaded_input_mutation_cannot_poison_later_navigation(self):
        expected = self.lookup("同形")
        packet = self.lookup("同形")
        packet["matches"][0]["matches"][0]["origin"].clear()
        self.loaded["inputs"]["nomenclature"]["items"][0]["zh_form"] = "Injected name"
        self.assertEqual(self.lookup("同形"), expected)
        self.assertEqual(self.lookup("Injected name")["match_count"], 0)

    def test_missing_binding_never_falls_back_to_the_original_table(self):
        _, _, bindings = self.fx.fx.pointer_view()
        logical = "data/nomenclature/forms.tsv"
        self.assertTrue((self.root / logical).is_file())
        bindings.pop(logical)
        self.loaded["current_view"] = delta.PinnedEditorialView(self.root, list(bindings.values()))
        self.loaded["version_id"] = self.loaded["current_view"].version_id
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared current consumer"):
            self.lookup("别形")

    def test_frozen_navigation_never_reads_original_logical_paths(self):
        target = self.root / "build/frozen-name-navigation"
        delta.freeze_editorial_version(self.root, self.store, target)
        self.loaded = delta.load_editorial_version_inputs(self.root, target)
        allowed = {(self.root / storage).resolve() for view in
                   (self.loaded["current_view"], self.loaded["evidence_view"])
                   for storage, _ in view._entries.values()}
        allowed.add((target / "current.json").resolve())
        original = Path.read_bytes

        def guarded(path):
            self.assertIn(path.resolve(), allowed, f"original or undeclared read: {path}")
            return original(path)
        with mock.patch.object(Path, "read_bytes", guarded):
            self.assertEqual(self.lookup("同形")["match_count"], 2)

    def test_pointer_drift_and_cached_file_drift_reject(self):
        pointer = self.store / "current.json"
        original_pointer = pointer.read_bytes()
        verify = self.loaded["evidence_view"].verify

        def change_pointer():
            verify()
            pointer.write_bytes(original_pointer + b" ")
        with mock.patch.object(self.loaded["evidence_view"], "verify", side_effect=change_pointer):
            with self.assertRaisesRegex(pipeline.PipelineError, "pointer changed"):
                self.lookup("同形")
        with self.assertRaisesRegex(pipeline.PipelineError, "pointer changed"):
            self.lookup("同形")
        pointer.write_bytes(original_pointer)
        view = self.loaded["current_view"]
        logical = "data/nomenclature/forms.tsv"
        view.read_bytes(logical)
        path = self.root / view._entries[logical][0]
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            self.lookup("别形")

    def test_cli_rechecks_pointer_after_navigation_before_stdout(self):
        lookup = pipeline.lookup_current_editorial_name

        def drift(loaded, name):
            result = lookup(loaded, name)
            path = self.store / "current.json"
            path.write_bytes(path.read_bytes() + b" ")
            return result
        with mock.patch.object(pipeline, "lookup_current_editorial_name", side_effect=drift):
            code, packet, error = self.invoke("同形")
        self.assertEqual(code, 2)
        self.assertIsNone(packet)
        self.assertIn("pointer changed", error)


if __name__ == "__main__":
    unittest.main()
