"""Current installation addresses; locked literary readers own evidence checks."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from scripts import novel_pipeline as p


class InstallAddressTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory(prefix="direct-install-")
        self.addCleanup(area.cleanup)
        self.root = Path(area.name).resolve()
        patch = mock.patch.object(p, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)
        self.formal = self.root / "data/nomenclature/manifest.json"
        self.formal.parent.mkdir(parents=True)
        self.formal.write_bytes(b"{}\n")

    def raw(self, name, *, digest="A" * 64, **extra):
        return json.dumps(dict(evidence=dict(path=name, sha256=digest), **extra)).encode()

    def check(self, raw, bindings=None):
        return p._prepare_install_evidence_handoff({self.formal: raw}, bindings)

    def test_domain_address_requires_no_alias_or_copy(self):
        self.assertIsNone(self.check(self.raw("data/nomenclature/batches/attempts/p.json")))
        self.assertEqual(self.formal.read_bytes(), b"{}\n")

    def test_new_build_addresses_rejected_in_all_spellings(self):
        for name in ("build/run/p.json", "BUILD\\run\\p.json", "./Build/run/p.json",
                     "data/../build/run/p.json"):
            with self.subTest(name=name), self.assertRaisesRegex(p.PipelineError, "build dependencies"):
                self.check(self.raw(name))

    def test_new_archive_addresses_rejected(self):
        for name in ("data/archive/old.json", "DATA\\ARCHIVE\\old.json",
                     "./data/source/../archive/old.json"):
            with self.subTest(name=name), self.assertRaisesRegex(p.PipelineError, "data/archive"):
                self.check(self.raw(name))

    def test_new_escape_rejected(self):
        with self.assertRaisesRegex(p.PipelineError, "escapes the project"):
            self.check(self.raw("build/../../outside.json"))

    def test_retired_bindings_rejected_without_reading_or_writing(self):
        with self.assertRaisesRegex(p.PipelineError, "alias installation is retired"):
            self.check(self.raw("build/run/p.json"), [
                dict(path="build/run/p.json", storage_path="data/p.json", sha256="A" * 64)])
        self.assertEqual(self.formal.read_bytes(), b"{}\n")
        self.assertFalse((self.root / "data/p.json").exists())

    def test_unchanged_old_reference_is_provenance_not_reopened(self):
        for name in ("build/old/p.json", "data/archive/old.json", "../historical.json"):
            with self.subTest(name=name):
                self.formal.write_bytes(self.raw(name))
                with mock.patch.object(p, "pinned_path", side_effect=AssertionError("reopened")):
                    self.assertIsNone(self.check(self.raw(name, notes="same locked history")))

    def test_changed_old_identity_is_not_inherited(self):
        self.formal.write_bytes(self.raw("build/old/p.json"))
        with self.assertRaisesRegex(p.PipelineError, "build dependencies"):
            self.check(self.raw("build/old/p.json", digest="B" * 64))

    def test_unhashed_prose_does_not_create_a_dependency(self):
        self.assertIsNone(self.check(json.dumps(dict(notes="build/old/p.json")).encode()))

    def test_nested_direct_formal_reference_is_checked(self):
        raw = json.dumps(dict(groups=[dict(evidence=dict(path="build/p.json", sha256="A" * 64))])).encode()
        with self.assertRaisesRegex(p.PipelineError, "build dependencies"):
            self.check(raw)

    def test_locked_domain_original_is_not_recursively_replayed(self):
        original = self.root / "data/nomenclature/batches/attempts/old/p.json"
        original.parent.mkdir(parents=True)
        old_bytes = self.raw("build/old/historical-input.json")
        original.write_bytes(old_bytes)
        raw = self.raw(original.relative_to(self.root).as_posix(), digest=p.sha256_bytes(old_bytes))
        with mock.patch.object(p, "pinned_path", side_effect=AssertionError("replayed old tree")):
            self.assertIsNone(self.check(raw))
        self.assertEqual(original.read_bytes(), old_bytes)
        self.assertFalse((self.root / "build").exists())

    def test_direct_jsonl_reference_is_checked(self):
        output = self.root / "data/nomenclature/locks.jsonl"
        with self.assertRaisesRegex(p.PipelineError, "build dependencies"):
            p._prepare_install_evidence_handoff({output: self.raw("build/p.json") + b"\n"}, None)

    def test_direct_receipt_output_must_not_be_build(self):
        registry = self.root / "data/governance/task-receipts.tsv"
        registry.parent.mkdir(parents=True)
        registry.write_bytes(b"output_path\toutput_sha256\n")
        candidate = "output_path\toutput_sha256\nbuild/p.json\t" + "A" * 64 + "\n"
        with self.assertRaisesRegex(p.PipelineError, "build dependencies"):
            p._install_receipt_registry(registry, candidate, None)
        self.assertEqual(registry.read_bytes(), b"output_path\toutput_sha256\n")

    def test_domain_receipt_install_has_no_alias_or_retirement_side_effect(self):
        registry = self.root / "data/governance/task-receipts.tsv"
        registry.parent.mkdir(parents=True)
        registry.write_bytes(b"output_path\toutput_sha256\n")
        text = "output_path\toutput_sha256\ndata/nomenclature/p.json\t" + "A" * 64 + "\n"
        self.assertEqual(p._install_receipt_registry(registry, text, None), {})
        self.assertEqual(registry.read_bytes(), text.encode())
        self.assertFalse((self.root / "data/governance/legacy-path-bindings.json").exists())

    def test_atomic_writer_and_post_write_verification_still_run(self):
        seen = []
        p._install_with_evidence_handoff({self.formal: b'{"new":true}'},
            handoff=None, verify=lambda: seen.append(self.formal.read_bytes()))
        self.assertEqual(seen, [b'{"new":true}'])

    def test_failed_post_write_verification_still_rolls_back(self):
        before = self.formal.read_bytes()
        def fail():
            self.assertEqual(self.formal.read_bytes(), b'{"new":true}')
            raise p.PipelineError("synthetic verification failure")
        with self.assertRaisesRegex(p.PipelineError, "synthetic verification"):
            p._install_with_evidence_handoff({self.formal: b'{"new":true}'}, handoff=None, verify=fail)
        self.assertEqual(self.formal.read_bytes(), before)

    def test_retired_handoff_object_cannot_reenter_writer(self):
        with self.assertRaisesRegex(p.PipelineError, "alias installation is retired"):
            p._install_with_evidence_handoff({self.formal: b"changed"}, handoff=object(), verify=lambda: None)
        self.assertEqual(self.formal.read_bytes(), b"{}\n")

    def test_all_six_cli_writers_reject_removed_alias_option(self):
        for command in ("m2-repair-assemble", "m3-assemble", "m2-receipts-assemble",
                        "m3-receipts-assemble", "receipts-assemble", "m4-receipts-assemble"):
            argv = [command, "--evidence-bindings", "removed.json"]
            if command == "receipts-assemble":
                argv += ["--candidate", "candidate.tsv"]
            with self.subTest(command=command), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                p.build_parser().parse_args(argv)

    def test_link_escape_rejected(self):
        with tempfile.TemporaryDirectory(prefix="outside-install-") as other:
            link = self.root / "data/linked"
            try:
                link.symlink_to(Path(other).resolve(), target_is_directory=True)
            except OSError:
                self.skipTest("symlink privilege is unavailable")
            with self.assertRaisesRegex(p.PipelineError, "escapes the project"):
                self.check(self.raw("data/linked/p.json"))


if __name__ == "__main__":
    unittest.main()
