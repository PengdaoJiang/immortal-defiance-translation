"""Isolated candidate regression; does not edit or enable production code."""
from __future__ import annotations

from collections import Counter
import difflib
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts import pipeline_governance as original_governance
from scripts.editorial_delta import EditorialDeltaError, PinnedEditorialView
from tests import test_pipeline_governance_selected as selected_fixture

OLD = '''def validate_task_receipts(
    receipt_path: Path | None = None,
    *,
    workspace_root: Path | None = None,
) -> dict[str, Any]:
    """Run the full validator, or reuse its private fixed-input scope result."""
    scope = _active_receipt_context()
'''
NEW = '''def validate_task_receipts(
    receipt_path: Path | None = None,
    *,
    workspace_root: Path | None = None,
    byte_reader: Callable[[str], bytes] | None = None,
) -> dict[str, Any]:
    """Run full output validation, optionally from exact frozen bindings.

    A byte_reader is the sole source for the registry and every output. Its
    owner must verify the frozen bindings before exposing the result. It never
    shares the live-file context cache; the default live behavior is unchanged.
    """
    if byte_reader is not None:
        if not callable(byte_reader):
            raise ValueError("receipt byte_reader must be callable")
        return _validate_task_receipts_uncached(
            receipt_path, workspace_root=workspace_root, byte_reader=byte_reader,
        )
    scope = _active_receipt_context()
'''


def candidate_module():
    path = ROOT / "scripts/pipeline_governance.py"
    source = path.read_text(encoding="utf-8")
    if source.count(OLD) != 1:
        raise RuntimeError("production source changed; rebase this candidate first")
    revised = source.replace(OLD, NEW, 1)
    module = ModuleType("isolated_full_receipt_reader_candidate")
    module.__file__ = str(path)
    exec(compile(revised, str(path) + " [isolated candidate]", "exec"), module.__dict__)
    patch = "".join(difflib.unified_diff(
        source.splitlines(keepends=True), revised.splitlines(keepends=True),
        fromfile="a/scripts/pipeline_governance.py", tofile="b/scripts/pipeline_governance.py",
    ))
    return module, patch


candidate, PATCH = candidate_module()


class FullReceiptReaderTests(unittest.TestCase):
    def setUp(self):
        # Existing six-receipt/two-chain fixture, not new literary evidence.
        selected_fixture.SelectedReceiptTests.setUp(self)

    def report(self, reader=None):
        return candidate.validate_task_receipts(
            self.registry, workspace_root=self.root, byte_reader=reader)

    def frozen(self, *, remove_originals=False):
        names = [self.registry.relative_to(self.root).as_posix()]
        names += [row["output_path"] for row in self.rows]
        bindings = []
        for name in names:
            path = self.root / name
            raw = path.read_bytes()
            digest = original_governance._sha256_bytes(raw)
            storage = f"build/test-frozen/{digest}.blob"
            target = self.root / storage
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.write_bytes(raw)
            self.assertEqual(target.read_bytes(), raw)
            bindings.append({"path": name, "storage_path": storage, "sha256": digest})
        if remove_originals:
            for name in names:
                (self.root / name).unlink()
        return PinnedEditorialView(self.root, bindings), bindings

    def test_all_six_outputs_read_after_original_paths_are_deleted(self):
        baseline = self.report()
        view, bindings = self.frozen(remove_originals=True)
        counts = Counter()
        def read(name):
            counts[name] += 1
            return view.read_bytes(name)
        result = self.report(read)
        view.verify()
        self.assertEqual(result, baseline)
        self.assertEqual(result["receipt_count"], 6)
        self.assertEqual(result["accepted_chains"], 2)
        self.assertNotIn("output_scope", result)
        self.assertEqual(counts, Counter({row["path"]: 1 for row in bindings}))
        self.assertTrue(all(not (self.root / row["path"]).exists() for row in bindings))

    def test_missing_binding_does_not_fall_back_to_intact_original(self):
        _, bindings = self.frozen()
        for removed in range(len(bindings)):
            with self.subTest(removed=removed):
                view = PinnedEditorialView(self.root, bindings[:removed] + bindings[removed + 1:])
                with self.assertRaisesRegex(EditorialDeltaError, "undeclared"):
                    self.report(view.read_bytes)

    def test_wrong_physical_hash_for_each_binding_fails(self):
        _, bindings = self.frozen(remove_originals=True)
        for binding in bindings:
            with self.subTest(path=binding["path"]):
                path = self.root / binding["storage_path"]
                raw = path.read_bytes()
                try:
                    path.write_bytes(raw + b" drift")
                    view = PinnedEditorialView(self.root, bindings)
                    with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
                        self.report(view.read_bytes)
                finally:
                    path.write_bytes(raw)

    def test_receipt_declared_hash_still_rejects_rehashed_bad_output(self):
        for row in self.rows:
            with self.subTest(role=row["role"], receipt=row["receipt_id"]):
                path = self.root / row["output_path"]
                before = path.read_bytes()
                try:
                    path.write_bytes(before + b" rehashed but not reviewed")
                    view, _ = self.frozen()
                    result = self.report(view.read_bytes)
                    self.assertFalse(result["valid"])
                    self.assertIn("has drifted", "\n".join(result["errors"]))
                finally:
                    path.write_bytes(before)

    def test_frozen_calls_never_reuse_an_existing_live_context_result(self):
        with candidate.receipt_validation_context():
            self.assertTrue(self.report()["valid"])
            view, _ = self.frozen()
            raw_registry = view.read_bytes(self.registry.relative_to(self.root))
            original_id = self.rows[0]["task_id"].encode()
            def altered(name):
                if name == self.registry.relative_to(self.root).as_posix():
                    return raw_registry.replace(original_id, b"not a canonical task", 1)
                return view.read_bytes(name)
            self.assertFalse(self.report(altered)["valid"])
            self.assertTrue(self.report(view.read_bytes)["valid"])
            view.verify()

    def test_owner_verify_detects_postread_drift_not_live_scope(self):
        view, bindings = self.frozen(remove_originals=True)
        with candidate.receipt_validation_context():
            scope = candidate._active_receipt_context()
            self.assertTrue(self.report(view.read_bytes)["valid"])
            self.assertEqual(scope.results, {})
            self.assertEqual(scope.locks, {})
            target = self.root / bindings[-1]["storage_path"]
            target.write_bytes(target.read_bytes() + b" changed after read")
        with self.assertRaisesRegex(EditorialDeltaError, "binding changed"):
            view.verify()

    def test_registry_identity_and_chain_edges_are_still_checked(self):
        for field, value, fragment in (
            ("task_id", "not a canonical task", "canonical"),
            ("input_sha256", "0" * 64, "breaks the chain"),
        ):
            original = self.rows[4][field]
            try:
                self.rows[4][field] = value
                self.workspace._write_registry()
                view, _ = self.frozen()
                report = self.report(view.read_bytes)
                self.assertFalse(report["valid"])
                self.assertIn(fragment, "\n".join(report["errors"]))
            finally:
                self.rows[4][field] = original
                self.workspace._write_registry()
        self.rows[2]["task_id"] = self.rows[0]["task_id"]
        self.workspace._write_registry()
        view, _ = self.frozen()
        report = self.report(view.read_bytes)
        errors = candidate.validate_receipt_chain(
            report, **self.selected.artifact_fields(), stage="M2", scope_id="PROJECT",
            subject_sha256="A" * 64)
        self.assertIn("distinct Codex tasks", "\n".join(errors))

    def test_no_reader_keeps_old_result_and_live_drift_checks(self):
        self.assertEqual(self.report(), original_governance.validate_task_receipts(
            self.registry, workspace_root=self.root))
        with self.assertRaises(candidate.ReceiptValidationDriftError):
            with candidate.receipt_validation_context():
                self.assertTrue(self.report()["valid"])
                (self.root / self.rows[-1]["output_path"]).write_bytes(b"live drift")

    def test_invalid_reader_rejected_without_file_access(self):
        with mock.patch.object(Path, "read_bytes", side_effect=AssertionError("must not read")):
            with self.assertRaisesRegex(ValueError, "must be callable"):
                self.report(True)

    def test_saved_unified_patch_matches_candidate(self):
        path = Path(__file__).with_name("full-receipt-reader.patch")
        self.assertEqual(path.read_text(encoding="utf-8"), PATCH)


if __name__ == "__main__":
    if sys.argv[1:] == ["--print-patch"]:
        print(PATCH, end="")
    elif sys.argv[1:] == ["--legacy-regression"]:
        from tests import test_pipeline_governance as live_fixture
        from scripts import novel_pipeline as pipeline
        loader = unittest.defaultTestLoader
        suite = unittest.TestSuite([
            loader.loadTestsFromModule(live_fixture),
            loader.loadTestsFromModule(selected_fixture),
        ])
        with mock.patch.object(live_fixture, "governance", candidate), mock.patch.object(
            selected_fixture, "governance", candidate
        ), mock.patch.object(pipeline, "_pipeline_governance", candidate):
            result = unittest.TextTestRunner(verbosity=1).run(suite)
        raise SystemExit(0 if result.wasSuccessful() else 1)
    else:
        unittest.main()
