"""Exact domain JSONL versions; storage changes do not re-sign literary work."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

from scripts import record_versions as rv
from scripts import editorial_delta as editorial


class RecordVersionsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="record-versions-test-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.root = self.directory / "source"
        self.root.mkdir()
        self.stage = self.directory / "candidate"
        self.bundle_path = "data/nomenclature/history/record-versions/example/bundle.json"
        self.names = {"base": "data/literary/base.jsonl", "next": "data/literary/next.jsonl"}
        first = {"item": "NOM-1", "meaning": "原始判断", "voice": "speaker"}
        second = {"item": "NOM-2", "condition": "限于此处"}
        self.raw = {
            "base": (json.dumps(first, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
                     + json.dumps(second, ensure_ascii=False, separators=(",", ":")).encode() + b"\r\n"),
            "next": (json.dumps(first, ensure_ascii=False).encode() + b"\n"
                     + b'{"item":"NOM-3","meaning":"genuine new decision"}\n'
                     + json.dumps(second, ensure_ascii=False, separators=(",", ":")).encode() + b"\r\n"),
        }
        for ident, name in self.names.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(self.raw[ident])
        self.report = rv.build_record_bundle(self.root, self.bundle_path, self.names, self.stage, base_version="base")
        # Only candidate bundle/delta are installed in this isolated fixture.
        for name in self.report["candidate_files"]:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((self.stage / name).read_bytes())
        self.bundle = json.loads((self.root / self.bundle_path).read_bytes())

    def read(self, ident="next", **changes):
        args = dict(root=self.root, bundle_path=self.bundle_path, version_id=ident,
                    expected_path=self.names[ident], expected_sha256=hashlib.sha256(self.raw[ident]).hexdigest(),
                    expected_bytes=len(self.raw[ident]))
        args.update(changes)
        return rv.read_record_bundle(**args)

    def edit_bundle(self, bundle):
        (self.root / self.bundle_path).write_text(json.dumps(bundle), encoding="utf-8")

    def test_exact_bytes_before_and_after_removing_only_expanded_successor(self):
        for ident in self.names:
            self.assertEqual(self.read(ident), self.raw[ident])
        (self.root / self.names["next"]).unlink()
        self.assertEqual(self.read(), self.raw["next"])
        self.assertFalse((self.root / self.names["next"]).exists())
        self.assertFalse((self.stage / self.names["base"]).exists())
        operations = self.bundle["versions"][1]["operations"]
        self.assertEqual([op["op"] for op in operations], ["copy", "literal", "copy"])
        self.assertEqual(operations[0]["profile"], "default-space")
        self.assertEqual(operations[-1]["profile"], "raw")
        self.assertEqual(self.report["exact_versions_verified"], ["base", "next"])

    def test_wrong_selection_or_original_lock_never_falls_back(self):
        for change in ({"version_id": "missing"}, {"expected_path": "data/another.jsonl"},
                       {"expected_sha256": "F" * 64}, {"expected_bytes": 1},
                       {"expected_bytes": True}):
            with self.subTest(change=change), self.assertRaises(rv.RecordVersionError):
                self.read(**change)

    def test_existing_original_drift_is_not_masked_by_reconstruction(self):
        (self.root / self.names["next"]).write_bytes(b"different existing original\n")
        with self.assertRaises(rv.RecordVersionError):
            self.read()

    def test_existing_read_scope_rechecks_all_physical_inputs_at_exit(self):
        targets = (self.bundle_path, self.names["base"], self.names["next"],
                   self.bundle["versions"][1]["delta"]["path"])
        for name in targets:
            target = self.root / name
            original = target.read_bytes()
            try:
                with self.subTest(changed_after_read=name), self.assertRaises(editorial.EditorialDeltaError):
                    with editorial._editorial_read_scope(self.root.resolve()):
                        self.assertEqual(self.read(), self.raw["next"])
                        target.write_bytes(original + b"changed after read\n")
            finally:
                target.write_bytes(original)
            self.assertIsNone(editorial._ACTIVE_READ_SCOPE.get())

    def test_base_drift_missing_or_changed_delta_are_rejected(self):
        base = self.root / self.names["base"]
        base.write_bytes(b"changed base\n")
        with self.assertRaises(rv.RecordVersionError):
            self.read()
        base.write_bytes(self.raw["base"])
        delta = self.root / self.bundle["versions"][1]["delta"]["path"]
        raw = delta.read_bytes()
        delta.write_bytes(raw + b"changed\n")
        with self.assertRaises(rv.RecordVersionError):
            self.read()
        delta.unlink()
        with self.assertRaisesRegex(rv.RecordVersionError, "unavailable"):
            self.read()

    def test_invalid_operations_and_duplicate_versions_fail_closed(self):
        changes = (
            lambda b: b["versions"].append(copy.deepcopy(b["versions"][0])),
            lambda b: b["versions"][1].update(source_path=b["versions"][0]["source_path"]),
            lambda b: b["versions"][1]["operations"][0].update(start=999),
            lambda b: b["versions"][1]["operations"][0].update(count=-1),
            lambda b: b["versions"][1]["operations"][0].update(count=True),
            lambda b: b["versions"][1]["operations"][0].update(profile="invented"),
            lambda b: b["versions"][1]["operations"][1].update(start=999),
            lambda b: b["versions"][1].pop("delta"),
            lambda b: b["versions"][1].update(records=999),
            lambda b: b["versions"][1]["operations"][0].update(op="lookup"),
        )
        for change in changes:
            bundle = copy.deepcopy(self.bundle)
            change(bundle)
            self.edit_bundle(bundle)
            with self.subTest(change=change), self.assertRaises(rv.RecordVersionError):
                self.read()

    def test_paths_cannot_escape_or_use_implicit_aliases(self):
        for bad in ("../outside.jsonl", "/outside.jsonl", "C:/outside.jsonl", "data\\base.jsonl", "data/../base.jsonl"):
            with self.subTest(path=bad):
                bundle = copy.deepcopy(self.bundle)
                bundle["base"]["path"] = bad
                self.edit_bundle(bundle)
                with self.assertRaises(rv.RecordVersionError):
                    self.read()
        self.edit_bundle(self.bundle)
        with self.assertRaises(rv.RecordVersionError):
            self.read(bundle_path="../bundle.json")

    def test_symlink_or_reparse_input_rejected(self):
        base = (self.root / self.names["base"]).resolve()
        linked = rv._linked
        with mock.patch.object(rv, "_linked", side_effect=lambda path: path == base or linked(path)):
            with self.assertRaisesRegex(rv.RecordVersionError, "symlink/reparse"):
                self.read()

    def test_real_symlink_parent_rejected_where_supported(self):
        link = self.root / "linked"
        try:
            link.symlink_to(self.root / "data", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("native symlinks unavailable to this test account")
        with self.assertRaisesRegex(rv.RecordVersionError, "symlink/reparse"):
            self.read(bundle_path="linked/nomenclature/history/record-versions/example/bundle.json")

    def test_duplicate_json_keys_rejected(self):
        path = self.root / self.bundle_path
        raw = path.read_bytes()
        path.write_bytes(b'{"schema":"invalid",' + raw[1:])
        with self.assertRaisesRegex(rv.RecordVersionError, "duplicate JSON key"):
            self.read()

    def test_builder_refuses_checkout_output_and_overwrite(self):
        with self.assertRaisesRegex(rv.RecordVersionError, "outside"):
            rv.build_record_bundle(self.root, self.bundle_path, self.names, self.root / "build")
        saved = {name: (self.stage / name).read_bytes() for name in self.report["candidate_files"]}
        with self.assertRaisesRegex(rv.RecordVersionError, "overwrite"):
            rv.build_record_bundle(self.root, self.bundle_path, self.names, self.stage)
        self.assertEqual(saved, {name: (self.stage / name).read_bytes() for name in saved})

    def test_builder_cannot_replace_an_original_with_its_descriptor(self):
        with self.assertRaisesRegex(rv.RecordVersionError, "overlaps an original"):
            rv.build_record_bundle(self.root, self.names["base"], self.names,
                                   self.directory / "overlap", base_version="base")
        self.assertEqual((self.root / self.names["base"]).read_bytes(), self.raw["base"])

    def test_cli_explicit_versions_and_duplicate_rejection(self):
        output = self.directory / "cli"
        args = ["build", "--root", str(self.root), "--bundle-path", self.bundle_path,
                "--output-root", str(output), "--base-version", "base"]
        for ident, name in self.names.items():
            args.extend(["--version", f"{ident}={name}"])
        with redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(rv.main(args), 0)
        self.assertEqual(json.loads(stream.getvalue())["versions"], 2)
        with self.assertRaisesRegex(rv.RecordVersionError, "duplicate"):
            rv.main(args + ["--version", "base=data/another.jsonl"])

    def test_compact_profile_and_missing_final_newline_preserve_bytes(self):
        data = {"meaning": "甲", "scope": "只此处"}
        versions = {"spaced": "data/more/spaced.jsonl", "compact": "data/more/compact.jsonl"}
        original = json.dumps(data, ensure_ascii=False).encode()  # No final newline.
        compact = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
        for ident, raw in (("spaced", original), ("compact", compact)):
            target = self.root / versions[ident]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        output = self.directory / "compact"
        name = "data/more/bundle.json"
        report = rv.build_record_bundle(self.root, name, versions, output, base_version="spaced")
        bundle = json.loads((output / name).read_bytes())
        self.assertEqual(bundle["versions"][1]["operations"][0]["profile"], "compact")
        for candidate in report["candidate_files"]:
            (self.root / candidate).write_bytes((output / candidate).read_bytes())
        self.assertEqual(rv.read_record_bundle(self.root, name, "compact", versions["compact"],
                         hashlib.sha256(compact).hexdigest(), len(compact)), compact)
        self.assertEqual(rv.read_record_bundle(self.root, name, "spaced", versions["spaced"],
                         hashlib.sha256(original).hexdigest(), len(original)), original)


if __name__ == "__main__":
    unittest.main()
