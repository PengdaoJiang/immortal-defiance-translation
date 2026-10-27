"""Real existing commit witness; no clone, checkout, extraction or Git writes."""
from __future__ import annotations

import difflib
import importlib.util
from pathlib import Path
import sys
from types import ModuleType
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

SOURCE = ROOT / "scripts/editorial_delta.py"
source = SOURCE.read_text(encoding="utf-8")
old = "        key = (self.root, storage, expected)\n"
new = '        key = (self.root, storage, expected, getattr(view, "_storage_namespace", None))\n'
if source.count(old) != 1:
    raise RuntimeError("scope source changed; rebase this candidate")
revised = source.replace(old, new, 1)
delta = ModuleType("scripts.editorial_delta")
delta.__file__ = str(SOURCE)
delta.__package__ = "scripts"
exec(compile(revised, str(SOURCE) + " [isolated Git scope candidate]", "exec"), delta.__dict__)
spec = importlib.util.spec_from_file_location("isolated_git_pinned_view", HERE / "git_pinned_view_candidate.py")
adapter = importlib.util.module_from_spec(spec)
with mock.patch.dict(sys.modules, {"scripts.editorial_delta": delta}):
    spec.loader.exec_module(adapter)

COMMIT = "740315215f5f25b98d38e7a7be6f20b9d45377c4"
PREFIX = "build/native-construction/m3-install-compatibility-independent-sol-20261018/m0-exact-route-20261022/"
LOCKED = (
    ("review.md", "D0B42BA5E68C34556C49A1A7206A573FB4AF237E51DB11270075526BBB6D246F", 4219),
    ("input-locks.json", "3C4D69A1F9EF5C77499C698F67D94E7161F4EDC57BF4E0D6235684801C88BDC8", 19067),
    ("results.json", "C4F8E0F5AC63B2F46EB89403E18D0756D23413CBEE54EFC484A5E6B367E65986", 39509),
)


def bindings():
    return [{"path": PREFIX + name, "storage_path": PREFIX + name, "sha256": sha}
            for name, sha, _ in LOCKED]


class GitPinnedViewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Exact pre-existing immutable witness; no files copied by this test.
        cls.original = {PREFIX + name: (ROOT / (PREFIX + name)).read_bytes()
                        for name, _, _ in LOCKED}
        for name, sha, size in LOCKED:
            raw = cls.original[PREFIX + name]
            assert len(raw) == size and delta._sha(raw) == sha

    def view(self, rows=None, commit=COMMIT):
        return adapter.GitPinnedEditorialView(ROOT, bindings() if rows is None else rows, commit_oid=commit)

    def test_real_frozen_bytes_without_any_worktree_read_bytes(self):
        with mock.patch.object(Path, "read_bytes", side_effect=AssertionError("worktree access forbidden")):
            view = self.view()
            for path, expected in self.original.items():
                self.assertEqual(view.read_bytes(path), expected)
            view.verify()
        self.assertFalse(hasattr(view, "accepted"))

    def test_aliases_preserve_logical_members_and_identity_without_duplicate_storage(self):
        row = bindings()[0]
        rows = [{**row, "path": "data/historical-review-one.md"},
                {**row, "path": "data/historical-review-two.md"}]
        self.assertTrue(all(not (ROOT / row["path"]).exists() for row in rows))
        view = self.view(rows)
        self.assertEqual(len(view.paths), 2)
        self.assertEqual(view.version_id, delta.PinnedEditorialView(ROOT, rows).version_id)
        for logical in view.paths:
            self.assertEqual(view.read_bytes(logical), self.original[row["path"]])
        view.verify()

    def test_branch_short_id_and_noncommit_objects_reject(self):
        for bad in ("HEAD", "main", "7403152", COMMIT + "^", "0" * 40,
                    "411cf2433f87cc312cd851d8885dcb19e5fb27ae"):
            with self.subTest(commit=bad), self.assertRaises(delta.EditorialDeltaError):
                self.view(commit=bad)

    def test_missing_blob_never_falls_back_to_worktree(self):
        row = bindings()[0]
        missing = {**row, "storage_path": "build/storage-cleanup-20261022/git_pinned_view_candidate.py"}
        self.assertTrue((ROOT / missing["storage_path"]).is_file())
        with self.assertRaisesRegex(delta.EditorialDeltaError, "missing or unreadable"):
            self.view([missing]).read_bytes(row["path"])

    def test_wrong_hash_and_undeclared_member_reject(self):
        row = bindings()[0]
        with self.assertRaisesRegex(delta.EditorialDeltaError, "binding changed"):
            self.view([{**row, "sha256": "0" * 64}]).read_bytes(row["path"])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "undeclared"):
            self.view().read_bytes("data/not-declared.md")

    def test_unsafe_storage_and_wrong_checkout_root_reject(self):
        row = bindings()[0]
        for path in ("../escape.md", "C:/escape.md", "a:bad", "x/../bad"):
            with self.subTest(path=path), self.assertRaises(delta.EditorialDeltaError):
                self.view([{**row, "storage_path": path}])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "exact checkout root"):
            adapter.GitPinnedEditorialView(ROOT / "build", [row], commit_oid=COMMIT)

    def test_read_scope_never_uses_git_bytes_as_missing_disk_evidence(self):
        row = bindings()[0]
        git_view = self.view([row])
        disk_view = delta.PinnedEditorialView(ROOT, [row])
        with self.assertRaisesRegex(delta.EditorialDeltaError, "cannot read bound"):
            with delta._editorial_read_scope(ROOT):
                self.assertEqual(git_view.read_bytes(row["path"]), self.original[row["path"]])
                with mock.patch.object(Path, "read_bytes", side_effect=FileNotFoundError("fixture absent")):
                    disk_view.read_bytes(row["path"])

    def test_git_environment_cannot_redirect_repository_or_replace_objects(self):
        with mock.patch.dict("os.environ", {"GIT_DIR": "does-not-exist", "GIT_WORK_TREE": "wrong",
                                           "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.repositoryFormatVersion",
                                           "GIT_CONFIG_VALUE_0": "99"}):
            view = self.view()
            self.assertEqual(view.read_bytes(bindings()[0]["path"]), self.original[bindings()[0]["path"]])
            self.assertEqual(view._git_environment["GIT_NO_LAZY_FETCH"], "1")

    def test_read_scope_patch_is_exact(self):
        patch = "".join(difflib.unified_diff(source.splitlines(keepends=True), revised.splitlines(keepends=True),
                       fromfile="a/scripts/editorial_delta.py", tofile="b/scripts/editorial_delta.py"))
        self.assertEqual((HERE / "git-view-read-scope.patch").read_text(encoding="utf-8"), patch)

    def test_complete_insertion_patch_matches_tested_class_and_scope(self):
        class_text = (HERE / "git_pinned_view_candidate.py").read_text(encoding="utf-8")
        class_text = class_text[class_text.index("class GitPinnedEditorialView("):]
        full = revised.replace("import re\n", "import re\nimport subprocess\n", 1)
        full = full.replace("def read_accepted_editorial_controls(",
                            class_text + "\n\ndef read_accepted_editorial_controls(", 1)
        patch = "".join(difflib.unified_diff(source.splitlines(keepends=True), full.splitlines(keepends=True),
                       fromfile="a/scripts/editorial_delta.py", tofile="b/scripts/editorial_delta.py"))
        self.assertEqual((HERE / "git-pinned-view.patch").read_text(encoding="utf-8"), patch)


if __name__ == "__main__":
    if sys.argv[1:] == ["--print-full-patch"]:
        class_text = (HERE / "git_pinned_view_candidate.py").read_text(encoding="utf-8")
        class_text = class_text[class_text.index("class GitPinnedEditorialView("):]
        full = revised.replace("import re\n", "import re\nimport subprocess\n", 1)
        anchor = "def read_accepted_editorial_controls("
        assert full.count(anchor) == 1
        full = full.replace(anchor, class_text + "\n\n" + anchor, 1)
        print("".join(difflib.unified_diff(source.splitlines(keepends=True), full.splitlines(keepends=True),
                     fromfile="a/scripts/editorial_delta.py", tofile="b/scripts/editorial_delta.py")), end="")
    else:
        unittest.main()
