"""Offline tests for the contribution guard; fixtures contain no real identities."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_contribution_privacy as privacy


PUBLIC_EMAIL = "77777+synthetic-contributor@users.noreply.github.com"
PRIVATE_EMAIL = "synthetic" + ".private" + "@" + "mail.example.net"
FAKE_TOKEN = "gh" + "p_" + "abc012XY" * 4 + "pq78"
PRIVATE_PATH = "Z:" + "\\".join(("", "Users", "fixture-only", "local-notes.txt"))


@unittest.skipUnless(shutil.which("git"), "Git is needed for index/history fixtures")
class ContributionPrivacyTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="contribution-privacy-test-")
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name).resolve()
        self.repo = root / "checkout"
        self.repo.mkdir()
        empty_config = root / "empty.gitconfig"
        empty_config.touch()
        isolated_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        isolated_env.update(GIT_CONFIG_GLOBAL=str(empty_config), GIT_CONFIG_NOSYSTEM="1",
                            GIT_TERMINAL_PROMPT="0")
        env = patch.dict(os.environ, isolated_env, clear=True)
        env.start()
        self.addCleanup(env.stop)

        self.git("init", "-q", "-b", "main")
        self.git("config", "--local", "user.name", "Synthetic Contributor")
        self.git("config", "--local", "user.email", PUBLIC_EMAIL)
        self.git("config", "--local", "commit.gpgSign", "false")
        self.stage("README.md", b"Synthetic baseline.\n")
        self.git("commit", "-qm", "Synthetic baseline")
        self.base = self.git("rev-parse", "HEAD").strip()

        prior_dir = Path.cwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, prior_dir)
        base_override = patch.object(privacy, "SANITIZED_ROOT", self.base)
        base_override.start()
        self.addCleanup(base_override.stop)

    def git(self, *args):
        completed = subprocess.run(["git", *args], cwd=self.repo, check=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   encoding="utf-8")
        return completed.stdout

    def write(self, rel, data):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def stage(self, rel, data):
        path = self.write(rel, data)
        self.git("add", "-f", "--", rel)
        return path

    def scan(self, *args):
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed), contextlib.redirect_stderr(printed):
            result = privacy.main(list(args))
        return result, printed.getvalue()

    def expect_block(self, *args, hidden=()):
        result, report = self.scan(*args)
        self.assertEqual(result, 1, "a verified privacy finding should block")
        self.assertTrue(report.strip(), "a blocked contribution should explain the next step")
        self.expect_private_output(report, *hidden)

    def expect_private_output(self, report, *hidden):
        for value in (str(self.repo), self.repo.as_posix(), *hidden):
            self.assertFalse(value.casefold() in report.casefold(),
                             "guard echoed a private fixture value or machine-local path")

    def test_staged_secret_blocks_even_when_worktree_was_fixed(self):
        path = self.stage("notes/draft.md", f"temporary credential {FAKE_TOKEN}\n".encode())
        path.write_bytes(b"Revised in the worktree but not in the index.\n")
        self.expect_block("--staged", hidden=(FAKE_TOKEN,))

    def test_unstaged_content_is_not_read(self):
        path = self.stage("notes/draft.md", b"Suitable for contribution.\n")
        path.write_bytes(f"temporary credential {FAKE_TOKEN}\n".encode())
        result, report = self.scan("--staged")
        self.assertEqual(result, 0, "an unstaged secret is not an outgoing blob")
        self.expect_private_output(report, FAKE_TOKEN)

    def test_range_scans_a_secret_introduced_then_removed(self):
        rel = "notes/draft.md"
        self.stage(rel, f"temporary credential {FAKE_TOKEN}\n".encode())
        self.git("commit", "-qm", "First draft")
        self.git("rm", "-q", "--", rel)
        self.git("commit", "-qm", "Remove first draft")
        self.assertEqual(self.git("diff", "--name-only", self.base, "HEAD"), "")
        self.expect_block("--range", self.base, "HEAD", hidden=(FAKE_TOKEN,))

    def test_range_checks_actual_author_not_current_config(self):
        self.git("commit", "-q", "--allow-empty", "--author",
                 f"Synthetic Contributor <{PRIVATE_EMAIL}>", "-m", "Private author fixture")
        self.assertEqual(self.git("config", "user.email").strip(), PUBLIC_EMAIL)
        self.expect_block("--range", self.base, "HEAD", hidden=(PRIVATE_EMAIL,))

    def test_range_checks_committer_email(self):
        self.git("-c", f"user.email={PRIVATE_EMAIL}", "commit", "-q", "--allow-empty",
                 "--author", f"Synthetic Contributor <{PUBLIC_EMAIL}>", "-m", "Private committer fixture")
        self.expect_block("--range", self.base, "HEAD", hidden=(PRIVATE_EMAIL,))

    def test_range_checks_commit_message_coauthor(self):
        self.git("commit", "-q", "--allow-empty", "-m", "Qualified revision",
                 "-m", f"Co-authored-by: Another Contributor <{PRIVATE_EMAIL}>")
        self.expect_block("--range", self.base, "HEAD", hidden=(PRIVATE_EMAIL,))

    def test_normal_noreply_uuid_hash_and_public_source_are_allowed(self):
        payload = {
            "task_id": "11111111-aaaa-4bbb-8ccc-999999999999",
            "source_sha256": "cf" * 32,
            "source_url": "https://doi.org/10.1000/fiction-test",
        }
        self.stage("evidence/citation.json", json.dumps(payload).encode())
        self.assertEqual(self.scan("--staged")[0], 0)
        self.git("commit", "-qm", "A literary source and equation",
                 "-m", f"Co-authored-by: Another Contributor <{PUBLIC_EMAIL}>")
        self.assertEqual(self.scan("--range", self.base, "HEAD")[0], 0)

    def test_json_escaped_machine_path_blocks_without_echoing(self):
        content = json.dumps({"machine_output": PRIVATE_PATH})
        self.stage("notes/draft.json", content.encode())
        self.expect_block("--staged", hidden=(PRIVATE_PATH, json.dumps(PRIVATE_PATH)[1:-1], "fixture-only"))

    def test_deeply_wrapped_profile_after_escaped_newline(self):
        content = r"\r\n" + PRIVATE_PATH
        for _ in range(6):
            content = json.dumps({"outer": content})
        self.stage("notes/diagnostic.json", content.encode())
        self.expect_block("--staged", hidden=(PRIVATE_PATH, "fixture-only"))

    def test_a_long_escape_run_is_not_itself_a_profile(self):
        content = b"C:" + b"\\" * 12000 + b"not-a-user-directory\n"
        self.stage("notes/escape-example.txt", content)
        self.assertEqual(self.scan("--staged")[0], 0)

    def test_binary_session_log_is_blocked_without_printing_its_path(self):
        filename = f".codex/sessions/trace-{PRIVATE_EMAIL}.log"
        self.stage(filename, b"\x00\xfe\x00opaque log fixture\x00")
        self.expect_block("--staged", hidden=(filename, PRIVATE_EMAIL))

    def lfs_pointer(self, payload, *, materialized):
        self.git("config", "--local", "lfs.storage", str(self.repo / ".git" / "custom-lfs"))
        oid = hashlib.sha256(payload).hexdigest()
        pointer = ("version https://git-lfs.github.com/spec/v1\n"
                   f"oid sha256:{oid}\nsize {len(payload)}\n").encode()
        self.stage("notes/carryover.md", pointer)
        for line in self.git("lfs", "env").splitlines():
            if line.startswith("LocalMediaDir="):
                media = Path(line.partition("=")[2]).resolve()
                break
        else:
            self.fail("git-lfs did not expose its local object directory")
        self.assertTrue(media.is_relative_to(self.repo.resolve()))
        if materialized:
            path = media / oid[:2] / oid[2:4] / oid
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)

    @unittest.skipUnless(shutil.which("git-lfs"), "Git LFS is optional for these tests")
    def test_clean_lfs_object_in_custom_media_path_is_read(self):
        self.lfs_pointer(b"Local copy of a public literary contribution.\n", materialized=True)
        self.assertEqual(self.scan("--staged")[0], 0)

    @unittest.skipUnless(shutil.which("git-lfs"), "Git LFS is optional for these tests")
    def test_lfs_pointer_cannot_hide_private_payload(self):
        self.lfs_pointer(f"temporary credential {FAKE_TOKEN}\n".encode(), materialized=True)
        self.expect_block("--staged", hidden=(FAKE_TOKEN, "custom-lfs"))

    @unittest.skipUnless(shutil.which("git-lfs"), "Git LFS is optional for these tests")
    def test_missing_lfs_payload_does_not_pass(self):
        self.lfs_pointer(b"Payload unavailable locally.\n", materialized=False)
        result, report = self.scan("--staged")
        self.assertIn(result, (1, 2), "a missing object cannot be certified clean")
        self.expect_private_output(report, "custom-lfs")

    def simulate_pre_push(self, tip):
        self.git("update-ref", "refs/remotes/upstream/main", self.base)
        wire = f"refs/heads/main {tip} refs/heads/contribution {'0' * 40}\n".encode("ascii")
        real_git = privacy.git
        forwarded = []
        remote = "synthetic"
        url = "https://forge.example.net/synthetic/fixture.git"

        def offline_git(*args, data=None):
            if args[:2] == ("lfs", "pre-push"):
                forwarded.append((args, data))
                return b""
            return real_git(*args, data=data)

        with io.TextIOWrapper(io.BytesIO(wire), encoding="ascii") as stream:
            with patch.object(sys, "stdin", stream), patch.object(privacy, "git", side_effect=offline_git):
                result, report = self.scan("--pre-push", remote, url)
        return result, report, forwarded, (("lfs", "pre-push", remote, url), wire)

    def test_prepush_checks_pushed_ref_then_blocks_lfs_before_transmission(self):
        self.stage("notes/draft.md", (FAKE_TOKEN + "\n").encode())
        self.git("commit", "-qm", "Unredacted draft")
        tip = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "-q", "--detach", self.base)
        result, report, forwarded, _ = self.simulate_pre_push(tip)
        self.assertEqual(result, 1, "the wire tip must be checked even if HEAD is clean")
        self.assertFalse(forwarded, "do not invoke LFS for a blocked push")
        self.expect_private_output(report, FAKE_TOKEN)

    def test_prepush_preserves_lfs_arguments_and_input_for_a_clean_ref(self):
        self.stage("notes/draft.md", b"Public literary revision.\n")
        self.git("commit", "-qm", "Clean revision")
        tip = self.git("rev-parse", "HEAD").strip()
        result, _, forwarded, expected = self.simulate_pre_push(tip)
        self.assertEqual(result, 0)
        self.assertEqual(forwarded, [expected])

    def test_crlf_git_identities_accept_public_noreply_and_block_private_email(self):
        public_check = privacy.Checks()
        public_check.identity(
            f"Synthetic Contributor <{PUBLIC_EMAIL}> 1700000000 +0000\r\n".encode(),
            "staged-author",
        )
        self.assertEqual(public_check.findings, set())

        private_check = privacy.Checks()
        private_check.identity(
            f"Synthetic Contributor <{PRIVATE_EMAIL}> 1700000000 +0000\r\n".encode(),
            "staged-author",
        )
        self.assertEqual(
            {code for code, _, _ in private_check.findings},
            {"configure-a-public-noreply-identity", "email"},
        )


if __name__ == "__main__":
    unittest.main()
