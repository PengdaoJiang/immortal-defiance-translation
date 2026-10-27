"""Isolated publication mechanics only: no literary acceptance is simulated."""
from __future__ import annotations

import copy
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from scripts import editorial_delta as delta
from scripts import novel_pipeline as pipeline


class EditorialPublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / "build").mkdir()
        self.store = self.root / "build/isolated-publication"
        self.metadata = {"parent": None, "evidence": [{"path": "locked/P.json", "sha256": "1" * 64}],
                         "storage": "files/data/current.json", "scope": "mechanical test only"}
        self.files = {"data/current.json": b'{"name":"old"}\n', "docs/unread.md": b"locked\r\n"}

    def stage(self, **metadata):
        return delta.stage_editorial_version(self.root, self.store, {**self.metadata, **metadata}, self.files)

    def commit(self, reference, expected=None):
        return delta.commit_editorial_pointer(self.root, self.store, reference, expected)

    def read(self):
        return delta.read_editorial_pointer(self.root, self.store)

    def payload(self, reference, name="data/current.json"):
        manifest = self.root / reference["manifest_path"]
        document = delta._json(manifest.read_bytes())
        row = next(row for row in document["files"] if row["path"] == name)
        return manifest.parent / row.get("member", "files/" + name)

    def test_complete_manifest_identity_and_immutable_staging(self):
        self.assertIsNone(self.read())
        self.assertFalse(self.store.exists())  # A read never creates the store.
        original_metadata, original_files = copy.deepcopy(self.metadata), dict(self.files)
        reference = self.stage()
        self.assertIsNone(self.read())
        raw = (self.root / reference["manifest_path"]).read_bytes()
        self.assertEqual(delta._sha(raw), reference["manifest_sha256"])
        for replacement in ({"parent": "different-parent"}, {"evidence": []}, {"storage": "different-route"}):
            with self.subTest(replacement=replacement):
                self.assertNotEqual(reference, self.stage(**replacement))
        with self.assertRaisesRegex(delta.EditorialDeltaError, "output appeared"):
            self.stage()
        self.assertEqual((self.root / reference["manifest_path"]).read_bytes(), raw)
        self.assertEqual(self.metadata, original_metadata)
        self.assertEqual(self.files, original_files)
        committed = self.commit(reference)
        self.assertEqual(committed, self.read())
        view = delta.PinnedEditorialView(self.root, committed["logical_bindings"])
        self.assertEqual({name: view.read_bytes(name) for name in self.files}, self.files)
        view.verify()
        self.assertNotIn("accepted", committed)
        self.assertNotIn("valid", committed)
        committed["manifest"]["evidence"].clear()
        committed["logical_bindings"][0]["storage_path"] = "do-not-follow-caller-mutation"
        self.assertEqual(self.read()["manifest"]["evidence"], original_metadata["evidence"])
        self.assertNotEqual(committed["logical_bindings"], self.read()["logical_bindings"])

    def test_shared_lock_and_full_pointer_compare_and_swap(self):
        first, second, third = self.stage(), self.stage(parent="first"), self.stage(parent="also-first")
        initial = self.commit(first)
        previous = (self.store / "current.json").read_bytes()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "compare-and-swap"):
            self.commit(second, None)
        self.assertEqual((self.store / "current.json").read_bytes(), previous)
        original_write = pipeline.atomic_write_bytes

        def competing_writer(path, data):
            # Different version directories still compete for the same pointer lock.
            with self.assertRaises(FileExistsError):
                self.commit(third, initial["pointer_sha256"])
            original_write(path, data)

        with mock.patch.object(pipeline, "atomic_write_bytes", side_effect=competing_writer):
            updated = self.commit(second, initial["pointer_sha256"])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "compare-and-swap"):
            self.commit(third, initial["pointer_sha256"])
        self.assertEqual(self.read(), updated)
        # Identical JSON meaning with different bytes is still a different CAS token.
        pointer = self.store / "current.json"
        pointer.write_bytes(pointer.read_bytes() + b" ")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "compare-and-swap"):
            self.commit(third, updated["pointer_sha256"])
        self.assertFalse((self.store / "current.lock").exists())

    def test_pointer_is_read_once_and_never_switches_mid_read(self):
        first, second = self.stage(), self.stage(parent="first")
        self.commit(first)
        original_read = Path.read_bytes
        pointer = self.store / "current.json"
        seen = []

        def advancing_reader(path):
            raw = original_read(path)
            if path == pointer:
                seen.append(raw)
                pointer.write_bytes(delta._encoded(second) + b"\n")
            return raw

        with mock.patch.object(Path, "read_bytes", advancing_reader):
            result = self.read()
        self.assertEqual(len(seen), 1)
        self.assertEqual(result["manifest_ref"], first)
        self.assertEqual(result["pointer_sha256"], delta._sha(seen[0]))
        self.assertEqual(self.read()["manifest_ref"], second)

    def test_faults_leave_old_pointer_and_foreign_lock_unchanged(self):
        first = self.stage()
        initial = self.commit(first)
        old_pointer = (self.store / "current.json").read_bytes()
        with mock.patch.object(delta.os, "rename", side_effect=OSError("stage rename failure")):
            with self.assertRaisesRegex(OSError, "stage rename failure"):
                self.stage(parent="rename-fails")
        self.assertFalse(list((self.store / "versions").glob(".editorial-delta-*")))
        self.assertFalse(list((self.store / "versions").glob("*.editorial-delta.lock")))
        second = self.stage(parent="first")
        with mock.patch.object(pipeline.os, "replace", side_effect=PermissionError("Windows sharing violation")):
            with self.assertRaisesRegex(PermissionError, "sharing violation"):
                self.commit(second, initial["pointer_sha256"])
        self.assertEqual((self.store / "current.json").read_bytes(), old_pointer)
        self.assertTrue((self.root / second["manifest_path"]).is_file())  # Safe unreferenced version.
        self.assertFalse((self.store / "current.lock").exists())
        self.assertFalse(list(self.store.glob(".current.json.*")))
        lock = self.store / "current.lock"
        lock.write_bytes(b"another writer or unresolved stale lock")
        with self.assertRaises(FileExistsError):
            self.commit(second, initial["pointer_sha256"])
        self.assertEqual(lock.read_bytes(), b"another writer or unresolved stale lock")
        self.assertEqual((self.store / "current.json").read_bytes(), old_pointer)

    def test_all_content_drift_and_manifest_drift_reject_without_pointer_write(self):
        initial = self.commit(self.stage())
        pointer_before = (self.store / "current.json").read_bytes()
        for target in ("data/current.json", "docs/unread.md", "manifest.json"):
            with self.subTest(target=target):
                reference = self.stage(parent="drift-" + target)
                path = self.root / reference["manifest_path"] if target == "manifest.json" else self.payload(reference, target)
                before, stat = path.read_bytes(), path.stat()
                path.write_bytes(bytes([before[0] ^ 1]) + before[1:])
                os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
                with self.assertRaises(delta.EditorialDeltaError):
                    self.commit(reference, initial["pointer_sha256"])
                self.assertEqual((self.store / "current.json").read_bytes(), pointer_before)
                self.assertFalse((self.store / "current.lock").exists())
        active = self.payload(initial["manifest_ref"], "docs/unread.md")
        active.unlink()
        with self.assertRaisesRegex(delta.EditorialDeltaError, "cannot read bound"):
            self.read()

    def test_post_commit_lock_cleanup_failure_reports_success_and_fails_closed(self):
        reference = self.stage()
        lock = self.store / "current.lock"
        original_unlink = Path.unlink

        def denied_cleanup(path, *args, **kwargs):
            if path == lock:
                raise PermissionError("lock cleanup denied after commit")
            return original_unlink(path, *args, **kwargs)

        with mock.patch.object(Path, "unlink", denied_cleanup):
            result = self.commit(reference)
        warning = result.pop("lock_cleanup_error")
        self.assertIn("PermissionError", warning)
        self.assertEqual(result, self.read())
        self.assertEqual(result["manifest_ref"], reference)
        self.assertTrue(lock.is_file())
        with self.assertRaises(FileExistsError):
            self.commit(reference, result["pointer_sha256"])
        self.assertEqual(self.read(), result)

    def test_safe_paths_store_boundary_case_collisions_and_no_fallback(self):
        for store in (self.root, self.root / "build", self.root / "data/store", self.root / "build/../escape"):
            with self.subTest(store=store), self.assertRaises(delta.EditorialDeltaError):
                delta.stage_editorial_version(self.root, store, {}, {"a": b"a"})
        for name in ("../escape", "/absolute", "C:/old-root/file", "a:stream", "CON", "a.", "a ", "a\\b"):
            with self.subTest(name=name), self.assertRaises(delta.EditorialDeltaError):
                delta.stage_editorial_version(self.root, self.store, {}, {name: b"a"})
        for files in ({"a": b"a", "A": b"b"}, {"a": b"a", "a/b": b"b"},
                      {"A/one": b"a", "a/two": b"b"}):
            with self.subTest(files=files), self.assertRaises(delta.EditorialDeltaError):
                delta.stage_editorial_version(self.root, self.store, {}, files)
        with self.assertRaises(delta.EditorialDeltaError):
            delta.stage_editorial_version(self.root, self.store, {"files": []}, {})
        reference = self.stage()
        for bad in ({**reference, "manifest_path": "../manifest.json"},
                    {**reference, "manifest_path": reference["manifest_path"].replace("/versions/", "/elsewhere/")},
                    {**reference, "manifest_sha256": "0" * 64}):
            with self.subTest(bad=bad), self.assertRaises(delta.EditorialDeltaError):
                self.commit(bad)
        self.assertIsNone(self.read())

    def test_symlink_store_or_version_member_is_rejected(self):
        real = self.root / "build/real"
        real.mkdir()
        alias = self.root / "build/alias"
        try:
            alias.symlink_to(real, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation unavailable on this host")
        with self.assertRaisesRegex(delta.EditorialDeltaError, "symlink/junction"):
            delta.stage_editorial_version(self.root, alias / "store", {}, {"a": b"a"})
        reference = self.stage()
        member = self.payload(reference)
        raw = member.read_bytes()
        member.unlink()
        outside = self.root / "outside.json"
        outside.write_bytes(raw)
        member.symlink_to(outside)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "symlink/junction"):
            self.commit(reference)

    def test_clone_root_does_not_change_identity_or_need_old_location(self):
        reference = self.stage()
        original = self.commit(reference)
        with tempfile.TemporaryDirectory(prefix="editorial-clone-") as directory:
            clone = Path(directory).resolve()
            cloned_store = clone / self.store.relative_to(self.root)
            shutil.copytree(self.store, cloned_store)
            self.store.rename(self.store.with_name("old-store-unavailable"))
            relocated = delta.read_editorial_pointer(clone, cloned_store)
            self.assertEqual(relocated, original)
            self.assertNotIn(str(self.root), delta._encoded(relocated).decode())
            successor = delta.stage_editorial_version(clone, cloned_store, {**self.metadata, "parent": reference}, self.files)
            result = delta.commit_editorial_pointer(clone, cloned_store, successor, original["pointer_sha256"])
            self.assertEqual(result, delta.read_editorial_pointer(clone, cloned_store))

    def test_long_logical_carrier_returns_explicit_verified_binding(self):
        self._long_carrier_probe(4 * 1024 * 1024, 268)

    def _long_carrier_probe(self, payload_size, final_path_length):
        prefix = self.store / "versions" / ("0" * 64) / "files"
        padding = final_path_length - len(str(prefix)) - 1 - len("data//carrier.json")
        self.assertGreater(padding, 0)
        logical = "data/" + "x" * padding + "/carrier.json"
        # A bounded real IO fixture, not a mock permission failure: five 4 MiB
        # carriers reproduce the long final path shape without project inputs.
        files = {logical.replace("carrier.json", f"carry-{index}.json"):
                 bytes([65 + index]) * payload_size for index in range(5)}
        original_rename = delta.os.rename
        lengths = []
        self.relocation_probe = {"file_count": len(files), "payload_bytes": sum(map(len, files.values())),
                                 "staging_final_max_path_lengths": lengths, "published": False}

        def inspect_rename(source, destination):
            members = [path.relative_to(source) for path in Path(source).rglob("*") if path.is_file()]
            lengths.append((max(len(str(Path(source) / path)) for path in members),
                            max(len(str(Path(destination) / path)) for path in members)))
            return original_rename(source, destination)

        try:
            with mock.patch.object(delta.os, "rename", side_effect=inspect_rename):
                reference = delta.stage_editorial_version(self.root, self.store, {}, files)
        except OSError as exc:
            self.fail(f"isolated carrier publication: winerror={getattr(exc, 'winerror', None)}, "
                      f"staging/final longest path={lengths}: {exc}")
        result = self.commit(reference)
        self.relocation_probe["published"] = True
        self.assertEqual({binding["path"]: (self.root / binding["storage_path"]).read_bytes()
                          for binding in result["logical_bindings"]}, files)
        self.assertEqual(result["manifest"]["file_layout"], "flat-indexed-v1")
        for row in result["manifest"]["files"]:
            self.assertRegex(row["member"], r"^files/\d{6}\.blob$")

    def test_flat_members_reuse_exact_bytes_and_are_hash_sorted(self):
        files = {"data/second.json": b"identical", "docs/first.md": b"identical", "data/third.tsv": b"other"}
        reference = delta.stage_editorial_version(self.root, self.store, {}, files)
        result = self.commit(reference)
        rows = result["manifest"]["files"]
        unique = sorted({delta._sha(raw) for raw in files.values()})
        expected = {sha: f"files/{index:06d}.blob" for index, sha in enumerate(unique, start=1)}
        self.assertEqual({row["sha256"]: row["member"] for row in rows}, expected)
        self.assertEqual(len(list((self.root / result["version_dir"] / "files").iterdir())), 2)
        view = delta.PinnedEditorialView(self.root, result["logical_bindings"])
        self.assertEqual({name: view.read_bytes(name) for name in files}, files)
        view.verify()

    def test_known_legacy_layout_reads_without_rewriting_and_unknown_layout_rejects(self):
        document = {**self.metadata, "files": delta._version_file_rows(self.files)}

        def fixture(document):
            raw = delta._encoded(document) + b"\n"
            digest = delta._sha(raw)
            output = self.store / "versions" / digest
            output.parent.mkdir(parents=True, exist_ok=True)
            delta._publish_files(output, {Path("manifest.json"): raw,
                **{Path("files") / name: data for name, data in self.files.items()}}, lambda: None)
            return {"manifest_path": (output / "manifest.json").relative_to(self.root).as_posix(),
                    "manifest_sha256": digest}, raw

        reference, original = fixture(document)
        result = self.commit(reference)
        self.assertNotIn("file_layout", result["manifest"])
        self.assertEqual((self.root / reference["manifest_path"]).read_bytes(), original)
        view = delta.PinnedEditorialView(self.root, result["logical_bindings"])
        self.assertEqual({name: view.read_bytes(name) for name in self.files}, self.files)
        for label in ("unknown", "flat-indexed-v1"):
            bad, _ = fixture({**document, "file_layout": label})
            with self.subTest(label=label), self.assertRaises(delta.EditorialDeltaError):
                self.commit(bad, result["pointer_sha256"])
        self.assertEqual(self.read(), result)

    @unittest.skipUnless(os.name == "nt", "Windows junction semantics")
    def test_windows_junction_store_and_member_are_rejected(self):
        real = self.root / "junction-real"
        real.mkdir()
        alias = self.root / "build/junction-alias"

        def junction(path, destination):
            subprocess.run(["cmd", "/c", "mklink", "/J", str(path), str(destination)],
                           check=True, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)

        junction(alias, real)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "symlink/junction"):
            delta.stage_editorial_version(self.root, alias / "store", {}, {"a": b"a"})
        reference = self.stage()
        parent = self.payload(reference).parent
        saved = parent.with_name("saved-original-data")
        parent.rename(saved)
        junction(parent, saved)
        with self.assertRaisesRegex(delta.EditorialDeltaError, "symlink/junction"):
            self.commit(reference)
        self.assertIsNone(self.read())


if __name__ == "__main__":
    unittest.main()
