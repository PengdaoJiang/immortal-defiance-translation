"""Offline candidate regressions; no formal install, index write, or corpus build."""
from __future__ import annotations

import ast
import copy
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as live
from scripts.editorial_delta import EditorialDeltaError
from scripts import editorial_delta as editorial
from m3_reference_input_candidate import candidate_source


def load_candidate():
    name = "scripts._m3_reference_input_candidate"
    module = types.ModuleType(name)
    module.__file__ = str(ROOT / "scripts/novel_pipeline.py")
    module.__package__ = "scripts"
    sys.modules[name] = module
    exec(compile(candidate_source()[1], module.__file__, "exec"), module.__dict__)
    return module


p = load_candidate()


def logical_paths():
    return ["data/nomenclature/manifest.json", "data/nomenclature/n0-inventory-coverage.tsv",
            "data/research/sources.tsv", *[f"data/nomenclature/{n}.tsv" for n in p.NOMENCLATURE_TABLE_SCHEMAS],
            *[f"data/termbase/{n}.tsv" for n in p.TERMBASE_TABLE_SCHEMAS]]


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


class BindingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-reference-", dir=HERE)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        patch = mock.patch.object(p, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)
        self.rows = []
        for index, logical in enumerate(logical_paths()):
            storage = f"frozen-inputs/input-{index}.dat"
            path = self.root / storage
            path.parent.mkdir(exist_ok=True)
            raw = (logical + "\n").encode()
            path.write_bytes(raw)
            self.rows.append({"path": logical, "storage_path": storage, "sha256": digest(raw)})

    def test_full_logical_inputs_need_no_candidate_tree_or_links(self):
        view, paths = p._m3_candidate_file_bindings(self.rows)
        self.assertFalse((self.root / "data").exists())
        self.assertEqual(len(paths), 15)
        for row in self.rows:
            self.assertEqual(view.read_bytes(row["path"]), (row["path"] + "\n").encode())
        view.verify()

    def test_missing_binding_never_falls_back(self):
        with self.assertRaisesRegex(p.PipelineError, "complete exact"):
            p._m3_candidate_file_bindings(self.rows[:-1])

    def test_wrong_hash_missing_storage_and_duplicate_fail(self):
        wrong = copy.deepcopy(self.rows)
        wrong[0]["sha256"] = "0" * 64
        with self.assertRaises(p.PipelineError):
            p._m3_candidate_file_bindings(wrong)
        wrong[0]["storage_path"] = "frozen-inputs/does-not-exist"
        with self.assertRaises(p.PipelineError):
            p._m3_candidate_file_bindings(wrong)
        with self.assertRaises(p.PipelineError):
            p._m3_candidate_file_bindings([*self.rows, self.rows[0]])

    def test_unsafe_storage_and_unknown_logical_input_fail(self):
        for path in ("../outside", "C:/outside", "/outside", "frozen-inputs/../input-0.dat"):
            wrong = copy.deepcopy(self.rows)
            wrong[0]["storage_path"] = path
            with self.subTest(path=path), self.assertRaises(p.PipelineError):
                p._m3_candidate_file_bindings(wrong)
        wrong = copy.deepcopy(self.rows)
        wrong[0]["path"] = "data/editorial/patches.json"
        with self.assertRaisesRegex(p.PipelineError, "complete exact"):
            p._m3_candidate_file_bindings(wrong)

    def test_later_mutation_is_rejected_not_latest(self):
        view, paths = p._m3_candidate_file_bindings(self.rows)
        old = view.read_bytes(self.rows[0]["path"])
        paths[self.rows[0]["path"]].write_bytes(b"changed")
        self.assertEqual(view.read_bytes(self.rows[0]["path"]), old)
        with self.assertRaises(EditorialDeltaError):
            view.verify()

    def test_two_bound_views_and_live_table_do_not_share_wrong_cache(self):
        logical = "data/nomenclature/items.tsv"
        header = p.NOMENCLATURE_TABLE_SCHEMAS["items"]

        def raw(identifier):
            row = {key: "" for key in header}
            row["item_id"] = identifier
            return ("\t".join(header) + "\n" + "\t".join(row[key] for key in header) + "\n").encode()

        first = next(r for r in self.rows if r["path"] == logical)
        (self.root / first["storage_path"]).write_bytes(raw("NOM-000001"))
        first["sha256"] = digest(raw("NOM-000001"))
        second_rows = copy.deepcopy(self.rows)
        second = next(r for r in second_rows if r["path"] == logical)
        second.update(storage_path="frozen-inputs/second-items.tsv", sha256=digest(raw("NOM-000002")))
        (self.root / second["storage_path"]).write_bytes(raw("NOM-000002"))
        live_path = self.root / logical
        live_path.parent.mkdir(parents=True)
        live_path.write_bytes(raw("NOM-000003"))
        with editorial._editorial_read_scope(self.root), p._pipeline_governance.receipt_validation_context():
            a, _ = p._m3_candidate_file_bindings(self.rows)
            b, _ = p._m3_candidate_file_bindings(second_rows)
            self.assertNotEqual(a.version_id, b.version_id)
            for view, expected in ((a, "NOM-000001"), (b, "NOM-000002"), (None, "NOM-000003"), (a, "NOM-000001")):
                errors = []
                result = p._load_nomenclature_table("items", errors, nomenclature_dir=live_path.parent,
                            **({"current_view": view} if view else {}))
                self.assertEqual(errors, [])
                self.assertEqual(result[0]["item_id"], expected)


class AssemblyWiringTests(unittest.TestCase):
    """Existing acceptance functions are mocked only for offline wiring checks.

    This fixture cannot produce acceptance. The actual write function is never
    called; the inherited chain fixture comes from the existing test suite.
    """
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="m3-reference-wiring-", dir=HERE)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.candidate = self.root / "candidate"
        spec = importlib.util.spec_from_file_location("existing_m3_successor_fixtures", ROOT / "tests/test_m3_successor.py")
        fixture = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fixture)
        self.chain = fixture.chain(70, "M3", "M3-N2N4-A")
        self.bindings = []
        for logical in logical_paths():
            source = self.root / logical
            source.parent.mkdir(parents=True, exist_ok=True)
            if logical.endswith("manifest.json"):
                raw = b"{}\n"
            elif logical.startswith("data/nomenclature/") and Path(logical).stem in p.NOMENCLATURE_TABLE_SCHEMAS:
                raw = ("\t".join(p.NOMENCLATURE_TABLE_SCHEMAS[Path(logical).stem]) + "\n").encode()
            elif logical.startswith("data/termbase/"):
                raw = ("\t".join(p.TERMBASE_TABLE_SCHEMAS[Path(logical).stem]) + "\n").encode()
            else:
                raw = b"fixture\n"
            source.write_bytes(raw)
            candidate = self.candidate / logical.removeprefix("data/")
            candidate.parent.mkdir(parents=True, exist_ok=True)
            candidate.write_bytes(raw)
            self.bindings.append({"path": logical, "storage_path": logical, "sha256": digest(raw)})
        self.registry = self.root / "data/governance/task-receipts.tsv"
        self.registry.parent.mkdir(parents=True)
        self.registry.write_bytes(b"old fixture registry")
        snapshot = self.root / "data/editorial/m2-chinese-nomenclature-snapshot.json"
        snapshot.parent.mkdir(parents=True)
        snapshot.write_text(json.dumps({"schema_version": 1, "chinese_projection_sha256": "A" * 64}), encoding="utf-8")
        report = {"valid": True, "english_naming_complete": True, "canonical_promotion_complete": True,
                  "accepted_m3_batches": 1, "m3_batch_total": 1, "chinese_projection_sha256": "A" * 64,
                  "errors": []}
        self.reports = [copy.deepcopy(report) for _ in range(3)]
        self.captured = None
        self.real_transaction = p._atomic_replace_file_set

        def temporary_registry(text, **kwargs):
            target = self.root / "temporary-receipts.tsv"
            target.write_text(text, encoding="utf-8")
            return target

        def no_write(payloads, *, verify):
            self.captured = payloads
            verify()

        patches = [mock.patch.multiple(p, ROOT=self.root,
                    NOMENCLATURE_DIR=self.root / "data/nomenclature", TERMBASE_DIR=self.root / "data/termbase",
                    RESEARCH_SOURCES_PATH=self.root / "data/research/sources.tsv",
                    NOMENCLATURE_MANIFEST_PATH=self.root / "data/nomenclature/manifest.json",
                    N0_INVENTORY_COVERAGE_PATH=self.root / "data/nomenclature/n0-inventory-coverage.tsv",
                    M2_NOMENCLATURE_SNAPSHOT_PATH=snapshot),
                   mock.patch.object(p, "_current_corpus_for_assembly", return_value=({}, "", [], [], object(), "B" * 64)),
                   mock.patch.object(p, "validate_nomenclature", side_effect=lambda *a, **k: self.reports.pop(0)),
                   mock.patch.object(p, "validate_m2_nomenclature_snapshot", return_value={"valid": True, "complete": True}),
                   mock.patch.object(p, "_prepare_m3_receipt_merge", return_value=("new fixture registry", self.chain)),
                   mock.patch.object(p, "_temporary_receipt_registry", side_effect=temporary_registry),
                   mock.patch.object(p, "validate_task_receipts", return_value={"valid": True, "by_id": {r["receipt_id"]: r for r in self.chain}}),
                   mock.patch.object(p, "_validate_m3_accepted_scope_uniqueness"),
                   mock.patch.object(p, "m3_n2n4_batches", return_value=[{"batch_id": "M3-N2N4-A"}]),
                   mock.patch.object(p, "validate_termbase", return_value={"valid": True}),
                   mock.patch.object(p, "_atomic_replace_file_set", side_effect=no_write)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def call(self, *, references=True):
        return p.assemble_m3_naming_system(self.candidate, registry_path=self.registry,
                    **({"candidate_bindings": self.bindings} if references else {}))

    def test_binding_mode_preserves_full_validation_and_omits_same_byte_writes(self):
        before = self.registry.read_bytes()
        result = self.call()
        self.assertEqual(result["formal_write_count"], 1)
        self.assertEqual(set(self.captured), {self.registry})
        self.assertEqual(p.validate_nomenclature.call_count, 3)
        self.assertEqual(p.validate_termbase.call_count, 2)
        self.assertEqual(self.registry.read_bytes(), before)

    def test_legacy_full_directory_mode_still_works_without_view(self):
        result = self.call(references=False)
        self.assertEqual(result["formal_write_count"], 1)
        for call in p.validate_nomenclature.call_args_list:
            self.assertNotIn("current_view", call.kwargs)

    def test_installation_rejects_deferred_read_scope_before_any_writes(self):
        for references in (True, False):
            with self.subTest(references=references), editorial._editorial_read_scope(self.root):
                with self.assertRaisesRegex(p.PipelineError, "deferred read-only scope"):
                    self.call(references=references)
        p._atomic_replace_file_set.assert_not_called()
        p._current_corpus_for_assembly.assert_not_called()

    def test_normal_transaction_rolls_back_on_post_write_binding_drift(self):
        original_registry = self.registry.read_bytes()
        changed_input = self.root / self.bindings[1]["storage_path"]

        def transaction(payloads, *, verify):
            def post_write_drift():
                self.assertEqual(self.registry.read_bytes(), b"new fixture registry")
                changed_input.write_bytes(b"external drift after staging")
                verify()
            # Original transaction implementation, only disposable fixture paths.
            self.real_transaction(payloads, verify=post_write_drift)

        p._atomic_replace_file_set.side_effect = transaction
        with self.assertRaises(EditorialDeltaError):
            self.call()
        self.assertEqual(self.registry.read_bytes(), original_registry)

    def test_invalid_candidate_does_not_write(self):
        self.reports[1]["valid"] = False
        with self.assertRaisesRegex(p.PipelineError, "complete N2-N4"):
            self.call()
        self.assertIsNone(self.captured)

    def test_changed_chinese_projection_still_fails(self):
        self.reports[1]["chinese_projection_sha256"] = "C" * 64
        with self.assertRaisesRegex(p.PipelineError, "frozen M2 Chinese projection"):
            self.call()
        self.assertIsNone(self.captured)

    def test_invalid_termbase_still_fails(self):
        p.validate_termbase.return_value = {"valid": False, "errors": ["fixture rejection"]}
        with self.assertRaisesRegex(p.PipelineError, "termbase failed"):
            self.call()
        self.assertIsNone(self.captured)

    def test_incomplete_chain_coverage_still_fails(self):
        p.m3_n2n4_batches.return_value = [{"batch_id": "M3-N2N4-MISSING"}]
        with self.assertRaisesRegex(p.PipelineError, "complete declared package"):
            self.call()
        self.assertIsNone(self.captured)

    def test_changed_source_after_validation_fails_before_write(self):
        def validate_then_change(*args, **kwargs):
            if kwargs.get("current_view") is not None:
                (self.root / self.bindings[1]["storage_path"]).write_bytes(b"drift")
            return {"valid": True}
        p.validate_termbase.side_effect = validate_then_change
        with self.assertRaises(EditorialDeltaError):
            self.call()
        self.assertIsNone(self.captured)


class ActualReadEquivalenceTests(unittest.TestCase):
    def test_actual_validator_equivalence_with_existing_external_fixture(self):
        # Extract the existing fixture class only: avoid its module-level test
        # directory creation, and never fabricate new editorial identities.
        source = (ROOT / "tests/test_m2_external_route.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        fixture_class = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "ExternalFixture")
        namespace = {"p": p, "Path": Path, "json": json, "csv": csv, "copy": copy}
        exec(compile(ast.Module(body=[fixture_class], type_ignores=[]), "existing-external-fixture", "exec"), namespace)
        with tempfile.TemporaryDirectory(prefix="m3-real-validator-", dir=HERE) as temporary:
            root = Path(temporary).resolve()
            with mock.patch.object(p, "ROOT", root):
                fx = namespace["ExternalFixture"](root)
                before = fx.validate()
                storage = root / "frozen-inputs"
                storage.mkdir()
                rows = []
                for index, logical in enumerate(logical_paths()):
                    path = root / logical
                    raw = path.read_bytes()
                    if logical.startswith(("data/nomenclature/", "data/termbase/")) and path.stem in {*p.NOMENCLATURE_TABLE_SCHEMAS, *p.TERMBASE_TABLE_SCHEMAS}:
                        destination = storage / f"{index}.tsv"
                        path.rename(destination)
                    else:
                        destination = path
                    rows.append({"path": logical, "storage_path": destination.relative_to(root).as_posix(), "sha256": digest(raw)})
                view, paths = p._m3_candidate_file_bindings(rows)
                after = p.validate_nomenclature(fx.corpus, fx.critical, nomenclature_dir=fx.nom,
                        research_sources_path=fx.sources, receipt_path=fx.registry, termbase_dir=fx.terms,
                        required_seed_forms=set(), m2_snapshot_path=fx.snapshot, current_view=view)
                self.assertEqual(after, before)
                self.assertFalse((fx.nom / "items.tsv").exists())
                view.verify()

    def test_real_fifteen_file_candidate_uses_exact_unchanged_inputs(self):
        candidate = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-candidate-20261022/candidate-root/data"
        frozen = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/final-combination-20261022/install-ready"
        frozen_lock = frozen / "output-locks.json"
        lock_raw = frozen_lock.read_bytes()
        self.assertEqual(digest(lock_raw), "EAA84250A512B4C716B0272367BD0580743D1A9315604E8B0AE73379B28245B8")
        locked = {r["path"]: r for r in json.loads(lock_raw)["files"]}
        rows, expected, inherited, changed = [], {}, [], []
        for logical in logical_paths():
            physical = candidate / logical.removeprefix("data/")
            raw = physical.read_bytes()
            expected[logical] = raw
            historical = frozen / logical
            original_ref = locked[historical.relative_to(ROOT).as_posix()]
            original_raw = historical.read_bytes()
            self.assertEqual(digest(original_raw), original_ref["sha256"])
            self.assertEqual(len(original_raw), original_ref["bytes"])
            same = original_raw == raw
            storage = historical if same else physical
            (inherited if same else changed).append(logical)
            rows.append({"path": logical, "storage_path": storage.relative_to(ROOT).as_posix(), "sha256": digest(raw)})
        view, paths = p._m3_candidate_file_bindings(rows)
        forbidden = {candidate / name.removeprefix("data/") for name in inherited}
        forbidden.update(ROOT / name for name in logical_paths())
        original_read, original_open = Path.read_bytes, Path.open

        def read(path):
            if path in forbidden:
                raise AssertionError("mutable formal files and unchanged copied candidate must not be read")
            return original_read(path)

        def opened(path, *args, **kwargs):
            if path in forbidden:
                raise AssertionError("mutable formal files and unchanged copied candidate must not be opened")
            return original_open(path, *args, **kwargs)

        with mock.patch.object(Path, "read_bytes", read), mock.patch.object(Path, "open", opened):
            for logical, raw in expected.items():
                self.assertEqual(view.read_bytes(logical), raw)
            for name in p.NOMENCLATURE_TABLE_SCHEMAS:
                errors = []
                actual = p._load_nomenclature_table(name, errors, current_view=view)
                self.assertEqual(errors, [])
                reference = list(__import__("csv").DictReader(__import__("io").StringIO(expected[f"data/nomenclature/{name}.tsv"].decode()), delimiter="\t"))
                self.assertEqual([{k:v for k,v in row.items() if k != "_line_number"} for row in actual], reference)
            for name in p.TERMBASE_TABLE_SCHEMAS:
                errors = []
                actual = p._load_termbase_table(candidate / "termbase", name, errors, current_view=view)
                self.assertEqual(errors, [])
                self.assertEqual(len(actual), len(expected[f"data/termbase/{name}.tsv"].splitlines()) - 1)
            view.verify()
        self.assertEqual(len(rows), 15)
        print(json.dumps({"scope": "read-only current real candidate; not literary acceptance or installation",
                          "logical_files": len(rows), "unchanged_references": len(inherited), "changed_files": len(changed),
                          "unchanged_bytes_not_copied": sum(len(expected[n]) for n in inherited),
                          "frozen_source": frozen.relative_to(ROOT).as_posix(), "frozen_output_lock_sha256": digest(lock_raw),
                          "changed": changed}, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
