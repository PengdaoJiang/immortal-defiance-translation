"""Physical/domain reads and existing lock/observer contracts; no legacy index."""
import hashlib
import io
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path as NativePath
import tempfile
import unittest
from unittest import mock

from scripts import project_paths as paths
from scripts import editorial_delta as editorial
from scripts import novel_pipeline as pipeline
from scripts import m3_m2_validation_reuse as reuse


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


class ProjectPathTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory(prefix="physical-project-paths-")
        self.addCleanup(area.cleanup)
        self.native = NativePath(area.name).resolve()
        self.root = paths.Path(self.native)

    def put(self, name, raw):
        target = self.native / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        return paths.Path(target)

    def test_native_reads_do_not_patch_pathlib(self):
        native_open = NativePath.open
        path = self.put("data/editorial/p.json", b"original")
        self.assertEqual(path.read_bytes(), b"original")
        self.assertEqual(paths.real_read_path(path), NativePath(path))
        self.assertEqual(paths.read_path_dependencies(path), (NativePath(path),))
        self.assertIs(NativePath.open, native_open)

    def test_live_build_is_an_ordinary_physical_file(self):
        path = self.put("build/current.txt", b"working")
        self.assertEqual(path.read_bytes(), b"working")
        self.assertEqual(list(path.parent.iterdir()), [path])
        self.assertEqual(list(path.parent.glob("*.txt")), [path])
        self.assertEqual(list(path.parent.rglob("*.txt")), [path])

    def test_missing_old_address_never_uses_even_a_present_legacy_table(self):
        self.put("data/governance/legacy-path-bindings.json", b"not even JSON")
        original = self.put("data/nomenclature/batches/attempts/p.json", b"locked")
        missing = self.root / "build/old/p.json"
        self.assertFalse(missing.exists())
        self.assertFalse(missing.is_file())
        self.assertFalse(missing.parent.is_dir())
        self.assertEqual(list(missing.parent.glob("**/*")), [])
        with self.assertRaises(FileNotFoundError):
            paths.pinned_path(missing, digest(b"locked")).read_bytes()
        self.assertEqual(original.read_bytes(), b"locked")

    def test_no_index_codec_writer_or_virtual_listing_api_remains(self):
        for name in ("_load_index", "prepare_domain_handoff", "encode_domain_bindings",
                     "decode_domain_bindings", "DOMAIN_BINDINGS", "ARCHIVE_MANIFEST"):
            self.assertFalse(hasattr(paths, name), name)
        self.assertFalse(hasattr(paths.Path, "legacy_glob"))

    def test_pinned_resolve_retains_identity_without_resurrecting_missing_file(self):
        missing = paths.pinned_path(self.root / "build/retired.txt", "A" * 64)
        self.assertEqual(missing.resolve()._expected_sha256, "A" * 64)
        with self.assertRaises(FileNotFoundError):
            missing.resolve(strict=True)
        self.assertFalse((self.native / "build").exists())

    def test_invalid_pin_is_rejected(self):
        for value in ("a" * 64, "A" * 63, None, 4):
            with self.subTest(value=value), self.assertRaises(paths.ProjectPathError):
                paths.pinned_path(self.root / "data/p.json", value)

    def test_explicit_domain_view_checks_exact_bytes_and_has_no_old_path_fallback(self):
        target = self.put("data/nomenclature/p.json", b"exact")
        entries = [dict(path="data/nomenclature/p.json",
                        storage_path="data/nomenclature/p.json", sha256=digest(b"exact"))]
        view = editorial.PinnedEditorialView(self.root, entries)
        self.assertEqual(view.read_bytes("data/nomenclature/p.json"), b"exact")
        target.write_bytes(b"changed")
        with self.assertRaises(editorial.EditorialDeltaError):
            editorial.PinnedEditorialView(self.root, entries).read_bytes("data/nomenclature/p.json")

    def test_m2_locked_reader_keeps_its_hash_check(self):
        self.put("data/nomenclature/p.json", b"exact")
        with mock.patch.object(pipeline, "ROOT", self.root):
            ref = dict(path="data/nomenclature/p.json", sha256=digest(b"exact"))
            self.assertEqual(pipeline._m2_locked_reference(ref).read_bytes(), b"exact")
            with self.assertRaises(pipeline.PipelineError):
                pipeline._m2_locked_reference({**ref, "sha256": digest(b"wrong")})

    def test_git_reader_never_substitutes_working_file(self):
        name = "data/nomenclature/p.json"
        self.put(name, b"working")
        def git(_self, *arguments):
            if arguments[:1] == ("rev-parse",):
                return str(self.native).encode() + b"\n"
            if arguments[:2] == ("cat-file", "-t"):
                return b"commit\n"
            return b"git original"
        with mock.patch.object(editorial.GitPinnedEditorialView, "_git", autospec=True, side_effect=git):
            entry = dict(path=name, storage_path=name, sha256=digest(b"git original"))
            view = editorial.GitPinnedEditorialView(self.root, [entry], commit_oid="a" * 40)
            self.assertEqual(view.read_bytes(name), b"git original")
            wrong = editorial.GitPinnedEditorialView(self.root,
                [{**entry, "sha256": digest(b"working")}], commit_oid="a" * 40)
            with self.assertRaisesRegex(editorial.EditorialDeltaError, "Git evidence binding changed"):
                wrong.read_bytes(name)

    def test_observer_tracks_domain_file_and_detects_drift(self):
        path = self.put("data/editorial/p.json", b"locked")
        index = self.put("data/governance/legacy-path-bindings.json", b"retired")
        native_open = NativePath.open
        with reuse.M3M2GuardReadSet() as observed:
            self.assertEqual(path.read_bytes(), b"locked")
            self.assertIs(NativePath.open, native_open)
        frozen = observed.freeze()
        self.assertEqual({key for key, _ in frozen.dependencies}, {os.path.normcase(str(path))})
        index.write_bytes(b"irrelevant change")
        reuse.assert_m3_m2_guard_dependencies_unchanged(frozen)
        path.write_bytes(b"actual drift")
        with self.assertRaises(reuse.M3M2AcceptanceReuseError):
            reuse.assert_m3_m2_guard_dependencies_unchanged(frozen)

    def test_scoped_old_source_reader_restores_project_hooks_only(self):
        path = self.put("data/source/history/original.txt", b"retained")
        project_open, native_open = paths.Path.open, NativePath.open
        fixture = ({path: b"signed prestate"}, None, "C" * 64, None, None, [])
        with mock.patch.object(pipeline, "_m2_source_old_read_bindings", return_value=fixture):
            with pipeline._m2_source_predecessor_reads(None, "C" * 64, {}, {},
                    candidate_root=self.root, originals={}):
                with reuse.M3M2GuardReadSet():
                    self.assertEqual(path.read_bytes(), b"signed prestate")
        self.assertIs(paths.Path.open, project_open)
        self.assertIs(NativePath.open, native_open)
        self.assertEqual(path.read_bytes(), b"retained")

    def test_cli_checks_domain_file_hash_and_cannot_resolve_old_address(self):
        path = self.put("data/editorial/p.txt", b"original")
        with mock.patch.object(paths, "__file__", str(self.native / "scripts/project_paths.py")):
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                self.assertEqual(paths._main(["data/editorial/p.txt", "--sha256", digest(b"original")]), 0)
            self.assertEqual(stdout.getvalue().strip(), str(path))
            for args in (["data/editorial/p.txt", "--sha256", "A" * 64],
                         ["build/old/p.txt"], ["../outside.txt"]):
                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    paths._main(args)

    def test_live_build_link_escape_is_rejected(self):
        self.put("data/p.txt", b"domain")
        link = self.native / "build/link"
        link.parent.mkdir()
        try:
            link.symlink_to(self.native / "data", target_is_directory=True)
        except OSError:
            self.skipTest("symlink privilege is unavailable")
        with self.assertRaises(paths.ProjectPathError):
            (self.root / "build/link/p.txt").read_bytes()


if __name__ == "__main__":
    unittest.main()
