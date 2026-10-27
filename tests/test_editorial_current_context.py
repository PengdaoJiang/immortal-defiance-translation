"""One mixed reading request over the existing temporary real lock-chain fixture.

The only fixture addition is explicit existing synthetic use-key metadata, not
new literary acceptance. No real project data or model task is created.
"""
from __future__ import annotations

import contextlib
import io
import json
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline
from tests import test_editorial_current_pilot as pilot_fixture


class CurrentEditorialContextTests(unittest.TestCase):
    SELECTIONS = ("item:NOM-000001", "sample:PILOT-001", "style")

    def setUp(self):
        self.fx = pilot_fixture.CurrentPilotInputsTests(methodName="runTest")
        self.fx.setUp()
        self.addCleanup(self.fx.doCleanups)
        self.root, self.store = self.fx.root, self.fx.store
        self.store_name = self.store.relative_to(self.root).as_posix()
        self.config = self.root / "project.json"
        self.fx.base.write_json("project.json", {"editorial_store": self.store_name})

        # The old pilot fixture predates complete item-use selectors. Its two
        # synthetic records explicitly supply A/B keys; add those declarations
        # to this reading fixture only, without changing any original P/C/A.
        evidence = self.fx.loaded["evidence_view"]
        before_evidence = {name: evidence.read_bytes(name) for name in evidence.paths}
        declared = {"NOM-000001": "A" * 64, "NOM-000002": "B" * 64}

        def complete_use_metadata(manifest, files):
            logical = "data/editorial/effective-items.json"
            document = json.loads(files[logical])
            for item in document["items"]:
                uses = item["item_record"]["actual_uses"]
                records = self.fx.loaded["current_view"].read_jsonl(uses["current_use_asset"])
                key = declared[item["item_id"]]
                self.assertEqual(sum(row["association"]["source_key_sha256"] == key
                                     for row in records), 1)
                self.assertNotIn("source_key_sha256s", uses)
                uses["source_key_sha256s"] = [key]
            files[logical] = delta._encoded(document)

        self.fx.version.seal_invalid_test_version(complete_use_metadata)
        self.loaded = delta.load_editorial_version_inputs(self.root, self.store)
        self.assertEqual(before_evidence, {name: self.loaded["evidence_view"].read_bytes(name)
                                          for name in evidence.paths})

    def invoke(self, selections=None, *, single=None, default=False):
        arguments = ["editorial-current-read"]
        if not default:
            arguments += ["--editorial-store", self.store_name]
        if single is None:
            arguments += ["--context", *(self.SELECTIONS if selections is None else selections)]
        else:
            arguments += list(single)
        output, error = io.StringIO(), io.StringIO()
        with mock.patch.object(pipeline, "ROOT", self.root), \
                mock.patch.object(pipeline, "run_build", side_effect=AssertionError("must not build")), \
                mock.patch.object(pipeline, "_atomic_replace_file_set", side_effect=AssertionError("must not install")), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = pipeline.main(arguments)
        return code, output.getvalue(), error.getvalue()

    def test_mixed_cli_returns_same_complete_packets_as_single_reads(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        code, stdout, error = self.invoke()
        self.assertEqual((code, error), (0, ""))
        mixed = json.loads(stdout)
        self.assertEqual(mixed["kind"], "current-editorial-context")
        self.assertEqual(set(mixed["consumers"]), {"items", "samples", "style"})
        self.assertFalse(mixed["formal_acceptance"])
        for kind, selection in (("items", ("--item", "NOM-000001")),
                                ("samples", ("--sample", "PILOT-001")), ("style", ("--style",))):
            with self.subTest(kind=kind):
                code, stdout, error = self.invoke(single=selection)
                self.assertEqual((code, error), (0, ""))
                packet = mixed["consumers"][kind]
                self.assertEqual(packet, json.loads(stdout))
                self.assertEqual(packet["version_id"], mixed["version_id"])
                self.assertEqual(packet["pointer_sha256"], mixed["pointer_sha256"])
                self.assertEqual(packet["content_source"], "explicit-store")
        sample = mixed["consumers"]["samples"]["samples"][0]
        self.assertEqual([row["zh_critical"] for row in sample["source_paragraphs"]],
                         [self.fx.source_lines[2], self.fx.source_lines[4]])
        self.assertEqual(sample["current"]["target_segments"][0]["en"],
                         self.fx.proposal["operations"][0]["after"])
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()})

    def test_missing_selected_preparation_inputs_discard_already_read_packets(self):
        pointer = (self.store / "current.json").read_bytes()
        completed = []
        item_reader, pilot_reader = pipeline.read_current_literary_inputs, pipeline.read_current_pilot_inputs

        def read_items(*args, **kwargs):
            result = item_reader(*args, **kwargs)
            completed.append("items")
            return result

        def read_samples(*args, **kwargs):
            result = pilot_reader(*args, **kwargs)
            completed.append("samples")
            return result

        # This fixture has actual item/pilot/style chains but no TP inputs.
        # Do not manufacture a TP acceptance merely to make the request pass.
        with mock.patch.object(pipeline, "read_current_literary_inputs", side_effect=read_items), \
                mock.patch.object(pipeline, "read_current_pilot_inputs", side_effect=read_samples), \
                mock.patch.object(pipeline, "read_current_preparation_inputs",
                                  wraps=pipeline.read_current_preparation_inputs) as preparation:
            code, stdout, error = self.invoke((*self.SELECTIONS, "tp:TP-042"))
        self.assertEqual(completed, ["items", "samples"])
        preparation.assert_called_once()
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("ERROR:", error)
        self.assertEqual((self.store / "current.json").read_bytes(), pointer)
        self.assertIsNone(delta._ACTIVE_READ_SCOPE.get())

    def test_explicit_paragraphs_share_publication_keep_full_prose_and_do_not_expand_neighbors(self):
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        key = "SU-000001-P0002"
        code, stdout, error = self.invoke((*self.SELECTIONS, "paragraph:" + key), default=True)
        self.assertEqual((code, error), (0, ""))
        result = json.loads(stdout)
        packet = result["consumers"]["paragraphs"]
        for field in ("version_id", "pointer_sha256", "publication_manifest"):
            self.assertEqual(packet[field], result[field])
            self.assertTrue(all(consumer[field] == result[field] for consumer in result["consumers"].values()))
        self.assertEqual(packet["content_source"], "project-config-store")
        self.assertFalse(packet["formal_acceptance"])
        self.assertEqual(packet["coverage_kind"], "explicit-source-paragraph-IDs-only")
        self.assertEqual(packet["source_paragraphs"], [{
            "paragraph_id": key, "source_unit_id": "SU-000001", "zh_critical": self.fx.source_lines[4],
            "critical_sha256": pipeline.sha256_text(self.fx.source_lines[4]),
            "source_unit_critical_sha256": self.fx.sample["source_unit_critical_sha256"],
        }])
        source = self.loaded["current_view"].read_bytes("build/zh-critical.txt")
        self.assertEqual(packet["critical_source"],
                         {"path": "build/zh-critical.txt", "sha256": delta._sha(source), "bytes": len(source)})
        selected = pipeline.read_current_source_paragraphs(self.loaded, [key, "SU-000001-P0001"])
        self.assertEqual([row["paragraph_id"] for row in selected["source_paragraphs"]],
                         [key, "SU-000001-P0001"])
        selected["source_paragraphs"][0]["zh_critical"] = "Caller mutation"
        selected["publication_manifest"]["path"] = "not-the-manifest"
        self.assertEqual(pipeline.read_current_source_paragraphs(self.loaded, [key]),
                         {name: value for name, value in packet.items() if name != "content_source"})
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()})

    def test_paragraph_ids_require_exact_unique_existing_bounds_without_ranges(self):
        for ids in ([], "SU-000001-P0001", [None], ["SU-1-P1"], ["SU-000001-P0001 "],
                    ["SU-000001-P0001–P0002"], ["SU-000001-P0001", "SU-000001-P0001"]):
            with self.subTest(ids=ids), self.assertRaisesRegex(pipeline.PipelineError, "unique exact"):
                pipeline.read_current_source_paragraphs(self.loaded, ids)
        for key in ("SU-000000-P0001", "SU-000002-P0001", "SU-999999-P9999",
                    "SU-000001-P0000", "SU-000001-P0003"):
            with self.subTest(key=key), self.assertRaisesRegex(pipeline.PipelineError, "absent"):
                pipeline.read_current_source_paragraphs(self.loaded, [key])
        for selections in (("paragraph:SU-000001-P0001",) * 2,
                           ("paragraph:SU-1-P1",),
                           ("sample:PILOT-001", "paragraph:SU-000001-P0003")):
            with self.subTest(selections=selections):
                code, stdout, error = self.invoke(selections)
                self.assertEqual((code, stdout), (2, ""))
                self.assertIn("ERROR:", error)
                self.assertIsNone(delta._ACTIVE_READ_SCOPE.get())

    def test_paragraph_missing_binding_never_falls_back_to_present_source(self):
        path = "build/zh-critical.txt"
        self.assertTrue((self.root / path).is_file())
        original = self.loaded["current_view"]
        self.loaded["current_view"] = delta.PinnedEditorialView(self.root, [
            {"path": name, "storage_path": storage, "sha256": digest}
            for name, (storage, digest) in original._entries.items() if name != path])
        self.loaded["version_id"] = self.loaded["current_view"].version_id
        with self.assertRaisesRegex(pipeline.PipelineError, "missing frozen literary input"):
            pipeline.read_current_source_paragraphs(self.loaded, ["SU-000001-P0001"])

    def test_terminal_dependency_pointer_and_default_config_drift_emit_no_partial_json(self):
        serialize = json.dumps
        logical = "build/zh-critical.txt"
        storage, expected = self.loaded["current_view"]._entries[logical]
        targets = {"dependency": self.root / storage,
                   "pointer": self.store / "current.json", "config": self.config}
        for defect, target in targets.items():
            with self.subTest(defect=defect):
                original = target.read_bytes()
                changed = []

                def drift(value, *args, **kwargs):
                    encoded = serialize(value, *args, **kwargs)
                    if isinstance(value, dict) and value.get("kind") == "current-editorial-context":
                        self.assertEqual(set(value["consumers"]), {"items", "samples", "style", "paragraphs"})
                        self.assertFalse(changed)
                        scope = delta._ACTIVE_READ_SCOPE.get()
                        self.assertIsNotNone(scope)
                        self.assertIn((self.root, storage, expected), scope.bytes)
                        target.write_bytes(original + b" ")
                        changed.append(True)
                    return encoded

                try:
                    with mock.patch.object(pipeline.json, "dumps", side_effect=drift):
                        code, stdout, error = self.invoke(
                            (*self.SELECTIONS, "paragraph:SU-000001-P0001"), default=True)
                    self.assertEqual(changed, [True])
                    self.assertEqual(code, 2)
                    self.assertEqual(stdout, "")
                    self.assertIn({"dependency": "current consumer binding changed",
                                   "pointer": "current pointer changed",
                                   "config": "source configuration changed"}[defect], error)
                    self.assertIsNone(delta._ACTIVE_READ_SCOPE.get())
                finally:
                    target.write_bytes(original)


class CriticalParagraphBoundaryTests(unittest.TestCase):
    def test_ordinals_follow_structural_boundaries_not_printed_chapter_numbers(self):
        lines = ["第一卷 起始", "第三章 重号", "", "　　第一段完整空格。", "", "第二段。", "",
                 "第二卷 后续", "卷间说明不属章", "第三章 再次重号", "", "　　另一章。", ""]
        structure = pipeline._current_critical_structure(("\r\n".join(lines) + "\r\n").encode())
        first_hash, first = pipeline._current_critical_unit(structure, 1)
        second_hash, second = pipeline._current_critical_unit(structure, 2)
        self.assertEqual(first, [lines[3], lines[5]])
        self.assertEqual(first_hash, pipeline.sha256_text("\n".join([lines[1], *lines[3:6]])))
        self.assertEqual(second, [lines[11]])
        self.assertEqual(second_hash, pipeline.sha256_text("\n".join([lines[9], lines[11]])))


if __name__ == "__main__":
    unittest.main()
