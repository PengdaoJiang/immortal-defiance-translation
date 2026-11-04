"""Explicit original/excerpt reads, not another cache or acceptance layer."""
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

from scripts import editorial_delta as d


class EvidenceSelectionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="evidence-selection-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.name = "data/evidence.jsonl"
        self.file = self.root / self.name
        self.file.parent.mkdir()
        self.raw = ('{"id":"old","condition":"speaker only"}\r\n'
                    '{"id":"new","judgment":{"reason":"different judgment","a/b":"retained"}}\r\n').encode()
        self.file.write_bytes(self.raw)
        self.sha = d._sha(self.raw)

    def read(self, **kwargs):
        return d.read_evidence_selection(self.root, self.name, self.sha, **kwargs)

    def test_exact_line_and_pointer_preserve_complete_selected_judgment(self):
        result = self.read(line_1_based=2, pointer="/judgment")
        self.assertEqual(set(result), {"source", "selection", "content"})
        self.assertEqual(result["selection"], {"line_1_based": 2, "pointer": "/judgment"})
        self.assertEqual(result["content"], {"reason": "different judgment", "a/b": "retained"})
        self.assertEqual(result["source"], {"path": self.name, "sha256": self.sha})
        self.assertEqual(self.read(line_1_based=2, pointer="/judgment/a~1b")["content"], "retained")
        self.assertEqual(self.read()["content"].encode(), self.raw)
        self.assertEqual(self.file.read_bytes(), self.raw)
        self.assertFalse((self.root / "build").exists())

    def test_invalid_locator_and_drift_do_not_yield_an_excerpt(self):
        for selection in ({"line_1_based": 0}, {"line_1_based": 3}, {"line_1_based": True},
                          {"line_1_based": 2, "pointer": "/absent"},
                          {"line_1_based": 2, "pointer": "/bad~2escape"}):
            with self.subTest(selection=selection), self.assertRaises(d.EditorialDeltaError):
                self.read(**selection)
        self.file.write_bytes(self.raw.replace(b"speaker only", b"everyone"))
        with self.assertRaises(d.EditorialDeltaError):
            self.read(line_1_based=2, pointer="/judgment")

    def test_original_path_and_identity_are_required_before_selection(self):
        for name in ("../evidence.jsonl", str(self.file), "data/../evidence.jsonl",
                     "data/evidence.jsonl:stream", "data/evidence.jsonl.", "data/NUL"):
            with self.subTest(path=name), self.assertRaises(d.EditorialDeltaError):
                d.read_evidence_selection(self.root, name, self.sha, line_1_based=1)
        for digest in (None, "", "A" * 63, "Z" * 64, "0" * 64):
            with self.subTest(sha=digest), self.assertRaises(d.EditorialDeltaError):
                d.read_evidence_selection(self.root, self.name, digest, line_1_based=1)

    def test_json_selection_is_exact_and_rejects_ambiguous_originals(self):
        raw = b'{"rows":[{"condition":"speaker only"}],"":"empty key","~":"tilde"}'
        self.file.write_bytes(raw)
        def select(pointer):
            return d.read_evidence_selection(self.root, self.name, d._sha(raw), pointer=pointer)
        self.assertEqual(select("")["content"], json.loads(raw))
        self.assertEqual(select("/rows/0/condition")["content"], "speaker only")
        self.assertEqual(select("/")["content"], "empty key")
        self.assertEqual(select("/~0")["content"], "tilde")
        for pointer in ("/rows/00", "/rows/-1", "/rows/1", "/rows/-", "rows/0"):
            with self.subTest(pointer=pointer), self.assertRaises(d.EditorialDeltaError):
                select(pointer)
        for raw in (b'{"condition":"one","condition":"two"}', b'{"value":NaN}'):
            self.file.write_bytes(raw)
            with self.subTest(raw=raw), self.assertRaises(d.EditorialDeltaError):
                select("")

    def test_exact_git_history_does_not_use_or_recreate_working_copy(self):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        def git(*args):
            return subprocess.run(["git", "-c", "core.autocrlf=false", "-c", f"core.attributesFile={os.devnull}", "-C", str(self.root), *args], check=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env).stdout
        git("init", "-q")
        (self.root / ".gitattributes").write_bytes(b"* -text\n")
        git("add", ".")
        git("-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "-qm", "exact original")
        revision = git("rev-parse", "HEAD").decode().strip()
        self.file.unlink()
        before = git("status", "--porcelain")
        with self.assertRaises(d.EditorialDeltaError):
            self.read(line_1_based=1, pointer="/condition")
        self.assertEqual(self.read(commit_oid=revision, line_1_based=1, pointer="/condition")["content"], "speaker only")
        self.assertFalse(self.file.exists())
        self.assertEqual(git("status", "--porcelain"), before)
        self.file.write_bytes(b"different live content")
        self.assertEqual(self.read(commit_oid=revision, line_1_based=1, pointer="/condition")["content"], "speaker only")
        live_sha = d._sha(self.file.read_bytes())
        self.assertEqual(d.read_evidence_selection(self.root, self.name, live_sha)["content"], "different live content")
        with self.assertRaises(d.EditorialDeltaError):
            d.read_evidence_selection(self.root, self.name, live_sha, commit_oid=revision)
        for bad in ("HEAD", "0" * 40):
            with self.subTest(commit=bad), self.assertRaises(d.EditorialDeltaError):
                self.read(commit_oid=bad)

    def test_cli_is_read_only_and_modes_cannot_mix(self):
        args = ["--root", str(self.root), "--read-evidence", self.name,
                "--evidence-sha256", self.sha, "--line", "2", "--json-pointer", "/judgment"]
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(d.main(args), 0)
        self.assertEqual(json.loads(out.getvalue())["content"]["reason"], "different judgment")
        for extra in (["--output", str(self.root / "out")], ["--field-deltas", self.name],
                      ["--use-deltas", self.name], ["--baseline-hashes", self.name],
                      ["--normalize-bundle", self.name]):
            with self.subTest(extra=extra), redirect_stderr(io.StringIO()):
                self.assertEqual(d.main(args + extra), 2)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(d.main(["--root", str(self.root)]), 2)
            self.assertEqual(d.main(["--root", str(self.root), "--read-evidence", self.name]), 2)
        for orphan in (["--evidence-sha256", self.sha], ["--evidence-commit", "0" * 40],
                       ["--line", "1"], ["--json-pointer", ""]):
            with self.subTest(orphan=orphan), redirect_stderr(io.StringIO()):
                self.assertEqual(d.main(["--root", str(self.root), *orphan]), 2)
        self.assertEqual(self.file.read_bytes(), self.raw)
        self.assertFalse((self.root / "out").exists())


if __name__ == "__main__":
    unittest.main()
