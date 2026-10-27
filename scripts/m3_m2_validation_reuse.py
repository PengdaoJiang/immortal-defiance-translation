"""Ephemeral witnesses for one synchronous M3 M2-guard validation.

This module never accepts a validator callback and keeps no cross-call cache.
The only proof mint site is the fixed pipeline path immediately after its real
``require_m2_external_acceptance_for_m3`` call returns successfully.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
from dataclasses import dataclass, field
from typing import Any

try:
    from scripts.project_paths import Path, real_read_path, read_path_dependencies
except ModuleNotFoundError:
    from project_paths import Path, real_read_path, read_path_dependencies


class M3M2AcceptanceReuseError(ValueError):
    """A proof is absent, stale, invalid, or belongs to another call."""


@dataclass(frozen=True)
class M3M2GuardReadSetBinding:
    dependencies: tuple[tuple[str, tuple[int, ...] | None], ...]
    glob_memberships: tuple[tuple[str, str, tuple[str, ...]], ...]


_M3_M2_REUSE_PROOF_SEAL = object()
_READ_SET_LOCK = threading.RLock()
_ACTIVE_READ_SET: "M3M2GuardReadSet | None" = None
_MISSING = object()
_HASH = re.compile(r"[A-F0-9]{64}\Z")


def _path_key(path: Path | str) -> str:
    return os.path.normcase(os.path.abspath(os.fspath(path)))


def _stat_signature(path: Path | str) -> tuple[int, ...] | None:
    try:
        stat = os.stat(real_read_path(path))
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as exc:
        raise M3M2AcceptanceReuseError(
            f"cannot inspect a current M2 guard dependency: {path}"
        ) from exc
    return (
        int(stat.st_dev),
        int(stat.st_ino),
        int(stat.st_mode),
        int(stat.st_nlink),
        int(stat.st_size),
        int(getattr(stat, "st_mtime_ns", stat.st_mtime * 1_000_000_000)),
        int(getattr(stat, "st_ctime_ns", stat.st_ctime * 1_000_000_000)),
    )


class M3M2GuardReadSet:
    """Observe the exact Path inputs opened or existence-checked by one guard.

    The observer is installed only for the synchronous guard call, restored in
    ``__exit__``, and stores path/stat identities only. It does not copy or hash
    the corpus, historical dossiers, or receipt outputs.
    """

    def __init__(self) -> None:
        self._dependencies: dict[str, tuple[int, ...] | None] = {}
        self._glob_memberships: dict[tuple[str, str], tuple[str, ...]] = {}
        self._thread_id: int | None = None
        self._original_open: Any = None
        self._original_exists: Any = None
        self._original_is_file: Any = None
        self._original_glob: Any = None
        self._active = False

    def _record(self, path: Path, signature: tuple[int, ...] | None) -> None:
        for index, physical in enumerate(read_path_dependencies(path)):
            key = _path_key(physical)
            observed = signature if index == 0 else _stat_signature(physical)
            prior = self._dependencies.get(key, _MISSING)
            if prior is not _MISSING and prior != observed:
                raise M3M2AcceptanceReuseError(
                    f"M2 guard dependency changed during validation: {key}"
                )
            self._dependencies[key] = observed

    @staticmethod
    def _descriptor_signature(handle: Any) -> tuple[int, ...] | None:
        try:
            return _signature_from_stat(os.fstat(handle.fileno()))
        except (AttributeError, OSError, ValueError):
            return None

    def __enter__(self) -> "M3M2GuardReadSet":
        global _ACTIVE_READ_SET
        _READ_SET_LOCK.acquire()
        try:
            if _ACTIVE_READ_SET is not None:
                raise M3M2AcceptanceReuseError("nested M2 guard read-set capture")
            self._thread_id = threading.get_ident()
            self._original_open = Path.open
            self._original_exists = Path.exists
            self._original_is_file = Path.is_file
            self._original_glob = Path.glob

            def observed_open(path: Path, *args: Any, **kwargs: Any) -> Any:
                if threading.get_ident() != self._thread_id:
                    return self._original_open(path, *args, **kwargs)
                mode = kwargs.get("mode", args[0] if args else "r")
                if not isinstance(mode, str) or "r" not in mode or any(
                    flag in mode for flag in ("w", "a", "x", "+")
                ):
                    return self._original_open(path, *args, **kwargs)
                before = _stat_signature(path)
                try:
                    handle = self._original_open(path, *args, **kwargs)
                except OSError:
                    after = _stat_signature(path)
                    if before != after:
                        raise M3M2AcceptanceReuseError(
                            f"M2 guard dependency changed while opening: {_path_key(path)}"
                        )
                    self._record(path, after)
                    raise
                try:
                    opened = self._descriptor_signature(handle)
                    after = _stat_signature(path)
                    observed = opened if opened is not None else after
                    # Windows reports slightly different ctime values for a
                    # path stat and descriptor stat; compare stable identity,
                    # size and write time across the opened handle, then retain
                    # the path stat tuple for before/after drift checks.
                    if (
                        before is None
                        or after is None
                        or observed is None
                        or before[:6] != observed[:6]
                        or after[:6] != observed[:6]
                        or before != after
                    ):
                        raise M3M2AcceptanceReuseError(
                            "M2 guard dependency changed while opening: "
                            f"{_path_key(path)} before={before!r} opened={observed!r} after={after!r}"
                        )
                    self._record(path, after)
                except BaseException:
                    handle.close()
                    raise
                return handle

            def observed_query(path: Path, original: Any, *args: Any, **kwargs: Any) -> Any:
                if threading.get_ident() != self._thread_id:
                    return original(path, *args, **kwargs)
                before = _stat_signature(path)
                try:
                    result = original(path, *args, **kwargs)
                except OSError:
                    after = _stat_signature(path)
                    if before != after:
                        raise M3M2AcceptanceReuseError(
                            f"M2 guard dependency changed while checking: {_path_key(path)}"
                        )
                    self._record(path, after)
                    raise
                after = _stat_signature(path)
                if before != after:
                    raise M3M2AcceptanceReuseError(
                        f"M2 guard dependency changed while checking: {_path_key(path)}"
                    )
                self._record(path, after)
                return result

            def observed_exists(path: Path, *args: Any, **kwargs: Any) -> Any:
                return observed_query(path, self._original_exists, *args, **kwargs)

            def observed_is_file(path: Path, *args: Any, **kwargs: Any) -> Any:
                return observed_query(path, self._original_is_file, *args, **kwargs)

            def observed_iteration(
                path: Path, original: Any, *args: Any, **kwargs: Any
            ) -> Any:
                if threading.get_ident() != self._thread_id:
                    return original(path, *args, **kwargs)
                pattern = args[0] if args else kwargs.get("pattern")
                if not isinstance(pattern, str):
                    raise M3M2AcceptanceReuseError(
                        "M2 guard directory scan has no supported string pattern"
                    )
                directory_key = _path_key(path)
                membership_key = (directory_key, pattern)

                def tracked() -> Any:
                    before = _stat_signature(path)
                    self._record(path, before)
                    try:
                        members_before = tuple(
                            sorted(_path_key(entry) for entry in original(path, *args, **kwargs))
                        )
                    except OSError as exc:
                        raise M3M2AcceptanceReuseError(
                            f"cannot enumerate M2 guard directory: {directory_key}"
                        ) from exc
                    yielded: list[str] = []
                    try:
                        for entry in original(path, *args, **kwargs):
                            yielded.append(_path_key(entry))
                            self._record(entry, _stat_signature(entry))
                            yield entry
                    finally:
                        after = _stat_signature(path)
                        if before != after:
                            raise M3M2AcceptanceReuseError(
                                f"M2 guard directory changed while listing: {_path_key(path)}"
                            )
                        self._record(path, after)
                        try:
                            members_after = tuple(
                                sorted(_path_key(entry) for entry in original(path, *args, **kwargs))
                            )
                        except OSError as exc:
                            raise M3M2AcceptanceReuseError(
                                f"cannot re-enumerate M2 guard directory: {directory_key}"
                            ) from exc
                        if members_before != members_after or not set(yielded).issubset(
                            members_before
                        ):
                            raise M3M2AcceptanceReuseError(
                                f"M2 guard directory membership changed while listing: {directory_key}"
                            )
                        prior = self._glob_memberships.get(membership_key)
                        if prior is not None and prior != members_before:
                            raise M3M2AcceptanceReuseError(
                                f"M2 guard directory membership changed during validation: {directory_key}"
                            )
                        self._glob_memberships[membership_key] = members_before

                return tracked()

            def observed_glob(path: Path, *args: Any, **kwargs: Any) -> Any:
                return observed_iteration(path, self._original_glob, *args, **kwargs)

            Path.open = observed_open  # type: ignore[method-assign]
            Path.exists = observed_exists  # type: ignore[method-assign]
            Path.is_file = observed_is_file  # type: ignore[method-assign]
            Path.glob = observed_glob  # type: ignore[method-assign]
            _ACTIVE_READ_SET = self
            self._active = True
            return self
        except BaseException:
            if self._original_open is not None:
                Path.open = self._original_open  # type: ignore[method-assign]
            if self._original_exists is not None:
                Path.exists = self._original_exists  # type: ignore[method-assign]
            if self._original_is_file is not None:
                Path.is_file = self._original_is_file  # type: ignore[method-assign]
            if self._original_glob is not None:
                Path.glob = self._original_glob  # type: ignore[method-assign]
            if _ACTIVE_READ_SET is self:
                _ACTIVE_READ_SET = None
            self._active = False
            _READ_SET_LOCK.release()
            raise

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        global _ACTIVE_READ_SET
        try:
            if self._active:
                Path.open = self._original_open  # type: ignore[method-assign]
                Path.exists = self._original_exists  # type: ignore[method-assign]
                Path.is_file = self._original_is_file  # type: ignore[method-assign]
                Path.glob = self._original_glob  # type: ignore[method-assign]
                _ACTIVE_READ_SET = None
                self._active = False
        finally:
            _READ_SET_LOCK.release()

    def freeze(self) -> M3M2GuardReadSetBinding:
        if self._active:
            raise M3M2AcceptanceReuseError("M2 guard read set is still active")
        frozen = M3M2GuardReadSetBinding(
            dependencies=tuple(sorted(self._dependencies.items())),
            glob_memberships=tuple(
                sorted(
                    (directory, pattern, members)
                    for (directory, pattern), members in self._glob_memberships.items()
                )
            ),
        )
        assert_m3_m2_guard_dependencies_unchanged(frozen)
        return frozen


def _signature_from_stat(stat: os.stat_result) -> tuple[int, ...]:
    return (
        int(stat.st_dev),
        int(stat.st_ino),
        int(stat.st_mode),
        int(stat.st_nlink),
        int(stat.st_size),
        int(getattr(stat, "st_mtime_ns", stat.st_mtime * 1_000_000_000)),
        int(getattr(stat, "st_ctime_ns", stat.st_ctime * 1_000_000_000)),
    )


def assert_m3_m2_guard_dependencies_unchanged(
    binding: M3M2GuardReadSetBinding,
) -> None:
    for path, expected in binding.dependencies:
        if _stat_signature(path) != expected:
            raise M3M2AcceptanceReuseError(
                f"a file read by the current M2 guard has drifted: {path}"
            )
    for directory, pattern, expected_members in binding.glob_memberships:
        try:
            current_members = tuple(
                sorted(_path_key(entry) for entry in Path(directory).glob(pattern))
            )
        except OSError as exc:
            raise M3M2AcceptanceReuseError(
                f"a directory read by the current M2 guard is unavailable: {directory}"
            ) from exc
        if current_members != expected_members:
            raise M3M2AcceptanceReuseError(
                f"a directory read by the current M2 guard has drifted: {directory}"
            )


def m3_m2_snapshot_binding(snapshot_path: Path) -> tuple[str, str, str, str]:
    path = _path_key(snapshot_path)
    try:
        raw = Path(path).read_bytes()
        document = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise M3M2AcceptanceReuseError("current M2 snapshot is unavailable or invalid") from exc
    if not isinstance(document, dict):
        raise M3M2AcceptanceReuseError("current M2 snapshot root must be an object")
    projection = document.get("chinese_projection_sha256")
    critical = document.get("source_critical_sha256")
    if document.get("schema_version") != 2 or document.get("status") != "captured":
        raise M3M2AcceptanceReuseError(
            "a supplied M2 reuse proof requires the captured schema-v2 snapshot"
        )
    if not isinstance(projection, str) or not _HASH.fullmatch(projection):
        raise M3M2AcceptanceReuseError("current M2 snapshot has no valid Chinese projection lock")
    if not isinstance(critical, str) or not _HASH.fullmatch(critical):
        raise M3M2AcceptanceReuseError("current M2 snapshot has no valid source critical lock")
    return path, hashlib.sha256(raw).hexdigest().upper(), projection, critical


def m3_m2_reuse_code_sha256s(code_paths: tuple[Path, ...]) -> tuple[tuple[str, str], ...]:
    paths = {_path_key(Path(__file__))}
    paths.update(_path_key(path) for path in code_paths)
    locks: list[tuple[str, str]] = []
    for path in sorted(paths):
        try:
            digest = hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()
        except OSError as exc:
            raise M3M2AcceptanceReuseError(f"M3 validation code is unavailable: {path}") from exc
        locks.append((path, digest))
    return tuple(locks)


@dataclass(frozen=True)
class M3M2AcceptanceReuseProof:
    snapshot_path: str
    snapshot_sha256: str
    chinese_projection_sha256: str
    source_critical_sha256: str
    current_critical_sha256: str
    dependency_signatures: M3M2GuardReadSetBinding
    code_sha256s: tuple[tuple[str, str], ...]
    scope: object = field(repr=False, compare=False)
    _seal: object = field(repr=False, compare=False)


def require_current_m3_m2_reuse(
    proof: M3M2AcceptanceReuseProof,
    *,
    scope: object,
    snapshot_path: Path,
    current_critical_sha256: str,
    code_paths: tuple[Path, ...],
) -> None:
    """Validate a pipeline-minted proof without accepting a validator callback."""
    if type(proof) is not M3M2AcceptanceReuseProof or proof._seal is not _M3_M2_REUSE_PROOF_SEAL:
        raise M3M2AcceptanceReuseError("M3 M2 reuse requires the pipeline's current-guard proof")
    if scope is not proof.scope:
        raise M3M2AcceptanceReuseError("M3 M2 reuse proof belongs to another validation call")
    binding = m3_m2_snapshot_binding(snapshot_path)
    expected = (
        proof.snapshot_path,
        proof.snapshot_sha256,
        proof.chinese_projection_sha256,
        proof.source_critical_sha256,
    )
    if binding != expected:
        raise M3M2AcceptanceReuseError("M2 snapshot path, schema, state, or content has drifted")
    if (
        not isinstance(current_critical_sha256, str)
        or not _HASH.fullmatch(current_critical_sha256)
        or current_critical_sha256 != proof.current_critical_sha256
        or current_critical_sha256 != proof.source_critical_sha256
    ):
        raise M3M2AcceptanceReuseError("the current critical-text version has drifted")
    if m3_m2_reuse_code_sha256s(code_paths) != proof.code_sha256s:
        raise M3M2AcceptanceReuseError("M3 guard or validation code has drifted")
    assert_m3_m2_guard_dependencies_unchanged(proof.dependency_signatures)
