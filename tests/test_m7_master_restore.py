"""Small exact-byte recovery fixtures; no literary or whole-corpus QA."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import restore_master as r
from scripts import m5_bounded_freeze as bounded
from scripts.novel_pipeline import atomic_write_bytes
from scripts.optimized_translation.runtime.platform_api import publish_noreplace


class RestoreTests(unittest.TestCase):
    def fixture(self, folder):
        root = Path(folder).resolve()
        original = root / "accepted-control.json"
        original.write_bytes(b"unchanged accepted evidence")
        guard = bounded.ReadGuard(SimpleNamespace(ROOT=root, PipelineError=ValueError))
        guard.record_units()
        guard.add(original.name)
        artifacts = {name: (name + "\r\nExact UTF-8 原文").encode() for name in r.CANONICAL}
        rows = [{"path": name, "sha256": r.sha(raw)} for name, raw in sorted(artifacts.items())]
        control = {"status": "frozen", "files": rows,
                   "tree_sha256": r.sha(json.dumps(rows, ensure_ascii=False, sort_keys=True,
                                                  separators=(",", ":")).encode())}
        operations = dict(atomic_write=atomic_write_bytes,
                          publish=publish_noreplace, boundary=guard.verify)
        return guard, control, artifacts, operations

    def test_missing_partial_and_idempotent_keep_existing_bytes_and_identity(self):
        for retained in (0, 1, 2, 3):
            with self.subTest(retained=retained), TemporaryDirectory() as folder:
                guard, control, artifacts, operations = self.fixture(folder)
                before = {}
                for name in sorted(artifacts)[:retained]:
                    path = guard._path(name)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(artifacts[name])
                    before[name] = guard._signature(path.stat())
                result = r.restore_files(guard, control, artifacts, **operations)
                self.assertEqual(len(result["created"]), 3 - retained)
                self.assertEqual({name: guard._signature(guard._path(name).stat()) for name in before}, before)
                for name, raw in artifacts.items():
                    self.assertEqual(guard._path(name).read_bytes(), raw)
                complete = r.inventory(guard, r.frozen_files(control))
                self.assertEqual(r.restore_files(guard, control, artifacts, **operations)["status"], "already-present")
                self.assertEqual(r.inventory(guard, r.frozen_files(control)), complete)
                self.assertEqual((guard.root / "accepted-control.json").read_bytes(), b"unchanged accepted evidence")

    def test_drift_with_missing_refuses_every_write(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            name = sorted(artifacts)[0]
            bad = guard._path(name)
            bad.parent.mkdir(parents=True)
            bad.write_bytes(b"do not overwrite")
            with self.assertRaisesRegex(ValueError, "differs from frozen"):
                r.restore_files(guard, control, artifacts, **operations)
            self.assertEqual(bad.read_bytes(), b"do not overwrite")
            self.assertEqual(list(bad.parent.iterdir()), [bad])

    def test_unknown_members_and_directories_refused(self):
        for directory in (False, True):
            with self.subTest(directory=directory), TemporaryDirectory() as folder:
                guard, control, artifacts, operations = self.fixture(folder)
                extra = guard.root / "build/master/unknown"
                extra.parent.mkdir(parents=True)
                extra.mkdir() if directory else extra.write_bytes(b"not disposable")
                with self.assertRaisesRegex(ValueError, "unexpected master"):
                    r.restore_files(guard, control, artifacts, **operations)
                self.assertTrue(extra.exists())

    def test_symbolic_link_refused(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            name = sorted(artifacts)[0]
            path = guard._path(name)
            path.parent.mkdir(parents=True)
            original = guard.root / "original"
            original.write_bytes(artifacts[name])
            try:
                path.symlink_to(original)
            except OSError:
                self.skipTest("host does not grant symbolic-link creation")
            with self.assertRaisesRegex(ValueError, "linked"):
                r.restore_files(guard, control, artifacts, **operations)
            self.assertEqual(original.read_bytes(), artifacts[name])

    def test_interrupted_link_publication_is_readonly_and_retryable(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            name = sorted(artifacts)[0]
            path = guard._path(name)
            path.parent.mkdir(parents=True)
            staged = guard.root / "interrupted-staging-original"
            staged.write_bytes(artifacts[name])
            os.link(staged, path)
            before = guard._signature(path.stat())
            self.assertEqual(path.stat().st_nlink, 2)
            result = r.restore_files(guard, control, artifacts, **operations)
            self.assertEqual(result["status"], "restored")
            self.assertEqual(result["matched"], [name])
            self.assertEqual(guard._signature(path.stat()), before)
            self.assertEqual(staged.read_bytes(), artifacts[name])

    def test_linked_parent_rejected_even_without_host_link_creation_privilege(self):
        for method in ("is_symlink", "is_junction"):
            with self.subTest(method=method), TemporaryDirectory() as folder:
                guard, control, artifacts, operations = self.fixture(folder)
                output = guard.root / "build/master"
                output.mkdir(parents=True)
                with patch.object(Path, method, lambda path: path == output, create=True):
                    with self.assertRaisesRegex(ValueError, "linked"):
                        r.restore_files(guard, control, artifacts, **operations)
                self.assertEqual(list(output.iterdir()), [])

    def test_output_hash_or_control_drift_refused_before_write(self):
        for change in ("control", "artifact"):
            with self.subTest(change=change), TemporaryDirectory() as folder:
                guard, control, artifacts, operations = self.fixture(folder)
                if change == "control":
                    control["tree_sha256"] = "0" * 64
                else:
                    artifacts[sorted(artifacts)[0]] += b"changed"
                with self.assertRaisesRegex(ValueError, "differs"):
                    r.restore_files(guard, control, artifacts, **operations)
                self.assertFalse((guard.root / "build/master").exists())

    def test_publication_failure_retains_exact_partial_and_retry_converges(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            retained = guard._path("build/master/manifest.json")
            retained.parent.mkdir(parents=True)
            retained.write_bytes(artifacts["build/master/manifest.json"])
            sig = guard._signature(retained.stat())
            calls = []
            def fail_second(src, dst):
                calls.append(dst)
                if len(calls) == 2:
                    raise OSError("injected publication failure")
                publish_noreplace(src, dst)
            with self.assertRaisesRegex(OSError, "injected"):
                r.restore_files(guard, control, artifacts, **{**operations, "publish": fail_second})
            self.assertEqual(len(list(retained.parent.iterdir())), 2)
            self.assertEqual(calls[0].read_bytes(), artifacts[calls[0].relative_to(guard.root).as_posix()])
            self.assertEqual(guard._signature(retained.stat()), sig)
            self.assertEqual(r.restore_files(guard, control, artifacts, **operations)["status"], "restored")

    def test_racing_foreign_file_is_not_overwritten_or_removed(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            victims = []
            def race(src, dst):
                if not victims:
                    dst.write_bytes(b"concurrent other writer")
                    victims.append(dst)
                publish_noreplace(src, dst)
            with self.assertRaises(FileExistsError):
                r.restore_files(guard, control, artifacts, **{**operations, "publish": race})
            self.assertEqual(victims[0].read_bytes(), b"concurrent other writer")

    def test_input_change_after_staging_prevents_publication(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            checks = []
            def changed_input():
                checks.append(True)
                if len(checks) == 2:
                    (guard.root / "accepted-control.json").write_bytes(b"changed concurrently")
                guard.verify()
            with self.assertRaisesRegex(ValueError, "drifted"):
                r.restore_files(guard, control, artifacts, **{**operations, "boundary": changed_input})
            self.assertFalse(list((guard.root / "build/master").glob("*")))


if __name__ == "__main__":
    unittest.main()
