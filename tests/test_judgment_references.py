"""Lossless domain-record references without changing signed judgment bytes."""
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts import editorial_delta as d
from scripts import judgment_references as j


class JudgmentReferenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="judgment-references-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.original_name = "data/judgments/adjudication.json"
        self.source_name = "data/judgments/counter-review.json"
        self.source = {"task_id": "actual-counter", "items": [
            {"item_id": "NOM-1", "reason": "speaker only", "condition": {"voice": "uncertain"}},
            {"item_id": "NOM-2", "reason": "retain distinct use"},
        ]}
        self.original = {"task_id": "actual-adjudicator", "disposition": "accepted",
                         "full_C": copy.deepcopy(self.source),
                         "items": [{"item_id": row["item_id"], "C": copy.deepcopy(row),
                                    "reason": "explicit independent disposition"}
                                   for row in self.source["items"]],
                         "unknown_literary_field": "must not disappear"}
        self.original_raw = (json.dumps(self.original, ensure_ascii=False, indent=2) + "\r\n").encode()
        self.source_raw = (json.dumps(self.source, ensure_ascii=False, indent=2) + "\n").encode()
        self.sha = d._sha(self.original_raw)
        self.source_sha = d._sha(self.source_raw)
        (self.root / "data/judgments").mkdir(parents=True)
        (self.root / self.original_name).write_bytes(self.original_raw)
        (self.root / self.source_name).write_bytes(self.source_raw)
        (self.root / ".gitattributes").write_bytes(b"* -text\n")
        self.env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "signed originals")
        self.revision = self.git("rev-parse", "HEAD").decode().strip()
        self.view_path = self.root / "data/judgments/adjudication.reading.json"
        self.document = copy.deepcopy(self.original)
        self.document["full_C"] = self.ref("")
        for index, row in enumerate(self.document["items"]):
            row["C"] = self.ref(f"/items/{index}")
        self.view = {"kind": j.KIND, "original": {"path": self.original_name,
                    "sha256": self.sha, "bytes": len(self.original_raw)},
                    "source_git_commit": self.revision, "document": self.document}
        self.save()

    def git(self, *args):
        return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *args], check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env).stdout

    def ref(self, pointer, **extra):
        return {j.REFERENCE_KEY: {"path": self.source_name, "sha256": self.source_sha,
                                 "pointer": pointer, **extra}}

    def save(self):
        self.view_path.write_bytes((json.dumps(self.view, ensure_ascii=False)).encode('utf-8'))

    def read(self, **changes):
        args = {"root": self.root, "view_path": self.view_path, "expected_path": self.original_name,
                "expected_sha256": self.sha, "expected_bytes": len(self.original_raw)}
        return j.read_judgment_view(**(args | changes))

    def test_complete_object_and_distinct_judgment_survive_without_original_worktree(self):
        (self.root / self.original_name).unlink()
        before = self.git("status", "--porcelain")
        self.assertEqual(self.read(), self.original)
        raw = j.read_judgment_original_bytes(self.root, self.view_path, self.original_name,
                                            self.sha, len(self.original_raw))
        self.assertEqual(raw, self.original_raw)
        self.assertNotEqual(raw, json.dumps(self.read(), separators=(",", ":")).encode())
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertFalse((self.root / self.original_name).exists())
        self.assertFalse((self.root / "build").exists())

    def test_absent_source_uses_only_the_explicit_revision(self):
        (self.root / self.source_name).unlink()
        self.assertEqual(self.read(), self.original)
        self.document["full_C"][j.REFERENCE_KEY]["source_git_commit"] = "0" * 40
        self.save()
        with self.assertRaises(j.JudgmentReferenceError):
            self.read()
        self.assertFalse((self.root / self.source_name).exists())

    def test_existing_source_drift_is_not_hidden_by_git(self):
        (self.root / self.source_name).write_bytes(self.source_raw.replace(b"speaker only", b"everyone"))
        with self.assertRaises(j.JudgmentReferenceError):
            self.read()

    def test_existing_target_drift_is_not_hidden_by_its_old_git_identity(self):
        (self.root / self.original_name).write_bytes(self.original_raw.replace(b"actual-adjudicator", b"other-adjudicator"))
        with self.assertRaises(j.JudgmentReferenceError):
            self.read()
        # This separate method explicitly reads historical identity, not a
        # validated current semantic view or a replacement acceptance claim.
        self.assertEqual(j.read_judgment_original_bytes(
            self.root, self.view_path, self.original_name, self.sha, len(self.original_raw)), self.original_raw)

    def test_view_drift_after_return_is_caught_by_existing_outer_read_scope(self):
        with self.assertRaises(j.JudgmentReferenceError):
            with d._editorial_read_scope(self.root):
                self.assertEqual(self.read(), self.original)
                self.view_path.write_bytes(self.view_path.read_bytes() + b"\n")

    def test_root_record_list_is_preserved_and_reordering_fails(self):
        self.original = copy.deepcopy(self.source["items"])
        self.original_raw = (json.dumps(self.original, indent=2) + "\n").encode()
        self.sha = d._sha(self.original_raw)
        (self.root / self.original_name).write_bytes(self.original_raw)
        self.git("add", self.original_name)
        self.git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "exact record list")
        self.revision = self.git("rev-parse", "HEAD").decode().strip()
        self.view["source_git_commit"] = self.revision
        self.view["original"] = {"path": self.original_name, "sha256": self.sha, "bytes": len(self.original_raw)}
        self.view["document"] = [self.ref("/items/0"), self.ref("/items/1")]
        self.save()
        self.assertEqual(self.read(), self.original)
        self.view["document"].reverse()
        self.save()
        with self.assertRaises(j.JudgmentReferenceError):
            self.read()

    def test_full_equivalence_not_just_required_machine_fields(self):
        for mutate in (
            lambda: self.document.pop("unknown_literary_field"),
            lambda: self.document.update(task_id="different-adjudicator"),
            lambda: self.document["items"][0].update(reason="changed disposition"),
            lambda: self.document["items"][0].update(C=self.ref("/items/1")),
        ):
            previous = copy.deepcopy(self.document)
            mutate()
            self.save()
            with self.assertRaises(j.JudgmentReferenceError):
                self.read()
            self.document.clear()
            self.document.update(previous)

    def test_selected_original_identity_cannot_be_redefined_by_view(self):
        for changes in ({"expected_sha256": "0" * 64}, {"expected_bytes": len(self.original_raw) + 1},
                        {"expected_bytes": True}, {"expected_path": self.source_name}):
            with self.subTest(changes=changes), self.assertRaises(j.JudgmentReferenceError):
                self.read(**changes)
        for revision in ("HEAD", "0" * 40):
            self.view["source_git_commit"] = revision
            self.save()
            with self.subTest(revision=revision), self.assertRaises(j.JudgmentReferenceError):
                self.read()

    def test_unsafe_or_nonrecord_references_fail(self):
        for changes in ({"path": "../counter-review.json"}, {"path": "data/NUL.json"},
                        {"path": self.original_name}, {"path": "data/other.reading.json"},
                        {"sha256": "0" * 64}, {"pointer": "/missing"},
                        {"pointer": "/items/01"}, {"pointer": "/items/0/reason"},
                        {"pointer": "/bad~2escape"}, {"source_git_commit": "HEAD"}):
            self.document["full_C"] = self.ref("")
            self.document["full_C"][j.REFERENCE_KEY].update(changes)
            self.save()
            with self.subTest(changes=changes), self.assertRaises(j.JudgmentReferenceError):
                self.read()
        self.document["full_C"] = self.ref("") | {"hidden_condition": "must not be dropped"}
        self.save()
        with self.assertRaises(j.JudgmentReferenceError):
            self.read()


if __name__ == "__main__":
    unittest.main()
