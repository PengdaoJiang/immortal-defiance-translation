"""Check the exact staged or outgoing objects before sending a contribution."""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote_to_bytes

SANITIZED_ROOT = "ce232ae92d7eab55c67a3b9637df7ded6757f410"
MAX_BLOB = 160 * 1024 * 1024
OID = re.compile(rb"[0-9a-f]{40}")
EMAIL = re.compile(rb"[a-z0-9_.+-]+(?:\[bot\])?@[a-z0-9.-]+\.[a-z]{2,}", re.I)
NOREPLY = re.compile(rb"(?:[0-9]+\+)?[a-z0-9-]+(?:\[bot\])?@users\.noreply\.github\.com", re.I)
MAINTENANCE = b"maintenance@users.noreply.invalid"
LFS_VERSION = b"version https://git-lfs.github.com/spec/v1"
LFS = re.compile(rb"version https://git-lfs\.github\.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize (0|[1-9]\d{0,18})\n")
OPAQUE = (b".zip", b".gz", b".tgz", b".xz", b".7z", b".rar", b".tar", b".bundle", b".pack",
          b".pdf", b".png", b".jpeg", b".jpg", b".gif", b".webp", b".svg", b".avif",
          b".docx", b".xlsx", b".pptx", b".sqlite", b".db", b".mp4", b".webm")
PATTERNS = {
    "credential": re.compile(
        rb"(?i)(?:-----BEGIN (?:[A-Z0-9]+ )?PRIVATE KEY-----|"
        rb"github_pat_[a-z0-9_]{35,}|gh[pousr]_[a-z0-9]{30,}|"
        rb"sk-(?:(?:proj|svcacct|admin)-)?[a-z0-9_-]{24,}|"
        rb"xox[baprs]-[a-z0-9-]{24,}|ya29\.[a-z0-9_-]{25,}|"
        rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|"
        rb"\bBearer[ \t]+[a-z0-9_./+-]{24,}|"
        rb"\b(?:openai_api_key|aws_secret_access_key|github_token|client_secret|refresh_token|access_token)"
        rb"[\"']?[ \t]*[:=][ \t]*[\"']?(?!(?:example|placeholder|redacted|your_))[a-z0-9_.+/-]{24,})"
    ),
    "private-link": re.compile(
        rb"(?i)(?:https?://(?:drive|docs)\.google\.com/(?:file/|drive/|document/|spreadsheets/|presentation/|folders/|open\?|uc\?)|"
        rb"codex://threads/[0-9a-f-]{20,}|https?://chatgpt\.com/(?:c|share)/[0-9a-z-]{20,}|"
        rb"[?&](?:x-amz-(?:signature|credential|security-token)|x-goog-(?:signature|credential)|"
        rb"key-pair-id|awsaccesskeyid|auth_key|access_token|x-ms-signature)=[^ \t\r\n\"']+)"
    ),
    "machine-path": re.compile(
        rb"(?i)(?:[a-z]:[\\/]+Users[\\/]+[a-z0-9_. @-]+|"
        rb"/(?:home|Users)/[a-z0-9_.@-]+(?=/)|"
        rb"[\"'](?:cwd|workdir|state_root|home_dir)[\"']\s*:\s*[\"'](?:[a-z]:(?:\\+|/)|/))"
    ),
    "machine-identity": re.compile(
        rb"(?i)(?:[\"'](?:computername|machine_name|hostname|host_name|device_name)[\"']\s*:\s*[\"']"
        rb"(?!localhost[\"']|example(?:-host)?[\"']|redacted[\"'])[a-z][a-z0-9_.-]{2,}[\"']|"
        rb"(?m:^[ \t]*(?:COMPUTERNAME|HOSTNAME)=(?!localhost\b|example\b|redacted\b)[a-z][a-z0-9_.-]{2,}[ \t]*$)|"
        rb"(?<![\d.])(?:192\.168|172\.(?:1[6-9]|2[0-9]|3[01])|10\.\d{1,3})\.\d{1,3}\.\d{1,3}(?![\d.]))"
    ),
    "private-runtime-id": re.compile(
        rb"(?i)[\"'](?:drive_id|previous_drive_id|drive_file_id|drive_folder_id|"
        rb"response_id|root_turn_id|turn_id|session_id|message_id|client_thread_id)[\"']\s*:\s*[\"']"
        rb"(?!private-|redacted|example)[a-z0-9_-]{20,}[\"']"
    ),
    "encoded-attachment": re.compile(
        rb"(?i)(?:data:[a-z0-9_./+-]+;base64,|[\"'](?:attachment|image|archive)_base64[\"']\s*:\s*[\"'])"
        rb"[a-z0-9+/=_-]{96,}"
    ),
}


class CheckError(Exception):
    """A fixed diagnostic code; subprocess messages are never printed."""


def git(*args: str, data: bytes | None = None) -> bytes:
    result = subprocess.run(["git", "--no-replace-objects", *args], input=data, capture_output=True)
    if result.returncode:
        raise CheckError("git-read")
    return result.stdout


def revision(spec: str) -> bytes:
    return git("rev-parse", "--verify", "--end-of-options", spec + "^{commit}").strip()


def ancestor(old: bytes, new: bytes) -> bool:
    status = subprocess.run(["git", "--no-replace-objects", "merge-base", "--is-ancestor",
                             old.decode("ascii"), new.decode("ascii")],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    if status not in (0, 1):
        raise CheckError("missing-base-history")
    return status == 0


def public_address(value: bytes) -> bool:
    return bool(NOREPLY.fullmatch(value)) or value.lower() == MAINTENANCE


def text_findings(raw: bytes):
    # Catch routine JSON/HTML/URL escaping without treating hashes as secrets.
    normal = (raw.replace(br"\/", b"/").replace(br'\"', b'"')
              .replace(br"\u0022", b'"').replace(br"\u0026", b"&").replace(b"&amp;", b"&")
              .replace(br"\u005c", b"\\").replace(br"\u005C", b"\\"))
    if b"%40" in normal or b"%3a" in normal.lower():
        normal = unquote_to_bytes(normal)
    for code, pattern in PATTERNS.items():
        match = pattern.search(normal)
        if match:
            yield code, 1 + normal.count(b"\n", 0, match.start())
    for match in EMAIL.finditer(normal):
        address = match[0].lower()
        if not (public_address(address) or address.endswith((b"@example.com", b"@example.org", b"@example.invalid"))):
            yield "email", 1 + normal.count(b"\n", 0, match.start())
            break


def path_code(path: bytes) -> str | None:
    path = path.lower()
    fields = path.split(b"/")
    leaf = fields[-1]
    if (any(p in fields for p in (b".codex", b".ssh", b"raw-calls", b"__pycache__", b"node_modules"))
            or fields[0] == b"build"
            or leaf in (b"stdout.jsonl", b"stderr.log", b"prompt.txt", b"auth.json", b"credentials.json")
            or leaf.endswith((b".log", b".pem", b".key", b".p12", b".pfx"))
            or (leaf.startswith(b".env.") or leaf == b".env") and leaf != b".env.example"):
        return "local-state-or-raw-call"
    if leaf.endswith(OPAQUE):
        return "opaque-attachment"
    return None


def lfs_store() -> Path:
    for line in git("lfs", "env").splitlines():
        if line.startswith(b"LocalMediaDir="):
            return Path(os.fsdecode(line.split(b"=", 1)[1]))
    raise CheckError("lfs-store-not-known")


def lfs_contents(raw: bytes) -> bytes:
    pointer = LFS.fullmatch(raw)
    if not pointer:
        raise CheckError("unsupported-lfs-pointer")
    oid = pointer[1].decode("ascii")
    size = int(pointer[2])
    if size > MAX_BLOB:
        raise CheckError("large-lfs-needs-local-review")
    store = lfs_store()
    loc = store / oid[:2] / oid[2:4] / oid
    if not loc.is_file() or loc.stat().st_size != size:
        raise CheckError("missing-or-incomplete-lfs-payload")
    body = loc.read_bytes()
    if len(body) != size or hashlib.sha256(body).hexdigest() != oid:
        raise CheckError("lfs-payload-identity-mismatch")
    return body


def changed(raw: bytes):
    fields = iter(raw.split(b"\0"))
    for header in fields:
        if not header:
            continue
        item = header.split()
        if len(item) != 5 or not OID.fullmatch(item[3]):
            raise CheckError("unsupported-git-diff")
        yield next(fields), item[0][1:], item[1], item[2], item[3]


DIFF_OPTIONS = ("--raw", "--no-abbrev", "-z", "--no-renames", "--diff-filter=ACMT")


class Checks:
    def __init__(self) -> None:
        self.findings: set[tuple[str, str, int]] = set()
        self.blobs: set[bytes] = set()
        self.commits: set[bytes] = set()

    def note(self, code: str, label: str, line: int = 0) -> None:
        self.findings.add((code, label, line))

    def text(self, raw: bytes, label: str) -> None:
        for code, line in text_findings(raw):
            self.note(code, label, line)

    def identity(self, raw: bytes, label: str) -> None:
        match = re.search(rb"<([^<>\r\n]+)> \d+ [+-]\d{4}$", raw.rstrip(b"\r\n"))
        if not match or not public_address(match[1]):
            self.note("configure-a-public-noreply-identity", label)
        self.text(raw, label)

    def files(self, delta: bytes) -> None:
        for path, oldmode, mode, old, oid in changed(delta):
            label = "path:" + hashlib.sha256(path).hexdigest()[:12]
            self.text(path, label)
            unsupported = path_code(path)
            if unsupported or mode not in (b"100644", b"100755"):
                self.note(unsupported or "non-regular-file", label)
                continue
            if (oid == old and mode == oldmode) or oid in self.blobs:
                continue
            self.blobs.add(oid)
            blob = oid.decode("ascii")
            label = "blob:" + blob[:12]
            if int(git("cat-file", "-s", blob)) > MAX_BLOB:
                self.note("large-blob-needs-local-review", label)
                continue
            body = git("cat-file", "blob", blob)
            if body.startswith(LFS_VERSION):
                try:
                    body = lfs_contents(body)
                except CheckError as error:
                    self.note(str(error), label)
                    continue
            try:
                body.decode("utf-8-sig")
            except UnicodeDecodeError:
                self.note("opaque-attachment", label)
                continue
            if b"\0" in body or body.startswith((b"%PDF-", b"PK\x03\x04", b"# v2 git bundle", b"# v3 git bundle")):
                self.note("opaque-attachment", label)
                continue
            self.text(body, label)

    def staged(self) -> None:
        if not ancestor(revision(SANITIZED_ROOT), revision("HEAD")):
            raise CheckError("not-a-clean-history-clone")
        if git("ls-files", "-u", "-z"):
            raise CheckError("unmerged-index")
        self.identity(git("var", "GIT_AUTHOR_IDENT"), "staged-author")
        self.identity(git("var", "GIT_COMMITTER_IDENT"), "staged-committer")
        self.files(git("diff", "--cached", *DIFF_OPTIONS, "HEAD", "--"))

    def history(self, base: str, tip: str) -> None:
        head, root, minimum = revision(tip), revision(base), revision(SANITIZED_ROOT)
        if not ancestor(minimum, root) or not ancestor(root, head):
            raise CheckError("base-is-not-a-clean-ancestor")
        rides = git("rev-list", "--parents", root.decode() + ".." + head.decode()).splitlines()
        for row in rides:
            parts = row.split()
            if len(parts) < 2:
                raise CheckError("unrelated-or-old-history-in-range")
        for row in rides:
            oid, parent, *_ = row.split()
            if oid in self.commits:
                continue
            self.commits.add(oid)
            label = "commit:" + oid[:12].decode("ascii")
            data, sep, message = git("cat-file", "commit", oid.decode()).partition(b"\n\n")
            identities = [line for line in data.splitlines() if line.startswith((b"author ", b"committer "))]
            if not sep or len(identities) != 2:
                raise CheckError("invalid-commit-metadata")
            for identity in identities:
                self.identity(identity, label)
            self.text(message, label)
            self.files(git("diff-tree", "-r", "--no-commit-id", *DIFF_OPTIONS,
                           parent.decode(), oid.decode(), "--"))

    def output(self) -> int:
        if not self.findings:
            print("Contribution privacy preflight: pass for the checked scope.")
            return 0
        print(f"Contribution privacy preflight: {len(self.findings)} finding(s).")
        for code, item, line in sorted(self.findings)[:24]:
            print(f"{code} | {item}" + (f" | line {line}" if line else ""))
        if len(self.findings) > 24:
            print("Only the first 24 redacted locations are shown.")
        print("Review locally; do not paste a match or private path into an issue or PR.")
        return 1


def pre_push(check: Checks, remote: str, url: str) -> int:
    wire = sys.stdin.buffer.read()
    rows = [line.split() for line in wire.splitlines() if line.strip()]
    if not rows:
        return check.output()
    if len(rows) != 1 or len(rows[0]) != 4:
        raise CheckError("push-one-reviewed-branch")
    _, tip, target, _ = rows[0]
    if not target.startswith(b"refs/heads/") or not OID.fullmatch(tip) or tip == b"0" * 40:
        raise CheckError("not-an-ordinary-branch-update")
    base = "refs/remotes/upstream/main"
    try:
        revision(base)
    except CheckError:
        base = "refs/remotes/origin/main"
    check.history(base, tip.decode())
    status = check.output()
    if status:
        return status
    # Forward exactly what Git gave to the existing LFS pre-push operation.
    try:
        git("lfs", "pre-push", remote, url, data=wire)
    except CheckError as error:
        raise CheckError("lfs-pre-push-failed") from error
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--staged", action="store_true", help="check index and commit identities")
    group.add_argument("--range", nargs=2, metavar=("BASE", "HEAD"), help="check every outgoing commit")
    group.add_argument("--pre-push", nargs=2, metavar=("REMOTE", "URL"), help=argparse.SUPPRESS)
    opts = parser.parse_args(argv)
    check = Checks()
    try:
        if opts.staged:
            check.staged()
        elif opts.range:
            check.history(*opts.range)
        else:
            return pre_push(check, *opts.pre_push)
        return check.output()
    except (CheckError, OSError, ValueError, StopIteration) as error:
        code = str(error) if isinstance(error, CheckError) else "unreadable-or-invalid-input"
        print(f"Contribution privacy preflight could not verify the contribution: {code}.")
        print("Stop before uploading; use a current clean clone and review locally.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
