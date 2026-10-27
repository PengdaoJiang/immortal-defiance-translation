"""Isolated current-value readers; no corpus build or literary acceptance."""
from __future__ import annotations

import csv
import hashlib
import io
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline


class EditorialCurrentConsumerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.counter = 0
        patcher = mock.patch.multiple(
            pipeline, ROOT=self.root,
            TERMBASE_DIR=self.root / "data/termbase",
            NOMENCLATURE_DIR=self.root / "data/nomenclature",
            PILOT_APPROVAL_PATH=self.root / "data/editorial/pilot-approval.json",
            STYLE_FREEZE_PATH=self.root / "data/editorial/style-freeze.json",
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def write(self, logical, raw):
        path = self.root / logical
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return path

    def view(self, files):
        self.counter += 1
        bindings = []
        for logical, raw in files.items():
            storage = f"build/view-{self.counter}/{logical}"
            self.write(storage, raw)
            bindings.append({"path": logical, "storage_path": storage,
                             "sha256": hashlib.sha256(raw).hexdigest()})
        return delta.PinnedEditorialView(self.root, bindings)

    @staticmethod
    def tsv(header, rows=()):
        output = io.StringIO(newline="")
        writer = csv.writer(output, delimiter="\t", lineterminator="\r\n")
        writer.writerow(header)
        writer.writerows(rows)
        return output.getvalue().encode("utf-8")

    @staticmethod
    def jsonl(rows):
        return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf-8")

    def load(self, family, name, view=None):
        errors = []
        if family == "termbase":
            rows = pipeline._load_termbase_table(
                pipeline.TERMBASE_DIR, name, errors, current_view=view)
        else:
            rows = pipeline._load_nomenclature_table(name, errors, current_view=view)
        return rows, errors

    def current_files(self):
        files = {}
        for family, schemas in (("termbase", pipeline.TERMBASE_TABLE_SCHEMAS),
                                ("nomenclature", pipeline.NOMENCLATURE_TABLE_SCHEMAS)):
            for name, header in schemas.items():
                files[f"data/{family}/{name}.tsv"] = self.tsv(header)
        files.update({
            "data/termbase/corpus-manifest.json": b'{"source":"pinned termbase","notes":{"keep":"all"}}',
            "data/nomenclature/manifest.json": b'{"source":"pinned nomenclature","conditions":["retain"]}',
            "data/editorial/pilot-approval.json": b'{"status":"approved","receipt_id":"OLD-PCA"}',
            "data/editorial/style-freeze.json": b'{"status":"frozen","receipt_id":"OLD-PCA"}',
            "docs/editorial/translation-style-guide.md": "current guide\n".encode(),
            "docs/editorial/taste-profile.md": "current taste\n".encode(),
        })
        return files

    def test_zero_change_all_table_readers_match_original_paths(self):
        for family, schemas in (("termbase", pipeline.TERMBASE_TABLE_SCHEMAS),
                                ("nomenclature", pipeline.NOMENCLATURE_TABLE_SCHEMAS)):
            for name, header in schemas.items():
                with self.subTest(family=family, name=name):
                    logical = f"data/{family}/{name}.tsv"
                    raw = self.tsv(header, [[f"value-{index}" for index in range(len(header))]])
                    self.write(logical, raw)
                    self.assertEqual(self.load(family, name), self.load(family, name, self.view({logical: raw})))

    def test_complete_source_registry_is_read_from_the_same_current_view(self):
        files = self.current_files()
        row = {key: "complete " + key for key in pipeline.RESEARCH_SOURCE_HEADER}
        row["source_id"] = "SRC-REV-EXAMPLE"
        files["data/research/sources.tsv"] = self.tsv(pipeline.RESEARCH_SOURCE_HEADER,
            [[row[key] for key in pipeline.RESEARCH_SOURCE_HEADER]])
        self.write("data/research/sources.tsv", b"wrong live registry")
        result = pipeline.load_editorial_current_inputs(self.view(files), translation_members=[], metadata_present=False)
        self.assertEqual(result["research_sources"], [row])
        self.assertFalse(result["formal_acceptance"])
        self.assertEqual((self.root / "data/research/sources.tsv").read_bytes(), b"wrong live registry")

    def test_current_source_registry_rejects_missing_columns_and_duplicate_ids(self):
        row = ["same"] * len(pipeline.RESEARCH_SOURCE_HEADER)
        for raw in (self.tsv(("source_id",)), self.tsv(pipeline.RESEARCH_SOURCE_HEADER, [row, row])):
            with self.subTest(raw=raw[:50]):
                files = self.current_files()
                files["data/research/sources.tsv"] = raw
                with self.assertRaises(pipeline.PipelineError):
                    pipeline.load_editorial_current_inputs(self.view(files), translation_members=[], metadata_present=False)

    def test_effective_use_overlay_reroutes_only_its_exact_domain(self):
        old_asset, new_asset = "data/old.jsonl", "data/shared.jsonl"
        def use(key, owner):
            return {"association": {"source_key_sha256": key},
                    "current_projection": {"associated_item_ids": [owner], "conditions": "all retained"}}
        files = {old_asset: self.jsonl([use("A" * 64, "NOM-PERSON")]),
                 new_asset: self.jsonl([use("B" * 64, "NOM-PERSON"), use("C" * 64, "NOM-BEAST")])}
        item = {"item_id": "NOM-PERSON", "item_record": {"item_id": "NOM-PERSON", "actual_uses": {
            "current_use_asset": old_asset, "source_key_sha256s": ["A" * 64],
            "current_reviewed_use_assets": [{"current_asset": new_asset, "source_key_sha256s": ["B" * 64],
                "reviewed_source_key_sha256s": ["B" * 64, "C" * 64]}]}}}
        item["bindings"] = [{"path": new_asset, "sha256": pipeline.sha256_bytes(files[new_asset]), "bytes": len(files[new_asset])}]
        result = pipeline.select_effective_item_uses(self.view(files), item)
        self.assertEqual([x["current_asset"] for x in result], [old_asset, new_asset])
        self.assertEqual([x["record"]["association"]["source_key_sha256"] for x in result], ["A" * 64, "B" * 64])
        item["item_id"] = item["item_record"]["item_id"] = "NOM-BEAST"
        item["item_record"]["actual_uses"].update(current_use_asset=new_asset, source_key_sha256s=["B" * 64, "C" * 64])
        item["item_record"]["actual_uses"]["current_reviewed_use_assets"][0]["source_key_sha256s"] = ["C" * 64]
        result = pipeline.select_effective_item_uses(self.view(files), item)
        self.assertEqual([x["record"]["association"]["source_key_sha256"] for x in result], ["C" * 64])

    def test_use_overlay_does_not_trust_misattributed_or_missing_keys(self):
        asset = "data/shared.jsonl"
        row = {"association": {"source_key_sha256": "A" * 64},
               "current_projection": {"associated_item_ids": ["NOM-A"]}}
        item = {"item_id": "NOM-B", "item_record": {"item_id": "NOM-B", "actual_uses": {
            "current_reviewed_use_assets": [{"current_asset": asset, "source_key_sha256s": ["A" * 64],
                "reviewed_source_key_sha256s": ["A" * 64]}]}}}
        raw = self.jsonl([row])
        item["bindings"] = [{"path": asset, "sha256": pipeline.sha256_bytes(raw), "bytes": len(raw)}]
        with self.assertRaisesRegex(pipeline.PipelineError, "object relations"):
            pipeline.select_effective_item_uses(self.view({asset: self.jsonl([row])}), item)

    def test_reviewed_cross_asset_use_cannot_omit_its_item_dependency(self):
        asset = "data/shared.jsonl"
        row = {"association": {"source_key_sha256": "A" * 64},
               "current_projection": {"associated_item_ids": ["NOM-A"]}}
        item = {"item_id": "NOM-A", "item_record": {"item_id": "NOM-A", "actual_uses": {
            "current_reviewed_use_assets": [{"current_asset": asset, "source_key_sha256s": ["A" * 64],
                "reviewed_source_key_sha256s": ["A" * 64]}]}}}
        with self.assertRaisesRegex(pipeline.PipelineError, "dependency binding"):
            pipeline.select_effective_item_uses(self.view({asset: self.jsonl([row])}), item)

    def test_current_bytes_override_without_changing_default_reader(self):
        for family, name, schemas in (("termbase", "terms", pipeline.TERMBASE_TABLE_SCHEMAS),
                                     ("nomenclature", "items", pipeline.NOMENCLATURE_TABLE_SCHEMAS)):
            with self.subTest(family=family):
                header = schemas[name]
                logical = f"data/{family}/{name}.tsv"
                old = self.tsv(header, [["old"] * len(header)])
                new = self.tsv(header, [["current"] * len(header)])
                self.write(logical, old)
                rows, errors = self.load(family, name, self.view({logical: new}))
                self.assertEqual(errors, [])
                self.assertEqual(rows[0][header[0]], "current")
                self.assertEqual(self.load(family, name)[0][0][header[0]], "old")
                self.assertEqual((self.root / logical).read_bytes(), old)

    def test_exact_headers_empty_tables_and_column_counts_are_preserved(self):
        for family, name, schemas in (("termbase", "terms", pipeline.TERMBASE_TABLE_SCHEMAS),
                                     ("nomenclature", "items", pipeline.NOMENCLATURE_TABLE_SCHEMAS)):
            header = schemas[name]
            logical = f"data/{family}/{name}.tsv"
            cases = (b"", self.tsv(("wrong",)), self.tsv(header, [["short"]]))
            for raw in cases:
                with self.subTest(family=family, raw=raw[:20]):
                    self.write(logical, raw)
                    old = self.load(family, name)
                    self.assertTrue(old[1])
                    self.assertEqual(old, self.load(family, name, self.view({logical: raw})))

    def test_legacy_nomenclature_header_only_exception_is_not_broadened(self):
        for name, omitted in (("items", "alignment_issue_ids"),
                              ("forms", "alignment_issue_ids"),
                              ("dossiers", "research_batch_id")):
            header = tuple(field for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS[name] if field != omitted)
            logical = f"data/nomenclature/{name}.tsv"
            for rows in ([], [["value"] * len(header)]):
                with self.subTest(name=name, populated=bool(rows)):
                    raw = self.tsv(header, rows)
                    self.write(logical, raw)
                    actual = self.load("nomenclature", name, self.view({logical: raw}))
                    self.assertEqual(actual, self.load("nomenclature", name))
                    self.assertEqual(bool(actual[1]), bool(rows))

    def test_quoted_tsv_control_character_is_still_rejected(self):
        header = pipeline.NOMENCLATURE_TABLE_SCHEMAS["items"]
        raw = self.tsv(header, [["embedded\nline"] + [""] * (len(header) - 1)])
        rows, errors = self.load("nomenclature", "items", self.view({"data/nomenclature/items.tsv": raw}))
        self.assertEqual(len(rows), 1)
        self.assertIn("field contains TSV control character", errors[0])

    def test_missing_table_binding_never_falls_back_to_existing_file(self):
        view = self.view({"docs/unrelated.md": b"unrelated"})
        for family, name, schemas in (("termbase", "terms", pipeline.TERMBASE_TABLE_SCHEMAS),
                                     ("nomenclature", "items", pipeline.NOMENCLATURE_TABLE_SCHEMAS)):
            self.write(f"data/{family}/{name}.tsv", self.tsv(schemas[name]))
            with self.subTest(family=family), self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
                self.load(family, name, view)

    def test_termbase_validation_passes_explicit_view_to_all_five_loaders(self):
        files = {path: raw for path, raw in self.current_files().items() if path.startswith("data/termbase/")}
        view = self.view(files)
        corpus = pipeline.Corpus([], [], [], [], {})
        with mock.patch.object(pipeline, "_load_termbase_table", wraps=pipeline._load_termbase_table) as loader:
            report = pipeline.validate_termbase({}, corpus, "", [], [],
                                                termbase_dir=pipeline.TERMBASE_DIR, current_view=view)
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(loader.call_count, 5)
        self.assertTrue(all(call.kwargs["current_view"] is view for call in loader.call_args_list))

    @staticmethod
    def use_record(key, line=251):
        # Same nested structure as the current M3 actual-use assets, including
        # source/projection data that must not be reduced to an English string.
        return {
            "association": {
                "aggregate_line_1_based": line, "source_key_sha256": key,
                "source_tuple": ["EN01", "build/source-use.jsonl", "B" * 64, line],
                "raw_record_sha256": "C" * 64, "raw_record_path": "raw.jsonl",
                "current_record_path": "current.jsonl", "direct_item_ids": [],
                "routing_item_ids": ["NOM-001389"], "linked_item_ids": ["NOM-001389"],
                "packages": ["0079", "titles"], "original_routing": {},
                "association_rule": "explicit-source", "explicit_dependency_edges": [],
            },
            "explicit_dependency_edges": [{"consumer": "use", "depends_on": "NOM-001389"}],
            "current_projection": {"route": "EN01", "record_number": line,
                                   "selected_english_main": "same spelling", "payload": {"voice": "narrator"}},
            "raw_source": {"formal_target_path": "data/nomenclature/actual-use-current.jsonl",
                           "aggregate_line_1_based": line, "raw_record_sha256": "C" * 64},
            "current_scope_roles": ["dependent-current-use"],
        }

    def test_actual_use_batch_preserves_complete_records_and_parses_asset_once(self):
        asset = "data/nomenclature/actual-use-current.jsonl"
        first, second = self.use_record("A" * 64), self.use_record("B" * 64, 252)
        view = self.view({asset: self.jsonl([first, second])})
        with mock.patch.object(view, "read_jsonl", wraps=view.read_jsonl) as reader, \
                mock.patch.object(view, "read_bytes", wraps=view.read_bytes) as reads:
            selected = pipeline.select_current_actual_uses(view, asset, ["b" * 64, "A" * 64])
            self.assertEqual(selected, [second, first])
            selected[0]["current_projection"]["payload"]["voice"] = "modified by caller"
            reads.reset_mock()
            again = pipeline.select_current_actual_use(view, asset, "B" * 64)
            reads.assert_called_once_with(asset)
            self.assertEqual(again, second)
            again["association"]["source_tuple"].append("caller mutation")
            self.assertEqual(pipeline.select_current_actual_use(view, self.root / asset, "B" * 64), second)
        reader.assert_called_once_with(asset)
        self.assertEqual(view.read_jsonl(asset), [first, second])

    def test_actual_use_index_is_scoped_to_view_and_logical_asset(self):
        assets = ("data/a.jsonl", "data/b.jsonl")
        records = [self.use_record("A" * 64, line) for line in (1, 2, 3)]
        first = self.view({asset: self.jsonl([row]) for asset, row in zip(assets, records)})
        second = self.view({assets[0]: self.jsonl([records[2]])})
        with mock.patch.object(first, "read_jsonl", wraps=first.read_jsonl) as first_reads, \
                mock.patch.object(second, "read_jsonl", wraps=second.read_jsonl) as second_reads:
            for _ in range(2):
                for asset, record in zip(assets, records):
                    self.assertEqual(pipeline.select_current_actual_use(first, asset, "A" * 64), record)
                self.assertEqual(pipeline.select_current_actual_use(second, assets[0], "A" * 64), records[2])
        self.assertEqual(first_reads.call_count, 2)
        self.assertEqual(second_reads.call_count, 1)

    def test_actual_use_index_keeps_unrequested_duplicate_selection_semantics(self):
        asset = "data/uses.jsonl"
        first, duplicate = self.use_record("A" * 64), self.use_record("B" * 64)
        view = self.view({asset: self.jsonl([first, duplicate, duplicate])})
        with mock.patch.object(view, "read_jsonl", wraps=view.read_jsonl) as reader:
            self.assertEqual(pipeline.select_current_actual_use(view, asset, "A" * 64), first)
            with self.assertRaisesRegex(pipeline.PipelineError, "matched 2"):
                pipeline.select_current_actual_use(view, asset, "B" * 64)
            with self.assertRaisesRegex(pipeline.PipelineError, "matched 0"):
                pipeline.select_current_actual_use(view, asset, "C" * 64)
            self.assertEqual(pipeline.select_current_actual_use(view, asset, "A" * 64), first)
        reader.assert_called_once_with(asset)

    def test_actual_use_failed_index_never_masks_unrequested_invalid_records(self):
        asset = "data/uses.jsonl"
        first = self.jsonl([self.use_record("A" * 64)])
        cases = (
            (b'{"association":{}}\n', pipeline.PipelineError),
            (b'{"association":{},"association":{}}\n', delta.EditorialDeltaError),
            (b'{"number":NaN}\n', delta.EditorialDeltaError),
            (b'not JSON\n', delta.EditorialDeltaError),
            (b'\n', delta.EditorialDeltaError),
        )
        for suffix, error in cases:
            with self.subTest(suffix=suffix):
                view = self.view({asset: first + suffix})
                with mock.patch.object(view, "read_jsonl", wraps=view.read_jsonl) as reader:
                    for _ in range(2):
                        with self.assertRaises(error):
                            pipeline.select_current_actual_use(view, asset, "A" * 64)
                    self.assertEqual(reader.call_count, 2)
                self.assertEqual(view._actual_use_indexes, {})

    def test_actual_use_cached_selection_stays_pinned_but_final_verify_rejects_drift(self):
        asset = "data/uses.jsonl"
        record = self.use_record("A" * 64)
        view = self.view({asset: self.jsonl([record])})
        self.assertEqual(pipeline.select_current_actual_use(view, asset, "A" * 64), record)
        self.write(f"build/view-{self.counter}/{asset}", self.jsonl([self.use_record("A" * 64, 999)]))
        self.assertEqual(pipeline.select_current_actual_use(view, asset, "A" * 64), record)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            view.verify()

    def test_actual_use_missing_duplicate_and_malformed_identity_fail_closed(self):
        asset = "data/nomenclature/actual-use-current.jsonl"
        record = self.use_record("A" * 64)
        cases = (([record], "B" * 64, "matched 0"),
                 ([record, record], "A" * 64, "matched 2"),
                 ([record, {"association": {}}], "A" * 64, "lacks a valid"),
                 ([[]], "A" * 64, "lacks a valid"))
        for rows, key, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(pipeline.PipelineError, error):
                pipeline.select_current_actual_use(self.view({asset: self.jsonl(rows)}), asset, key)
        view = self.view({asset: self.jsonl([record])})
        for requested in ([], ["not-a-sha"], ["A" * 64, "a" * 64], "A" * 64):
            with self.subTest(requested=requested), self.assertRaises(pipeline.PipelineError):
                pipeline.select_current_actual_uses(view, asset, requested)

    def test_actual_use_asset_is_part_of_identity_and_missing_binding_does_not_fall_back(self):
        first_asset, second_asset = "data/a.jsonl", "data/b.jsonl"
        first, second = self.use_record("A" * 64), self.use_record("A" * 64, 999)
        view = self.view({first_asset: self.jsonl([first]), second_asset: self.jsonl([second])})
        self.assertEqual(pipeline.select_current_actual_use(view, second_asset, "A" * 64), second)
        self.write("data/missing.jsonl", self.jsonl([first]))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            pipeline.select_current_actual_use(view, "data/missing.jsonl", "A" * 64)

    def test_combination_reads_one_candidate_version_without_acceptance_or_old_validators(self):
        files = self.current_files()
        for logical in files:
            self.write(logical, b"old physical current file must not be used")
        view = self.view(files)
        with mock.patch.object(pipeline, "validate_nomenclature", side_effect=AssertionError("old PCA")), \
                mock.patch.object(pipeline, "validate_pilot_approval", side_effect=AssertionError("old pilot")), \
                mock.patch.object(pipeline, "validate_style_freeze", side_effect=AssertionError("old style")), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("full build")):
            result = pipeline.load_editorial_current_inputs(view)
        self.assertEqual(result["version_id"], view.version_id)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["pilot_approval"]["status"], "approved")
        self.assertEqual(result["style_freeze"]["status"], "frozen")
        self.assertEqual(result["style_guide"], "current guide\n")
        self.assertEqual(result["taste_profile"], "current taste\n")
        self.assertEqual(result["termbase_manifest"], {"source": "pinned termbase", "notes": {"keep": "all"}})
        self.assertEqual(result["nomenclature_manifest"], {"source": "pinned nomenclature", "conditions": ["retain"]})
        self.assertEqual(result["translation_boundary"], {
            "unit_members": None, "metadata_present": None, "complete": False})
        self.assertIsNone(result["translation_units"])
        self.assertIsNone(result["metadata_translation"])
        self.assertIsNone(result["m2_screening"])
        self.assertEqual(set(result["termbase"]), set(pipeline.TERMBASE_TABLE_SCHEMAS))
        self.assertEqual(set(result["nomenclature"]), set(pipeline.NOMENCLATURE_TABLE_SCHEMAS))
        self.assertTrue(result["candidate_only"])
        self.assertIs(result["formal_acceptance"], False)
        self.assertIs(result["publishable"], False)

    def test_combination_reports_schema_errors_but_never_grants_acceptance(self):
        files = self.current_files()
        files["data/termbase/terms.tsv"] = b"wrong\n"
        files["data/editorial/style-freeze.json"] = b"[]"
        result = pipeline.load_editorial_current_inputs(self.view(files))
        self.assertEqual(len(result["errors"]), 2)
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])

    def test_combination_missing_binding_or_changed_unconsumed_member_fails(self):
        files = self.current_files()
        missing = "docs/editorial/taste-profile.md"
        self.write(missing, files.pop(missing))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            pipeline.load_editorial_current_inputs(self.view(files))
        files = self.current_files()
        files["docs/unconsumed.md"] = b"locked"
        view = self.view(files)
        self.write(f"build/view-{self.counter}/docs/unconsumed.md", b"changed")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            pipeline.load_editorial_current_inputs(view)

    def test_combination_requires_both_manifest_bindings_and_preserves_shape_errors(self):
        for logical in ("data/termbase/corpus-manifest.json", "data/nomenclature/manifest.json"):
            with self.subTest(logical=logical):
                files = self.current_files()
                self.write(logical, files.pop(logical))
                with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
                    pipeline.load_editorial_current_inputs(self.view(files))
                files[logical] = b"[]"
                result = pipeline.load_editorial_current_inputs(self.view(files))
                self.assertEqual(len(result["errors"]), 1)
                self.assertIn("manifest: current document must be an object", result["errors"][0])

    def test_manifest_screening_reads_full_locked_guidance_and_requires_its_binding(self):
        logical = "data/nomenclature/input-dispositions.json"
        screening = {"dispositions": [{"item_id": "NOM-000001", "rationale": "完整理由",
                                       "limits": ["limited association"],
                                       "later_translation_guidance": {"condition": "if addressed", "voice": "speaker"}}]}
        raw = json.dumps(screening, ensure_ascii=False).encode()
        ref = {"path": logical, "sha256": hashlib.sha256(raw).hexdigest()}
        files = self.current_files()
        files["data/nomenclature/manifest.json"] = json.dumps({"screening_evidence": ref}).encode()
        self.write(logical, raw)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            pipeline.load_editorial_current_inputs(self.view(files))
        files[logical] = raw
        view = self.view(files)
        result = pipeline.load_editorial_current_inputs(view)
        self.assertEqual(result["m2_screening"], screening)
        result["m2_screening"]["dispositions"][0]["limits"].clear()
        self.assertEqual(view.read_json(logical), screening)
        files[logical] = b'{"unreviewed":"different, but bound in the view"}'
        with self.assertRaisesRegex(pipeline.PipelineError, "manifest lock"):
            pipeline.load_editorial_current_inputs(self.view(files))

    def test_screening_reference_rejects_unlocked_or_nonrelative_paths(self):
        for ref in (None, {}, {"path": "data/a.json", "sha256": "invalid"},
                    {"path": "../a.json", "sha256": "A" * 64},
                    {"path": "/a.json", "sha256": "A" * 64},
                    {"path": "C:/a.json", "sha256": "A" * 64}):
            files = self.current_files()
            files["data/nomenclature/manifest.json"] = json.dumps({"screening_evidence": ref}).encode()
            with self.subTest(reference=ref), self.assertRaises(pipeline.PipelineError):
                pipeline.load_editorial_current_inputs(self.view(files))

    def test_translation_empty_boundary_is_explicit_and_does_not_inspect_live_tree(self):
        self.write("translation/en/units/OLD.json", b"must not read live unit")
        self.write("translation/en/metadata.json", b"must not read live metadata")
        view = self.view(self.current_files())
        unknown = pipeline.load_editorial_current_inputs(view)
        self.assertFalse(unknown["translation_boundary"]["complete"])
        self.assertIsNone(unknown["translation_units"])
        result = pipeline.load_editorial_current_inputs(view, translation_members=[], metadata_present=False)
        self.assertEqual(result["translation_boundary"], {
            "unit_members": [], "metadata_present": False, "complete": True})
        self.assertEqual(result["translation_units"], {})
        self.assertIsNone(result["metadata_translation"])
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])

    def test_translation_members_and_metadata_preserve_full_pinned_documents(self):
        paths = ["translation/en/units/SU-0002.json", "translation/en/units/SU-0001.json"]
        documents = [
            {"segments": [{"en": "One", "voice": "speaker", "conditions": ["only here"]}], "notes": {"keep": True}},
            {"segments": [{"en": "Two", "exceptions": ["ambiguous"]}], "status": "pilot-draft"},
        ]
        metadata = {"segments": [{"en": "Title"}], "notes": {"source": "full payload"}}
        files = self.current_files()
        files.update({path: json.dumps(doc).encode() for path, doc in zip(paths, documents)})
        files["translation/en/metadata.json"] = json.dumps(metadata).encode()
        for path in [*paths, "translation/en/metadata.json"]:
            self.write(path, b"old physical current must not be read")
        view = self.view(files)
        result = pipeline.load_editorial_current_inputs(view, translation_members=paths, metadata_present=True)
        self.assertEqual(list(result["translation_units"]), paths)
        self.assertEqual(list(result["translation_units"].values()), documents)
        self.assertEqual(result["metadata_translation"], metadata)
        self.assertTrue(result["translation_boundary"]["complete"])
        result["translation_units"][paths[0]]["notes"]["keep"] = False
        self.assertTrue(view.read_json(paths[0])["notes"]["keep"])
        partial = pipeline.load_editorial_current_inputs(view, translation_members=paths)
        self.assertFalse(partial["translation_boundary"]["complete"])
        self.assertIsNone(partial["metadata_translation"])

    def test_translation_boundary_rejects_missing_extra_ambiguous_and_unsafe_members(self):
        path = "translation/en/units/SU-0001.json"
        files = self.current_files()
        files[path] = b"{}"
        view = self.view(files)
        for members in ([], [path, "translation/en/units/SU-0002.json"], [path, path],
                        [path, path.upper()], ["../" + path], ["/" + path],
                        ["translation/en/units/nested/SU-0001.json"], ["SU-0001.json"],
                        path, [None]):
            with self.subTest(members=members), self.assertRaises(pipeline.PipelineError):
                pipeline.load_editorial_current_inputs(view, translation_members=members)
        self.write(path, b"{}")
        with self.assertRaisesRegex(pipeline.PipelineError, "boundary differs"):
            pipeline.load_editorial_current_inputs(self.view(self.current_files()), translation_members=[path])
        for bound in (path.upper(), "translation/en/units/nested/SU-0001.json"):
            with self.subTest(bound=bound), self.assertRaisesRegex(pipeline.PipelineError, "boundary differs"):
                pipeline.load_editorial_current_inputs(
                    self.view({**self.current_files(), bound: b"{}"}), translation_members=[])

    def test_metadata_boundary_rejects_contradiction_and_translation_nonobjects_report_errors(self):
        logical = "translation/en/metadata.json"
        for present, include in ((True, False), (False, True), (1, True), ("yes", True)):
            files = self.current_files()
            if include:
                files[logical] = b"{}"
            with self.subTest(present=present, include=include), self.assertRaises(pipeline.PipelineError):
                pipeline.load_editorial_current_inputs(self.view(files), metadata_present=present)
        path = "translation/en/units/SU-0001.json"
        files = {**self.current_files(), path: b"[]", logical: b"[]"}
        result = pipeline.load_editorial_current_inputs(
            self.view(files), translation_members=[path], metadata_present=True)
        self.assertEqual(len(result["errors"]), 2)
        self.assertFalse(result["formal_acceptance"])

    def payload_files(self, payloads, *, refs=None, successors=None):
        files = {**self.current_files(), **payloads}
        references = refs if refs is not None else [
            {"path": path, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw), "kind": "proposal_payloads"}
            for path, raw in payloads.items()]
        successor = {"scope": ["NOM-001122"], "reports": [{"path": "historical/A.md", "sha256": "A" * 64}],
                     "adjudication_text": "Full real disposition and conditions, not an acceptance boolean.",
                     "current_payloads": references}
        files["data/editorial/effective-items.json"] = json.dumps({
            "schema": "editorial-effective-items-v1", "items": [],
            "local_successors": successors if successors is not None else [successor]}, ensure_ascii=False).encode()
        return files

    def test_current_successor_payloads_are_read_without_old_supplemental_and_kept_complete(self):
        document = {"items": [{"item_id": "NOM-001122", "proposed_rendering": {"reason": "完整原理由", "conditions": ["voice", "only this referent"]}}],
                    "formal_acceptance": True, "unknown_extra": {"preserve": [None, 1, False]}}
        rows = [{"local_key": "source-1", "url": "https://example.test/source", "limits": "Component only"},
                {"local_key": "source-2", "full_quote_and_bounds": {"not_doctrinal_identity": True}}]
        payloads = {"build/reviewed/full-proposal.json": json.dumps(document, ensure_ascii=False).encode(),
                    "build/reviewed/full-sources.jsonl": self.jsonl(rows)}
        files = self.payload_files(payloads)
        for name in payloads:
            self.write(name, b"old physical source must not be used")
        result = pipeline.load_editorial_current_inputs(self.view(files))
        successor = result["local_successor_payloads"][0]
        self.assertEqual(successor["scope"], ["NOM-001122"])
        self.assertIn("Full real disposition", successor["adjudication_text"])
        self.assertEqual(successor["current_payloads"][0]["content"], document)
        self.assertEqual(successor["current_payloads"][1]["content"], rows)
        self.assertEqual(successor["current_payloads"][0]["kind"], "proposal_payloads")
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])

    def test_field_only_successor_keeps_its_narrow_scope_in_consumed_context(self):
        files = self.payload_files({"build/reviewed/fields.jsonl": b'{"field":"notes"}\n'})
        document = json.loads(files["data/editorial/effective-items.json"])
        fields = [{"item_id": "NOM-001122", "table": "data/nomenclature/items.tsv",
                   "row_key": {"item_id": "NOM-001122"}, "field": "notes",
                   "origin": {"path": "build/reviewed/fields.jsonl", "line_1_based": 1, "sha256": "A" * 64}}]
        document["local_successors"][0]["field_scope"] = fields
        files["data/editorial/effective-items.json"] = json.dumps(document).encode()
        result = pipeline.load_editorial_current_inputs(self.view(files))
        self.assertEqual(result["local_successor_payloads"][0]["field_scope"], fields)
        self.assertFalse(result["formal_acceptance"])

    def test_current_payload_hash_size_kind_and_relative_path_contracts_fail_closed(self):
        name, raw = "build/reviewed/source.json", b'{"original":"complete"}'
        good = {"path": name, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw), "kind": "source_payloads"}
        cases = [{**good, "sha256": "0" * 64}, {**good, "bytes": len(raw) + 1}, {**good, "bytes": True},
                 {**good, "bytes": -1}, {**good, "kind": " "}, {**good, "kind": ["source_payloads"]},
                 {**good, "path": "../source.json"}, {**good, "path": "/source.json"},
                 {**good, "path": "C:/source.json"}, {**good, "path": "build\\source.json"},
                 {**good, "path": "build//source.json"}, {**good, "path": "build/./source.json"},
                 {**good, "extra_acceptance": True}]
        for ref in cases:
            with self.subTest(reference=ref), self.assertRaises(pipeline.PipelineError):
                pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: raw}, refs=[ref])))

    def test_current_payload_missing_binding_does_not_use_existing_physical_file(self):
        name, raw = "build/reviewed/source.json", b'{"original":"complete"}'
        files = self.payload_files({name: raw})
        self.write(name, files.pop(name))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            pipeline.load_editorial_current_inputs(self.view(files))

    def test_current_payload_duplicates_and_untyped_files_are_rejected(self):
        name, raw = "build/reviewed/source.json", b"[]"
        ref = {"path": name, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "kind": "unknown-semantic-tag"}
        for second in (ref, {**ref, "path": name.upper()}):
            with self.subTest(second=second), self.assertRaisesRegex(pipeline.PipelineError, "duplicate"):
                pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: raw}, refs=[ref, second])))
        name = "build/reviewed/untyped.bin"
        with self.assertRaisesRegex(pipeline.PipelineError, "JSON/JSONL"):
            pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: b"text"})))

    def test_current_markdown_and_text_payloads_preserve_complete_physical_text(self):
        payloads = {
            "build/reviewed/producer.md": "\ufeff# 完整文学稿\r\n\r\n条件：保留原声。  \n\t末行无换行".encode("utf-8"),
            "build/reviewed/notes.txt": b"Not JSON: {unquoted}\r\n\n  final spaces  \r\n",
        }
        view = self.view(self.payload_files(payloads))
        result = pipeline.load_editorial_current_inputs(view)
        loaded = result["local_successor_payloads"][0]["current_payloads"]
        self.assertEqual(len(loaded), 2)
        for payload in loaded:
            raw = payloads[payload["path"]]
            self.assertIsInstance(payload["content"], str)
            self.assertEqual(payload["content"].encode("utf-8"), raw)
            self.assertEqual(payload["content"].splitlines(keepends=True), raw.decode("utf-8").splitlines(keepends=True))
            self.assertEqual(payload["bytes"], len(raw))
            self.assertEqual(payload["sha256"], hashlib.sha256(raw).hexdigest().upper())
            self.assertNotIn("record_lines", payload)
            self.assertEqual(view.read_bytes(payload["path"]), raw)
        self.assertFalse(result["formal_acceptance"])
        self.assertFalse(result["publishable"])

    def test_current_text_payload_hash_size_and_utf8_remain_strict(self):
        for suffix in ("md", "txt"):
            name, raw = "build/reviewed/complete." + suffix, "原文\r\n\r\n".encode("utf-8")
            good = {"path": name, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "kind": "support_payloads"}
            for ref in ({**good, "sha256": "0" * 64}, {**good, "bytes": len(raw) - 1}):
                with self.subTest(suffix=suffix, reference=ref), self.assertRaisesRegex(pipeline.PipelineError, "lock"):
                    pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: raw}, refs=[ref])))
            with self.subTest(suffix=suffix), self.assertRaisesRegex(pipeline.PipelineError, "UTF-8"):
                pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: b"\xff\xfe\x00"})))

    def test_current_payload_json_validation_does_not_silently_drop_malformed_records(self):
        for name, raw in (("build/source.json", b'{"key":1,"key":2}'),
                          ("build/source.jsonl", b'{"row":1}\nnot JSON\n'),
                          ("build/source.json", b'{"number":NaN}')):
            with self.subTest(path=name), self.assertRaises(delta.EditorialDeltaError):
                pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: raw})))
        name = "build/complete-array.json"
        result = pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: b'[null,1,{"keep":true}]'})))
        self.assertEqual(result["local_successor_payloads"][0]["current_payloads"][0]["content"], [None, 1, {"keep": True}])

    def test_readable_current_jsonl_allows_locked_blank_lines_and_preserves_physical_locators(self):
        name = "build/reviewed/current-literary-successors.jsonl"
        raw = b' \t\r\n{"local_key":"one","conditions":["complete"]}\r\n\r\n{"local_key":"two"}\n\n'
        view = self.view(self.payload_files({name: raw}))
        with mock.patch.object(view, "read_jsonl", side_effect=AssertionError("physical-use reader must not be relaxed")):
            result = pipeline.load_editorial_current_inputs(view)
        payload = result["local_successor_payloads"][0]["current_payloads"][0]
        self.assertEqual(payload["content"], [{"local_key": "one", "conditions": ["complete"]}, {"local_key": "two"}])
        self.assertEqual(payload["record_lines"], [2, 4])
        self.assertEqual(payload["bytes"], len(raw))
        self.assertEqual(payload["sha256"], hashlib.sha256(raw).hexdigest().upper())
        self.assertEqual(view.read_bytes(name), raw)
        with self.assertRaises(delta.EditorialDeltaError):
            view.read_jsonl(name)
        duplicate = b'\n{"local_key":"one","local_key":"two"}\n\n'
        with self.assertRaises(delta.EditorialDeltaError):
            pipeline.load_editorial_current_inputs(self.view(self.payload_files({name: duplicate})))

    def test_reused_current_payload_is_parsed_once_but_retains_each_successor_context(self):
        name, raw = "build/shared-source.json", b'{"limits":["same exact source"]}'
        ref = {"path": name, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "kind": "source_payloads"}
        successors = [{"scope": [item], "adjudication_text": "full " + item, "current_payloads": [ref]}
                      for item in ("NOM-000001", "NOM-000002")]
        view = self.view(self.payload_files({name: raw}, successors=successors))
        with mock.patch.object(view, "read_json", wraps=view.read_json) as reader:
            result = pipeline.load_editorial_current_inputs(view)
        self.assertEqual(sum(call.args == (name,) for call in reader.call_args_list), 1)
        self.assertEqual([value["scope"] for value in result["local_successor_payloads"]], [["NOM-000001"], ["NOM-000002"]])
        self.assertTrue(all(value["current_payloads"][0]["content"] == {"limits": ["same exact source"]}
                            for value in result["local_successor_payloads"]))

    def test_new_current_payloads_and_existing_supplemental_are_both_consumed(self):
        name, raw, critical = "build/source.json", b'[{"local_key":"source","limits":"unchanged"}]', b"Chinese critical text"
        ref = {"path": name, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw), "kind": "source_payloads"}
        successor = {"scope": ["NOM-001122"], "reports": [], "adjudication_text": "complete disposition", "current_payloads": [ref],
                     "supplemental": {"paths": {"uses": None, "sources": name, "renderings": None},
                         "bindings": [{key: value for key, value in ref.items() if key != "kind"}],
                         "counts": {"uses": 0, "sources": 1, "renderings": 0},
                         "critical_source_sha256": hashlib.sha256(critical).hexdigest().upper()}}
        result = pipeline.load_editorial_current_inputs(self.view(self.payload_files(
            {name: raw, "build/zh-critical.txt": critical}, successors=[successor])))
        payload = result["local_successor_payloads"][0]
        self.assertEqual(payload["sources"], [{"local_key": "source", "limits": "unchanged"}])
        self.assertEqual(payload["current_payloads"][0]["content"], payload["sources"])
        self.assertEqual(payload["uses"], [])
        self.assertFalse(result["formal_acceptance"])


class EditorialCurrentCloneTests(unittest.TestCase):
    """Import from a now-unavailable root; never patch ROOT or path globals."""
    current_files = EditorialCurrentConsumerTests.current_files
    tsv = staticmethod(EditorialCurrentConsumerTests.tsv)
    write = EditorialCurrentConsumerTests.write
    view = EditorialCurrentConsumerTests.view

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="editorial-current-clone-")
        self.addCleanup(self.temporary.cleanup)
        base = Path(self.temporary.name).resolve()
        self.root, self.counter = base / "clone", 0
        old_root = base / "old-checkout"
        module_path = old_root / "scripts/novel_pipeline.py"
        module_path.parent.mkdir(parents=True)
        shutil.copy2(pipeline.__file__, module_path)
        name = "_editorial_current_clone_pipeline"
        spec = importlib.util.spec_from_file_location(name, module_path)
        self.loaded = importlib.util.module_from_spec(spec)
        sys.modules[name] = self.loaded
        self.addCleanup(sys.modules.pop, name, None)
        spec.loader.exec_module(self.loaded)
        self.assertEqual(self.loaded.ROOT, old_root)
        old_root.rename(base / "retired-checkout")
        self.assertFalse(self.loaded.ROOT.exists())

    def test_combination_uses_only_relative_logical_paths_after_original_root_disappears(self):
        view = self.view(self.current_files())
        with mock.patch.object(view, "read_bytes", wraps=view.read_bytes) as reads:
            result = self.loaded.load_editorial_current_inputs(
                view, translation_members=[], metadata_present=False)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["style_guide"], "current guide\n")
        self.assertTrue(result["translation_boundary"]["complete"])
        for call in reads.call_args_list:
            self.assertIsInstance(call.args[0], str)
            self.assertFalse(Path(call.args[0]).is_absolute())
        self.assertFalse(self.loaded.ROOT.exists())

    def test_clone_missing_bindings_never_use_physical_current_files(self):
        for missing in ("data/termbase/terms.tsv", "data/nomenclature/items.tsv",
                        "data/nomenclature/manifest.json", "docs/editorial/taste-profile.md"):
            with self.subTest(missing=missing):
                files = self.current_files()
                self.write(missing, files.pop(missing))
                with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
                    self.loaded.load_editorial_current_inputs(self.view(files))

    def test_clone_table_shape_errors_do_not_depend_on_original_root(self):
        files = self.current_files()
        files["data/termbase/terms.tsv"] = b"wrong\n"
        files["data/nomenclature/items.tsv"] = b"wrong\n"
        result = self.loaded.load_editorial_current_inputs(self.view(files))
        self.assertEqual(len(result["errors"]), 2)
        self.assertTrue(all("data" in error and "header" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
