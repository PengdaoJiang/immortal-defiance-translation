"""Private, call-scoped reuse for a successful current M2 validation.

This file is the exact helper proposed for scripts/m3_m2_validation_reuse.py.
It deliberately stores no report, disk cache, or cross-call state.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


class M3M2AcceptanceReuseError(ValueError):
    """A proof is absent, stale, invalid, or belongs to another call."""


_PROOF_SEAL = object()


@dataclass(frozen=True)
class M3M2AcceptanceReuseProof:
    snapshot_path: Path
    snapshot_sha256: str
    chinese_projection_sha256: str
    critical_sha256: str
    input_projection_sha256: str
    code_sha256s: tuple[tuple[str, str], ...]
    scope: object = field(repr=False, compare=False)
    _seal: object = field(repr=False, compare=False)


def _sha256_file(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest().upper()
    except OSError as exc:
        raise M3M2AcceptanceReuseError(f"reuse dependency is unavailable: {path}") from exc


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest().upper()


def _code_locks(pipeline_path: Path) -> tuple[tuple[str, str], ...]:
    paths = (pipeline_path.resolve(), Path(__file__).resolve())
    return tuple((str(path), _sha256_file(path)) for path in paths)


def _snapshot_state(snapshot_path: Path) -> tuple[Path, str, str]:
    resolved = snapshot_path.resolve()
    try:
        raw = resolved.read_bytes()
    except OSError as exc:
        raise M3M2AcceptanceReuseError(f"M2 snapshot is unavailable: {resolved}") from exc
    try:
        document = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise M3M2AcceptanceReuseError("M2 snapshot is not readable JSON") from exc
    if not isinstance(document, dict):
        raise M3M2AcceptanceReuseError("M2 snapshot root must be an object")
    if document.get("schema_version") != 2 or document.get("status") != "captured":
        raise M3M2AcceptanceReuseError("M2 snapshot is not the captured schema v2 snapshot")
    projection = document.get("chinese_projection_sha256")
    if (
        not isinstance(projection, str)
        or len(projection) != 64
        or any(char not in "0123456789ABCDEF" for char in projection)
    ):
        raise M3M2AcceptanceReuseError("M2 snapshot has no valid Chinese projection lock")
    return resolved, hashlib.sha256(raw).hexdigest().upper(), projection


def capture_m3_m2_acceptance_reuse(
    validate_current: Callable[[Path], Mapping[str, Any]],
    *,
    snapshot_path: Path,
    pipeline_path: Path,
    critical_sha256: str,
    input_projection: Any,
    scope: object,
) -> M3M2AcceptanceReuseProof:
    """Run the real validator now, then mint a proof only for this local scope."""
    snapshot_before = _snapshot_state(snapshot_path)
    code_before = _code_locks(pipeline_path)
    input_before = _canonical_sha256(input_projection)
    report = validate_current(snapshot_path)
    if not report.get("valid") or not report.get("chinese_research_complete"):
        raise M3M2AcceptanceReuseError("current M2 validation did not pass completely")
    snapshot_after = _snapshot_state(snapshot_path)
    code_after = _code_locks(pipeline_path)
    input_after = _canonical_sha256(input_projection)
    if snapshot_after != snapshot_before:
        raise M3M2AcceptanceReuseError("M2 snapshot changed during current validation")
    if code_after != code_before:
        raise M3M2AcceptanceReuseError("pipeline code changed during current validation")
    if input_after != input_before:
        raise M3M2AcceptanceReuseError("M2 input projection changed during current validation")
    if report.get("chinese_projection_sha256") != snapshot_after[2]:
        raise M3M2AcceptanceReuseError("validated M2 projection differs from the captured snapshot")
    if (
        not isinstance(critical_sha256, str)
        or len(critical_sha256) != 64
        or any(char not in "0123456789ABCDEF" for char in critical_sha256)
    ):
        raise M3M2AcceptanceReuseError("current critical-text hash is invalid")
    return M3M2AcceptanceReuseProof(
        snapshot_path=snapshot_after[0],
        snapshot_sha256=snapshot_after[1],
        chinese_projection_sha256=snapshot_after[2],
        critical_sha256=critical_sha256,
        input_projection_sha256=input_after,
        code_sha256s=code_after,
        scope=scope,
        _seal=_PROOF_SEAL,
    )


def require_or_reuse_m3_m2_acceptance(
    validate_current: Callable[[Path], Mapping[str, Any]],
    *,
    proof: M3M2AcceptanceReuseProof | None,
    scope: object | None,
    snapshot_path: Path,
    pipeline_path: Path,
    critical_sha256: str,
    input_projection: Any,
) -> Mapping[str, Any] | None:
    """Keep the default strict; reuse only a matching proof from this call."""
    if proof is None:
        if scope is not None:
            raise M3M2AcceptanceReuseError("reuse scope has no current validation proof")
        return validate_current(snapshot_path)
    if type(proof) is not M3M2AcceptanceReuseProof or proof._seal is not _PROOF_SEAL:
        raise M3M2AcceptanceReuseError("M2 reuse requires an internally minted proof")
    if scope is None or proof.scope is not scope:
        raise M3M2AcceptanceReuseError("M2 reuse proof belongs to another validation call")
    snapshot_now = _snapshot_state(snapshot_path)
    if snapshot_now != (
        proof.snapshot_path,
        proof.snapshot_sha256,
        proof.chinese_projection_sha256,
    ):
        raise M3M2AcceptanceReuseError("M2 snapshot or Chinese projection has drifted")
    if _code_locks(pipeline_path) != proof.code_sha256s:
        raise M3M2AcceptanceReuseError("pipeline or reuse helper code has drifted")
    if critical_sha256 != proof.critical_sha256:
        raise M3M2AcceptanceReuseError("current critical text has drifted")
    if _canonical_sha256(input_projection) != proof.input_projection_sha256:
        raise M3M2AcceptanceReuseError("M2 input projection has drifted")
    return None
