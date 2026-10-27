"""Candidate-to-candidate mechanics; these fixtures confer no acceptance."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts import editorial_delta as delta


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


class EditorialDeltaCurrentViewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "original"
        (self.root / "build").mkdir(parents=True)
        self.names = ("data/object.json", "data/terms.tsv", "data/uses.jsonl")
        self.keep_line = b' { "id": 1, "name": "untouched" } \r\n'
        self.source_hash = "A" * 64
        self.originals = {
            self.names[0]: json.dumps({"name": "old", "conditions": ["speaker only"],
                                       "reason": "Keep the full reason."}).encode(),
            self.names[1]: b"id\tname\r\n1\told\r\n2\tuntouched\r\n",
            self.names[2]: self.keep_line + json.dumps({
                "raw_source": {"raw_record_sha256": self.source_hash},
                "current_projection": {"name": "old", "condition": "only when addressed"},
            }).encode() + b"\n",
        }
        for name, raw in self.originals.items():
            self.put(name, raw)

    def put(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value if isinstance(value, bytes) else json.dumps(value).encode())
        return path

    def packets(self, label, raws, before, after):
        fields = {"field_changes": [
            {"document": self.names[0], "document_sha256": sha(raws[self.names[0]]),
             "pointer": "/name", "before": before, "after": after},
            {"table": self.names[1], "row_key": {"id": "1"},
             "field": "name", "before": before, "after": after},
        ]}
        use = {"current_asset": self.names[2], "current_line_1_based": 2,
               "raw_record_sha256": self.source_hash,
               "operations": [{"op": "replace", "pointer": "/current_projection/name",
                               "before": before, "after": after}]}
        paths = (self.put(f"build/{label}-fields.json", fields),
                 self.put(f"build/{label}-uses.jsonl", json.dumps(use).encode() + b"\n"))
        return paths, {name: sha(raw) for name, raw in raws.items()}

    def prepare(self, label, paths, locks, *, view=None):
        return delta.prepare_editorial_delta(
            self.root, [paths[0]], [paths[1]], self.root / f"build/{label}",
            baseline_hashes=locks, current_view=view)

    def first_round(self):
        paths, locks = self.packets("first", self.originals, "old", "new")
        report = self.prepare("first", paths, locks)
        bindings = [{"path": row["path"], "storage_path": "build/first/" + row["candidate"],
                     "sha256": row["after_sha256"]} for row in report["targets"]]
        raws = {row["path"]: (self.root / row["storage_path"]).read_bytes() for row in bindings}
        return report, bindings, raws

    def assert_unpublished(self, label="second"):
        self.assertFalse((self.root / f"build/{label}").exists())
        self.assertFalse(list((self.root / "build").glob(".editorial-delta-*")))
        self.assertFalse(list((self.root / "build").glob("*.editorial-delta.lock")))

    def test_two_rounds_use_exact_previous_candidates_and_leave_formal_sources_untouched(self):
        first, bindings, raws = self.first_round()
        view = delta.PinnedEditorialView(self.root, bindings)
        paths, locks = self.packets("second", raws, "new", "final")
        second = self.prepare("second", paths, locks, view=view)
        self.assertEqual(second["current_view_version_id"], view.version_id)
        self.assertEqual({r["path"]: r["after_sha256"] for r in first["targets"]},
                         {r["path"]: r["before_sha256"] for r in second["targets"]})
        self.assertFalse(second["formal_acceptance"])
        self.assertFalse(second["publishable"])
        self.assertFalse(first["formal_acceptance"])
        self.assertFalse(first["publishable"])
        candidate = self.root / "build/second/candidate"
        document = json.loads((candidate / self.names[0]).read_bytes())
        self.assertEqual(document, {"name": "final", "conditions": ["speaker only"],
                                    "reason": "Keep the full reason."})
        self.assertEqual((candidate / self.names[1]).read_bytes(),
                         b"id\tname\r\n1\tfinal\r\n2\tuntouched\r\n")
        actual = (candidate / self.names[2]).read_bytes()
        self.assertTrue(actual.startswith(self.keep_line))
        self.assertEqual(json.loads(actual.splitlines()[1]), {
            "raw_source": {"raw_record_sha256": self.source_hash},
            "current_projection": {"name": "final", "condition": "only when addressed"}})
        for name, raw in self.originals.items():
            self.assertEqual((self.root / name).read_bytes(), raw)

    def test_delta_packets_remain_original_evidence_even_if_view_binds_their_paths(self):
        _, bindings, raws = self.first_round()
        paths, locks = self.packets("second", raws, "new", "final")
        decoy = self.put("build/not-a-delta.json", b"{}")
        for path in paths:
            bindings.append({"path": path.relative_to(self.root).as_posix(),
                             "storage_path": "build/not-a-delta.json", "sha256": sha(decoy.read_bytes())})
        view = delta.PinnedEditorialView(self.root, bindings)
        report = self.prepare("second", paths, locks, view=view)
        self.assertEqual(report["inputs"], [
            {"path": path.relative_to(self.root).as_posix(), "sha256": sha(path.read_bytes())}
            for path in sorted(paths)])
        self.assertEqual(report["unique_operations"], 3)

    def test_clone_works_after_original_root_and_formal_target_files_are_removed(self):
        _, bindings, raws = self.first_round()
        paths, locks = self.packets("second", raws, "new", "final")
        relative_inputs = [path.relative_to(self.root) for path in paths]
        clone = self.root.with_name("relocated")
        shutil.copytree(self.root, clone)
        # Both paths are exact fixture-owned siblings under TemporaryDirectory.
        self.assertEqual(self.root.parent, Path(self.temp.name).resolve())
        self.assertEqual(self.root.name, "original")
        shutil.rmtree(self.root)
        self.root = clone
        for name in self.names:
            (self.root / name).unlink()
        view = delta.PinnedEditorialView(clone, bindings)
        report = self.prepare("second", [clone / p for p in relative_inputs], locks, view=view)
        self.assertEqual(report["unique_operations"], 3)
        self.assertFalse(any((clone / name).exists() for name in self.names))

    def test_missing_binding_never_falls_back_to_existing_formal_file(self):
        _, bindings, raws = self.first_round()
        paths, locks = self.packets("second", raws, "new", "final")
        for missing in self.names:
            view = delta.PinnedEditorialView(self.root, [row for row in bindings if row["path"] != missing])
            with self.subTest(missing=missing), self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
                self.prepare("second", paths, locks, view=view)
            self.assert_unpublished()

    def test_stale_before_fails_for_each_selected_file_even_with_correct_view_hashes(self):
        _, bindings, raws = self.first_round()
        view = delta.PinnedEditorialView(self.root, bindings)
        for kind in ("json", "tsv", "jsonl"):
            paths, locks = self.packets("second", raws, "new", "final")
            if kind == "jsonl":
                packet = json.loads(paths[1].read_bytes())
                packet["operations"][0]["before"] = "old"
                paths[1].write_bytes(json.dumps(packet).encode())
            else:
                packet = json.loads(paths[0].read_bytes())
                packet["field_changes"][kind == "tsv"]["before"] = "old"
                paths[0].write_bytes(json.dumps(packet).encode())
            with self.subTest(kind=kind), self.assertRaisesRegex(delta.EditorialDeltaError, "before mismatch"):
                self.prepare("second", paths, locks, view=view)
            self.assert_unpublished()

    def test_whole_file_locks_must_match_view_not_formal_sources(self):
        _, bindings, raws = self.first_round()
        view = delta.PinnedEditorialView(self.root, bindings)
        paths, locks = self.packets("second", raws, "new", "final")
        for name in self.names:
            stale = {**locks, name: sha(self.originals[name])}
            with self.subTest(name=name), self.assertRaisesRegex(delta.EditorialDeltaError, "file SHA256 mismatch"):
                self.prepare("second", paths, stale, view=view)
            self.assert_unpublished()

    def test_plain_jsonl_record_hash_is_checked_against_selected_view_line(self):
        selected = b'{"name":"new"}\n'
        self.put("build/plain-current.jsonl", selected)
        view = delta.PinnedEditorialView(self.root, [{"path": self.names[2],
            "storage_path": "build/plain-current.jsonl", "sha256": sha(selected)}])
        row = {"current_asset": self.names[2], "current_line_1_based": 1,
               "raw_record_sha256": sha(b'{"name":"old"}'),
               "operations": [{"op": "replace", "pointer": "/name", "before": "new", "after": "final"}]}
        packet = self.put("build/plain-use.jsonl", row)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "raw_record_sha256 mismatch"):
            delta.prepare_editorial_delta(self.root, [], [packet], self.root / "build/second", current_view=view)
        self.assert_unpublished()
        row["raw_record_sha256"] = sha(selected.rstrip(b"\n"))
        self.put("build/plain-use.jsonl", row)
        delta.prepare_editorial_delta(self.root, [], [packet], self.root / "build/second", current_view=view)
        self.assertEqual((self.root / "build/second/candidate" / self.names[2]).read_bytes(), b'{"name":"final"}\n')

    def test_primed_view_backing_drift_is_rejected_before_candidate_publication(self):
        _, bindings, raws = self.first_round()
        view = delta.PinnedEditorialView(self.root, bindings)
        for name in self.names:
            view.read_bytes(name)
        paths, locks = self.packets("second", raws, "new", "final")
        self.put(bindings[0]["storage_path"], b"drift after pinned read")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            self.prepare("second", paths, locks, view=view)
        self.assert_unpublished()


if __name__ == "__main__":
    unittest.main()
