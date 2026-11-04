"""Project-local observable paths; reads use only the named physical entity.

Historical locked bytes are supplied by explicit domain or pinned Git readers.
There is no relocation index, virtual build tree, hash search or alias writer.
This subclass stays separate from pathlib so scoped read observers never patch
the Python standard library. Locked readers still verify SHA/size themselves.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path as NativePath, PureWindowsPath
import re

_CONCRETE_PATH = type(NativePath())


class ProjectPathError(ValueError):
    """A selected physical path or content identity is unsafe."""


def _relative(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value or any(ord(c) < 32 or ord(c) == 127 or c in '<>"|?*' for c in value):
        raise ProjectPathError("paths must be canonical repository-relative POSIX paths")
    parts = value.split("/")
    reserved = getattr(os.path, "isreserved", lambda part: PureWindowsPath(part).is_reserved())
    if any(part in {"", ".", ".."} or part != part.rstrip(" .") or reserved(part)
           or re.fullmatch(r"(?i:CON|PRN|AUX|NUL|CLOCK\$|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])", part.split(".")[0].rstrip(" ."))
           for part in parts):
        raise ProjectPathError("unsafe or ambiguous project path")
    return parts


def _safe_physical(path, root):
    """Check containment and links without calling the observable subclass."""
    path, root = NativePath(path), NativePath(root)
    try:
        parts = path.relative_to(root).parts
    except ValueError as exc:
        raise ProjectPathError("physical path escapes its project") from exc
    cursor = root
    for part in parts:
        cursor /= part
        if cursor.is_symlink() or getattr(cursor, "is_junction", lambda: False)():
            raise ProjectPathError(f"read refuses symlink/junction: {cursor}")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ProjectPathError("physical resolution escapes its project")
    return path


def _build_location(path):
    absolute = NativePath(os.path.abspath(os.fspath(path)))
    for offset, part in enumerate(absolute.parts):
        if part.casefold() == "build":
            return absolute, NativePath(*absolute.parts[:offset])
    return absolute, None


def _file_sha256(path):
    digest = hashlib.sha256()
    with NativePath(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def real_read_path(path, *, expected_sha256=None):
    """Name the actual file, never recover a missing old spelling.

    An expected identity is syntax-checked here and verified by the locked
    reader against the bytes it consumes. It never selects a different file.
    """
    expected = expected_sha256 or getattr(path, "_expected_sha256", None)
    if expected is not None and (not isinstance(expected, str) or not re.fullmatch(r"[A-F0-9]{64}", expected)):
        raise ProjectPathError("pinned read requires an exact uppercase SHA256")
    absolute, root = _build_location(path)
    if root is not None:
        return _safe_physical(absolute, root)
    return NativePath(path)


def pinned_path(path, sha256):
    """Carry a caller's byte lock; this is not a historical address resolver."""
    if not isinstance(sha256, str) or not re.fullmatch(r"[A-F0-9]{64}", sha256):
        raise ProjectPathError("pinned read requires an exact uppercase SHA256")
    result = Path(path)
    result._expected_sha256 = sha256
    return result


def read_path_dependencies(path):
    """The named physical file is the only storage read dependency."""
    return (real_read_path(path),)


class Path(_CONCRETE_PATH):
    """Physical project paths with hooks for existing scoped read observers."""

    def open(self, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
        target = NativePath(self) if any(flag in mode for flag in "wax+") else real_read_path(self)
        return target.open(mode, buffering=buffering, encoding=encoding, errors=errors, newline=newline)

    def stat(self, *, follow_symlinks=True):
        return real_read_path(self).stat(follow_symlinks=follow_symlinks)

    def exists(self, *, follow_symlinks=True):
        target = real_read_path(self)
        if follow_symlinks:
            return target.exists()
        try:
            target.stat(follow_symlinks=False)
            return True
        except (FileNotFoundError, NotADirectoryError):
            return False

    def is_file(self, *, follow_symlinks=True):
        import stat
        try:
            return stat.S_ISREG(self.stat(follow_symlinks=follow_symlinks).st_mode)
        except (FileNotFoundError, NotADirectoryError):
            return False

    def is_dir(self, *, follow_symlinks=True):
        import stat
        try:
            return stat.S_ISDIR(self.stat(follow_symlinks=follow_symlinks).st_mode)
        except (FileNotFoundError, NotADirectoryError):
            return False

    def resolve(self, strict=False):
        absolute, root = _build_location(self)
        if root is not None:
            _safe_physical(absolute, root)
        result = Path(NativePath(self).resolve(strict=strict))
        if hasattr(self, "_expected_sha256"):
            result._expected_sha256 = self._expected_sha256
        return result

    def iterdir(self):
        yield from (Path(path) for path in NativePath(self).iterdir())

    def glob(self, pattern, **kwargs):
        yield from (Path(path) for path in NativePath(self).glob(pattern, **kwargs))

    def rglob(self, pattern, **kwargs):
        yield from self.glob("**/" + os.fspath(pattern), **kwargs)


def _main(argv=None):
    """Verify and print one actual project file; no extraction or writes."""
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logical_path", help="actual repository-relative file path")
    parser.add_argument("--sha256", help="exact uppercase SHA256 from the original lock")
    args = parser.parse_args(argv)
    try:
        root = NativePath(__file__).resolve().parent.parent
        logical = root.joinpath(*_relative(args.logical_path))
        _safe_physical(logical, root)
        selected = pinned_path(logical, args.sha256) if args.sha256 else Path(logical)
        physical = _safe_physical(real_read_path(selected), root).resolve(strict=True)
        if not physical.is_file():
            raise ProjectPathError("the selected path is not a regular file")
        if args.sha256 and _file_sha256(physical) != args.sha256:
            raise ProjectPathError("selected bytes differ from the requested SHA256")
        print(physical)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
