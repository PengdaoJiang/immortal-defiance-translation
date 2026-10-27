"""Offline M2 storage bindings; no real corpus, acceptance or installation."""
import ast
import copy
import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial
from tests import test_m2_accepted_successor as successor_tests

NAME_WITNESS = p._m2_external_name_witness
SIGNED_SUCCESSOR_INPUTS = successor_tests.SIGNED_SUCCESSOR_INPUTS


class BindingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="m2-reference-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        patch = mock.patch.object(p, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)
        self.rows = []
        for index, logical in enumerate(sorted(p._m2_candidate_logical_paths())):
            storage = self.root / f"data/editorial/history/input-{index}.txt"
            storage.parent.mkdir(parents=True, exist_ok=True)
            raw = logical.encode()
            storage.write_bytes(raw)
            self.rows.append(dict(path=logical, storage_path=storage.relative_to(self.root).as_posix(),
                                  sha256=p.sha256_bytes(raw)))

    def test_complete_bindings_need_no_candidate_tree(self):
        view, paths = p._m2_candidate_file_bindings(self.rows)
        self.assertEqual(set(paths), p._m2_candidate_logical_paths())
        for row in self.rows:
            self.assertEqual(view.read_bytes(row["path"]), row["path"].encode())
        self.assertFalse((self.root / "candidate").exists())

    def test_missing_unknown_duplicate_hash_and_unsafe_storage_fail(self):
        for change in ("missing", "unknown", "duplicate", "hash", "unsafe", "missing-storage"):
            rows = copy.deepcopy(self.rows)
            if change == "missing":
                rows.pop()
            elif change == "unknown":
                rows[0]["path"] = "data/unknown.tsv"
            elif change == "duplicate":
                rows.append(rows[0])
            elif change == "hash":
                rows[0]["sha256"] = "0" * 64
            else:
                rows[0]["storage_path"] = "../outside" if change == "unsafe" else "missing"
            with self.subTest(change=change), self.assertRaises(p.PipelineError):
                p._m2_candidate_file_bindings(rows)

    def test_fake_partial_or_foreign_views_do_not_unlock_successor_validation(self):
        partial = editorial.PinnedEditorialView(self.root, self.rows[:-1])
        for view in (object(), partial):
            with self.assertRaisesRegex(p.PipelineError, "complete exact typed"):
                p.validate_nomenclature(None, "C" * 64, current_view=view, _m2_successor_candidate=True)

    def test_backing_drift_is_not_a_latest_fallback(self):
        view, paths = p._m2_candidate_file_bindings(self.rows)
        logical = self.rows[0]["path"]
        raw = view.read_bytes(logical)
        paths[logical].write_bytes(b"changed")
        self.assertEqual(view.read_bytes(logical), raw)
        with self.assertRaises(editorial.EditorialDeltaError):
            view.verify()

    def test_cli_forwards_explicit_bindings(self):
        path = self.root / "bindings.json"
        path.write_text(json.dumps(dict(bindings=self.rows)), encoding="utf-8")
        args = p.build_parser().parse_args([
            "m2-repair-assemble", "--candidate-root", str(self.root / "logical-only"),
            "--candidate-bindings", str(path), "--accepted-successor", "--dry-run"])
        report = dict(acceptance_profile=p.M2_EXTERNAL_PROFILE, dry_run=True,
                      item_count=1, snapshot_complete=True, formal_acceptance=False)
        with mock.patch.object(p, "assemble_m2_repair", return_value=report) as install, redirect_stdout(io.StringIO()):
            self.assertEqual(args.func(args), 0)
        self.assertEqual(install.call_args.kwargs["candidate_bindings"], self.rows)
        self.assertTrue(install.call_args.kwargs["accepted_successor"])


class ReferenceTransactionTests(unittest.TestCase):
    # Reuse the established isolated transaction fixture, not a real project.
    setUp = successor_tests.AcceptedTransactionTests.setUp
    assert_unchanged = successor_tests.AcceptedTransactionTests.assert_unchanged
    signed_manifest_fixture = successor_tests.AcceptedTransactionTests.signed_manifest_fixture

    def bound_fixture(self):
        old = json.loads(self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH])
        old.update(schema_version=2, source_critical_sha256="C" * 64)
        p.M2_NOMENCLATURE_SNAPSHOT_PATH.write_text(json.dumps(old), encoding="utf-8")
        self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH] = p.M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes()
        prior = p.M2_NOMENCLATURE_SNAPSHOT_PATH.parent / "history" / (
            "m2-chinese-nomenclature-snapshot-" + p.sha256_bytes(self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH]) + ".json")
        prior.write_bytes(self.originals[p.M2_NOMENCLATURE_SNAPSHOT_PATH])
        self.prior = dict(path=prior.relative_to(self.root).as_posix(), sha256=p.sha256_bytes(prior.read_bytes()))
        manifest_file = self.candidate / "nomenclature/manifest.json"
        manifest_file.write_text(json.dumps(dict(schema_version=2, acceptance_profile=p.M2_EXTERNAL_PROFILE)), encoding="utf-8")
        self.candidate_inputs[manifest_file] = manifest_file.read_bytes()
        row, _ = self.signed_manifest_fixture()
        doc = dict(schema_version=2, acceptance_profile=p.M2_EXTERNAL_PROFILE, status="captured",
                   prior_snapshot=self.prior, source_critical_sha256="C" * 64,
                   chinese_projection_sha256="B" * 64, screening_sha256="C" * 64)
        subject = p.governed_subject_sha256(doc)
        input_path, output_path, producer_path = [self.root / name for name in ("input.json", "output.json", "producer.json")]
        manifest = json.loads(input_path.read_bytes())
        manifest["subject_sha256"] = subject
        self.bindings, storage_paths = [], {}
        for index, logical in enumerate(sorted(p._m2_candidate_logical_paths())):
            source = self.candidate / ("task-receipts.tsv" if logical == "data/governance/task-receipts.tsv" else logical.removeprefix("data/"))
            destination = self.root / f"data/nomenclature/discovery/attempts/frozen/input-{index}.tsv"
            destination.parent.mkdir(parents=True, exist_ok=True)
            source.rename(destination)
            storage_paths[source] = destination
            self.bindings.append(dict(path=logical, storage_path=destination.relative_to(self.root).as_posix(),
                                      sha256=p.sha256_bytes(destination.read_bytes())))
        for entry in manifest["candidate_files"]:
            entry["storage_path"] = storage_paths[self.root / entry["path"]].relative_to(self.root).as_posix()
        input_path.write_text(json.dumps(manifest), encoding="utf-8")
        output_path.write_text(json.dumps(dict(files=manifest["candidate_files"])), encoding="utf-8")
        ref = lambda path: dict(path=path.relative_to(self.root).as_posix(), sha256=p.sha256_bytes(path.read_bytes()))
        producer = json.loads(producer_path.read_bytes())
        producer.update(subject_sha256=subject, chinese_projection_sha256=doc["chinese_projection_sha256"],
                        screening_sha256=doc["screening_sha256"], input_manifest=ref(input_path),
                        candidate_output_locks=ref(output_path))
        producer_path.write_text(json.dumps(producer), encoding="utf-8")
        row.update(input_sha256=ref(input_path)["sha256"], output_sha256=ref(producer_path)["sha256"])
        self.new[0].update(row)
        registry = storage_paths[self.candidate / "task-receipts.tsv"]
        rows = copy.deepcopy(self.old_rows)
        for before in rows:
            before.update(status="superseded", notes="exact local successor")
        rows.extend(self.new)
        registry.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows), encoding="utf-8")
        next(r for r in self.bindings if r["path"] == "data/governance/task-receipts.tsv")["sha256"] = p.sha256_bytes(registry.read_bytes())
        self.report["external_screening"]["prior_snapshot"] = self.prior
        for folder in (self.candidate / "nomenclature", self.candidate / "research", self.candidate):
            folder.rmdir()  # Empty, fixture-owned directories only.
        self.row, self.doc = row, doc
        self.storage_paths = storage_paths

    def run_bound(self, *, dry_run=False, public=False):
        with mock.patch.object(p, "_m2_signed_successor_inputs", side_effect=SIGNED_SUCCESSOR_INPUTS), \
                mock.patch.object(p, "m2_nomenclature_snapshot_document", side_effect=lambda *a: dict(self.doc)):
            function = p.assemble_m2_repair if public else p._assemble_m2_external_repair
            return function(self.candidate, captured_at="2026-10-18T01:00:00Z", dry_run=dry_run,
                            accepted_successor=True, candidate_bindings=self.bindings)

    def test_public_dry_run_needs_no_tree_and_writes_nothing(self):
        self.bound_fixture()
        with mock.patch.object(p, "_atomic_replace_file_set") as commit:
            result = self.run_bound(dry_run=True, public=True)
        commit.assert_not_called()
        self.assertEqual(result["formal_write_count"], 11)  # Includes this fixture's v2 manifest.
        self.assertFalse(self.candidate.exists())
        self.assert_unchanged()

    def test_installed_evidence_and_name_witness_survive_without_candidate_tree(self):
        self.bound_fixture()
        result = self.run_bound()
        self.assertTrue(result["formal_acceptance"])
        self.assertFalse(self.candidate.exists())
        snapshot = json.loads(p.M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes())
        receipts = p.validate_task_receipts()
        with mock.patch.object(p, "_m2_signed_successor_inputs", side_effect=SIGNED_SUCCESSOR_INPUTS), \
                mock.patch.object(p, "validate_codex_artifact_receipts", return_value=dict(errors=[], receipt_chain_accepted=True)):
            originals, candidates = p._m2_accepted_successor_evidence(snapshot, receipts)
            names = NAME_WITNESS(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts)
        self.assertEqual(originals, self.originals)
        self.assertEqual(candidates, self.candidate_inputs)
        self.assertEqual(names[0]["literal_elements"], "new Chinese")
        self.assertEqual(names[0]["pinyin_form"], "")  # Original M2 witness, not the M3-spliced live NAME.

    def test_unsigned_storage_override_is_rejected_even_with_same_bytes(self):
        self.bound_fixture()
        row = next(r for r in self.bindings if r["path"] == "data/nomenclature/items.tsv")
        copy_path = self.root / "unrelated.tsv"
        copy_path.write_bytes((self.root / row["storage_path"]).read_bytes())
        row["storage_path"] = copy_path.relative_to(self.root).as_posix()
        with self.assertRaisesRegex(p.PipelineError, "P-signed original"):
            self.run_bound()
        self.assert_unchanged()

    def test_wrong_signed_root_or_producer_still_fails(self):
        self.bound_fixture()
        for row, root in ((self.row, self.root / "other-root"), ({**self.row, "task_id": "wrong"}, self.candidate)):
            with self.assertRaisesRegex(p.PipelineError, "literary P/input/root"):
                SIGNED_SUCCESSOR_INPUTS(row, self.doc, root)

    def test_signed_candidate_storage_cannot_escape(self):
        with self.assertRaisesRegex(p.PipelineError, "unsafe"):
            p._m2_candidate_reference(dict(path="logical/items.tsv", storage_path="../outside", sha256="A" * 64))

    def test_bound_english_guard_preserves_current_english_and_rejects_new_names(self):
        self.bound_fixture()
        view, _ = p._m2_candidate_file_bindings(self.bindings)
        errors = []
        tables = {name: p._load_nomenclature_table(name, errors, current_view=view)
                  for name in p.NOMENCLATURE_TABLE_SCHEMAS}
        self.assertEqual(errors, [])
        with mock.patch.object(p, "_m2_external_english_permission", return_value=True):
            p._m2_successor_candidate_english(self.candidate / "nomenclature", tables,
                                            p.M2_NOMENCLATURE_SNAPSHOT_PATH, current_view=view)
            tables["name-analysis"][0]["pinyin_form"] = "new English"
            with self.assertRaisesRegex(p.PipelineError, "English NAME"):
                p._m2_successor_candidate_english(self.candidate / "nomenclature", tables,
                                                p.M2_NOMENCLATURE_SNAPSHOT_PATH, current_view=view)

    def test_binding_drift_during_commit_rolls_back(self):
        self.bound_fixture()
        backing = self.root / next(r["storage_path"] for r in self.bindings if r["path"] == "data/nomenclature/items.tsv")
        real_commit = p._atomic_replace_file_set
        def commit(payloads, *, verify):
            def after():
                backing.write_bytes(b"concurrent drift")
                verify()
            real_commit(payloads, verify=after)
        with mock.patch.object(p, "_atomic_replace_file_set", side_effect=commit), \
                self.assertRaises(editorial.EditorialDeltaError):
            self.run_bound()
        self.assert_unchanged()

    def test_deferred_scope_rejects_before_installation(self):
        self.bound_fixture()
        with editorial._editorial_read_scope(self.root), mock.patch.object(p, "_atomic_replace_file_set") as commit:
            with self.assertRaisesRegex(p.PipelineError, "deferred read-only"):
                self.run_bound()
        commit.assert_not_called()


class ActualValidatorTests(unittest.TestCase):
    def test_bound_candidate_and_legacy_directory_have_identical_valid_report(self):
        # Reuse only the established synthetic fixture class, avoiding its
        # module-level creation of a build test directory.
        root = Path(__file__).resolve().parents[1]
        source = ast.parse((root / "tests/test_m2_external_route.py").read_text(encoding="utf-8"))
        fixture = next(node for node in source.body if isinstance(node, ast.ClassDef) and node.name == "ExternalFixture")
        namespace = dict(p=p, Path=Path, json=json, csv=csv, copy=copy,
                         TASKS=[f"{n}" * 8 + "-" + f"{n}" * 4 + "-" + f"{n}" * 4 + "-" + f"{n}" * 4 + "-" + f"{n}" * 12 for n in (1, 2, 3)])
        exec(compile(ast.Module(body=[fixture], type_ignores=[]), "existing-external-fixture", "exec"), namespace)
        with tempfile.TemporaryDirectory(prefix="m2-real-validator-") as temporary:
            temp_root = Path(temporary).resolve()
            fx = namespace["ExternalFixture"](temp_root)
            values = dict(ROOT=temp_root, NOMENCLATURE_DIR=fx.nom, NOMENCLATURE_MANIFEST_PATH=fx.nom / "manifest.json",
                          M2_EXTERNAL_INPUT_LOCKS=tuple(fx.locks), M2_EXTERNAL_TP_COUNT=1, M2_EXTERNAL_TP_CRITICAL=fx.critical,
                          TASK_RECEIPTS_PATH=fx.registry, M2_NOMENCLATURE_SNAPSHOT_PATH=fx.snapshot,
                          RESEARCH_SOURCES_PATH=fx.sources, TERMBASE_DIR=fx.terms,
                          ISSUE_SCOPES_PATH=temp_root / "data/editorial/issue-scopes.tsv")
            with mock.patch.multiple(p, **values), mock.patch.object(p._pipeline_governance, "ROOT", temp_root):
                fx.project()
                candidate = temp_root / "logical-candidate"
                rows = []
                for index, logical in enumerate(sorted(p._m2_candidate_logical_paths())):
                    relative = "task-receipts.tsv" if logical == "data/governance/task-receipts.tsv" else logical.removeprefix("data/")
                    path = candidate / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes((temp_root / logical).read_bytes())
                    destination = temp_root / f"data/editorial/history/exact-{index}.tsv"
                    rows.append(dict(path=logical, storage_path=destination.relative_to(temp_root).as_posix(),
                                     sha256=p.sha256_bytes(path.read_bytes())))
                options = dict(nomenclature_dir=candidate / "nomenclature", research_sources_path=candidate / "research/sources.tsv",
                               receipt_path=candidate / "task-receipts.tsv", termbase_dir=fx.terms,
                               required_seed_forms=set(), m2_snapshot_path=fx.snapshot,
                               _chinese_only=True, _m2_successor_candidate=True)
                with mock.patch.object(p, "_m2_external_english_permission", return_value=True), \
                        mock.patch.object(p, "_m2_external_name_witness", return_value=[]):
                    before = p.validate_nomenclature(fx.corpus, fx.critical, **options)
                    self.assertTrue(before["valid"], before["errors"])
                    for row in rows:
                        relative = "task-receipts.tsv" if row["path"] == "data/governance/task-receipts.tsv" else row["path"].removeprefix("data/")
                        destination = temp_root / row["storage_path"]
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        (candidate / relative).rename(destination)
                    for folder in (candidate / "nomenclature", candidate / "research", candidate):
                        folder.rmdir()
                    view, paths = p._m2_candidate_file_bindings(rows)
                    options.update(current_view=view, manifest_path=paths["data/nomenclature/manifest.json"],
                                   coverage_path=paths["data/nomenclature/n0-inventory-coverage.tsv"],
                                   research_sources_path=paths["data/research/sources.tsv"], receipt_path=paths["data/governance/task-receipts.tsv"])
                    after = p.validate_nomenclature(fx.corpus, fx.critical, **options)
                    self.assertEqual(after, before)
                    self.assertFalse(candidate.exists())


if __name__ == "__main__":
    unittest.main()
