"""Read-only Git storage adapter candidate; never installs literary state.

Insertion: add this class after PinnedEditorialView in editorial_delta.py,
reuse that module's existing names, and add `import subprocess`. Also apply
git-view-read-scope.patch so mixed storage backends never share a cache key.
This candidate file imports the current base solely for isolated testing.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess
from typing import Sequence

from scripts.editorial_delta import EditorialDeltaError, PinnedEditorialView, _sha


class GitPinnedEditorialView(PinnedEditorialView):
    """Exact historical bytes in one explicit immutable Git commit.

    Logical paths, SHA256 locks, authorship and acceptance are not changed.
    No branch lookup, replacement objects, worktree fallback, checkout,
    extraction, index write, pointer publication or new acceptance occurs.
    """

    def __init__(self, root: Path, bindings: Sequence[dict], *, commit_oid: str) -> None:
        if not isinstance(commit_oid, str) or not re.fullmatch(
            r"(?:[0-9a-f]{40}|[0-9a-f]{64})", commit_oid
        ):
            raise EditorialDeltaError("Git evidence requires one full lowercase commit OID")
        super().__init__(root, bindings)
        self._commit_oid = commit_oid
        # Exclude inherited GIT_DIR/worktree/object-dir/config overrides.
        self._git_environment = {
            key: value for key, value in os.environ.items()
            if not key.upper().startswith("GIT_")
        }
        self._git_environment.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
        try:
            toplevel = Path(os.fsdecode(self._git("rev-parse", "--show-toplevel")).rstrip("\r\n"))
            actual_root = toplevel.resolve(strict=True)
        except (OSError, ValueError) as exc:
            raise EditorialDeltaError("cannot establish Git evidence checkout root") from exc
        if actual_root != self._root:
            raise EditorialDeltaError("Git evidence root must be the exact checkout root")
        if self._git("cat-file", "-t", commit_oid).strip() != b"commit":
            raise EditorialDeltaError("Git evidence OID must identify a commit, not another object")
        # Only storage cache identity changes; the inherited literary version
        # remains logical path + original SHA256, not commit/storage location.
        self._storage_namespace = ("git", commit_oid)

    def _git(self, *arguments: str) -> bytes:
        try:
            result = subprocess.run(
                ["git", "--no-replace-objects", "-C", str(self._root), *arguments],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                env=self._git_environment, check=False, timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise EditorialDeltaError("cannot read pinned Git evidence") from exc
        if result.returncode:
            raise EditorialDeltaError("pinned Git evidence object is missing or unreadable")
        return result.stdout

    def _read_bound(self, logical: str) -> bytes:
        storage, expected = self._entries[logical]
        raw = self._git("cat-file", "blob", f"{self._commit_oid}:{storage}")
        if _sha(raw) != expected:
            raise EditorialDeltaError(f"Git evidence binding changed: {logical}")
        return raw
