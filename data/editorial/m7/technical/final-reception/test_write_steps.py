"""Isolated mechanics tests; no synthetic literary roles or formal provenance."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

import write_steps as w


class WriteStepTests(unittest.TestCase):
    def fixture(self, folder):
        root = Path(folder).resolve(strict=True)
        (root / "input").write_bytes(b"immutable input")
        (root / "existing").write_bytes(b"old output")
        fake = SimpleNamespace(ROOT=root, PipelineError=w.p.PipelineError)
        guard = w.a.bounded.ReadGuard(fake)
        guard.record_units()
        guard.add("input")
        guard.add("existing")
        before = {"existing": w.p.sha256_bytes(b"old output"), "new": None, "result.json": None}
        return root, guard, before

    def test_success_expected_poststate_not_old_guard(self):
        with TemporaryDirectory(prefix="m7-write-success-") as folder:
            root, guard, before = self.fixture(folder)
            def verify(post):
                self.assertEqual(post.add("existing"), b"new exact output")
                self.assertEqual(post.add("input"), b"immutable input")
                return {"synthetic_mechanics": "verified; no literary role"}
            result = w.apply_transaction(guard, before=before, initial={"existing": b"new exact output", "new": b"new file"},
                      verify=verify, result_path="result.json", context={"operation": "synthetic-mechanics"})
            self.assertEqual(result["result"]["sha256"], w.p.sha256_bytes((root / "result.json").read_bytes()))
            self.assertEqual({path.name for path in root.iterdir()}, {"input", "existing", "new", "result.json"})

    def test_failed_verification_rolls_back_old_and_new(self):
        with TemporaryDirectory(prefix="m7-write-rollback-") as folder:
            root, guard, before = self.fixture(folder)
            def verify(post):
                raise RuntimeError("injected validator refusal")
            with self.assertRaisesRegex(RuntimeError, "validator refusal"):
                w.apply_transaction(guard, before=before, initial={"existing": b"new exact output", "new": b"new file"},
                        verify=verify, result_path="result.json", context={"operation": "synthetic-mechanics"})
            self.assertEqual((root / "existing").read_bytes(), b"old output")
            self.assertFalse((root / "new").exists())
            self.assertFalse((root / "result.json").exists())
            self.assertEqual((root / "input").read_bytes(), b"immutable input")

    def test_dynamic_render_outputs_have_exact_allowed_set(self):
        with TemporaryDirectory(prefix="m7-write-derived-") as folder:
            root, guard, before = self.fixture(folder)
            result = w.apply_transaction(guard, before=before, initial={"existing": b"new exact output"},
                      dynamic_paths=["new"], derive=lambda post: {"new": b"derived exact bytes"},
                      verify=lambda post: {"derived_sha256": w.p.sha256_bytes(post.add("new"))},
                      result_path="result.json", context={"operation": "synthetic-mechanics"})
            self.assertEqual((root / "new").read_bytes(), b"derived exact bytes")
            self.assertIn("derived_sha256", result["facts"])

    def test_wrong_dynamic_set_rolls_back(self):
        with TemporaryDirectory(prefix="m7-write-wrong-derived-") as folder:
            root, guard, before = self.fixture(folder)
            with self.assertRaisesRegex(w.p.PipelineError, "different exact artifact set"):
                w.apply_transaction(guard, before=before, initial={"existing": b"new exact output"},
                          dynamic_paths=["new"], derive=lambda post: {"unscoped": b"no"},
                          verify=lambda post: {}, result_path="result.json", context={"operation": "synthetic-mechanics"})
            self.assertEqual((root / "existing").read_bytes(), b"old output")
            self.assertFalse((root / "unscoped").exists())

    def test_stale_before_refused_without_writes(self):
        with TemporaryDirectory(prefix="m7-write-cas-") as folder:
            root, guard, before = self.fixture(folder)
            before["existing"] = "0" * 64
            with self.assertRaisesRegex(w.p.PipelineError, "compare-and-swap"):
                w.apply_transaction(guard, before=before, initial={"existing": b"new exact output", "new": b"new file"},
                      verify=lambda post: {}, result_path="result.json", context={"operation": "synthetic-mechanics"})
            self.assertEqual((root / "existing").read_bytes(), b"old output")
            self.assertFalse((root / "new").exists())

    def test_unexpected_output_drift_is_not_adopted(self):
        with TemporaryDirectory(prefix="m7-write-drift-") as folder:
            root, guard, before = self.fixture(folder)
            def verify(post):
                (root / "existing").write_bytes(b"not the expected payload")
                return {}
            with self.assertRaises(w.p.PipelineError):
                w.apply_transaction(guard, before=before, initial={"existing": b"new exact output", "new": b"new file"},
                     verify=verify, result_path="result.json", context={"operation": "synthetic-mechanics"})
            self.assertEqual((root / "existing").read_bytes(), b"old output")
            self.assertFalse((root / "new").exists())

    def test_exact_en_token_preserves_all_other_bytes(self):
        with TemporaryDirectory(prefix="m7-byte-token-") as folder:
            root = Path(folder).resolve(strict=True)
            raw = b'{\r\n "segments": [{"en": "old words", "notes": "keep me"}], "status": "approved"\r\n}\r\n'
            (root / "unit.json").write_bytes(raw)
            guard = w.a.bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=w.p.PipelineError))
            delta = {"changes": [{"path": "unit.json", "base_file_sha256": w.p.sha256_bytes(raw), "before": "old words", "after": "new words"}]}
            after = json.loads(raw)
            after["segments"][0]["en"] = "new words"
            payload = w.exact_en_payloads(guard, delta, {"unit.json": after})["unit.json"]
            self.assertEqual(payload, raw.replace(b'"old words"', b'"new words"', 1))
            self.assertEqual((root / "unit.json").read_bytes(), raw)

    def test_repeated_en_token_refused(self):
        with TemporaryDirectory(prefix="m7-byte-token-repeat-") as folder:
            root = Path(folder).resolve(strict=True)
            raw = b'{"segments":[{"en":"old words"}],"notes":"old words"}'
            (root / "unit.json").write_bytes(raw)
            guard = w.a.bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=w.p.PipelineError))
            delta = {"changes": [{"path": "unit.json", "base_file_sha256": w.p.sha256_bytes(raw), "before": "old words", "after": "new words"}]}
            with self.assertRaisesRegex(w.p.PipelineError, "non-unique"):
                w.exact_en_payloads(guard, delta, {"unit.json": {}})

    def test_formal_boundary_drift_rolls_back(self):
        with TemporaryDirectory(prefix="m7-write-head-window-") as folder:
            root, guard, before = self.fixture(folder)
            calls = []
            def boundary():
                calls.append(1)
                if len(calls) == 3:
                    raise RuntimeError("formal HEAD/authority drift")
            with self.assertRaisesRegex(RuntimeError, "authority drift"):
                w.apply_transaction(guard, before=before, initial={"existing": b"new exact output", "new": b"new file"},
                    verify=lambda post: {}, boundary_check=boundary, result_path="result.json", context={"operation": "synthetic-mechanics"})
            self.assertEqual((root / "existing").read_bytes(), b"old output")
            self.assertFalse((root / "result.json").exists())

    def test_actual_entry_owner_not_self_filled_caller(self):
        raw = (w.a.ROOT / w.ENTRY).read_bytes()
        owner = w.entry_authorized_writer(raw)
        self.assertTrue(w.p.is_canonical_codex_task_id(owner))
        request = {"expected_head": "a" * 40, "execution_entry": {"path": w.ENTRY, "sha256": w.p.sha256_bytes(raw)}, "writer_task_id": "not-the-authorized-caller"}
        guard = SimpleNamespace(add_ref=lambda ref: raw)
        with patch.object(w.subprocess, "check_output", return_value=raw):
            with self.assertRaisesRegex(w.p.PipelineError, "not the actual currently authorized"):
                w.bind_formal_authority(guard, request, "not-the-authorized-caller")

    def composition_fixture(self, folder):
        root = Path(folder).resolve(strict=True)
        path = "translation/en/units/SU-000001.json"
        body = {"segments": [{"target_segment_id": "SU-000001-T0001", "source_paragraph_ids": ["SU-000001-P0001"], "en": "first old"},
                             {"target_segment_id": "SU-000001-T0002", "source_paragraph_ids": ["SU-000001-P0002"], "en": "second old"}]}
        raw = w.encode(body)
        archive = root / "data/editorial/history/M6-bilingual-approved.zip"
        archive.parent.mkdir(parents=True)
        with zipfile.ZipFile(archive, "w") as stream:
            stream.writestr(path, raw)
        entries = [{"path": path, "sha256": w.p.sha256_bytes(raw)}]
        frozen = {"files": entries, "translation_snapshot_sha256": w.p._target_tree_digest(entries)}
        corpus = SimpleNamespace(paragraphs=[SimpleNamespace(paragraph_id=f"SU-000001-P{n:04d}", source_unit_id="SU-000001", source_line=n, critical_sha256=w.p.sha256_text(str(n))) for n in (1, 2)])
        guard = w.a.bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=w.p.PipelineError))
        def delta(n, basis=None, basis_bytes=None):
            change = {"source_paragraph_id": f"SU-000001-P{n:04d}", "target_segment_id": f"SU-000001-T{n:04d}", "source_line": n,
                      "source_paragraph_critical_sha256": w.p.sha256_text(str(n)), "path": path,
                      "base_file_sha256": w.p.sha256_bytes(basis_bytes or raw), "pointer": f"/segments/{n-1}/en",
                      "before": "first old" if n == 1 else "second old", "after": "first new" if n == 1 else "second new"}
            value = {"stage": "M7", "author": "unapproved synthetic content fixture; not a task", "base_commit": "0" * 40,
                     "base_target_tree_sha256": basis or frozen["translation_snapshot_sha256"], "changes": [change]}
            encoded = w.encode(value)
            name = f"delta{n}.json"
            (root / name).write_bytes(encoded)
            return {"path": name, "sha256": w.p.sha256_bytes(encoded)}
        return guard, corpus, frozen, path, raw, delta

    def test_nonoverlap_groups_compose_from_same_m6_basis(self):
        with TemporaryDirectory(prefix="m7-en-union-") as folder:
            guard, corpus, frozen, path, raw, delta = self.composition_fixture(folder)
            result = w.a.compose_en_deltas(guard, corpus, frozen, [delta(1), delta(2)])
            self.assertEqual(result.raw_afters[path], raw.replace(b'"first old"', b'"first new"').replace(b'"second old"', b'"second new"'))
            self.assertNotEqual(result.tree, frozen["translation_snapshot_sha256"])

    def test_nonoverlap_group_can_use_known_selected_prefix(self):
        with TemporaryDirectory(prefix="m7-en-prefix-") as folder:
            guard, corpus, frozen, path, raw, delta = self.composition_fixture(folder)
            first_ref = delta(1)
            first = w.a.compose_en_deltas(guard, corpus, frozen, [first_ref])
            second_ref = delta(2, first.tree, first.raw_afters[path])
            result = w.a.compose_en_deltas(guard, corpus, frozen, [first_ref, second_ref])
            self.assertIn(b'"second new"', result.raw_afters[path])

    def test_overlapping_group_refused(self):
        with TemporaryDirectory(prefix="m7-en-overlap-") as folder:
            guard, corpus, frozen, path, raw, delta = self.composition_fixture(folder)
            ref = delta(1)
            with self.assertRaisesRegex(w.p.PipelineError, "overlapping"):
                w.a.compose_en_deltas(guard, corpus, frozen, [ref, ref])

    def test_unknown_prefix_refused(self):
        with TemporaryDirectory(prefix="m7-en-unknown-prefix-") as folder:
            guard, corpus, frozen, path, raw, delta = self.composition_fixture(folder)
            with self.assertRaisesRegex(w.p.PipelineError, "selected predecessor prefix"):
                w.a.compose_en_deltas(guard, corpus, frozen, [delta(1, "0" * 64)])


if __name__ == "__main__":
    unittest.main()
