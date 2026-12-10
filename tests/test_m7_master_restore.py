"""Small exact-byte recovery fixtures; no literary or whole-corpus QA."""
import json
import io
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from contextlib import ExitStack, contextmanager, redirect_stdout

from scripts import restore_master as r
from scripts import m5_bounded_freeze as bounded
from scripts import novel_pipeline as p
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

    def test_check_missing_never_creates_destination_or_build(self):
        with TemporaryDirectory() as folder:
            guard, control, _, operations = self.fixture(folder)
            before = list(guard.root.rglob("*"))
            with self.assertRaisesRegex(ValueError, "accepted master files missing"):
                r.check_files(guard, control, boundary=operations["boundary"])
            self.assertEqual(list(guard.root.rglob("*")), before)
            self.assertFalse((guard.root / "build").exists())

    def test_restore_and_readonly_check_never_resolve_build(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            actual_path = guard._path
            def domain_only(name):
                self.assertFalse(name == "build" or name.startswith("build/"), name)
                return actual_path(name)
            with patch.object(guard, "_path", side_effect=domain_only):
                r.restore_files(guard, control, artifacts, **operations)
                before = {str(p): guard._signature(p.stat()) for p in guard.root.rglob("*")}
                result = r.check_files(guard, control, boundary=operations["boundary"])
                self.assertEqual(result["status"], "checked")
                self.assertTrue(all(n.startswith(r.MASTER_DIR + "/") for n in result["matched"]))
                self.assertEqual({str(p): guard._signature(p.stat()) for p in guard.root.rglob("*")}, before)
            self.assertFalse((guard.root / "build").exists())

    def test_check_refuses_partial_or_drift_without_repair(self):
        for drift in (False, True):
            with self.subTest(drift=drift), TemporaryDirectory() as folder:
                guard, control, artifacts, operations = self.fixture(folder)
                name = sorted(artifacts)[0]
                path = guard._path(r.domain_name(name))
                path.parent.mkdir(parents=True)
                raw = b"unaccepted drift" if drift else artifacts[name]
                path.write_bytes(raw)
                before = guard._signature(path.stat())
                with self.assertRaisesRegex(ValueError, "differs from frozen|files missing"):
                    r.check_files(guard, control, boundary=operations["boundary"])
                self.assertEqual(list(path.parent.iterdir()), [path])
                self.assertEqual(path.read_bytes(), raw)
                self.assertEqual(guard._signature(path.stat()), before)
                self.assertFalse((guard.root / "build").exists())

    def test_cli_check_selects_readonly_preparation_not_restoration(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            r.restore_files(guard, control, artifacts, **operations)
            with patch.object(r, "prepare_delivery", return_value=(guard, control, None, operations)) as prep, \
                 patch.object(r, "prepare", side_effect=AssertionError("delivery check must not replay production")), \
                 patch.object(r, "restore_files", side_effect=AssertionError("check must not restore")), \
                 patch("sys.argv", ["restore_master.py", "--repository", folder, "--check"]), \
                 redirect_stdout(io.StringIO()) as output:
                r.main()
            prep.assert_called_once_with(Path(folder), check=True)
            self.assertEqual(json.loads(output.getvalue())["status"], "checked")

    def test_replay_requires_explicit_rebuild(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            with patch.object(r, "prepare", return_value=(guard, control, artifacts, operations)) as replay, \
                 patch.object(r, "prepare_delivery", side_effect=AssertionError("replay must use original inputs")), \
                 redirect_stdout(io.StringIO()):
                self.assertEqual(r.main(["--repository", folder, "--rebuild"]), 0)
            replay.assert_called_once_with(Path(folder))

    def write_delivery_controls(self, root, control):
        def write(path, document):
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            raw = json.dumps(document).encode()
            target.write_bytes(raw)
            return {"path": path, "sha256": r.sha(raw), "bytes": len(raw)}
        checksum = write(r.CHECKSUMS, control)
        gate = write(r.GATE, {
            "editorial_decisions": {"local_master_accepted": True},
            "artifact_locks": {"local_master_accepted": [checksum]},
        })
        write(r.RESULT, {"operation": "install-master", "facts": {"M7_milestone": {
            "state": "accepted", "blockers": [],
        }}, "outputs": [gate]})

    def committed_delivery(self, folder):
        guard, control, artifacts, operations = self.fixture(folder)
        root = guard.root
        self.write_delivery_controls(root, control)
        r.restore_files(guard, control, artifacts, **operations)
        git = ["git", "-C", str(root), "-c", "user.name=Tester", "-c", "user.email=tester@local",
               "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"]
        for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "fixture"]):
            subprocess.run([*git, *args], check=True, capture_output=True)
        return root, control, artifacts

    def test_committed_delivery_restores_without_production_files_or_receipts(self):
        with TemporaryDirectory() as folder:
            root, _, artifacts = self.committed_delivery(folder)
            for name in artifacts:
                (root / r.domain_name(name)).unlink()  # Only this test's disposable checkout.
            with patch.object(r, "prepare", side_effect=AssertionError("do not open production")), \
                 redirect_stdout(io.StringIO()):
                self.assertEqual(r.main(["--repository", folder]), 0)
                self.assertEqual(r.main(["--repository", folder, "--check"]), 0)
            self.assertEqual({name: (root / r.domain_name(name)).read_bytes() for name in artifacts}, artifacts)
            self.assertFalse((root / "build").exists())

    def test_check_refuses_a_rewritten_gate_or_reception_in_the_worktree(self):
        with TemporaryDirectory() as folder:
            root, control, artifacts = self.committed_delivery(folder)
            original_reception = (root / r.RESULT).read_bytes()
            name = sorted(artifacts)[0]
            new_bytes = b"unaccepted replacement"
            (root / r.domain_name(name)).write_bytes(new_bytes)
            for row in control["files"]:
                if row["path"] == name:
                    row["sha256"] = r.sha(new_bytes)
            control["tree_sha256"] = r.sha(json.dumps(control["files"], ensure_ascii=False, sort_keys=True,
                                                      separators=(",", ":")).encode())
            self.write_delivery_controls(root, control)
            with self.assertRaisesRegex(ValueError, "differs from its lock: .*installed-master"):
                r.prepare_delivery(root, check=True)
            (root / r.RESULT).write_bytes(original_reception)
            with self.assertRaisesRegex(ValueError, "differs from its lock: .*delivery-gate"):
                r.prepare_delivery(root, check=True)

    def test_missing_partial_and_idempotent_keep_existing_bytes_and_identity(self):
        for retained in (0, 1, 2, 3):
            with self.subTest(retained=retained), TemporaryDirectory() as folder:
                guard, control, artifacts, operations = self.fixture(folder)
                before = {}
                for name in sorted(artifacts)[:retained]:
                    path = guard._path(r.domain_name(name))
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(artifacts[name])
                    before[name] = guard._signature(path.stat())
                result = r.restore_files(guard, control, artifacts, **operations)
                self.assertEqual(len(result["created"]), 3 - retained)
                self.assertEqual({name: guard._signature(guard._path(r.domain_name(name)).stat()) for name in before}, before)
                for name, raw in artifacts.items():
                    self.assertEqual(guard._path(r.domain_name(name)).read_bytes(), raw)
                complete = r.inventory(guard, r.frozen_files(control))
                self.assertEqual(r.restore_files(guard, control, artifacts, **operations)["status"], "already-present")
                self.assertEqual(r.inventory(guard, r.frozen_files(control)), complete)
                self.assertEqual((guard.root / "accepted-control.json").read_bytes(), b"unchanged accepted evidence")
                self.assertFalse((guard.root / "build").exists())

    def test_drift_with_missing_refuses_every_write(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            name = sorted(artifacts)[0]
            bad = guard._path(r.domain_name(name))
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
                extra = guard.root / r.MASTER_DIR / "unknown"
                extra.parent.mkdir(parents=True)
                extra.mkdir() if directory else extra.write_bytes(b"not disposable")
                with self.assertRaisesRegex(ValueError, "unexpected master"):
                    r.restore_files(guard, control, artifacts, **operations)
                self.assertTrue(extra.exists())

    def test_symbolic_link_refused(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            name = sorted(artifacts)[0]
            path = guard._path(r.domain_name(name))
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
            path = guard._path(r.domain_name(name))
            path.parent.mkdir(parents=True)
            staged = guard.root / "interrupted-staging-original"
            staged.write_bytes(artifacts[name])
            os.link(staged, path)
            before = guard._signature(path.stat())
            self.assertEqual(path.stat().st_nlink, 2)
            result = r.restore_files(guard, control, artifacts, **operations)
            self.assertEqual(result["status"], "restored")
            self.assertEqual(result["matched"], [r.domain_name(name)])
            self.assertEqual(guard._signature(path.stat()), before)
            self.assertEqual(staged.read_bytes(), artifacts[name])

    def test_linked_parent_rejected_even_without_host_link_creation_privilege(self):
        for method in ("is_symlink", "is_junction"):
            with self.subTest(method=method), TemporaryDirectory() as folder:
                guard, control, artifacts, operations = self.fixture(folder)
                output = guard.root / r.MASTER_DIR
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
                self.assertFalse((guard.root / r.MASTER_DIR).exists())
                self.assertFalse((guard.root / "build").exists())

    def test_publication_failure_retains_exact_partial_and_retry_converges(self):
        with TemporaryDirectory() as folder:
            guard, control, artifacts, operations = self.fixture(folder)
            retained = guard._path(r.domain_name("build/master/manifest.json"))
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
            self.assertEqual(calls[0].read_bytes(), artifacts["build/master/" + calls[0].name])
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
            self.assertFalse(list((guard.root / r.MASTER_DIR).glob("*")))


@unittest.skipUnless(os.environ.get("IMMORTAL_CURRENT_READ_INTEGRATION") == "1",
                     "opt-in accepted M7 delivery read checks")
class CurrentMasterReadTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[1]

    @contextmanager
    def read_only(self):
        """Observe real IO; only published metadata and read-only Git are needed."""
        active = [True]
        root = os.path.normcase(str(self.root))
        build = os.path.join(root, "build")
        receipts = os.path.join(root, "data", "governance", "task-receipts.tsv")
        git = ["git", "--no-replace-objects", "-C", str(self.root)]
        head = subprocess.check_output([*git, "rev-parse", "--verify", "HEAD^{commit}"]).decode().strip()
        allowed = [
            [*git, "rev-parse", "--show-toplevel"],
            [*git, "rev-parse", "--verify", "HEAD^{commit}"],
            [*git, "cat-file", "blob", f"{head}:{r.RESULT}"],
        ]
        def inside(value, base):
            if not isinstance(value, (str, bytes, os.PathLike)):
                return False
            name = os.path.normcase(os.path.abspath(os.fsdecode(value)))
            return name == base or name.startswith(base + os.sep)
        def audit(event, args):
            if not active[0]:
                return
            if event == "open":
                self.assertFalse(inside(args[0], build), "physical build read")
                self.assertFalse(inside(args[0], receipts), "historical receipt read")
                mode, flags = args[1:3]
                writing = (isinstance(mode, str) and any(c in mode for c in "wax+")) or (
                    isinstance(flags, int) and flags & (
                        os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
                self.assertFalse(writing and inside(args[0], root), "repository write")
            elif event in {"os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.link",
                           "os.symlink", "os.chmod", "os.utime", "os.truncate"}:
                paths = args[:2] if event in {"os.rename", "os.link", "os.symlink"} else args[:1]
                self.assertFalse(any(inside(name, root) for name in paths), "repository mutation")
            elif event == "subprocess.Popen":
                command = args[1]
                self.assertIn(command, [subprocess.list2cmdline(expected) if isinstance(command, str)
                                        else expected for expected in allowed],
                              "only the accepted Git identity is needed")
        sys.addaudithook(audit)
        try:
            yield
        finally:
            active[0] = False

    def test_current_master_reads_without_old_stage_gates_or_reconstruction(self):
        with self.read_only(), ExitStack() as stack:
            for name in ("require_m2_external_acceptance_for_m3", "_m3_post_m2_successor_prestate",
                         "validate_nomenclature", "run_build", "build_expected_master_artifacts"):
                stack.enter_context(patch.object(p, name, side_effect=AssertionError(name + " was called")))
            guard, control, artifacts, operations = r.prepare_delivery(self.root, check=True)
            self.assertIsNone(artifacts)
            result = r.check_files(guard, control, boundary=operations["boundary"])
            self.assertEqual(result, {"status": "checked", "created": [],
                "matched": sorted(r.domain_name(name) for name in r.CANONICAL)})
            self.assertEqual(len(result["matched"]), 3)

    def test_current_manifest_drift_is_specific_and_never_written(self):
        target = self.root / r.MASTER_DIR / "manifest.json"
        original = target.read_bytes()
        signature = bounded.ReadGuard._signature(target.stat())
        native_read = Path.read_bytes
        changed = []
        def drift(path):
            raw = native_read(path)
            if path == target:
                changed.append(True)
                return raw + b"\n"
            return raw
        with self.read_only(), patch.object(Path, "read_bytes", drift):
            with self.assertRaisesRegex(ValueError,
                    r"^existing master differs from frozen bytes: build/master/manifest\.json$"):
                guard, control, _, operations = r.prepare_delivery(self.root, check=True)
                r.check_files(guard, control, boundary=operations["boundary"])
        self.assertEqual(changed, [True])
        self.assertEqual(target.read_bytes(), original)
        self.assertEqual(bounded.ReadGuard._signature(target.stat()), signature)


if __name__ == "__main__":
    unittest.main()
