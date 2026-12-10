"""Current command wiring over real temporary baseline and P/C/A fixtures.

No acceptance reader is mocked. Mocked old reports only test unchanged legacy
dispatch, not acceptance. Invalid versions are mechanically sealed solely to
exercise consumer rejection; sealing alone never grants literary authority.
"""
from __future__ import annotations

import contextlib
import copy
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_effective_version as effective_fixture


class EditorialCurrentCommandParserTests(unittest.TestCase):
    def test_all_current_commands_explicitly_select_current_store(self):
        for command in ("nomenclature-qa", "translation-qa", "editorial-revision-check", "gate", "milestones"):
            with self.subTest(command=command):
                args = pipeline.build_parser().parse_args([command, "--editorial-store", "build/current"])
                self.assertEqual(args.editorial_store, Path("build/current"))
        with contextlib.redirect_stderr(io.StringIO()):
            for arguments in (["editorial-revision-check", "build/revision.json", "--editorial-store", "build/current"],):
                with self.subTest(arguments=arguments), self.assertRaises(SystemExit) as caught:
                    pipeline.build_parser().parse_args(arguments)
                self.assertEqual(caught.exception.code, 2)

    def test_without_store_full_stage_build_dispatch_and_exit_status_are_unchanged(self):
        # These reports are dispatch sentinels, never proof of acceptance.
        reports = {
            "translation-qa": {"translation_qa": {"valid": True, "translation_files": 0,
                                                   "warnings": [], "errors": []}},
            "nomenclature-qa": {"nomenclature": {"valid": True, "english_naming_complete": False,
                                                   "chinese_research_complete": True, "item_count": 0,
                                                   "warnings": [], "errors": []}},
        }
        for command, audit in reports.items():
            with self.subTest(command=command), \
                    mock.patch.object(pipeline, "run_build", return_value=(audit, None)) as build, \
                    mock.patch.object(delta, "load_editorial_version_inputs", side_effect=AssertionError("new path called")), \
                    contextlib.redirect_stdout(io.StringIO()):
                args = [command, "--full-stage"] if command == "translation-qa" else [command]
                self.assertEqual(pipeline.main(args), 0 if command == "translation-qa" else 1)
                build.assert_called_once_with(quiet=True)

    def test_missing_store_keeps_legacy_gate_milestones_dispatch_without_claiming_user_authority(self):
        with tempfile.TemporaryDirectory(prefix="legacy-status-dispatch-") as temporary:
            root = Path(temporary)
            (root / "project.json").write_text("{}", encoding="utf-8")
            for ready in (False, True):
                for command in ("gate", "milestones"):
                    document = ({"ready_for_full_translation": ready, "blockers": []} if command == "gate" else
                                {"formal_translation_entry_authorized": ready, "project_complete": False, "milestones": []})
                    output = io.StringIO()
                    with self.subTest(command=command, ready=ready), \
                            mock.patch.object(pipeline, "ROOT", root), \
                            mock.patch.object(pipeline, "load_config", return_value={"build_dir": "build"}), \
                            mock.patch.object(pipeline, "build_is_fresh", return_value=True), \
                            mock.patch.object(pipeline, "load_json", return_value=document) as legacy_read, \
                            mock.patch.object(delta, "load_editorial_version_inputs", side_effect=AssertionError("must stay legacy")), \
                            contextlib.redirect_stdout(output):
                        code = pipeline.main([command])
                    self.assertEqual(code, (0 if ready else 1) if command == "gate" else 0)
                    legacy_read.assert_called_once()
                    if command == "milestones":
                        self.assertIn("旧合同技术入口满足：" + ("是" if ready else "否"), output.getvalue())
                        self.assertIn("不代表用户施工授权", output.getvalue())
                        self.assertNotIn("正式全文翻译放行", output.getvalue())
                        self.assertEqual(document["formal_translation_entry_authorized"], ready)


class EditorialCurrentCommandTests(unittest.TestCase):
    def setUp(self):
        self.fx = effective_fixture.EditorialEffectiveVersionTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        base = self.fx.base
        items, candidates = [], []
        for index, record in enumerate(base.package_document["item_records"], start=1):
            item_id, rendering_id = record["item_id"], f"REND-{index:06d}"
            english = "Synthetic Name" if index == 1 else "Second Synthetic Name"
            record.update(selected_rendering_id=rendering_id,
                          n3_rendering_design={"selected_rendering_id": rendering_id, "candidate_ids": [rendering_id]},
                          exact_current_projection={"selection": {
                              "item_id": item_id, "rendering_id": rendering_id, "english_main": english}})
            items.append({"item_id": item_id, "zh_form": "合成名称", "kind": "person-name",
                          "research_status": "approved"})
            candidates.append({"rendering_id": rendering_id, "item_id": item_id,
                               "english_form": english, "strategy": "synthetic", "status": "approved"})
        # A retired inventory row keeps its old FORM/DOS evidence, even where
        # the historical dossier still says accepted. It is not a current item.
        items.append({"item_id": "NOM-000003", "zh_form": "退役合成项", "kind": "person-name",
                      "research_status": "deprecated"})
        history_forms = [{"form_id": "FORM-000064", "item_id": "NOM-000003", "zh_form": "退役合成项"}]
        history_dossiers = [{"dossier_id": "DOS-007753", "item_id": "NOM-000003", "status": "accepted"}]
        for name, rows in (("items", items), ("rendering-candidates", candidates),
                           ("forms", history_forms), ("dossiers", history_dossiers)):
            logical = f"data/nomenclature/{name}.tsv"
            ref = base.write(logical, self.table_bytes(pipeline.NOMENCLATURE_TABLE_SCHEMAS[name], rows))
            for locks in (base.formal, base.manifest["formal_projection_locks"]):
                next(row for row in locks if row["path"] == logical).update(ref)
        base.sync_package()
        base.sync_controls()
        base.sync_project()
        self.fx.old_producer = copy.deepcopy(base.package["producer"])
        self.fx.fields[0]["document_sha256"] = self.fx.old_producer["output_sha256"]
        self.fx.sign_legacy()
        self.fx.originals = {path.relative_to(self.root).as_posix(): path.read_bytes()
                             for path in self.root.rglob("*") if path.is_file()}
        self.published = self.fx.initialize()

    @staticmethod
    def table_bytes(header, rows):
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\r\n")
        writer.writerow(header)
        writer.writerows([row.get(key, "") for key in header] for row in rows)
        return stream.getvalue().encode()

    def invoke(self, command="nomenclature-qa", store=None):
        output, error = io.StringIO(), io.StringIO()
        store = store or self.store.relative_to(self.root)
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "validate_nomenclature", side_effect=AssertionError("must not run legacy M3")), \
                mock.patch.object(pipeline, "validate_translation_units", side_effect=AssertionError("must not run old target QA")), \
                mock.patch.object(pipeline, "_atomic_replace_file_set", side_effect=AssertionError("must not install")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main([command, "--editorial-store", str(store)])
        return code, json.loads(output.getvalue()) if output.getvalue() else None, error.getvalue()

    def change_current_items(self, mutate):
        def change(manifest, files):
            logical = "data/editorial/effective-items.json"
            document = json.loads(files[logical])
            mutate(document)
            files[logical] = delta._encoded(document)
        self.fx.seal_invalid_test_version(change)

    def test_all_commands_read_same_pointer_and_actual_chains_without_writes(self):
        before = {path.relative_to(self.root).as_posix(): path.read_bytes()
                  for path in self.root.rglob("*") if path.is_file()}
        for command in ("nomenclature-qa", "translation-qa", "editorial-revision-check"):
            with self.subTest(command=command), \
                    mock.patch.object(delta, "load_editorial_version_inputs", wraps=delta.load_editorial_version_inputs) as load:
                code, report, error = self.invoke(command)
                self.assertEqual((code, error), (0, ""))
                self.assertEqual(load.call_count, 1)
                self.assertEqual(report["pointer_sha256"], self.published["pointer"]["pointer_sha256"])
                self.assertEqual(report["current_view_version_id"], self.published["version_id"])
                self.assertEqual(report["coverage_kind"], "current-input-mechanical-only")
                self.assertEqual(report["status"], "mechanical-pass")
                self.assertTrue(report["candidate_only"])
                for field in ("formal_acceptance", "full_literary_qa", "full_translation_qa", "default_consumers_switched"):
                    self.assertIs(report[field], False)
                coverage = report["coverage"]
                self.assertEqual(len(coverage["table_rows"]), 12)
                self.assertEqual(coverage["current_selected_renderings_checked"], 2)
                self.assertEqual(coverage["active_nomenclature_items"], 2)
                self.assertEqual(coverage["historical_exit_items"], 1)
                self.assertTrue(coverage["active_items_match_effective"])
                self.assertEqual(coverage["table_rows"]["nomenclature/forms"], 1)
                self.assertEqual(coverage["table_rows"]["nomenclature/dossiers"], 1)
                self.assertNotIn("nomenclature_items_without_effective_record", coverage)
                self.assertEqual(coverage["historical_local_chains_checked"], 1)
                self.assertEqual(coverage["historical_baseline_chains_checked"], 4)
                self.assertEqual(coverage["current_controls_differing_from_accepted_originals"], [])
                self.assertEqual(coverage["translation_units_read"], 0)
                self.assertEqual(coverage["translation_boundary"]["unit_members"], [])
                self.assertIn("translation sentence/source alignment QA", report["not_checked"])
                self.assertNotIn("READY", json.dumps(report))
        after = {path.relative_to(self.root).as_posix(): path.read_bytes()
                 for path in self.root.rglob("*") if path.is_file()}
        self.assertEqual(after, before)

    def test_current_selected_english_mismatch_fails_even_with_exact_version_bytes(self):
        self.change_current_items(lambda doc: doc["items"][0]["item_record"]["exact_current_projection"]["selection"].update(
            english_main="Not the selected candidate"))
        code, report, error = self.invoke()
        self.assertEqual((code, error), (2, ""))
        self.assertIn("current rendering selection/item/English disagree", report["errors"][0])

    def test_support_payload_only_successor_needs_no_new_supplemental_uses(self):
        fields, carriers = self.fx.second_rows()
        chain = self.fx.separate_chain(fields, carriers, label="support_only", extra_outputs={
            "actual-use-inheritance.json": delta._encoded({"conditions": ["Keep original voice."], "uses_unchanged": True})})
        self.fx.advance(chain, self.published["pointer"])
        code, report, error = self.invoke("editorial-revision-check")
        self.assertEqual((code, error), (0, ""))
        self.assertEqual(report["coverage"]["historical_local_chains_checked"], 2)
        self.assertEqual(report["coverage"]["supplemental_records"], {"uses": 0, "sources": 0, "renderings": 0})
        self.assertIs(report["formal_acceptance"], False)

    def test_changed_control_is_not_signed_by_its_copied_baseline_receipts(self):
        logical = "data/editorial/pilot-approval.json"
        _, view, _ = self.fx.pointer_view()
        document = view.read_json(logical)
        document["samples"][0]["target_segments"][0]["en"] = "Unaccepted isolated candidate."
        self.fx.seal_invalid_test_version(
            lambda manifest, files: files.update({logical: delta._encoded(document)}))
        code, report, error = self.invoke("translation-qa")
        # The baseline remains genuine; mechanical success cannot attest the
        # changed sentence, even though it carries the old receipt fields.
        self.assertEqual((code, error), (0, ""))
        self.assertEqual(report["coverage"]["historical_baseline_chains_checked"], 4)
        self.assertEqual(report["coverage"]["current_controls_differing_from_accepted_originals"], [logical])
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["full_translation_qa"])

    def test_explicit_empty_use_inheritance_does_not_call_nonempty_selector(self):
        asset = "build/empty-current-local-uses.jsonl"
        def change(manifest, files):
            logical = "data/editorial/effective-items.json"
            document = json.loads(files[logical])
            record = document["items"][0]["item_record"]
            record.setdefault("actual_uses", {})["current_cultural_transfer_successor"] = {
                "current_asset_local_path": asset, "item_selector": record["item_id"],
                "local_use_keys": [], "inherit_existing_assets_and_raw": True}
            files.update({asset: b"", logical: delta._encoded(document)})
        self.fx.seal_invalid_test_version(change)
        code, report, error = self.invoke()
        self.assertEqual((code, error), (0, ""))
        self.assertEqual(report["coverage"]["current_local_uses_selected"], 0)
        self.assertIs(report["formal_acceptance"], False)

    def test_current_selected_candidate_cannot_belong_to_another_item(self):
        def mutate(doc):
            record = doc["items"][0]["item_record"]
            record["selected_rendering_id"] = "REND-000002"
            record["n3_rendering_design"]["selected_rendering_id"] = "REND-000002"
            record["exact_current_projection"]["selection"].update(
                rendering_id="REND-000002", english_main="Second Synthetic Name")
        self.change_current_items(mutate)
        code, report, _ = self.invoke()
        self.assertEqual(code, 2)
        self.assertTrue(any("selection/item/English disagree" in value for value in report["errors"]))

    def test_two_approved_candidates_are_not_one_current_selection(self):
        _, view, _ = self.fx.pointer_view()
        logical = "data/nomenclature/rendering-candidates.tsv"
        rows = list(csv.DictReader(io.StringIO(view.read_text(logical)), delimiter="\t"))
        rows.append({**rows[0], "rendering_id": "REND-000003"})
        raw = self.table_bytes(pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"], rows)
        self.fx.seal_invalid_test_version(lambda manifest, files: files.update({logical: raw}))
        code, report, _ = self.invoke()
        self.assertEqual(code, 2)
        self.assertTrue(any("selection/item/English disagree" in value for value in report["errors"]))

    def test_duplicate_current_table_identity_is_not_collapsed_into_a_valid_lookup(self):
        _, view, _ = self.fx.pointer_view()
        logical = "data/nomenclature/items.tsv"
        rows = list(csv.DictReader(io.StringIO(view.read_text(logical)), delimiter="\t"))
        rows.append(copy.deepcopy(rows[0]))
        raw = self.table_bytes(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"], rows)
        self.fx.seal_invalid_test_version(lambda manifest, files: files.update({logical: raw}))
        code, report, _ = self.invoke()
        self.assertEqual(code, 2)
        self.assertTrue(any("missing/duplicate item_id" in value for value in report["errors"]))

    def test_active_inventory_item_missing_from_effective_is_rejected(self):
        _, view, _ = self.fx.pointer_view()
        logical = "data/nomenclature/items.tsv"
        rows = list(csv.DictReader(io.StringIO(view.read_text(logical)), delimiter="\t"))
        rows.append({"item_id": "NOM-000004", "zh_form": "未接入活动项", "research_status": "approved"})
        raw = self.table_bytes(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"], rows)
        self.fx.seal_invalid_test_version(lambda manifest, files: files.update({logical: raw}))
        code, report, _ = self.invoke()
        self.assertEqual(code, 2)
        self.assertFalse(report["coverage"]["active_items_match_effective"])
        self.assertTrue(any("missing active=['NOM-000004']" in value for value in report["errors"]))

    def test_retired_item_cannot_remain_effective_despite_an_approved_rendering(self):
        _, view, _ = self.fx.pointer_view()
        logical = "data/nomenclature/items.tsv"
        rows = list(csv.DictReader(io.StringIO(view.read_text(logical)), delimiter="\t"))
        rows[1]["research_status"] = "deprecated"
        raw = self.table_bytes(pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"], rows)
        self.fx.seal_invalid_test_version(lambda manifest, files: files.update({logical: raw}))
        code, report, _ = self.invoke()
        self.assertEqual(code, 2)
        self.assertEqual(report["coverage"]["current_selected_renderings_checked"], 2)
        self.assertEqual(report["coverage"]["historical_exit_items"], 2)
        self.assertFalse(report["coverage"]["active_items_match_effective"])
        self.assertTrue(any("unexpected or historical-exit=['NOM-000002']" in value for value in report["errors"]))

    def test_successor_must_retain_actual_locked_adjudication_not_a_manifest_claim(self):
        self.change_current_items(lambda doc: doc["local_successors"][0].update(
            adjudication_text="Accepted, but the actual qualification was removed."))
        code, report, _ = self.invoke("editorial-revision-check")
        self.assertEqual(code, 2)
        self.assertEqual(report["coverage"]["historical_local_chains_checked"], 0)
        self.assertIn("actual locked historical P/C/A", report["errors"][-1])

    def test_current_context_must_not_invent_narrower_or_broader_chain_scope(self):
        self.change_current_items(lambda doc: doc["local_successors"][0].update(
            field_scope=[{"item_id": self.fx.item_id, "field": "invented-current-boundary"}]))
        code, report, _ = self.invoke("editorial-revision-check")
        self.assertEqual(code, 2)
        self.assertEqual(report["coverage"]["historical_local_chains_checked"], 0)
        self.assertIn("actual locked historical P/C/A", report["errors"][-1])

    def test_missing_store_never_falls_back_to_live_project_or_old_build(self):
        code, report, error = self.invoke("translation-qa", Path("build/no-current-version"))
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("current-input-mechanical-only", error)
        self.assertIn("no isolated current", error)

    def test_all_commands_follow_frozen_chain_storage_not_historical_locations(self):
        chain = delta.read_legacy_locked_review_chain(self.root, *self.fx.chain.locks)
        relocated = {}
        for number, ref in enumerate(chain["bindings"]):
            storage = f"build/portable-chain/{number:04d}.blob"
            target = self.root / storage
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((self.root / ref["path"]).read_bytes())
            relocated[ref["path"]] = storage
        def relocate(manifest, files):
            for ref in manifest["review_evidence"]:
                if ref["path"] in relocated:
                    ref["storage_path"] = relocated[ref["path"]]
        self.fx.seal_invalid_test_version(relocate)
        original_paths = {self.root / name for name in relocated}
        reader = Path.read_bytes
        def confined(path):
            if path in original_paths:
                raise AssertionError("current command must use frozen evidence, not historical locations")
            return reader(path)
        for command in ("nomenclature-qa", "translation-qa", "editorial-revision-check"):
            with self.subTest(command=command), mock.patch.object(Path, "read_bytes", confined):
                code, report, error = self.invoke(command)
            self.assertEqual((code, error), (0, ""))
            self.assertEqual(report["current_view_version_id"], self.published["version_id"])
            self.assertEqual(report["coverage"]["historical_local_chains_checked"], 1)
            self.assertFalse(report["formal_acceptance"])

    def test_pointer_change_during_real_chain_read_is_rejected(self):
        original = delta.read_legacy_locked_review_chain
        pointer = self.store / "current.json"
        raw = pointer.read_bytes()

        def change_pointer(*args, **kwargs):
            result = original(*args, **kwargs)
            pointer.write_bytes(raw + b" ")
            return result

        with mock.patch.object(delta, "read_legacy_locked_review_chain", side_effect=change_pointer):
            code, report, error = self.invoke()
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("current pointer changed", error)


class EditorialDefaultSourceTests(unittest.TestCase):
    """Default routing is tested only in a real temporary version fixture."""

    def setUp(self):
        self.fx = EditorialCurrentCommandTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.config_path = self.root / "project.json"
        self.store_name = self.store.relative_to(self.root).as_posix()
        self.configure({"schema_version": 1, "editorial_store": self.store_name})

    def configure(self, value):
        raw = value if isinstance(value, bytes) else delta._encoded(value)
        self.config_path.write_bytes(raw)

    def invoke(self, arguments):
        output, error = io.StringIO(), io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "validate_nomenclature", side_effect=AssertionError("must not run legacy M3")), \
                mock.patch.object(pipeline, "atomic_write_bytes", side_effect=AssertionError("must not write")), \
                mock.patch.object(pipeline, "_atomic_replace_file_set", side_effect=AssertionError("must not install")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main(arguments)
        return code, json.loads(output.getvalue()) if output.getvalue() else None, error.getvalue()

    def test_default_and_explicit_select_the_same_complete_version_without_writes(self):
        before = {path.relative_to(self.root).as_posix(): path.read_bytes()
                  for path in self.root.rglob("*") if path.is_file()}
        for command in ("nomenclature-qa", "translation-qa", "editorial-revision-check"):
            with self.subTest(command=command):
                default_code, default, default_error = self.invoke([command])
                explicit_code, explicit, explicit_error = self.invoke([command, "--editorial-store", self.store_name])
                self.assertEqual((default_code, explicit_code, default_error, explicit_error), (0, 0, "", ""))
                self.assertEqual(default.pop("content_source"), "project-config-store")
                self.assertEqual(explicit.pop("content_source"), "explicit-store")
                self.assertEqual(default, explicit)
                self.assertEqual(default["coverage"]["effective_items"], 2)
                self.assertEqual(default["coverage"]["current_selected_renderings_checked"], 2)
                self.assertEqual(default["coverage"]["historical_local_chains_checked"], 1)
                self.assertEqual(default["coverage_kind"], "current-input-mechanical-only")
                self.assertIs(default["formal_acceptance"], False)
                self.assertIs(default["full_literary_qa"], False)
                self.assertIs(default["default_consumers_switched"], False)
        after = {path.relative_to(self.root).as_posix(): path.read_bytes()
                 for path in self.root.rglob("*") if path.is_file()}
        self.assertEqual(after, before)

    def test_explicit_store_precedes_even_a_broken_default(self):
        for config in ({"editorial_store": "build/missing"}, {"editorial_store": "../outside"}, b"not JSON"):
            self.configure(config)
            with self.subTest(config=config):
                code, report, error = self.invoke(["nomenclature-qa", "--editorial-store", self.store_name])
                self.assertEqual((code, error), (0, ""))
                self.assertEqual(report["content_source"], "explicit-store")

    def test_bad_default_is_not_ignored_or_replaced_by_the_old_workspace(self):
        values = [None, False, 7, {}, [], "", "../outside", "C:/outside", "build\\current",
                  "build", "data/current", "build/current/../other", "build/no-current-version"]
        for value in values:
            self.configure({"editorial_store": value})
            with self.subTest(value=value):
                code, report, error = self.invoke(["nomenclature-qa"])
                self.assertEqual(code, 2)
                self.assertIsNone(report)
                self.assertIn("ERROR:", error)
        for raw in (b"[]", b"not JSON", b'{"editorial_store":"build/a","editorial_store":"build/b"}'):
            self.configure(raw)
            with self.subTest(raw=raw):
                code, report, error = self.invoke(["translation-qa"])
                self.assertEqual(code, 2)
                self.assertIsNone(report)
                self.assertIn("ERROR:", error)

    def test_missing_default_preserves_full_stage_dispatch_not_a_new_acceptance_proof(self):
        self.configure({"schema_version": 1})
        # This is only a dispatch sentinel, not a mock proof of acceptance.
        audit = {"translation_qa": {"valid": False, "translation_files": 0,
                                     "warnings": [], "errors": ["legacy dispatch sentinel"]}}
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "run_build", return_value=(audit, None)) as build, \
                mock.patch.object(delta, "load_editorial_version_inputs", side_effect=AssertionError("must stay legacy")), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pipeline.main(["translation-qa", "--full-stage"]), 2)
            build.assert_called_once_with(quiet=True)
        code, report, error = self.invoke(["editorial-revision-check"])
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("requires a revision", error)

    def test_explicit_revision_is_never_intercepted_by_current_default(self):
        revision = self.root / "build/not-a-revision.json"
        revision.write_bytes(b"{}")
        self.configure(b"broken default configuration")
        # The real revision validator rejects this deliberately incomplete
        # document; its invocation proves routing without inventing acceptance.
        with mock.patch.object(delta, "validate_revision_chain", wraps=delta.validate_revision_chain) as validate, \
                mock.patch.object(delta, "load_editorial_version_inputs", side_effect=AssertionError("must not select current")):
            code, report, error = self.invoke(["editorial-revision-check", "build/not-a-revision.json"])
        self.assertEqual(code, 2)
        self.assertEqual(error, "")
        self.assertIs(report["chain_accepted"], False)
        self.assertIn("missing/unknown top-level fields", report["errors"][0])
        validate.assert_called_once_with(self.root, Path("build/not-a-revision.json"))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            pipeline.build_parser().parse_args(["editorial-revision-check", "build/not-a-revision.json",
                                               "--editorial-store", self.store_name])

    def test_unconnected_commands_are_rejected_before_their_handlers(self):
        calls = [(["build"], "command_build"), (["audit"], "command_audit"),
                 (["doctor", "--full-stage"], "command_doctor"), (["chinese-qa"], "command_chinese_qa"),
                 (["freeze-stage", "M5"], "command_freeze_stage"), (["master", "--full-stage"], "command_master"),
                 (["m1-assemble"], "command_m1_assemble"), (["m2-n0-assemble"], "command_m2_n0_assemble"),
                 (["m2-n1-assemble"], "command_m2_n1_assemble"),
                 (["m2-snapshot-capture"], "command_m2_snapshot_capture")]
        before = {path.relative_to(self.root).as_posix(): path.read_bytes()
                  for path in self.root.rglob("*") if path.is_file()}
        for arguments, handler in calls:
            with self.subTest(arguments=arguments), mock.patch.object(
                    pipeline, handler, side_effect=AssertionError("old handler must not start")) as dispatch:
                code, report, error = self.invoke(arguments)
                self.assertEqual(code, 2)
                self.assertIsNone(report)
                self.assertIn("does not support configured editorial_store", error)
                dispatch.assert_not_called()
        self.assertEqual(before, {path.relative_to(self.root).as_posix(): path.read_bytes()
                                  for path in self.root.rglob("*") if path.is_file()})

    def test_source_only_search_remains_independent_of_naming_selection(self):
        # Dispatch sentinel only: no real search index or corpus is created.
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "command_search", return_value=0) as search, \
                mock.patch.object(delta, "load_editorial_version_inputs", side_effect=AssertionError("source search needs no current")):
            self.assertEqual(pipeline.main(["search", "synthetic"]), 0)
            search.assert_called_once()

    def test_default_configuration_drift_during_chain_check_is_rejected(self):
        original = delta.read_legacy_locked_review_chain

        def change_config(*args, **kwargs):
            result = original(*args, **kwargs)
            self.configure({"editorial_store": "build/different-current"})
            return result

        with mock.patch.object(delta, "read_legacy_locked_review_chain", side_effect=change_config):
            code, report, error = self.invoke(["nomenclature-qa"])
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("editorial source configuration changed", error)


class EditorialCurrentStatusTests(unittest.TestCase):
    """Real frozen controls are historical facts, never current stage release."""

    def setUp(self):
        self.fx = EditorialDefaultSourceTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store

    def invoke(self, arguments):
        with mock.patch.object(pipeline, "evaluate_milestones", side_effect=AssertionError("no legacy evaluation")), \
                mock.patch.object(pipeline, "evaluate_gate", side_effect=AssertionError("no legacy gate")):
            return self.fx.invoke(arguments)

    def test_explicit_and_default_status_validate_once_and_never_release_whole_stages(self):
        before = {path.relative_to(self.root).as_posix(): path.read_bytes()
                  for path in self.root.rglob("*") if path.is_file()}
        for command in ("gate", "milestones"):
            results = []
            for explicit in (False, True):
                arguments = [command] + (["--editorial-store", self.fx.store_name] if explicit else [])
                with self.subTest(command=command, explicit=explicit), \
                        mock.patch.object(delta, "load_editorial_version_inputs", wraps=delta.load_editorial_version_inputs) as load:
                    code, report, error = self.invoke(arguments)
                self.assertEqual((code, error), (1 if command == "gate" else 0, ""))
                self.assertEqual(load.call_count, 1)
                self.assertEqual(report.pop("content_source"), "explicit-store" if explicit else "project-config-store")
                self.assertEqual(report["status"], "unknown")
                self.assertEqual(report["technical_release"], "unknown")
                self.assertEqual(report["current_stage_applicability"], "unknown")
                for field in ("formal_acceptance", "ready_for_full_translation", "grants_construction_authority", "grants_full_translation_authority"):
                    self.assertIs(report[field], False)
                self.assertEqual(len(report["historical_controls"]), 4)
                self.assertEqual([row["stage"] for row in report["historical_controls"]], ["M2", "M3", "M4", "M4"])
                for control in report["historical_controls"]:
                    self.assertEqual(control["historical_acceptance"], "accepted")
                    self.assertTrue(control["current_control_bytes_match"])
                    self.assertEqual(control["current_stage_applicability"], "unknown")
                    self.assertEqual(len({row["task_id"] for row in control["receipts"]}), 3)
                self.assertEqual(len(report["successor_responsibilities"]), 1)
                self.assertEqual(len(set(report["successor_responsibilities"][0]["recorded_task_ids"])), 3)
                for row in report["milestones"]:
                    self.assertEqual(row["current_stage_applicability"], "unknown")
                    if row["stage"] in {"M0", "M1"}:
                        self.assertEqual(row["historical_evidence"], "not-bound")
                        self.assertEqual(row["historical_control_paths"], [])
                        self.assertNotIn("state", row)
                self.assertEqual(report["pointer_sha256"], self.fx.fx.published["pointer"]["pointer_sha256"])
                self.assertIsNone(delta._ACTIVE_READ_SCOPE.get())
                results.append(report)
            self.assertEqual(*results)
        self.assertEqual(before, {path.relative_to(self.root).as_posix(): path.read_bytes()
                                  for path in self.root.rglob("*") if path.is_file()})

    def test_changed_control_retains_only_original_acceptance_and_unknown_current_applicability(self):
        fixture = self.fx.fx.fx
        logical = "data/editorial/pilot-approval.json"
        _, view, _ = fixture.pointer_view()
        document = view.read_json(logical)
        document["samples"][0]["target_segments"][0]["en"] = "Not accepted by the historical control."
        fixture.seal_invalid_test_version(lambda manifest, files: files.update({logical: delta._encoded(document)}))
        code, report, error = self.invoke(["gate"])
        self.assertEqual((code, error), (1, ""))
        control = next(row for row in report["historical_controls"] if row["path"] == logical)
        self.assertEqual(control["historical_acceptance"], "accepted")
        self.assertFalse(control["current_control_bytes_match"])
        self.assertEqual(control["current_stage_applicability"], "unknown")

    def test_missing_or_corrupt_control_evidence_is_error_not_an_unknown_success(self):
        loaded = delta.load_editorial_version_inputs(self.root, self.store)
        accepted = delta.read_accepted_editorial_controls(self.root, evidence_view=loaded["evidence_view"])
        ref = next(iter(accepted["chains"].values()))["receipts"][0]
        target = self.root / loaded["evidence_view"]._entries[ref["output_path"]][0]
        raw = target.read_bytes()
        try:
            target.write_bytes(raw + b"corrupt")
            code, report, error = self.invoke(["milestones"])
            self.assertEqual(code, 2)
            self.assertIsNone(report)
            self.assertIn("ERROR:", error)
        finally:
            target.write_bytes(raw)
        self.fx.fx.fx.seal_invalid_test_version(lambda manifest, files: manifest.update(
            baseline_evidence=[row for row in manifest["baseline_evidence"] if row["path"] != ref["output_path"]]))
        code, report, error = self.invoke(["gate"])
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("ERROR:", error)

    def test_corrupt_successor_cannot_be_reported_as_verified(self):
        self.fx.fx.change_current_items(lambda doc: doc["local_successors"][0].update(
            adjudication_text="Altered disposition cannot inherit the old chain."))
        code, report, error = self.invoke(["gate"])
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("ERROR:", error)

    def test_final_dependency_pointer_and_config_checks_precede_stdout(self):
        verify = delta._EditorialReadScope.verify
        pointer = self.store / "current.json"
        for target, message in ((pointer, "current pointer changed"),
                                (self.fx.config_path, "source configuration changed")):
            raw = target.read_bytes()
            def drift(scope):
                verify(scope)
                target.write_bytes(raw + b" ")
            try:
                with self.subTest(path=target.name), mock.patch.object(delta._EditorialReadScope, "verify", drift):
                    code, report, error = self.invoke(["milestones"])
                self.assertEqual(code, 2)
                self.assertIsNone(report)
                self.assertIn(message, error)
                self.assertIsNone(delta._ACTIVE_READ_SCOPE.get())
            finally:
                target.write_bytes(raw)
        loaded = delta.load_editorial_version_inputs(self.root, self.store)
        target = self.root / loaded["current_view"]._entries["docs/editorial/taste-profile.md"][0]
        raw, serialize = target.read_bytes(), json.dumps
        def drift_after_serialization(value, *args, **kwargs):
            encoded = serialize(value, *args, **kwargs)
            if isinstance(value, dict) and value.get("kind") == "editorial-current-status":
                target.write_bytes(raw + b"late drift")
            return encoded
        with mock.patch.object(pipeline.json, "dumps", side_effect=drift_after_serialization):
            code, report, error = self.invoke(["gate"])
        self.assertEqual(code, 2)
        self.assertIsNone(report)
        self.assertIn("current consumer binding changed", error)


class EditorialCurrentNativeStatusTests(unittest.TestCase):
    def test_pure_m4_native_successor_retains_pilot_style_documents_and_exact_revision_reference(self):
        from tests import test_editorial_revision_m4 as m4_fixture

        fixture = m4_fixture.M4PilotRevisionTests(methodName="runTest")
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        loaded, guide = fixture.initial, "docs/editorial/translation-style-guide.md"
        view = loaded["current_view"]
        pilot = view.read_json(fixture.PILOT)
        style = next(row["text"] for row in pipeline.read_current_style_inputs(loaded)["documents"]
                     if row["path"] == guide)
        documents = {
            fixture.PILOT: {"sha256": delta._sha(view.read_bytes(fixture.PILOT)), "content": pilot},
            guide: {"sha256": delta._sha(style.encode("utf-8")), "content": style},
        }
        changes = [{"document": fixture.PILOT, "pointer": "/samples/0/target_segments/0/en",
                    "before": pilot["samples"][0]["target_segments"][0]["en"],
                    "after": 'He said, "I was only told that he knew."'},
                   {"document": guide, "before": style,
                    "after": style + "\nRetain this exact local speaker condition.\n"}]
        revision = fixture.revision(loaded, documents, changes)
        self.assertEqual(revision["document"]["payload"]["baseline"]["items"], {})
        fixture.advance(revision)
        before = {path.relative_to(fixture.root).as_posix(): path.read_bytes()
                  for path in fixture.root.rglob("*") if path.is_file()}
        output, error = io.StringIO(), io.StringIO()
        with mock.patch.object(pipeline, "ROOT", fixture.root), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "evaluate_milestones", side_effect=AssertionError("must not evaluate old stages")), \
                mock.patch.object(pipeline, "evaluate_gate", side_effect=AssertionError("must not evaluate old gate")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main(["gate", "--editorial-store", fixture.store.relative_to(fixture.root).as_posix()])
        self.assertEqual((code, error.getvalue()), (1, ""))
        report = json.loads(output.getvalue())
        native = [row for row in report["successor_responsibilities"] if row["kind"] == "editorial-revision-v1"]
        self.assertEqual(len(native), 1)
        self.assertEqual(native[0]["scope"], [])
        self.assertEqual(set(native[0]["scope_documents"]), {fixture.PILOT, guide})
        self.assertEqual(native[0]["revision_reference"], {
            "path": revision["path"].relative_to(fixture.root).as_posix(),
            "sha256": delta._sha(revision["path"].read_bytes()),
        })
        self.assertEqual(native[0]["reports"], revision["reports"])
        self.assertEqual(len(set(native[0]["recorded_task_ids"])), 3)
        self.assertEqual(native[0]["current_stage_applicability"], "unknown")
        self.assertFalse(report["formal_acceptance"])
        self.assertFalse(report["ready_for_full_translation"])
        self.assertEqual(before, {path.relative_to(fixture.root).as_posix(): path.read_bytes()
                                  for path in fixture.root.rglob("*") if path.is_file()})


class EditorialCurrentReadScopeCommandTests(unittest.TestCase):
    """A real selected-item read must finish its scope before stdout escapes."""

    def setUp(self):
        # Import after this module is initialized: the existing literary-read
        # fixture itself reuses EditorialCurrentCommandTests above.
        from tests import test_editorial_current_read as read_fixture
        self.fx = read_fixture.EditorialCurrentReadTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store

    def assert_rejected_without_output(self, result, message):
        code, report, error = result
        self.assertEqual(code, 2)
        self.assertIsNone(report)  # invoke only returns None when stdout is empty.
        self.assertIn(message, error)
        self.assertIsNone(delta._ACTIVE_READ_SCOPE.get())

    def test_dependency_change_after_serialization_rejects_before_stdout(self):
        logical = self.fx.fx.support
        view = self.fx.fx.loaded["current_view"]
        storage, expected = view._entries[logical]
        target = self.root / storage
        raw = target.read_bytes()
        serialize = json.dumps
        changed = []

        def drift(value, *args, **kwargs):
            encoded = serialize(value, *args, **kwargs)
            if isinstance(value, dict) and value.get("kind") == "current-literary-inputs":
                scope = delta._ACTIVE_READ_SCOPE.get()
                self.assertIsNotNone(scope)
                # The request must already have consumed the expected bytes,
                # independent of its cache-key shape or namespace.
                self.assertIn(raw, scope.bytes.values())
                self.assertEqual(pipeline.sha256_bytes(raw), expected)
                self.assertFalse(changed)
                # The actual locked condition file changes after all inner
                # readers returned. Only the outer physical recheck can reject.
                target.write_bytes(raw + b"changed after serialization\n")
                changed.append(True)
            return encoded

        with mock.patch.object(pipeline.json, "dumps", side_effect=drift):
            result = self.fx.invoke()
        self.assertEqual(changed, [True])
        self.assert_rejected_without_output(result, "current consumer binding changed")

    def test_pointer_change_after_scope_recheck_rejects_before_stdout(self):
        pointer = self.store / "current.json"
        raw = pointer.read_bytes()
        verify = delta._EditorialReadScope.verify
        checked = []

        def drift(scope):
            verify(scope)
            checked.append(True)
            pointer.write_bytes(raw + b" ")

        with mock.patch.object(delta._EditorialReadScope, "verify", drift):
            result = self.fx.invoke()
        self.assertEqual(checked, [True])
        self.assert_rejected_without_output(result, "current pointer changed")

    def test_default_config_change_after_scope_recheck_rejects_before_stdout(self):
        self.fx.configure({"editorial_store": self.fx.store_name})
        verify = delta._EditorialReadScope.verify
        checked = []

        def drift(scope):
            verify(scope)
            checked.append(True)
            self.fx.configure({"editorial_store": "build/a-different-version"})

        with mock.patch.object(delta._EditorialReadScope, "verify", drift):
            result = self.fx.invoke(explicit=False)
        self.assertEqual(checked, [True])
        self.assert_rejected_without_output(result, "source configuration changed")


if __name__ == "__main__":
    unittest.main()
