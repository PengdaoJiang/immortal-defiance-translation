"""Prepare exact editorial candidates and isolated versions; never grant acceptance.

All before values refer to one cached baseline, including edits to row keys.
JSON documents and TSV tables require a whole-file SHA; matching before values
are not a full baseline lock. Legacy current-use packets bind
raw_source.raw_record_sha256 (a provenance identity), NOT the current line's
bytes; those packets additionally require a current-asset file SHA. Supply
missing file locks through baseline_hashes / --baseline-hashes.

Only existing-value replace and absent-object-key add are supported. Array
insertion/deletion and overlapping pointers are deliberately unsupported.
Operation order is canonical; replacing/adding an object orders its keys too.
Locked legacy fields, current uses, explicit mirrors and bounded carrier edits
are normalized by their exact adapters. Reviewed rendering proposals are
allocated at the single candidate outlet. Unsupported shapes fail explicitly;
compatibility does not confer literary acceptance. Version views preserve old
evidence identities independently of their physical storage location.
"""
from __future__ import annotations

import argparse
import asyncio
from contextlib import contextmanager
from contextvars import ContextVar
import copy
import csv
import hashlib
import io
import json
import os
from pathlib import PureWindowsPath
import re
import subprocess
import sys
import tempfile
import threading
from types import MappingProxyType
from typing import Any, Mapping, Sequence

try:
    from scripts.project_paths import Path, pinned_path, ProjectPathError
except ModuleNotFoundError:
    from project_paths import Path, pinned_path, ProjectPathError

if __package__:
    from . import pipeline_governance as _governance
else:
    import pipeline_governance as _governance


class EditorialDeltaError(ValueError):
    """An exact input, locator, or operation is unsafe or inconsistent."""


_ACTIVE_READ_SCOPE = ContextVar("editorial_read_scope", default=None)


class _EditorialReadScope:
    """One synchronous read request, not a persistent cache or authority.

    Repeated readers share only verified bytes. Their logical bindings and
    literary responsibilities remain distinct. Every declared dependency is
    reread without this cache before a result can leave the outer scope.
    """

    def __init__(self, root: Path):
        self.root = Path(root).resolve(strict=True)
        self.bindings = {}
        self.bytes = {}
        self.absent = set()
        self.closed = False
        self.thread = threading.get_ident()
        try:
            self.task = asyncio.current_task()
        except RuntimeError:
            self.task = None

    def _check_owner(self):
        try:
            task = asyncio.current_task()
        except RuntimeError:
            task = None
        if self.closed or threading.get_ident() != self.thread or task is not self.task:
            raise EditorialDeltaError("editorial read scope is closed or belongs to another execution context")

    def register(self, view, logical):
        self._check_owner()
        if view._root != self.root:
            raise EditorialDeltaError("current read scope cannot cross repository roots")
        storage, expected = view._entries[logical]
        key = (self.root, storage, expected, getattr(view, "_storage_namespace", None))
        self.bindings.setdefault(key, (view, logical))
        return key

    def read(self, view, logical):
        key = self.register(view, logical)
        if key not in self.bytes:
            self.bytes[key] = view._read_bound(logical)
        return self.bytes[key]

    def register_absent(self, root, logical):
        """Observe one explicitly selected absent input for this request only."""
        self._check_owner()
        if Path(root).resolve(strict=True) != self.root:
            raise EditorialDeltaError("current read scope cannot cross repository roots")
        name = _relative(logical).as_posix()
        if _inside(self.root, name).exists():
            raise EditorialDeltaError(f"selected absent input reappeared: {name}")
        self.absent.add(name)

    def verify(self):
        self._check_owner()
        # Deliberately call the actual physical reader, not read_bytes/verify.
        # This also checks declared members no selector needed to decode.
        for view, logical in self.bindings.values():
            view._read_bound(logical)
        for name in self.absent:
            if _inside(self.root, name).exists():
                raise EditorialDeltaError(f"selected absent input reappeared: {name}")


@contextmanager
def _editorial_read_scope(root: Path):
    """Coalesce nested checks only inside one no-output, read-only operation.

    Serialize the result inside this scope; after it exits successfully check
    the publication/configuration afresh before emitting anything. Standalone
    view calls and publication writes do not enter this private scope.
    """
    if _ACTIVE_READ_SCOPE.get() is not None:
        raise EditorialDeltaError("editorial read scopes must have one explicit outer boundary")
    scope = _EditorialReadScope(root)
    token = _ACTIVE_READ_SCOPE.set(scope)
    try:
        yield
        scope.verify()
    finally:
        scope.closed = True
        _ACTIVE_READ_SCOPE.reset(token)
        scope.bytes.clear()
        scope.bindings.clear()
        scope.absent.clear()


def _check_extensions(packet: dict) -> None:
    for name in ("cross_asset_mirrors", "new_rendering_records", "new_local_rendering_records"):
        if packet.get(name):
            raise EditorialDeltaError(f"unsupported nonempty extension: {name}; no candidate published")


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def _encoded(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _json(raw: bytes | str) -> Any:
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise EditorialDeltaError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid(value):
        raise EditorialDeltaError(f"non-finite JSON number: {value}")

    try:
        text = raw.decode("utf-8-sig") if isinstance(raw, bytes) else raw
        return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise EditorialDeltaError(f"invalid UTF-8/JSON: {exc}") from exc


def _equal(a: Any, b: Any) -> bool:
    # Python's True == 1 is not exact JSON equality.
    return json.dumps(a, sort_keys=True, ensure_ascii=False, allow_nan=False) == json.dumps(
        b, sort_keys=True, ensure_ascii=False, allow_nan=False)


def _relative(value: str) -> Path:
    if not isinstance(value, str) or not value or ":" in value or "\x00" in value:
        raise EditorialDeltaError("invalid repository-relative path")
    parts = value.replace("\\", "/").split("/")
    if PureWindowsPath(value).is_absolute() or any(p in {"", ".", ".."} for p in parts):
        raise EditorialDeltaError(f"unsafe path: {value}")
    # Windows aliases, device names and trailing dots/spaces must not redirect IO.
    reserved = getattr(os.path, "isreserved", lambda part: PureWindowsPath(part).is_reserved())
    if any(p != p.rstrip(" .") or reserved(p) for p in parts):
        raise EditorialDeltaError(f"ambiguous path: {value}")
    return Path(*parts)


def _inside(root: Path, value: Path | str) -> Path:
    candidate = Path(value)
    if not candidate.is_absolute():
        candidate = root / _relative(str(value))
    if not candidate.is_relative_to(root):
        raise EditorialDeltaError(f"path escapes repository: {value}")
    if candidate != root:
        # Absolute CLI paths must obey the same Windows alias/stream rules.
        _relative(candidate.relative_to(root).as_posix())
    cursor = root
    for part in candidate.relative_to(root).parts:
        if part in {".", ".."}:
            raise EditorialDeltaError(f"path escapes repository: {value}")
        cursor /= part
        if cursor.is_symlink() or getattr(cursor, "is_junction", lambda: False)():
            raise EditorialDeltaError(f"symlink/junction is not allowed: {value}")
    resolved = candidate.resolve()
    if not resolved.is_relative_to(root):
        raise EditorialDeltaError(f"path escapes repository: {value}")
    return resolved


def _target(root: Path, name: str, suffix: str) -> Path:
    rel = _relative(name)
    lower = rel.as_posix().lower()
    protected = ("data/editorial/patches.json", "data/source", "data/corpus", "build/manifests")
    if (rel.suffix.lower() != suffix or rel.parts[0].lower() not in {"data", "docs", "build"}
            or lower in protected or any(lower.startswith(p + "/") for p in protected)
            or "zh-critical" in rel.name.lower() or "source-cleaning-log" in rel.name.lower()):
        raise EditorialDeltaError(f"unsupported or protected source target: {name}")
    return _inside(root, rel)


class PinnedEditorialView:
    """Explicit current-value reads from one exact file binding set.

    This is a read adapter, NOT an acceptance proof or a publication pointer.
    Each binding is {path, storage_path, sha256}; path is the logical consumer
    path, storage_path is its immutable candidate/baseline location. Evidence
    and receipt validation read their original locked content identities, which
    may be stored under a different project-relative immutable location.
    Missing bindings never fall back to the workspace's old current files.

    Returned bytes remain pinned even if a backing file subsequently changes.
    Call verify() before exposing this view as a current result. A long-running
    consumer must separately check the publication version at commit time.
    """

    def __init__(self, root: Path, bindings: Sequence[dict]) -> None:
        self._root = Path(root).resolve(strict=True)
        entries, spelling = {}, {}
        for row in bindings:
            if not isinstance(row, dict) or set(row) != {"path", "storage_path", "sha256"}:
                raise EditorialDeltaError("view binding requires path, storage_path and sha256")
            logical = _relative(row["path"]).as_posix()
            storage = _relative(row["storage_path"]).as_posix()
            digest = row["sha256"]
            if not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest):
                raise EditorialDeltaError("view binding requires an exact SHA256")
            folded = logical.casefold()
            if folded in spelling:
                raise EditorialDeltaError(f"duplicate/ambiguous logical view path: {logical}")
            spelling[folded] = logical
            entries[logical] = (storage, digest.upper())
        if not entries:
            raise EditorialDeltaError("view requires at least one explicit binding")
        self._entries = MappingProxyType(entries)
        self._bytes: dict[str, bytes] = {}
        # Private parsed indexes belong to this exact view, never a process-
        # wide path cache. Selectors copy records before returning them.
        self._actual_use_indexes: dict[str, dict[str, list[dict[str, Any]]]] = {}
        # Physical relocation is not a literary version change. Logical member
        # additions/removals and exact byte changes are version changes.
        self._version_id = _sha(_encoded([
            {"path": logical, "sha256": entries[logical][1]}
            for logical in sorted(entries)
        ]))

    @property
    def version_id(self) -> str:
        return self._version_id

    @property
    def paths(self) -> tuple[str, ...]:
        return tuple(sorted(self._entries))

    def _logical(self, path: Path | str) -> str:
        candidate = Path(path)
        if candidate.is_absolute():
            try:
                candidate = candidate.relative_to(self._root)
            except ValueError as exc:
                raise EditorialDeltaError("consumer path escapes the view root") from exc
        logical = _relative(candidate.as_posix()).as_posix()
        if logical not in self._entries:
            raise EditorialDeltaError(f"undeclared current consumer: {logical}")
        return logical

    def _read_bound(self, logical: str) -> bytes:
        storage, expected = self._entries[logical]
        path = pinned_path(_inside(self._root, storage), expected)
        try:
            raw = path.read_bytes()
        except (OSError, ProjectPathError) as exc:
            raise EditorialDeltaError(f"cannot read bound current consumer: {logical}") from exc
        # Recheck physical path binding after opening, not just the byte hash.
        if _inside(self._root, storage) != path or _sha(raw) != expected:
            raise EditorialDeltaError(f"current consumer binding changed: {logical}")
        return raw

    def read_bytes(self, path: Path | str) -> bytes:
        logical = self._logical(path)
        scope = _ACTIVE_READ_SCOPE.get()
        if scope is not None:
            # Do not reuse this view's bytes from an earlier request. The new
            # scope independently reads/checks its first physical occurrence.
            return scope.read(self, logical)
        if logical not in self._bytes:
            self._bytes[logical] = self._read_bound(logical)
        return self._bytes[logical]

    def read_text(self, path: Path | str) -> str:
        try:
            return self.read_bytes(path).decode("utf-8")
        except UnicodeError as exc:
            raise EditorialDeltaError(f"current consumer is not UTF-8: {path}") from exc

    def read_json(self, path: Path | str) -> Any:
        # Parse each time, so consumers cannot mutate another consumer's result.
        return _json(self.read_bytes(path))

    def read_jsonl(self, path: Path | str) -> list[Any]:
        rows = self.read_bytes(path).splitlines()
        if any(not row.strip() for row in rows):
            raise EditorialDeltaError(f"blank row in bound JSONL consumer: {path}")
        return [_json(row) for row in rows]

    def verify(self) -> None:
        """Check every declared member, including consumers not yet read."""
        scope = _ACTIVE_READ_SCOPE.get()
        if scope is not None:
            for logical in self.paths:
                scope.register(self, logical)
            return
        for logical in self.paths:
            self._read_bound(logical)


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


def read_accepted_editorial_controls(
    root: Path, *, evidence_view: PinnedEditorialView | None = None,
) -> dict:
    """Bind the four actual legacy control chains, not caller-supplied approval.

    This is the governance part of baseline inheritance. It does not validate
    current table projections or actual-use coverage, and cannot publish. The
    selected registry validator still checks global row/edge consistency; only
    these twelve dossiers need byte reads. No retired directory is enumerated.
    Returned views keep evidence and current control bytes separate from future
    replacement values. Files must remain unchanged across the complete read.
    With evidence_view, every control, registry and dossier is read exclusively
    through its exact frozen binding. These chains prove only the original
    governed subjects, not acceptance of later current-value revisions.
    """
    if __package__:
        from .novel_pipeline import governed_subject_sha256
    else:
        from novel_pipeline import governed_subject_sha256

    root = Path(root).resolve(strict=True)
    if evidence_view is not None and (
            not isinstance(evidence_view, PinnedEditorialView) or evidence_view._root != root):
        raise EditorialDeltaError("frozen control evidence must belong to the requested project root")
    specifications = (
        ("M2", "PROJECT", "data/editorial/m2-chinese-nomenclature-snapshot.json", "captured"),
        ("M3", "PROJECT", "data/editorial/m3-english-naming-snapshot.json", "captured"),
        ("M4", "PROJECT-M4-PILOT", "data/editorial/pilot-approval.json", "approved"),
        ("M4", "PROJECT-M4-STYLE", "data/editorial/style-freeze.json", "frozen"),
    )
    raw_files, bindings = {}, {}

    def read(name):
        name = _relative(name).as_posix()
        if name not in raw_files:
            if evidence_view is not None:
                storage, expected = evidence_view._entries[evidence_view._logical(name)]
                raw = evidence_view.read_bytes(name)
                if _sha(raw) != expected:
                    raise EditorialDeltaError(f"frozen control evidence differs from its byte lock: {name}")
                raw_files[name] = raw
                bindings[name] = {"path": name, "storage_path": storage, "sha256": expected}
                return raw
            path = _inside(root, name)
            before = path.stat()
            raw = path.read_bytes()
            after = path.stat()
            signature = lambda stat: (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
            if signature(before) != signature(after) or _inside(root, name) != path:
                raise EditorialDeltaError(f"control evidence changed while reading: {name}")
            raw_files[name] = raw
            bindings[name] = {"path": name, "storage_path": name, "sha256": _sha(raw)}
        return raw_files[name]

    controls, selected = {}, set()
    link_fields = ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")
    for stage, scope, name, status in specifications:
        document = _json(read(name))
        if not isinstance(document, dict) or document.get("status") != status:
            raise EditorialDeltaError(f"legacy control has no current accepted state: {name}")
        ids = [document.get(field) for field in link_fields]
        if not all(isinstance(value, str) and value for value in ids) or len(set(ids)) != 3:
            raise EditorialDeltaError(f"legacy control has no exact P/C/A links: {name}")
        selected.update(ids)
        controls[name] = document

    registry_name = "data/governance/task-receipts.tsv"
    read(registry_name)
    receipts = _governance.validate_selected_task_receipts(
        sorted(selected), workspace_root=root,
        **({"byte_reader": read} if evidence_view is not None else {}),
    )
    if not receipts["valid"]:
        raise EditorialDeltaError("legacy control registry: " + "; ".join(receipts["errors"][:5]))
    if receipts.get("registry_sha256") != bindings[registry_name]["sha256"]:
        raise EditorialDeltaError("legacy control registry changed during validation")
    chains = {}
    for stage, scope, name, status in specifications:
        document = controls[name]
        ids = [document[field] for field in link_fields]
        subject = governed_subject_sha256(document)
        errors = _governance.validate_receipt_chain(
            receipts, producer_receipt_id=ids[0], review_receipt_id=ids[1],
            adjudication_receipt_id=ids[2], stage=stage, scope_id=scope,
            dossier_path=document["dossier_path"], subject_sha256=subject,
        )
        if errors:
            raise EditorialDeltaError(f"legacy control chain {name}: " + "; ".join(errors))
        rows = []
        for receipt_id in ids:
            row = receipts["by_id"][receipt_id]
            raw = read(row["output_path"])
            if _sha(raw) != row["output_sha256"]:
                raise EditorialDeltaError(f"legacy control dossier changed: {receipt_id}")
            if row["output_path"].endswith(".json"):
                _json(raw)
            rows.append({key: value for key, value in row.items() if not key.startswith("_")})
        chains[name] = {"stage": stage, "scope_id": scope, "subject_sha256": subject, "receipts": rows}

    # Actual accepted control dependencies, not a caller's accepted=true flag.
    m2, m3, pilot, style = [controls[spec[2]] for spec in specifications]
    checks = (
        (m3.get("m2_snapshot_sha256"), bindings[specifications[0][2]]["sha256"], "M3 -> M2"),
        (style.get("pilot_approval_sha256"), bindings[specifications[2][2]]["sha256"], "style -> pilot"),
        (pilot.get("source_critical_sha256"), m3.get("source_critical_sha256"), "pilot -> source"),
        (m2.get("source_critical_sha256"), m3.get("source_critical_sha256"), "M2/M3 source"),
        (style.get("nomenclature_manifest_sha256"), pilot.get("nomenclature_manifest_sha256"), "style/pilot naming"),
        (style.get("style_guide_sha256"), pilot.get("style_guide_sha256"), "style/pilot guide"),
    )
    for actual, expected, label in checks:
        if not isinstance(actual, str) or not re.fullmatch(r"[A-F0-9]{64}", actual) or actual != expected:
            raise EditorialDeltaError(f"legacy control dependency differs: {label}")
    view = PinnedEditorialView(root, list(bindings.values()))
    view.verify()
    return {
        "kind": "accepted-control-bindings", "chain_accepted": True,
        "new_acceptance": False, "publishable": False,
        "controls": copy.deepcopy(controls), "chains": chains, "evidence_view": view,
        "bindings": list(bindings.values()), "version_id": view.version_id,
        "pending": ["current semantic table bindings", "actual-use and condition coverage", "publication"],
    }


def read_accepted_editorial_baseline(root: Path) -> dict:
    """Inherit exact installed literary bytes through their real accepted chains.

    This is a legacy migration reader, not another literary assessment. The
    accepted PROJECT manifest determines the formal table locks and package
    list. Only explicit current-use attachment references are promoted into
    the consumer view; historical archives are not enumerated. Historical
    policy/code hashes do not require today's machine or tools to be identical.
    No caller-supplied accepted flag or previous QA report grants authority.

    This reader does not install a revision or switch default consumers. The
    current migration supports the accepted M4 pilot boundary (no M5 units).
    """
    root = Path(root).resolve(strict=True)
    accepted = read_accepted_editorial_controls(root)
    evidence = {row["path"]: row for row in accepted["bindings"]}
    current: dict[str, dict] = {}
    cache = {name: accepted["evidence_view"].read_bytes(name) for name in evidence}

    def bind(name, digest, *, consumer=False):
        name = _relative(name).as_posix()
        if not isinstance(digest, str) or not re.fullmatch(r"[A-F0-9]{64}", digest):
            raise EditorialDeltaError(f"missing exact inherited lock: {name}")
        row = {"path": name, "storage_path": name, "sha256": digest}
        if name in evidence and evidence[name] != row:
            raise EditorialDeltaError(f"conflicting inherited locks: {name}")
        if name not in cache:
            cache[name] = PinnedEditorialView(root, [row]).read_bytes(name)
        if _sha(cache[name]) != digest:
            raise EditorialDeltaError(f"inherited bytes differ: {name}")
        evidence[name] = row
        if consumer:
            current[name] = row
        return cache[name]

    def reference(value):
        if not isinstance(value, dict) or not {"path", "sha256"} <= value.keys():
            raise EditorialDeltaError("inherited reference requires path and sha256")
        return _json(bind(value["path"], value["sha256"]))

    m3_path = "data/editorial/m3-english-naming-snapshot.json"
    m3 = accepted["controls"][m3_path]
    producer = accepted["chains"][m3_path]["receipts"][0]
    prose = cache[producer["output_path"]].decode("utf-8-sig")
    manifest_names = re.findall(r"^input_manifest: ([^\r\n]+)\r?$", prose, re.MULTILINE)
    if len(manifest_names) != 1:
        raise EditorialDeltaError("accepted PROJECT producer needs one input_manifest")
    manifest = reference({"path": manifest_names[0], "sha256": producer["input_sha256"]})
    seen_manifests = {manifest_names[0]}
    while True:
        if (not isinstance(manifest, dict) or manifest.get("stage") != "M3"
                or manifest.get("scope_id") != "PROJECT"
                or manifest.get("subject_sha256") != accepted["chains"][m3_path]["subject_sha256"]
                or manifest.get("source_critical_sha256") != m3["source_critical_sha256"]):
            raise EditorialDeltaError("inherited PROJECT manifest scope/subject differs")
        if "formal_projection_locks" in manifest:
            break
        parent = manifest.get("inherited_input_manifest")
        if not isinstance(parent, dict) or parent.get("path") in seen_manifests:
            raise EditorialDeltaError("missing/cyclic inherited PROJECT manifest")
        seen_manifests.add(parent["path"])
        manifest = reference(parent)

    formal = manifest["formal_projection_locks"]
    if not isinstance(formal, list) or not formal:
        raise EditorialDeltaError("accepted formal projection locks are missing")
    for row in formal:
        if row["path"] in current:
            raise EditorialDeltaError("duplicate accepted formal projection path")
        bind(row["path"], row["sha256"], consumer=True)
    source_refs = [row for row in manifest.get("policy_and_source", [])
                   if row.get("path") == "仙逆.txt"]
    if len(source_refs) != 1:
        raise EditorialDeltaError("accepted baseline needs its immutable Chinese source lock")
    bind(source_refs[0]["path"], source_refs[0]["sha256"])
    # The accepted delivery file is located by its established artifact role,
    # not a dated directory or machine root. Its parent has already been locked.
    package_refs = [row for row in manifest.get("delivery_evidence", [])
                    if Path(row.get("path", "")).name == "current18-P-C-A-bindings.json"]
    if len(package_refs) != 1:
        raise EditorialDeltaError("accepted PROJECT needs one current package binding")
    packages = reference(package_refs[0]).get("packages")
    if not isinstance(packages, list) or len(packages) != m3["batch_count"]:
        raise EditorialDeltaError("accepted current package membership differs")
    roles = ("producer", "counter_reviewer", "adjudicator")
    selected = [package[role]["receipt_id"] for package in packages for role in roles]
    receipts = _governance.validate_selected_task_receipts(selected, workspace_root=root)
    if not receipts["valid"]:
        raise EditorialDeltaError("current package registry: " + "; ".join(receipts["errors"][:5]))
    if receipts.get("registry_sha256") != evidence["data/governance/task-receipts.tsv"]["sha256"]:
        raise EditorialDeltaError("current package registry changed during inheritance")
    producers, responsibilities = [], []
    for package in packages:
        rows = [package[role] for role in roles]
        for row in rows:
            registered = receipts["by_id"].get(row["receipt_id"], {})
            if any(registered.get(key) != value for key, value in row.items()):
                raise EditorialDeltaError("accepted package receipt differs from current registry")
            bind(row["output_path"], row["output_sha256"])
        errors = _governance.validate_receipt_chain(
            receipts, producer_receipt_id=rows[0]["receipt_id"],
            review_receipt_id=rows[1]["receipt_id"], adjudication_receipt_id=rows[2]["receipt_id"],
            stage="M3", scope_id=package["batch_id"], dossier_path=rows[0]["output_path"],
            subject_sha256=package["subject_sha256"],
        )
        if errors:
            raise EditorialDeltaError("current package chain: " + "; ".join(errors))
        document = _json(cache[rows[0]["output_path"]])
        if (document.get("batch_id") != package["batch_id"]
                or len(document.get("item_records", [])) != package["item_count"]):
            raise EditorialDeltaError("current package producer membership differs")
        producers.append(document)
        responsibilities.append({"batch_id": package["batch_id"], "receipts": copy.deepcopy(rows)})
    active = m3_active_consumer_bindings(producers)
    if active["item_count"] != m3["item_count"]:
        raise EditorialDeltaError("current item membership differs from accepted M3")
    for row in active["bindings"]:
        raw = bind(row["path"], row["sha256"], consumer=True)
        if len(raw) != row["bytes"]:
            raise EditorialDeltaError("current attachment byte count differs")

    for name in accepted["controls"]:
        bind(name, evidence[name]["sha256"], consumer=True)
    style = accepted["controls"]["data/editorial/style-freeze.json"]
    for name, key in (
        ("data/nomenclature/manifest.json", "nomenclature_manifest_sha256"),
        ("data/termbase/corpus-manifest.json", "termbase_manifest_sha256"),
        ("docs/editorial/translation-style-guide.md", "style_guide_sha256"),
        ("docs/editorial/taste-profile.md", "taste_profile_sha256"),
    ):
        bind(name, style[key], consumer=True)
    naming_manifest = _json(cache["data/nomenclature/manifest.json"])
    screening = naming_manifest.get("screening_evidence")
    m2 = accepted["controls"]["data/editorial/m2-chinese-nomenclature-snapshot.json"]
    if (not isinstance(screening, dict) or not {"path", "sha256"} <= screening.keys()
            or screening["sha256"] != m2.get("screening_sha256")):
        raise EditorialDeltaError("current M2 screening differs from its accepted snapshot")
    screening_document = _json(bind(screening["path"], screening["sha256"], consumer=True))
    # These two files carry the actual 427 preparation texts, not just the M2
    # dispositions. Old item witnesses and TP experiment reports stay history.
    for name in ("build/translation-preparation/tp4-v2/materials-v2.json",
                 "docs/research/translation-preparation/tp4-materials-v2.md"):
        refs = [row for row in screening_document.get("input_locks", []) if row.get("path") == name]
        if len(refs) != 1:
            raise EditorialDeltaError(f"accepted preparation text needs one lock: {name}")
        bind(name, refs[0]["sha256"], consumer=True)
    # The old accepted style control embeds this precise reference in its
    # notes. Parse only that legacy format; do not crawl arbitrary prose links.
    outcome_refs = re.findall(
        r"(docs/research/translation-preparation/tp5-outcome-[0-9]{8}\.md)（([A-F0-9]{64})）",
        style.get("notes", ""),
    )
    if len(outcome_refs) != 1:
        raise EditorialDeltaError("accepted style needs one exact TP5 use-boundary reference")
    bind(*outcome_refs[0], consumer=True)
    bind("build/zh-critical.txt", m3["source_critical_sha256"], consumer=True)

    def translation_boundary():
        units = _inside(root, "translation/en/units")
        metadata = _inside(root, "translation/en/metadata.json")
        return (sorted(path.relative_to(root).as_posix() for path in units.rglob("*")
                       if path.suffix.casefold() == ".json"), metadata.exists())

    observed_units, observed_metadata = translation_boundary()
    view = PinnedEditorialView(root, list(current.values()))
    evidence_view = PinnedEditorialView(root, list(evidence.values()))
    view.verify()
    evidence_view.verify()
    if translation_boundary() != (observed_units, observed_metadata):
        raise EditorialDeltaError("translation membership changed during inheritance")
    unbound_translation = observed_units + (["translation/en/metadata.json"] if observed_metadata else [])
    return {
        "kind": "inherited-editorial-baseline", "inherited_acceptance": True,
        "new_acceptance": False, "publishable": False, "construction_authorized": False,
        "version_id": view.version_id, "current_view": view, "evidence_view": evidence_view,
        "bindings": list(current.values()), "evidence_bindings": list(evidence.values()),
        "controls": accepted["controls"], "control_chains": accepted["chains"],
        "package_responsibilities": responsibilities, "item_bindings": active["item_bindings"],
        "attachment_bytes_verified": True,
        "translation_boundary": {"unit_members": [], "metadata_present": False,
                                 "unbound_paths": unbound_translation,
                                 "coverage_complete": not unbound_translation},
        "pending": ["adjudicated local successors", "active consumer publication"]
                   + (["unbound translation production"] if unbound_translation else []),
    }


def read_legacy_locked_review_chain(
    root: Path, producer_lock: dict, review_lock: dict, adjudication_lock: dict,
    *, evidence_view: PinnedEditorialView | None = None, scope_profile: str = "item",
) -> dict:
    """Read the existing native lock-file chain without re-signing its prose.

    This finite legacy adapter establishes exact outputs, distinct recorded
    identities and P -> C -> A input edges. It reports the existing A's stated
    disposition, not new literary acceptance, runtime identity authentication
    or permission to install. The complete reports and scope limits remain
    accessible through evidence_view. Old policy/tool inputs are not required
    to equal current files merely to inherit an unchanged historical judgment.
    A supplied frozen view is the sole evidence source: logical references and
    original locks remain unchanged, but historical physical paths are unused.
    The finite document-rules profile reads the two-generation rules candidate,
    not item approvals or installed document contents.
    """
    if scope_profile not in ("item", "document-rules"):
        raise EditorialDeltaError("unsupported legacy review scope profile")
    root = Path(root).resolve(strict=True)
    if evidence_view is not None and (
            not isinstance(evidence_view, PinnedEditorialView) or evidence_view._root != root):
        raise EditorialDeltaError("legacy frozen evidence must belong to the requested project root")
    bindings, raw_files = {}, {}

    def read(ref):
        if not isinstance(ref, dict) or not {"path", "sha256"} <= ref.keys():
            raise EditorialDeltaError("legacy chain reference needs path and sha256")
        path = _relative(ref["path"]).as_posix()
        digest = ref["sha256"]
        if not isinstance(digest, str) or not re.fullmatch(r"[A-F0-9]{64}", digest):
            raise EditorialDeltaError("legacy chain reference needs exact SHA256")
        storage = path
        if evidence_view is not None:
            storage, bound_sha = evidence_view._entries[evidence_view._logical(path)]
            if bound_sha != digest:
                raise EditorialDeltaError("legacy chain byte lock differs from frozen evidence")
        binding = {"path": path, "storage_path": storage, "sha256": digest}
        if path in bindings and bindings[path] != binding:
            raise EditorialDeltaError("legacy review chain has conflicting byte locks")
        if path not in raw_files:
            reader = evidence_view if evidence_view is not None else PinnedEditorialView(root, [binding])
            raw_files[path] = reader.read_bytes(path)
        if _sha(raw_files[path]) != digest:
            raise EditorialDeltaError("legacy chain byte lock mismatch")
        if "bytes" in ref and (type(ref["bytes"]) is not int or len(raw_files[path]) != ref["bytes"]):
            raise EditorialDeltaError("legacy chain byte count mismatch")
        bindings[path] = binding
        return raw_files[path]

    def index(rows):
        if not isinstance(rows, list) or not rows:
            raise EditorialDeltaError("legacy lock requires exact nonempty files")
        result = {}
        for row in rows:
            if not isinstance(row, dict) or not {"path", "sha256"} <= row.keys():
                raise EditorialDeltaError("legacy lock file reference is malformed")
            name = _relative(row["path"]).as_posix()
            if name in result or name.casefold() in {key.casefold() for key in result}:
                raise EditorialDeltaError("legacy lock has duplicate file references")
            result[name] = row
        return result

    def unique_file(files, *basenames):
        matches = [ref for name, ref in files.items() if Path(name).name in basenames]
        if len(matches) != 1:
            raise EditorialDeltaError(f"legacy role needs one exact {'/'.join(basenames)}")
        return matches[0]

    def output_files(document):
        # Two observed output-list spellings, not an arbitrary nested ref crawl.
        alternatives = [index(document[key]) for key in ("files", "outputs") if key in document]
        if not alternatives or any(not _equal(value, alternatives[0]) for value in alternatives[1:]):
            raise EditorialDeltaError("legacy output lock has missing/conflicting files/outputs")
        return alternatives[0]

    def input_files(document):
        if not isinstance(document, dict):
            raise EditorialDeltaError("legacy input lock must be an object")
        alternatives = [index(document[key]) for key in ("files", "inputs") if key in document]
        if alternatives:
            if any(not _equal(value, alternatives[0]) for value in alternatives[1:]):
                raise EditorialDeltaError("legacy input lock has conflicting files/inputs")
            result = alternatives[0]
        elif "producer_output_lock" in document and "producer_outputs" in document:
            # The astral C records its complete P edge separately from research.
            if not isinstance(document["producer_outputs"], list):
                raise EditorialDeltaError("legacy producer_outputs must be an explicit file list")
            result = index([document["producer_output_lock"], *document["producer_outputs"]])
        else:
            raise EditorialDeltaError("legacy input lock requires exact files/inputs")
        for key in ("additional_inputs", "effective_inputs"):
            if key in document:
                if not isinstance(document[key], list):
                    raise EditorialDeltaError(f"legacy {key} must be an explicit file list")
                result = index([*result.values(), *document[key]])
        if alternatives and ("producer_output_lock" in document or "producer_outputs" in document):
            if not isinstance(document.get("producer_outputs"), list) or "producer_output_lock" not in document:
                raise EditorialDeltaError("legacy duplicate producer edge is incomplete")
            repeated = index([document["producer_output_lock"], *document["producer_outputs"]])
            for path, ref in repeated.items():
                if path not in result or result[path]["sha256"] != ref["sha256"]:
                    raise EditorialDeltaError("legacy duplicate producer edge conflicts")
        return result

    def require_inputs(child, required):
        for ref in required:
            if not isinstance(ref, dict) or not {"path", "sha256"} <= ref.keys():
                raise EditorialDeltaError("legacy upstream reference is malformed")
            recorded = child["input_files"].get(_relative(ref["path"]).as_posix())
            if recorded is None or recorded.get("sha256") != ref["sha256"]:
                raise EditorialDeltaError("legacy reviewer did not bind the exact upstream output")
            read(recorded)  # Never reopen unrelated historical input files.

    identity_aliases = (("producer_task_id", "task_id"), ("counter_task_id", "counter_reviewer_task_id", "task_id"),
                        ("adjudicator_task_id", "task_id"))
    input_names = (("input-locks.json",),
                   ("input-locks.json", "counter-input-locks.json", "m3-counter-input-locks.json"),
                   ("input-locks.json", "adjudication-input-locks.json"))
    report_names = ("producer.md", "counter-review.md", "adjudication.md")
    if scope_profile == "document-rules":
        input_names = tuple((name,) for name in (
            "rules-input-locks.json", "rules-counter-input-locks.json", "rules-adjudication-input-locks.json"))
        report_names = ("rules-producer.md", "rules-counter-review.md", "rules-adjudication.md")

    def read_roles(refs):
        # Shared exact-byte/identity/edge reader; scope-specific acceptance
        # interpretation stays below, outside this mechanical core.
        roles, identities = [], []
        for ref, identity_fields, report_name, input_basenames in zip(
                refs, identity_aliases, report_names, input_names):
            document = _json(read(ref))
            if not isinstance(document, dict):
                raise EditorialDeltaError("legacy output lock must be an object")
            recorded = [document[key] for key in identity_fields if key in document]
            if (not recorded or any(not isinstance(value, str) for value in recorded)
                    or len(set(recorded)) != 1):
                raise EditorialDeltaError("legacy review role has missing/conflicting recorded identity")
            identity = recorded[0]
            if not _governance.is_canonical_codex_task_id(identity):
                raise EditorialDeltaError("legacy review role has no canonical recorded identity")
            identities.append(identity)
            files = output_files(document)
            for item in files.values():
                read(item)
            input_ref = unique_file(files, *input_basenames)
            if "input_lock" in document:
                declared = document["input_lock"]
                if (not isinstance(declared, dict) or declared.get("path") != input_ref["path"]
                        or declared.get("sha256") != input_ref["sha256"]):
                    raise EditorialDeltaError("legacy duplicate input_lock binding differs")
                read(declared)
            inputs = _json(read(input_ref))
            if not isinstance(inputs, dict):
                raise EditorialDeltaError("legacy input lock must be an object")
            locked_inputs = input_files(inputs)
            report_refs = [item for name, item in files.items() if Path(name).name == report_name]
            if roles or scope_profile == "document-rules":
                report_refs = [unique_file(files, report_name)]
            roles.append({"task_id": identity, "lock": copy.deepcopy(ref),
                          "document": document, "files": files, "inputs": inputs,
                          "input_files": locked_inputs, "reports": report_refs})
        if len(set(identities)) != 3:
            raise EditorialDeltaError("legacy P/C/A must have three distinct recorded identities")
        for child, parents in ((roles[1], roles[:1]), (roles[2], roles[:2])):
            for parent in parents:
                require_inputs(child, [parent["lock"], *parent["files"].values()])
        return roles, identities

    roles, identities = read_roles((producer_lock, review_lock, adjudication_lock))
    if scope_profile == "document-rules":
        # Only this observed rules-v2 successor is supported. Its predecessor
        # references come from locked inputs, never a guessed directory/hash.
        prior_refs = [unique_file(roles[0]["input_files"], name) for name in (
            "rules-output-locks.json", "rules-counter-output-locks.json", "rules-adjudication-output-locks.json")]
        require_inputs(roles[2], prior_refs)
        prior, prior_ids = read_roles(prior_refs)
        if prior_ids != identities:
            raise EditorialDeltaError("rules successor and inherited role identities differ")

        def rule_generation(generation, disposition):
            from datetime import datetime
            delta_ref = unique_file(generation[0]["files"], "rules-exact-deltas.json")
            payload = _json(read(delta_ref))
            operations = payload.get("operations") if isinstance(payload, dict) else None
            if (not isinstance(operations, list) or len(operations) != 18
                    or any(not isinstance(row, dict) or set(row) != {"path", "before", "after"}
                           or any(not isinstance(row[key], str) or not row[key] for key in row)
                           or row["before"] == row["after"] for row in operations)):
                raise EditorialDeltaError("rules delta requires eighteen complete text operations")
            paths = {_relative(row["path"]).as_posix() for row in operations}
            if len(paths) != 5 or payload.get("producer_task_id") != identities[0]:
                raise EditorialDeltaError("rules delta document scope/producer differs")
            for position, role in enumerate(generation):
                for document in (role["document"], role["inputs"]):
                    if any(document[key] != identities[position] for key in identity_aliases[position] if key in document):
                        raise EditorialDeltaError("rules input/output recorded identity differs")
                    if position and document.get("producer_task_id", identities[0]) != identities[0]:
                        raise EditorialDeltaError("rules reviewer producer binding differs")
                    if position == 2 and any(document[key] != identities[1] for key in (
                            "counter_task_id", "counter_reviewer_task_id") if key in document):
                        raise EditorialDeltaError("rules adjudicator counter-reviewer binding differs")
                    expected = {"reviewed_delta_sha256": delta_ref["sha256"],
                                "reviewed_P_sha256": generation[0]["reports"][0]["sha256"],
                                "reviewed_P_output_lock_sha256": generation[0]["lock"]["sha256"]}
                    if position:
                        expected["input_sha256"] = generation[position - 1]["reports"][0]["sha256"]
                        expected["producer_output_sha256"] = generation[0]["reports"][0]["sha256"]
                    expected["output_sha256"] = role["reports"][0]["sha256"]
                    if any(document[key] != value for key, value in expected.items() if key in document):
                        raise EditorialDeltaError("rules duplicate report/delta lock conflicts")
                if position and role["document"].get("reviewed_delta_sha256") != delta_ref["sha256"]:
                    raise EditorialDeltaError("rules reviewer lacks the exact delta binding")
                role["report"] = copy.deepcopy(role["reports"][0])
                try:
                    role["report_text"] = read(role["report"]).decode("utf-8-sig")
                except UnicodeError as exc:
                    raise EditorialDeltaError("rules report is not UTF-8") from exc
            adjudicator = generation[2]["document"]
            frozen = [adjudicator[key] for key in ("frozen_at_utc", "frozen_at") if key in adjudicator]
            try:
                times = [datetime.fromisoformat(value.replace("Z", "+00:00")) for value in frozen]
                confirmed = bool(times) and all(time.tzinfo is not None and time == times[0] for time in times)
            except (AttributeError, TypeError, ValueError):
                confirmed = False
            if (adjudicator.get("context_policy") != "full-context"
                    or adjudicator.get("status") != "completed-and-frozen-actual-final-A"
                    or adjudicator.get("disposition") != disposition
                    or generation[2]["inputs"].get("disposition", disposition) != disposition
                    or adjudicator.get("author_confirmed_exact_bytes", True) is not True or not confirmed):
                raise EditorialDeltaError("rules adjudication has incompatible frozen disposition")
            return {"recorded_task_ids": list(identities), "roles": generation,
                    "delta_ref": copy.deepcopy(delta_ref), "delta": payload,
                    "reported_disposition": disposition}

        current = rule_generation(roles, "accepted")
        inherited = rule_generation(prior, "rework-required")
        adjudicator, old_a = roles[2]["document"], prior[2]["document"]

        def indices(document, key):
            value = document.get(key)
            if (not isinstance(value, list) or not value
                    or any(type(number) is not int or not 1 <= number <= 18 for number in value)
                    or len(value) != len(set(value))):
                raise EditorialDeltaError("rules operation indices must be explicit, unique and in range")
            return value

        new = indices(adjudicator, "accepted_new_operation_indices")
        kept = indices(adjudicator, "inherited_accepted_operation_indices")
        old_kept = indices(old_a, "accepted_unchanged_components")
        if (new != [4] or set(new) & set(kept) or set(new + kept) != set(range(1, 19))
                or kept != old_kept or adjudicator.get("unaffected_operation4_text_inherited") is not True
                or adjudicator.get("mandatory_revisions") != [] or adjudicator.get("unresolved") != []):
            raise EditorialDeltaError("rules new/inherited acceptance indices or remaining revisions conflict")
        revisions = old_a.get("mandatory_revisions")
        old_ops, operations = inherited["delta"]["operations"], current["delta"]["operations"]
        if (not isinstance(revisions, list) or len(revisions) != 1 or not isinstance(revisions[0], dict)
                or revisions[0].get("operation_index_1based") != 4
                or revisions[0].get("target_path") != old_ops[3]["path"]
                or revisions[0].get("delta_pointer") != "/operations/3/after"
                or old_a.get("unresolved") != []):
            raise EditorialDeltaError("rules predecessor does not explicitly isolate operation four")
        if (any(not _equal(old_ops[number - 1], operations[number - 1]) for number in kept)
                or any(old_ops[3][key] != operations[3][key] for key in ("path", "before"))
                or old_ops[3]["after"] == operations[3]["after"]):
            raise EditorialDeltaError("rules successor changed inherited operations or the repair anchor")
        for role in roles[1:]:
            for document in (role["document"], role["inputs"]):
                if ("inherited_accepted_operation_indices" in document
                        and document["inherited_accepted_operation_indices"] != kept):
                    raise EditorialDeltaError("rules duplicated inheritance indices conflict")
        view = PinnedEditorialView(root, list(bindings.values()))
        view.verify()
        return {"kind": "legacy-locked-document-principles", "scope_profile": scope_profile,
                "chain_locked": True, "reported_disposition": "accepted",
                "new_acceptance": False, "formal_acceptance": False, "publishable": False,
                "documents_installed": False, "recorded_task_ids": identities,
                "operations": copy.deepcopy(operations), "current": current, "inherited": inherited,
                "accepted_new_operation_indices": copy.deepcopy(new),
                "inherited_accepted_operation_indices": copy.deepcopy(kept),
                "unaffected_operation4_text_inherited": True,
                "inherited_operation4": copy.deepcopy(old_ops[3]),
                "limits": {"current": copy.deepcopy(adjudicator.get("boundaries", {})),
                           "inherited": copy.deepcopy(old_a.get("boundaries", {}))},
                "bindings": list(bindings.values()), "evidence_view": view}

    producer = roles[0]
    effective_files = dict(producer["files"])
    effective_profile, file_map = "original", None
    maps = [item for name, item in producer["files"].items() if Path(name).name == "effective-file-map.json"]
    inherited_inputs, inherited_reports, supplement_items = {}, [], set()
    if maps:
        if len(maps) != 1:
            raise EditorialDeltaError("legacy producer has ambiguous effective file maps")
        file_map = _json(read(maps[0]))
        if not isinstance(file_map, dict):
            raise EditorialDeltaError("legacy effective file map must be an object")
        if file_map.get("producer_task_id", identities[0]) != identities[0]:
            raise EditorialDeltaError("legacy effective file map producer identity differs")
        if "files" in file_map and "predecessor_output_lock" not in file_map:
            effective_profile = "replacement-file-map"
            rows = file_map["files"]
            if not isinstance(rows, list) or not rows:
                raise EditorialDeltaError("legacy effective file map needs nonempty files")
            logical, effective_files = set(), {}
            for row in rows:
                if not isinstance(row, dict) or not {"logical_file", "old_path", "old_sha256", "current_path", "current_sha256"} <= row.keys():
                    raise EditorialDeltaError("legacy effective file map entry is malformed")
                name = _relative(row["logical_file"]).as_posix()
                if name.casefold() in logical:
                    raise EditorialDeltaError("legacy effective file map has duplicate logical files")
                logical.add(name.casefold())
                pair = [{"path": row[prefix + "_path"], "sha256": row[prefix + "_sha256"]}
                        for prefix in ("old", "current")]
                require_inputs(producer, pair[:1])
                available = {**producer["input_files"], **producer["files"]}
                for ref in pair:
                    match = available.get(_relative(ref["path"]).as_posix())
                    if match is None or match["sha256"] != ref["sha256"]:
                        raise EditorialDeltaError("legacy effective file map is not producer-locked")
                    read(match)
                for child in roles[1:]:
                    require_inputs(child, pair)
                effective_files = index([*effective_files.values(), pair[1]])
                if name == "producer.md":
                    inherited_reports.append(pair[0])
                if name == "input-locks.json":
                    inherited_inputs = input_files(_json(read(pair[0])))
        elif "predecessor_output_lock" in file_map and "files" not in file_map:
            effective_profile = "predecessor-plus-additions"
            prior_ref = file_map["predecessor_output_lock"]
            require_inputs(producer, [prior_ref])
            prior = _json(read(prior_ref))
            if (not isinstance(prior, dict) or prior.get("producer_task_id", prior.get("task_id")) != identities[0]
                    or any(prior[key] != identities[0] for key in ("producer_task_id", "task_id") if key in prior)):
                raise EditorialDeltaError("legacy predecessor producer identity differs")
            effective_files = output_files(prior)
            if any(Path(name).name == "effective-file-map.json" for name in effective_files):
                raise EditorialDeltaError("nested legacy predecessor maps are not supported")
            for child in roles[1:]:
                require_inputs(child, [prior_ref, *effective_files.values()])
            inherited_inputs = input_files(_json(read(unique_file(effective_files, "input-locks.json"))))
            inherited_reports = [ref for name, ref in effective_files.items() if Path(name).name == "producer.md"]
            additions = file_map.get("additional_field_operations")
            if not isinstance(additions, list) or not additions:
                raise EditorialDeltaError("legacy predecessor map needs explicit additions")
            for addition in additions:
                if not isinstance(addition, dict) or not {"path", "operation_count"} <= addition.keys():
                    raise EditorialDeltaError("legacy additional field operation is malformed")
                ref = producer["files"].get(_relative(addition["path"]).as_posix())
                if ref is None:
                    raise EditorialDeltaError("legacy additional field operation is not producer-locked")
                operation = _json(read(ref))
                if (not isinstance(operation, dict) or not {"item_id", "before", "after"} <= operation.keys()
                        or not isinstance(operation["item_id"], str)
                        or type(addition["operation_count"]) is not int or addition["operation_count"] != 1):
                    raise EditorialDeltaError("unsupported legacy additional field operation shape/count")
                supplement_items.add(operation["item_id"])
                effective_files = index([*effective_files.values(), ref])
        else:
            raise EditorialDeltaError("unsupported legacy effective file map profile")
    producer_reports = producer["reports"] + inherited_reports
    if file_map is not None:
        producer_reports += [ref for name, ref in producer["files"].items() if Path(name).name == "revision.md"]
    producer_reports = list({ref["path"]: ref for ref in producer_reports}.values())
    if not producer_reports or not any(Path(ref["path"]).name == "producer.md" for ref in producer_reports):
        raise EditorialDeltaError("legacy role needs one exact producer.md or locked inherited producer report")
    # The first P report is only a compatibility representative, not a claim
    # that a multi-report P has one principal author/text. Keep every report.
    producer["reports"] = producer_reports
    for role in roles:
        role["report"] = role["reports"][0]
    for name, ref in inherited_inputs.items():
        if name in producer["input_files"] and producer["input_files"][name]["sha256"] != ref["sha256"]:
            raise EditorialDeltaError("legacy inherited producer input conflicts")
        producer["input_files"].setdefault(name, ref)
    for position, role in enumerate(roles):
        for field in identity_aliases[position]:
            if field in role["inputs"] and role["inputs"][field] != identities[position]:
                raise EditorialDeltaError("legacy input/output recorded identity differs")
        for document in (role["document"], role["inputs"]):
            if position > 0 and "producer_task_id" in document and document["producer_task_id"] != identities[0]:
                raise EditorialDeltaError("legacy counter-review producer binding differs")
            if position == 2:
                for field in ("counter_task_id", "counter_reviewer_task_id"):
                    if field in document and document[field] != identities[1]:
                        raise EditorialDeltaError("legacy adjudication counter-reviewer binding differs")
    reviewer = roles[1]["inputs"]
    # The exact P output set and P lock above already identify what C read.
    # Older packets need not repeat those facts under one preferred field name;
    # an explicit contradictory duplicate is still an error.
    if (("producer_task_id" in reviewer and reviewer["producer_task_id"] != identities[0])
            or ("producer_output_sha256" in reviewer
                and reviewer["producer_output_sha256"] != roles[0]["report"]["sha256"])):
        raise EditorialDeltaError("legacy counter-review producer binding differs")
    adjudicator = roles[2]["document"]
    field_profile = adjudicator.get("status") == "completed-and-frozen-actual-final-A"
    role_matches = (adjudicator.get("role") in ("final-adjudicator", "adjudicator", "actual independent final A")
                    if "role" in adjudicator else "adjudicator_task_id" in adjudicator)
    disposition = adjudicator.get("disposition", adjudicator.get("status"))
    status_matches = ("status" not in adjudicator
                      or adjudicator["status"] in ("accepted", "completed and author-frozen")
                      or field_profile)
    confirmation = adjudicator.get("author_confirmed_exact_bytes") is True
    if "author_confirmed_exact_bytes" not in adjudicator:
        # Observed older A locks record their freeze time instead of a boolean.
        # Explicit accepted metadata + exact output locks suffice to report the
        # stated historical disposition; author_confirmation prose is not parsed.
        from datetime import datetime
        frozen = [adjudicator[key] for key in ("frozen_at_utc", "frozen_at") if key in adjudicator]
        try:
            times = [datetime.fromisoformat(value.replace("Z", "+00:00")) for value in frozen]
            confirmation = bool(times) and all(value.tzinfo is not None and value == times[0] for value in times)
        except (AttributeError, TypeError, ValueError):
            confirmation = False
    if (not role_matches or adjudicator.get("context_policy") != "full-context"
            or disposition != "accepted" or not status_matches or not confirmation):
        raise EditorialDeltaError("legacy final adjudication is not frozen accepted output")

    def chinese_field_scope():
        """Resolve the observed field-A format, never names mined from prose.

        P's exact delta and A's physical line selectors must cover each other.
        A NAME row belongs to the item recorded in P's locked TSV, not today's
        table. This reports the bounded historical judgment, not a new M2 gate.
        """
        ref = unique_file(effective_files, "exact-chinese-field-delta.jsonl")
        records = [(line, _json(raw)) for line, raw in enumerate(read(ref).splitlines(), 1) if raw.strip()]
        decisions = adjudicator.get("field_adjudications")
        if (not records or not isinstance(decisions, list) or len(decisions) != len(records)):
            raise EditorialDeltaError("legacy field adjudications must cover the complete exact delta")
        if roles[2]["inputs"].get("disposition", "accepted") != "accepted":
            raise EditorialDeltaError("legacy field input/output dispositions conflict")
        for role in roles[1:]:
            if role["document"].get("reviewed_delta_sha256") != ref["sha256"]:
                raise EditorialDeltaError("legacy field review does not bind its exact delta")
            if ("reviewed_delta_sha256" in role["inputs"]
                    and role["inputs"]["reviewed_delta_sha256"] != ref["sha256"]):
                raise EditorialDeltaError("legacy field input/output delta bindings conflict")
        by_line = {}
        for decision in decisions:
            if (not isinstance(decision, dict) or set(decision) != {
                    "table", "row_key", "field", "delta_line_1based", "disposition"}
                    or decision["disposition"] != "accepted"
                    or type(decision["delta_line_1based"]) is not int
                    or decision["delta_line_1based"] in by_line):
                raise EditorialDeltaError("legacy field adjudication needs a unique explicit accepted selector")
            by_line[decision["delta_line_1based"]] = decision
        primary_keys = {"data/nomenclature/items.tsv": "item_id",
                        "data/nomenclature/name-analysis.tsv": "name_analysis_id"}
        tables, item_ids, fields = {}, set(), []
        for line, row in records:
            if (not isinstance(row, dict) or not {"table", "row_key", "field", "before", "after"} <= row.keys()
                    or not isinstance(row["table"], str) or row["table"] not in primary_keys
                    or not isinstance(row["row_key"], dict)
                    or set(row["row_key"]) != {primary_keys[row["table"]]}
                    or not isinstance(row["field"], str) or row["field"] in {"item_id", "name_analysis_id"}
                    or any(not isinstance(row[key], str) for key in ("before", "after"))):
                raise EditorialDeltaError("legacy Chinese field delta has an unsupported exact row selector")
            table, key = row["table"], primary_keys[row["table"]]
            identity = row["row_key"][key]
            decision = by_line.get(line)
            if (not isinstance(identity, str) or not identity or decision is None
                    or any(decision[name] != value for name, value in
                           (("table", table), ("row_key", identity), ("field", row["field"])))):
                raise EditorialDeltaError("legacy field adjudication differs from its locked delta selector")
            if any((field["table"], field["row_key"], field["field"]) ==
                   (table, row["row_key"], row["field"]) for field in fields):
                raise EditorialDeltaError("legacy field delta has duplicate or conflicting selectors")
            if table not in tables:
                source = producer["input_files"].get(table)
                if source is None:
                    raise EditorialDeltaError("legacy field owner requires its producer-locked original table")
                try:
                    entries = list(csv.reader(io.StringIO(read(source).decode("utf-8-sig"), newline=""),
                                              delimiter="\t", strict=True))
                except (UnicodeError, csv.Error) as exc:
                    raise EditorialDeltaError("legacy field owner table is invalid TSV") from exc
                if (not entries or len(set(entries[0])) != len(entries[0])
                        or not {key, "item_id"} <= set(entries[0])
                        or any(len(values) != len(entries[0]) for values in entries[1:])):
                    raise EditorialDeltaError("legacy field owner table has an ambiguous header or row width")
                tables[table] = [dict(zip(entries[0], values)) for values in entries[1:]]
            matches = [value for value in tables[table] if value[key] == identity]
            if (len(matches) != 1 or matches[0].get(row["field"]) != row["before"]
                    or not re.fullmatch(r"NOM-[0-9]{6}", matches[0]["item_id"])):
                raise EditorialDeltaError("legacy field before/owner does not uniquely match its locked original row")
            item_id = matches[0]["item_id"]
            item_ids.add(item_id)
            fields.append({"item_id": item_id, "table": table, "row_key": copy.deepcopy(row["row_key"]),
                           "field": row["field"], "origin": {"path": ref["path"], "sha256": ref["sha256"],
                                                            "line_1_based": line}})
        supported = roles[1]["document"].get("supported_exact_fields")
        if supported is not None:
            expected = [{key: decision[key] for key in ("table", "row_key", "field")} for decision in decisions]
            if (not isinstance(supported, list) or len(supported) != len(expected)
                    or sorted(_encoded(value) for value in supported) != sorted(_encoded(value) for value in expected)):
                raise EditorialDeltaError("legacy counter-review field scope conflicts with final adjudication")
        return sorted(item_ids), fields

    scopes, ranged = [], False
    field_scope = []
    if field_profile:
        items, field_scope = chinese_field_scope()
        scopes.append(items)
    for document in (roles[2]["inputs"], adjudicator):
        for key in ("scope", "scope_item_ids"):
            if key not in document:
                continue
            value = document[key]
            if isinstance(value, str):
                # Only an explicit A scope field with one complete NOM range;
                # do not mine report prose or infer IDs from an English label.
                matches = re.findall(r"\bNOM-(\d{6})\s*(?:through|—|–|至)\s*NOM-(\d{6})\b", value)
                if not matches:
                    continue
                if len(matches) != 1 or len(re.findall(r"NOM-\d{6}", value)) != 2:
                    raise EditorialDeltaError("legacy adjudication scope range is ambiguous")
                first, last = map(int, matches[0])
                if not 0 <= last - first < 10000:
                    raise EditorialDeltaError("legacy adjudication scope range is invalid")
                value, ranged = [f"NOM-{number:06d}" for number in range(first, last + 1)], True
            if (not isinstance(value, list) or not value
                    or any(not isinstance(item, str) or not item.strip() for item in value)
                    or len(value) != len(set(value))):
                raise EditorialDeltaError("legacy adjudication needs an explicit unique item scope")
            scopes.append(value)
    inherited_scope_evidence = []
    if not scopes and effective_profile == "replacement-file-map":
        # A narrow successor may name only its repaired item and explicitly
        # inherit the prior scope. Follow the locked same-A predecessor, not
        # arbitrary IDs in its prose; the full mapped payload must match below.
        for ref in roles[2]["input_files"].values():
            if Path(ref["path"]).name != "output-locks.json":
                continue
            prior_a = _json(read(ref))
            if not isinstance(prior_a, dict):
                continue
            ids = [prior_a[key] for key in identity_aliases[2] if key in prior_a]
            if not ids or any(value != identities[2] for value in ids):
                continue
            if (prior_a.get("context_policy") != "full-context"
                    or prior_a.get("disposition", prior_a.get("status")) not in ("accepted", "rework-required")):
                raise EditorialDeltaError("legacy inherited adjudication has incompatible identity/state")
            prior_files = output_files(prior_a)
            prior_input = unique_file(prior_files, *input_names[2])
            prior_report = unique_file(prior_files, "adjudication.md")
            require_inputs(roles[2], [prior_input, prior_report])
            prior_inputs = _json(read(prior_input))
            if not isinstance(prior_inputs, dict):
                raise EditorialDeltaError("legacy inherited adjudication input must be an object")
            for key in identity_aliases[2]:
                if key in prior_inputs and prior_inputs[key] != identities[2]:
                    raise EditorialDeltaError("legacy inherited adjudication identity differs")
            prior_scope = prior_inputs.get("scope", prior_inputs.get("scope_item_ids"))
            if (not isinstance(prior_scope, list) or not prior_scope
                    or any(not isinstance(item, str) or not item.strip() for item in prior_scope)
                    or len(prior_scope) != len(set(prior_scope))):
                raise EditorialDeltaError("legacy inherited adjudication lacks an exact scope")
            require_inputs({"input_files": input_files(prior_inputs)},
                           [{"path": row["old_path"], "sha256": row["old_sha256"]} for row in file_map["files"]])
            for old_ref in prior_files.values():
                read(old_ref)
            scopes.append(prior_scope)
            inherited_scope_evidence.append(ref)
        if len(inherited_scope_evidence) != 1:
            raise EditorialDeltaError("legacy inherited scope is absent or ambiguous")
    if not scopes or any(set(value) != set(scopes[0]) for value in scopes[1:]):
        raise EditorialDeltaError("legacy adjudication input/output scope differs or is absent")
    scope = scopes[0]
    naming_scope = producer["document"].get("scope")
    naming_scope = naming_scope.get("naming_item_ids") if isinstance(naming_scope, dict) else None
    if ranged or naming_scope is not None or file_map is not None:
        payload_items = set()
        for name, ref in effective_files.items():
            if Path(name).name == "exact-field-deltas.json":
                payload = _json(read(ref))
                rows = payload.get("field_changes") if isinstance(payload, dict) else None
            elif Path(name).name == "exact-naming-delta.jsonl":
                rows = [_json(line) for line in read(ref).splitlines() if line.strip()]
            else:
                continue
            if not isinstance(rows, list) or not rows or any(not isinstance(row, dict) or not isinstance(row.get("item_id"), str) for row in rows):
                raise EditorialDeltaError("legacy scope needs exact producer item records")
            payload_items.update(row["item_id"] for row in rows)
        if payload_items != set(scope) or not supplement_items <= set(scope) or (naming_scope is not None and (
                not isinstance(naming_scope, list) or any(not isinstance(item, str) for item in naming_scope)
                or len(naming_scope) != len(set(naming_scope)) or set(naming_scope) != payload_items)):
            raise EditorialDeltaError("legacy exact producer items and adjudicated scope differ")
    view = PinnedEditorialView(root, list(bindings.values()))
    view.verify()
    return {"kind": "legacy-locked-review-chain", "chain_locked": True,
            "reported_disposition": "accepted", "new_acceptance": False,
            "formal_acceptance": False, "publishable": False,
            "recorded_task_ids": identities, "scope": list(scope),
            "reports": [role["report"] for role in roles],
            "producer_reports": producer_reports, "primary_report_is_representative": len(producer_reports) > 1,
            "producer_outputs": list(roles[0]["files"].values()),
            "effective_producer_outputs": list(effective_files.values()),
            "effective_output_profile": effective_profile, "effective_file_map": file_map,
            "inherited_scope_evidence": inherited_scope_evidence,
            **({"field_scope": field_scope,
                "field_adjudications": copy.deepcopy(adjudicator["field_adjudications"])} if field_profile else {}),
            "producer_input_files": list(roles[0]["input_files"].values()),
            "bindings": list(bindings.values()), "evidence_view": view}


def read_effective_legacy_payload(chain: dict) -> dict:
    """Index complete, locked legacy payloads; do not normalize or apply them.

    Rows keep their original dictionaries, order and conditions. Origins are
    exact JSON pointers (also line numbers for JSONL), not new literary IDs.
    Mirrors are a second index into their parent use, not extra occurrences.
    Rendering/precedent envelopes attach an enclosing item's identity without
    inserting it into the original row. Extraction is never installation QA.
    """
    if (not isinstance(chain, dict) or chain.get("kind") != "legacy-locked-review-chain"
            or chain.get("chain_locked") is not True
            or not isinstance(chain.get("evidence_view"), PinnedEditorialView)):
        raise EditorialDeltaError("effective payload needs a locked legacy chain")
    view = chain["evidence_view"]
    categories = ("field_rows", "carrier_rows", "current_use_rows", "mirror_rows",
                  "rendering_rows", "precedent_rows", "pilot_field_deltas", "naming_rows", "routing_rows")
    result = {key: [] for key in categories}
    result.update({key: [] for key in ("source_payloads", "source_references", "proposal_payloads",
                                      "support_payloads", "unsupported", "evidence_only")})
    origins = {key: [] for key in categories}
    documents, refs, extra_views, jsonl_lines = {}, {}, [], {}
    effective = chain.get("effective_producer_outputs")
    if not isinstance(effective, list) or not effective:
        raise EditorialDeltaError("effective payload has no explicit output selection")
    profile = chain.get("effective_output_profile")
    if profile not in ("original", "replacement-file-map", "predecessor-plus-additions"):
        raise EditorialDeltaError("unknown effective legacy output profile")
    additions = {row["path"] for row in (chain.get("effective_file_map") or {}).get("additional_field_operations", [])}

    def origin(path, pointer="", *, line=None, item=None):
        value = {"path": path, "sha256": refs[path]["sha256"], "pointer": pointer}
        if line is not None:
            value["line_1_based"] = line
        if item is not None:
            value["item_id"] = item
        return value

    def rows(category, values, path, prefix="", *, jsonl=False, item=None):
        if not isinstance(values, list) or any(not isinstance(value, dict) for value in values):
            raise EditorialDeltaError(f"legacy {category} requires complete object rows: {path}")
        for number, value in enumerate(values):
            location = origin(path, f"{prefix}/{number}", line=jsonl_lines[path][number] if jsonl else None, item=item)
            if category in ("rendering_rows", "precedent_rows"):
                owner = value.get("item_id", item)
                if owner not in chain["scope"] or (item is not None and owner != item):
                    raise EditorialDeltaError("legacy candidate has missing/conflicting enclosing item")
                exact_origin = {key: location[key] for key in
                                ("path", "sha256", "line_1_based" if jsonl else "pointer")}
                result[category].append({"row": copy.deepcopy(value), "origin": exact_origin, "item_id": owner})
            else:
                result[category].append(copy.deepcopy(value))
            origins[category].append(location)

    def envelope(category, value, path, pointer=""):
        result[category].append({"payload": copy.deepcopy(value), "origin": origin(path, pointer)})

    def load(ref, source_view):
        if not isinstance(ref, dict) or not {"path", "sha256"} <= ref.keys():
            raise EditorialDeltaError("legacy payload requires an exact file reference")
        path = _relative(ref["path"]).as_posix()
        if path in refs:
            raise EditorialDeltaError("duplicate effective legacy payload path")
        raw = source_view.read_bytes(path)
        if _sha(raw) != ref["sha256"] or ("bytes" in ref and (type(ref["bytes"]) is not int or ref["bytes"] != len(raw))):
            raise EditorialDeltaError("legacy payload reference differs from locked bytes")
        refs[path] = copy.deepcopy(ref)
        if Path(path).suffix == ".jsonl":
            numbered = [(number + 1, line) for number, line in enumerate(raw.splitlines()) if line.strip()]
            jsonl_lines[path] = [number for number, line in numbered]
            value = [_json(line) for number, line in numbered]
        elif Path(path).suffix == ".json":
            value = _json(raw)
        else:
            return path, None
        documents[path] = value
        return path, value

    use_names = {"current-use-deltas.jsonl", "current-use-successors.jsonl", "current-literary-successors.jsonl",
                 "exact-use-deltas.jsonl", "actual-use-successors.jsonl"}
    proposal_names = {"proposal.json", "two-item-proposal.json", "four-item-proposal.json",
                      "six-item-proposal.json", "seven-item-proposal.json"}
    support_names = {"actual-use-inheritance.json", "source-bound-constructions.json", "current-literary-fragments.json"}
    metadata_names = {"input-locks.json", "output-locks.json", "mechanical-check.json", "effective-file-map.json",
                      "handoff.json", "source-read-locks.json"}
    source_paths = set()
    for ref in effective:
        path, value = load(ref, view)
        name = Path(path).name
        if value is None:
            if name == "actual-use-review.md":
                # This older P records its complete uses and exceptions in
                # prose. Retain the locked text, not invented JSON judgments.
                envelope("support_payloads", view.read_text(path), path)
            if Path(path).suffix != ".md":
                result["unsupported"].append({"path": path, "reason": "unknown locked non-JSON payload"})
            continue
        if name in ("exact-field-deltas.json", "exact-field-deltas.jsonl", "exact-chinese-field-delta.jsonl"):
            if name.endswith(".jsonl"):
                rows("field_rows", value, path, jsonl=True)
                if name == "exact-chinese-field-delta.jsonl":
                    # Keep the original basis and field-only scope readable;
                    # normalization below does not rewrite this locked P.
                    envelope("support_payloads", value, path)
            else:
                if not isinstance(value, dict) or "field_changes" not in value:
                    raise EditorialDeltaError("legacy exact fields lack field_changes")
                rows("field_rows", value["field_changes"], path, "/field_changes")
                for source, category in (("new_rendering_records", "rendering_rows"), ("new_english_precedents", "precedent_rows")):
                    if source in value:
                        rows(category, value[source], path, "/" + source)
        elif path in additions:
            if not isinstance(value, dict) or not {"item_id", "before", "after"} <= value.keys():
                raise EditorialDeltaError("legacy additional exact field is malformed")
            result["field_rows"].append(copy.deepcopy(value))
            origins["field_rows"].append(origin(path))
        elif name in ("current-carrier-deltas.jsonl", "current-carrier-deltas.json", "current-use-reasoning-successors.json"):
            key = "operations" if name == "current-use-reasoning-successors.json" else "records"
            if name.endswith(".jsonl"):
                rows("carrier_rows", value, path, jsonl=True)
            else:
                if not isinstance(value, dict) or key not in value:
                    raise EditorialDeltaError("legacy carrier payload lacks its complete records")
                rows("carrier_rows", value[key], path, "/" + key)
        elif name in ("exact-naming-delta.jsonl", "exact-use-delta.jsonl"):
            # These are whole, differently shaped reviewed records, not flat
            # field operations. Keep their exact origins for the finite
            # projection adapters; extraction does not grant acceptance.
            rows("naming_rows" if name == "exact-naming-delta.jsonl" else "routing_rows",
                 value, path, jsonl=True)
        elif name in use_names:
            rows("current_use_rows", value, path, jsonl=True)
            for number, row in enumerate(value):
                if "cross_asset_mirrors" in row:
                    before = len(origins["mirror_rows"])
                    rows("mirror_rows", row["cross_asset_mirrors"], path, f"/{number}/cross_asset_mirrors")
                    for location in origins["mirror_rows"][before:]:
                        location.update({"parent_pointer": f"/{number}", "line_1_based": jsonl_lines[path][number],
                                         "relation": "physical-alias-not-new-occurrence"})
        elif name == "proposed-renderings.jsonl":
            rows("rendering_rows", value, path, jsonl=True)
        elif name == "m4-impact-proposal.json":
            if not isinstance(value, dict) or not {"document", "before_raw_sha256", "operations"} <= value.keys():
                raise EditorialDeltaError("legacy pilot proposal lacks its exact document baseline")
            rows("pilot_field_deltas", value["operations"], path, "/operations")
        elif name in proposal_names:
            if not isinstance(value, dict) or not isinstance(value.get("items"), list):
                raise EditorialDeltaError("legacy proposal lacks its complete items")
            envelope("proposal_payloads", value, path)
            for number, item in enumerate(value["items"]):
                if not isinstance(item, dict) or item.get("item_id") not in chain["scope"]:
                    raise EditorialDeltaError("legacy proposal item is outside the adjudicated scope")
                for key, category in (("proposed_rendering", "rendering_rows"), ("proposed_english_precedent", "precedent_rows")):
                    if key in item:
                        rows(category, [item[key]], path, f"/items/{number}/{key}", item=item["item_id"])
                        # This is one nested object, not an array inserted into P.
                        origins[category][-1]["pointer"] = f"/items/{number}/{key}"
                        result[category][-1]["origin"]["pointer"] = f"/items/{number}/{key}"
            for key in ("professional_sources", "source_evidence"):
                if key in value:
                    result["source_references"].append({"row": copy.deepcopy(value[key]), "origin": origin(path, "/" + key)})
        elif name in ("sources.json", "professional-sources.json", "source-proposals.jsonl"):
            envelope("source_payloads", value, path)
            source_paths.add(path)
        elif name in support_names:
            envelope("support_payloads", value, path)
        elif name not in metadata_names:
            result["unsupported"].append({"path": path,
                "reason": "unrecognized effective machine payload; complete document retained"})
    # Follow only explicitly declared reused-source references, never arbitrary
    # nested paths/URLs or every historical research input.
    input_refs = {ref["path"]: ref for ref in chain["producer_input_files"]}
    for declaration in result["source_references"]:
        ref = declaration["row"]
        if not isinstance(ref, dict) or not {"path", "sha256"} <= ref.keys():
            raise EditorialDeltaError("legacy reused source lacks an exact path/hash")
        path = _relative(ref["path"]).as_posix()
        if path in refs:
            if refs[path]["sha256"] != ref["sha256"]:
                raise EditorialDeltaError("legacy reused source has conflicting locks")
        else:
            if path not in input_refs or input_refs[path]["sha256"] != ref["sha256"]:
                raise EditorialDeltaError("legacy reused source was not bound by producer inputs")
            source_view = PinnedEditorialView(view._root, [{"path": path, "storage_path": path, "sha256": ref["sha256"]}])
            extra_views.append(source_view)
            load(input_refs[path], source_view)
        if path not in documents:
            raise EditorialDeltaError("legacy reused source must be a complete JSON payload")
        if path not in source_paths:
            envelope("source_payloads", documents[path], path)
            source_paths.add(path)
    selected = {ref["path"] for ref in effective}
    for ref in chain["producer_outputs"]:
        if ref["path"] not in selected:
            result["evidence_only"].append(copy.deepcopy(ref))
    view.verify()
    for source_view in extra_views:
        source_view.verify()
    return {**result, "kind": "effective-legacy-payload", "candidate_only": True,
            "formal_acceptance": False, "publishable": False, "mechanically_prepared": False,
            "extraction_complete": not result["unsupported"], "scope": list(chain["scope"]),
            "effective_output_profile": profile, "documents": documents,
            "jsonl_line_numbers": jsonl_lines,
            "payload_refs": list(refs.values()), "row_origins": origins,
            "counts": {key: len(result[key]) for key in categories}}


def project_reviewed_source_proposals(current_view: PinnedEditorialView, payload: dict, chain: dict,
                                      *, current_files: Mapping[str, bytes] | None = None) -> dict:
    """Allocate identities for complete, locked source rows at the sole outlet.

    No new source reading, attestation or ENPR is manufactured. The source's
    original local ID and full eleven-field row remain linked to the output
    line. Historical registry rows are never edited or silently reused.
    """
    if __package__:
        from .novel_pipeline import RESEARCH_SOURCE_HEADER
    else:
        from novel_pipeline import RESEARCH_SOURCE_HEADER
    files = dict(current_files or {})
    declarations = [entry for entry in payload.get("source_payloads", [])
                    if Path(entry["origin"]["path"]).name == "source-proposals.jsonl"]
    if not declarations:
        return {"files": files, "allocations": {}}
    name = "data/research/sources.tsv"
    raw = files.get(name)
    if raw is None:
        raw = current_view.read_bytes(name)
    parsed = list(csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))
    if (not parsed or tuple(parsed[0]) != tuple(RESEARCH_SOURCE_HEADER)
            or any(len(row) != len(RESEARCH_SOURCE_HEADER) for row in parsed[1:])):
        raise EditorialDeltaError("current source registry has an incompatible header/row")
    registry = [dict(zip(RESEARCH_SOURCE_HEADER, row)) for row in parsed[1:]]
    by_id = {row["source_id"]: row for row in registry}
    if len(by_id) != len(registry):
        raise EditorialDeltaError("current source registry contains duplicate identities")
    output_locks = {ref["path"]: ref for ref in chain["effective_producer_outputs"]}
    allocations, added = {}, []
    for declaration in declarations:
        origin = declaration["origin"]
        ref = output_locks.get(origin["path"])
        if not ref or ref["sha256"] != origin["sha256"]:
            raise EditorialDeltaError("source proposal is not a locked producer output")
        source_raw = chain["evidence_view"].read_bytes(origin["path"])
        numbered = [(line, _json(value)) for line, value in enumerate(source_raw.splitlines(), 1) if value.strip()]
        if (_sha(source_raw) != origin["sha256"]
                or not _equal([row for _, row in numbered], declaration["payload"])):
            raise EditorialDeltaError("source proposal differs from its complete locked output")
        for line, proposal in numbered:
            if (not isinstance(proposal, dict) or set(proposal) != set(RESEARCH_SOURCE_HEADER)
                    or any(not isinstance(proposal[key], str) for key in RESEARCH_SOURCE_HEADER)
                    or not proposal["source_id"].startswith("PENDING:")
                    or len(proposal["source_id"]) <= len("PENDING:")
                    or proposal["source_id"] in allocations):
                raise EditorialDeltaError("source proposal lacks unique local identity or complete literary columns")
            # The identity is stable across relocation and replay. This is a
            # mechanical ID, not an evidential score or a new source claim.
            source_id = "SRC-REV-" + _sha(_encoded(proposal))[:24]
            row = {**proposal, "source_id": source_id}
            if source_id in by_id and not _equal(by_id[source_id], row):
                raise EditorialDeltaError("allocated source identity conflicts with existing content")
            if source_id not in by_id:
                added.append(row)
                by_id[source_id] = row
            allocations[proposal["source_id"]] = {
                "source_id": source_id, "reviewed_source": copy.deepcopy(proposal),
                "origin": {"path": origin["path"], "sha256": origin["sha256"], "line_1_based": line},
            }
    if added:
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        for row in added:
            writer.writerow([row[key] for key in RESEARCH_SOURCE_HEADER])
        # Keep every old byte, including historical formatting, unchanged.
        files[name] = raw + (b"" if not raw or raw.endswith(b"\n") else b"\n") + stream.getvalue().encode("utf-8")
    return {"files": files, "allocations": allocations}


def initialize_reviewed_editorial_version(
    root: Path, store_dir: Path, producer_lock: dict, review_lock: dict, adjudication_lock: dict,
) -> dict:
    """Start an isolated combination; never overwrite an existing publication."""
    return _publish_reviewed_editorial_version(
        root, store_dir, producer_lock, review_lock, adjudication_lock, None)


def advance_reviewed_editorial_version(
    root: Path, store_dir: Path, producer_lock: dict, review_lock: dict, adjudication_lock: dict,
    *, expected_pointer_sha256: str,
) -> dict:
    """Append a locked legacy successor to the explicitly selected parent."""
    if not isinstance(expected_pointer_sha256, str) or not re.fullmatch(r"[A-F0-9]{64}", expected_pointer_sha256):
        raise EditorialDeltaError("continuation requires the exact current pointer token")
    return _publish_reviewed_editorial_version(
        root, store_dir, producer_lock, review_lock, adjudication_lock, expected_pointer_sha256)


def _publish_reviewed_editorial_version(
    root: Path, store_dir: Path, producer_lock: dict, review_lock: dict, adjudication_lock: dict,
    expected_pointer_sha256: str | None,
) -> dict:
    """Combine exact reviewed changes while keeping prior current values.

    Real baseline/chain readers run here, not a supplied approval callback.
    The whole locked field/carrier scope is transported, including the full A
    text and unchanged item responsibility. Historical Ps are never rewritten.
    No default consumers or receipts are switched here. Reusing a prior pointer
    requires its exact token and preserves its complete item/content/evidence
    combination. Original baseline evidence and current bytes remain separate.
    """
    if __package__:
        from .novel_pipeline import load_editorial_current_inputs
    else:
        from novel_pipeline import load_editorial_current_inputs
    root = Path(root).resolve(strict=True)
    store = _inside(root, store_dir)
    build = _inside(root, "build")
    if store == build or not store.is_relative_to(build):
        raise EditorialDeltaError("editorial publication migration is isolated below build")
    parent = None
    if expected_pointer_sha256 is None:
        if read_editorial_pointer(root, store) is not None:
            raise EditorialDeltaError("initial migration cannot overwrite an existing current version")
        baseline = read_accepted_editorial_baseline(root)
        previous_items, previous_manifest, previous_chains = None, {}, []
    else:
        parent = load_editorial_version_inputs(root, store)
        publication = parent["publication"]
        if publication["pointer_sha256"] != expected_pointer_sha256:
            raise EditorialDeltaError("editorial pointer compare-and-swap conflict")
        previous_manifest = publication["manifest"]
        previous_items = parent["inputs"]["effective_items"]
        previous_chains = previous_manifest.get(
            "legacy_review_chains", [previous_manifest["legacy_review_locks"]])
        bindings = {row["path"]: row for row in previous_manifest["inherited_bindings"]}
        bindings.update({row["path"]: row for row in publication["logical_bindings"]})
        baseline = {
            "current_view": parent["current_view"], "evidence_view": parent["evidence_view"],
            "version_id": parent["version_id"], "bindings": list(bindings.values()),
            "evidence_bindings": previous_manifest["baseline_evidence"],
            "package_responsibilities": previous_items["inherited_package_responsibilities"],
            "item_bindings": previous_items["items"],
            "translation_boundary": previous_manifest["translation_boundary"],
        }
    if not baseline["translation_boundary"]["coverage_complete"]:
        raise EditorialDeltaError("unbound translation consumers need disposition before publication")
    locks = [producer_lock, review_lock, adjudication_lock]
    if any(_equal(locks, existing) for existing in previous_chains):
        # Reuse only this exact applied chain, checking its original locks and
        # identities against the parent's frozen evidence, never old locations.
        read_legacy_locked_review_chain(
            root, producer_lock, review_lock, adjudication_lock,
            evidence_view=parent["evidence_view"])
        return {"kind": "isolated-reviewed-editorial-version", "already_applied": True,
                "pointer": parent["publication"], "current_view": parent["current_view"],
                "version_id": parent["version_id"], "scope_item_ids": previous_manifest["scope_item_ids"],
                "transported_operations": 0, "formal_installation": False,
                "default_consumers_switched": False, "new_literary_adjudication": False}

    chain = read_legacy_locked_review_chain(root, producer_lock, review_lock, adjudication_lock)
    payload = read_effective_legacy_payload(chain)
    if payload["unsupported"]:
        raise EditorialDeltaError("unhandled locked successor payload: " + ", ".join(
            row["path"] for row in payload["unsupported"]))
    if parent and payload["pilot_field_deltas"] and previous_manifest.get("revision_chains"):
        legacy_documents = {payload["documents"][origin["path"]]["document"]
                            for origin in payload["row_origins"]["pilot_field_deltas"]}
        for native, frozen in zip(previous_manifest["revision_chains"], parent["revision_evidence_views"]):
            document = frozen.read_json(native["revision"]["path"])
            if legacy_documents.intersection(validate_revision_application_shape(document)["document_changes"]):
                # Legacy pilot proposals address the original accepted text.
                # Even an equal final value cannot insert a new legacy chain
                # before native successors that were reviewed against another
                # predecessor. Exact already-applied chains returned above.
                raise EditorialDeltaError("legacy pilot proposal cannot follow a native document revision; use the current baseline")
    # Explicit source reuse remains locked by P; it is not a fresh web claim.
    chain["bindings"] = _merge_exact_bindings(chain["bindings"], [
        {"path": ref["path"], "storage_path": ref["path"], "sha256": ref["sha256"]}
        for ref in payload["payload_refs"]])
    chain["evidence_view"] = PinnedEditorialView(root, chain["bindings"])
    fields, carriers = copy.deepcopy(payload["field_rows"]), payload["carrier_rows"]
    if chain.get("field_scope"):
        scoped = chain["field_scope"]
        if len(fields) != len(scoped):
            raise EditorialDeltaError("reviewed field-only scope differs from its payload")
        for row, origin in zip(fields, payload["row_origins"]["field_rows"]):
            matches = [entry for entry in scoped
                       if entry["table"] == row.get("table")
                       and _equal(entry["row_key"], row.get("row_key"))
                       and entry["field"] == row.get("field")
                       and entry["origin"]["path"] == origin["path"]
                       and entry["origin"]["sha256"] == origin["sha256"]
                       and entry["origin"]["line_1_based"] == origin["line_1_based"]]
            if len(matches) != 1 or row.get("item_id", matches[0]["item_id"]) != matches[0]["item_id"]:
                raise EditorialDeltaError("field payload has no unique exact adjudicated owner")
            row["item_id"] = matches[0]["item_id"]
            # Narrative basis stays in the complete original payload, not in
            # the narrow operation shape passed to deterministic preparation.
            row.pop("basis", None)
    supplemental = read_reviewed_supplemental_payload(chain)
    if (({row.get("item_id") for row in fields} | {row.get("item_id") for row in payload["naming_rows"]}) != set(chain["scope"])
            or not {row["item_id"] for row in carriers if "item_id" in row} <= set(chain["scope"])):
        raise EditorialDeltaError("legacy change payload does not cover the exact adjudicated scope")
    input_hashes = {row["path"]: row["sha256"] for row in chain["producer_input_files"]}
    for row in fields:
        if row.pop("before_absent", False):
            if row.get("before") is not None:
                raise EditorialDeltaError("legacy absent field conflicts with before value")
            row.update(before=None, before_is_absent=True)
        if "document" in row and "document_sha256" not in row:
            if row["document"] not in input_hashes:
                raise EditorialDeltaError("legacy document target has no reviewed input lock")
            row["document_sha256"] = input_hashes[row["document"]]
        if ("document" in row and row.get("before") is None and "op" not in row
                and "before_is_absent" not in row):
            # Some locked older Ps used null for an absent object member.
            # Its exact input proves absence; no rewriting/re-signing is needed.
            name = row["document"]
            raw = baseline["evidence_view"].read_bytes(name)
            if _sha(raw) != row["document_sha256"] or input_hashes.get(name) != _sha(raw):
                raise EditorialDeltaError("legacy null/absent field lacks its exact reviewed predecessor")
            tokens = _tokens(row["pointer"])
            container = _parent(_json(raw), tokens)
            if isinstance(container, dict) and tokens[-1] not in container:
                row["before_is_absent"] = True
    naming_projection = None
    if payload["naming_rows"]:
        if fields or carriers or payload["rendering_rows"] or payload["precedent_rows"]:
            raise EditorialDeltaError("overlapping naming and flat successor shapes need an explicit disposition")
        naming_projection = project_reviewed_naming_rows(baseline, payload, chain)
        adapted = {"item_bindings": naming_projection["item_bindings"],
                   "item_changes": naming_projection["item_changes"], "remaining_field_rows": [],
                   "package_responsibilities": baseline["package_responsibilities"]}
    else:
        adapted = adapt_legacy_item_field_changes(baseline, fields)
    table_projection = None
    if chain.get("field_scope"):
        table_projection = project_reviewed_table_fields(baseline, fields, chain)
        adapted["item_bindings"] = table_projection["item_bindings"]
        adapted["item_changes"].extend(table_projection["item_changes"])
    # Some old TSV deltas put their whole-file lock in P's input manifest,
    # rather than repeating it in each row. Reuse that exact reviewed lock.
    # Do not manufacture a new lock from whatever happens to be on disk now.
    target_hashes = {}
    for row in adapted["remaining_field_rows"]:
        target = row.get("table") or row.get("document")
        if not target or target not in input_hashes:
            raise EditorialDeltaError("legacy successor target has no reviewed input lock")
        target_hashes[target] = input_hashes[target]
    current_items_path = "data/editorial/effective-items.json"
    current_items = copy.deepcopy(previous_items) if previous_items is not None else {
        "schema": "editorial-effective-items-v1",
        "inherited_package_responsibilities": adapted["package_responsibilities"],
        "local_successors": [],
    }
    current_items["items"] = adapted["item_bindings"]
    current_items["local_successors"].append({
            "scope": chain["scope"], "recorded_task_ids": chain["recorded_task_ids"],
            "reports": chain["reports"], "item_changes": adapted["item_changes"],
            "producer_reports": chain.get("producer_reports", [chain["reports"][0]]),
            # Whole judgment, not an extracted summary: C-BN-01 and all general
            # inheritance limits remain available with the affected objects.
            "adjudication_text": chain["evidence_view"].read_text(chain["reports"][2]["path"]),
        })
    if chain.get("field_scope"):
        current_items["local_successors"][-1]["field_scope"] = copy.deepcopy(chain["field_scope"])
    rebased = rebase_legacy_current_rows(
        baseline["evidence_view"], baseline["current_view"],
        adapted["remaining_field_rows"], [], chain["producer_input_files"],
    )
    remaining_fields = rebased["field_rows"]
    target_hashes = rebased["current_hashes"]
    normalized = normalize_reviewed_use_rows(chain, baseline, [
        row for row in payload["current_use_rows"] if "local_use_key" not in row])
    if payload["routing_rows"]:
        if not naming_projection:
            raise EditorialDeltaError("legacy routing requires its exact reviewed naming selection")
        routed = normalize_reviewed_astral_use_rows(
            chain, baseline, payload["routing_rows"], naming_projection["rendering_keys"],
            naming_rows=payload["naming_rows"])
        normalized["rows"].extend(routed["rows"])
        item_map = {item["item_id"]: item for item in current_items["items"]}
        for notice in routed["item_use_bindings"]:
            item = item_map[notice["item_id"]]
            uses = item["item_record"].setdefault("actual_uses", {})
            if not _equal(uses, notice["original_actual_uses"]) or "current_reviewed_use_assets" in uses:
                raise EditorialDeltaError("routed use selection conflicts with another current successor")
            # An explicit cross-asset overlay, never keys silently appended to
            # an unrelated PERSONS/PLACES asset. The old declaration remains
            # original evidence; the consumer applies the reviewed key domain.
            uses["current_reviewed_use_assets"] = copy.deepcopy(notice["current_reviewed_use_assets"])
            for ref in notice["current_reviewed_use_assets"]:
                name = ref["current_asset"]
                if not any(binding["path"] == name for binding in item["bindings"]):
                    raw = baseline["current_view"].read_bytes(name)
                    item["bindings"].append({"field": "current_reviewed_use_assets", "path": name,
                                             "sha256": _sha(raw), "bytes": len(raw)})
    carrier_changes = normalize_reviewed_carrier_rows(chain, baseline, carriers)
    if table_projection:
        # Mirror copies are mechanical propagation of the exact table fields,
        # not additional original literary decisions or new source occurrences.
        mirrors = normalize_reviewed_carrier_rows(chain, baseline, table_projection["carrier_rows"])
        carrier_changes["field_rows"].extend(mirrors["field_rows"])
        carrier_changes["use_rows"].extend(mirrors["use_rows"])
        carrier_changes["current_hashes"].update(mirrors["current_hashes"])
    use_changes = rebase_legacy_current_use_rows(
        baseline["evidence_view"], baseline["current_view"],
        [*normalized["rows"], *carrier_changes["use_rows"]], chain["producer_input_files"])
    uses = [row for row in use_changes["rows"] if row["operations"]]
    remaining_fields.extend(carrier_changes["field_rows"])
    target_hashes.update(carrier_changes["current_hashes"])
    target_hashes.update(use_changes["current_hashes"])
    for row, origin in zip(payload["pilot_field_deltas"], payload["row_origins"]["pilot_field_deltas"]):
        proposal = payload["documents"][origin["path"]]
        name = proposal["document"]
        old = baseline["evidence_view"].read_bytes(name)
        current = baseline["current_view"].read_bytes(name)
        if _sha(old) != proposal["before_raw_sha256"] or old != current:
            raise EditorialDeltaError("reviewed pilot target differs from its exact predecessor")
        _check_operation(_json(current), _operation(row))
        remaining_fields.append({"document": name, "document_sha256": _sha(current), **row})
        target_hashes[name] = _sha(current)
    operation_count = (len(fields) + len(payload["naming_rows"]) + len(payload["pilot_field_deltas"])
                       + carrier_changes["original_operations"]
                       + sum(len(row["operations"]) for row in normalized["rows"]))
    files = {}
    store.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".editorial-assembly-", dir=store.parent) as temporary:
        scratch = Path(temporary)
        packet = scratch / "remaining-fields.json"
        packet.write_bytes(_encoded({"field_changes": remaining_fields}))
        use_packet = scratch / "current-use-deltas.jsonl"
        use_packet.write_bytes(b"".join(_encoded(row) + b"\n" for row in uses))
        prepared = (prepare_editorial_delta(
            root, [packet] if remaining_fields else [], [use_packet] if uses else [], scratch / "prepared",
            current_view=baseline["current_view"],
            baseline_hashes=target_hashes,
        ) if remaining_fields or uses else {"targets": [], "unique_operations": 0, "operation_requests": 0})
        for target in prepared["targets"]:
            candidate = scratch / "prepared" / target["candidate"]
            raw = candidate.read_bytes()
            if _sha(raw) != target["after_sha256"]:
                raise EditorialDeltaError("prepared successor bytes changed")
            files[target["path"]] = raw
        if naming_projection:
            if set(files) & set(naming_projection["files"]):
                raise EditorialDeltaError("naming and use preparation overlap without a precise merge")
            files.update(naming_projection["files"])
            source_projection = project_reviewed_source_proposals(
                baseline["current_view"], payload, chain, current_files=files)
            files = source_projection["files"]
            current_items["local_successors"][-1]["source_allocations"] = source_projection["allocations"]
            for item in current_items["items"]:
                successor = item["item_record"].get("current_reviewed_naming")
                if item["item_id"] not in chain["scope"]:
                    continue
                if not isinstance(successor, dict):
                    raise EditorialDeltaError("naming projection lost its complete current source context")
                local_source = successor["reviewed_delta"]["n2"]["source_reference"]
                if local_source not in source_projection["allocations"]:
                    raise EditorialDeltaError("reviewed naming has an unresolved source-local identity")
                successor["source_bindings"] = {local_source: copy.deepcopy(source_projection["allocations"][local_source])}
        rendering_rows = naming_projection["rendering_rows"] if naming_projection else payload["rendering_rows"]
        if rendering_rows or payload["precedent_rows"]:
            projection = project_reviewed_rendering_candidates(
                baseline["current_view"], current_items["items"], rendering_rows, chain,
                current_files=files, precedent_rows=payload["precedent_rows"],
            )
            current_items["items"] = projection["item_bindings"]
            current_items["local_successors"][-1]["rendering_allocations"] = projection["allocations"]
            current_items["local_successors"][-1]["precedent_allocations"] = projection["precedent_allocations"]
            files = projection["files"]
        supplemental_binding = bind_reviewed_supplemental_payload(baseline, chain, current_items, supplemental)
        if supplemental_binding:
            current_items["local_successors"][-1]["supplemental"] = supplemental_binding
            files.update(supplemental["files"])
        # Keep complete proposals, constructions and source evidence readable
        # in this version, not merely buried in a producer's old directory.
        payload_kinds = {}
        for category in ("source_payloads", "proposal_payloads", "support_payloads"):
            for record in payload[category]:
                payload_kinds.setdefault(record["origin"]["path"], category)
        for category in ("current_use_rows", "carrier_rows", "pilot_field_deltas", "naming_rows", "routing_rows"):
            for origin in payload["row_origins"][category]:
                payload_kinds.setdefault(origin["path"], category)
        if naming_projection:
            # Narrative conditions in these older Ps are authoritative input,
            # not an invitation to reconstruct them from the new short name.
            for ref in chain.get("producer_reports", []):
                payload_kinds.setdefault(ref["path"], "producer_report")
        current_payloads = []
        for name, kind in payload_kinds.items():
            raw = chain["evidence_view"].read_bytes(name)
            if name in files and files[name] != raw:
                raise EditorialDeltaError("original proposal cannot overwrite a changed current asset")
            files[name] = raw
            current_payloads.append({"path": name, "sha256": _sha(raw), "bytes": len(raw), "kind": kind})
        if current_payloads:
            current_items["local_successors"][-1]["current_payloads"] = current_payloads
        # A shared carrier's file identity changes for every referencing item,
        # not just the items with new literary judgments. Original evidence
        # remains locked through inherited_package_responsibilities.
        changed_locks = {name: {"sha256": _sha(raw), "bytes": len(raw)}
                         for name, raw in files.items()}
        for item in current_items["items"]:
            for binding in item["bindings"]:
                if binding["path"] in changed_locks:
                    binding.update(changed_locks[binding["path"]])
        files[current_items_path] = _encoded(current_items)
        if prepared["operation_requests"] != len(remaining_fields) + sum(len(row["operations"]) for row in uses):
            raise EditorialDeltaError("not all locked successor operations were transported")
        manifest = {
            "schema": "editorial-effective-version-v1", "scope": "isolated-migration",
            "parent_manifest_sha256": (parent["publication"]["manifest_ref"]["manifest_sha256"]
                                       if parent else None),
            "baseline_version_id": previous_manifest.get("baseline_version_id", baseline["version_id"]),
            "inherited_bindings": baseline["bindings"],
            "baseline_evidence": baseline["evidence_bindings"],
            "legacy_review_locks": [producer_lock, review_lock, adjudication_lock],
            "legacy_review_chains": [*previous_chains, locks],
            "review_evidence": _merge_exact_bindings(previous_manifest.get("review_evidence", []), chain["bindings"]),
            "scope_item_ids": sorted(set(previous_manifest.get("scope_item_ids", [])) | set(chain["scope"])),
            "current_items_path": current_items_path,
            "translation_boundary": baseline["translation_boundary"],
            "transported_operations": previous_manifest.get("transported_operations", 0) + operation_count,
            "default_consumers_switched": False,
        }
        if "document_principles" in previous_manifest:
            manifest["document_principles"] = copy.deepcopy(previous_manifest["document_principles"])
        if "revision_chains" in previous_manifest:
            manifest["revision_chains"] = copy.deepcopy(previous_manifest["revision_chains"])
        staged = stage_editorial_version(root, store, manifest, files)
    staged_version = _read_editorial_version(root, store, staged)
    bindings = {row["path"]: row for row in baseline["bindings"]}
    for binding in staged_version["logical_bindings"]:
        bindings[binding["path"]] = binding
    current_view = PinnedEditorialView(root, list(bindings.values()))
    consumed = load_editorial_current_inputs(current_view, translation_members=[], metadata_present=False)
    if consumed["errors"]:
        raise EditorialDeltaError("effective successor inputs: " + "; ".join(consumed["errors"]))
    current_view.read_json(current_items_path)
    # One last exact check, after assembly and before the unique pointer switch.
    baseline["evidence_view"].verify()
    if parent:
        for frozen in parent.get("revision_evidence_views", []):
            frozen.verify()
    chain["evidence_view"].verify()
    current_view.verify()
    published = commit_editorial_pointer(root, store, staged, expected_pointer_sha256=expected_pointer_sha256)
    return {"kind": "isolated-reviewed-editorial-version", "pointer": published,
            "current_view": current_view, "version_id": current_view.version_id,
            "scope_item_ids": manifest["scope_item_ids"], "transported_operations": operation_count,
            "formal_installation": False, "default_consumers_switched": False,
            "new_literary_adjudication": False}


def _revision_responsibility_context(root: Path, publication: dict, item_ids: set, documents: set) -> tuple[dict, list]:
    """Exact applicable judgment identity, independent of physical storage.

    Conditions can change without changing an item or sentence. Read the real
    frozen chain to determine scope, including zero-net-text operations; a
    content hash or a caller's applicability assertion is not sufficient.
    """
    result, views = [], []
    for entry in publication["manifest"].get("revision_chains", []):
        _revision_entry_uses_payload(entry)
        frozen = PinnedEditorialView(root, entry["bindings"])
        chain = read_revision_chain(root, entry["revision"]["path"], evidence_view=frozen)
        views.append(chain["evidence_view"])
        if chain["revision_ref"] != entry["revision"]:
            raise EditorialDeltaError("revision context differs from its frozen responsibility")
        application = validate_revision_application_shape(chain["document"])
        baseline = chain["document"]["payload"]["baseline"]
        if item_ids.intersection(baseline["items"]) or documents.intersection(application["document_changes"]):
            result.append({"revision": chain["revision_ref"], "bindings": sorted(
                ({"path": row["path"], "sha256": row["sha256"]} for row in chain["bindings"]),
                key=lambda row: row["path"])})
    legacy_result = []
    manifest = publication["manifest"]
    legacy = manifest.get("legacy_review_chains", [manifest["legacy_review_locks"]]
                          if "legacy_review_locks" in manifest else [])
    if not isinstance(legacy, list) or len({_encoded(locks) for locks in legacy}) != len(legacy):
        raise EditorialDeltaError("revision context has malformed/duplicate legacy chains")
    if legacy:
        evidence = PinnedEditorialView(root, _merge_exact_bindings(
            manifest["baseline_evidence"], manifest["review_evidence"]))
        for locks in legacy:
            if not isinstance(locks, list) or len(locks) != 3:
                raise EditorialDeltaError("revision context requires three original legacy locks")
            chain = read_legacy_locked_review_chain(root, *locks, evidence_view=evidence)
            views.append(chain["evidence_view"])
            if item_ids.intersection(chain["scope"]):
                legacy_result.append({"scope": chain["scope"], "locks": copy.deepcopy(locks),
                    "recorded_task_ids": chain["recorded_task_ids"], "reports": chain["reports"],
                    "bindings": sorted(({"path": row["path"], "sha256": row["sha256"]}
                                        for row in chain["bindings"]), key=lambda row: row["path"])})
    return ({"revisions": result, "legacy": legacy_result,
             "document_principles": publication["manifest"].get("document_principles")}, views)


def _revision_input_item_locks(document: dict, input_manifest: dict) -> dict | None:
    """Opt in to complete object locks; explicit file locks remain mandatory."""
    if (not isinstance(input_manifest, dict)
            or set(input_manifest) not in ({"version_id", "files"}, {"version_id", "files", "items"})
            or input_manifest["version_id"] != document["payload"]["baseline"]["version_id"]
            or not isinstance(input_manifest["files"], list)):
        raise EditorialDeltaError("revision input manifest must bind the exact reviewed version/files")
    if "items" not in input_manifest:
        return None
    items = input_manifest["items"]
    scope = set(document["payload"]["baseline"]["items"])
    if (document["stage"] not in {"M2", "M3"} or not scope
            or not isinstance(items, dict) or not items
            or any(not isinstance(key, str) or not re.fullmatch(r"NOM-\d{6}", key)
                   or not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value)
                   for key, value in items.items())
            or not scope <= items.keys()):
        raise EditorialDeltaError("revision item locks need nonempty exact M2/M3 identities/hashes covering the write scope")
    return items


def _revision_reviewed_state(loaded: dict, store: Path, document: dict) -> dict:
    """Resolve original content AND responsibility, without re-signing either.

    New inputs may lock the exact publication through existing evidence_files.
    An older content-only identity is usable only if every matching ancestor
    has the same applicable responsibility context. Missing ancestry is not
    permission to guess, nor is matching current text evidence of no new limit.
    """
    baseline = document["payload"]["baseline"]
    version_id = baseline["version_id"]
    current, publication = loaded["current_view"], loaded["publication"]
    root = current._root
    current_reference = publication["manifest_ref"]
    manifest_raw = _inside(root, current_reference["manifest_path"]).read_bytes()
    if (_sha(manifest_raw) != current_reference["manifest_sha256"]
            or not _equal(_json(manifest_raw), publication["manifest"])):
        raise EditorialDeltaError("loaded revision publication differs from its exact manifest")
    manifest_pattern = re.escape(store.relative_to(root).as_posix()) + r"/versions/([A-F0-9]{64})/manifest\.json"
    references = []
    for ref in document["evidence_files"]:
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"} or not isinstance(ref["path"], str):
            raise EditorialDeltaError("revision evidence needs an exact path/hash reference")
        match = re.fullmatch(manifest_pattern, ref["path"])
        if not match and re.fullmatch(r".+/versions/[A-F0-9]{64}/manifest\.json", ref["path"], flags=re.IGNORECASE):
            raise EditorialDeltaError("reviewed publication is outside the current store ancestry or has noncanonical spelling")
        if match:
            if ref["sha256"] != match[1]:
                raise EditorialDeltaError("reviewed publication hash differs from its exact location")
            references.append({"manifest_path": ref["path"], "manifest_sha256": ref["sha256"]})
    if len(references) > 1:
        raise EditorialDeltaError("revision needs one unambiguous reviewed publication")
    requested = references[0] if references else None
    if requested is None and publication["manifest"].get("document_principles") is not None:
        # Early principle-binding publications did not retain their immediate
        # parent. Reaching the end of that old path cannot prove that no prior
        # same-content/different-guidance publication existed. Do not invent it.
        raise EditorialDeltaError("inherited document principles require the exact reviewed publication evidence")
    input_ref = document["input_manifest"]
    input_raw = _inside(root, input_ref["path"]).read_bytes()
    if _sha(input_raw) != input_ref["sha256"]:
        raise EditorialDeltaError("revision input manifest changed before context selection")
    input_document = _json(input_raw)
    item_locks = _revision_input_item_locks(document, input_document)
    if item_locks is not None and requested is None:
        raise EditorialDeltaError("revision item locks require the exact reviewed publication evidence")
    files = input_document.get("files") if isinstance(input_document, dict) else None
    if not isinstance(files, list) or any(not isinstance(row, dict) or not isinstance(row.get("path"), str) for row in files):
        raise EditorialDeltaError("revision input manifest requires explicit current files")
    paths = {row["path"] for row in files}
    item_ids = set(baseline["items"])
    if item_locks is not None:
        item_ids.update(item_locks)
    if "data/editorial/effective-items.json" in paths:
        item_ids.update(row["item_id"] for row in current.read_json("data/editorial/effective-items.json")["items"])
    # All actual literary reading packets include effective style guidance.
    # Its native successors are as relevant as legacy document_principles,
    # even when a proposal's physical file list forgot those two documents.
    documents = set(baseline.get("documents", {})) | paths | {
        "docs/editorial/translation-style-guide.md", "docs/editorial/taste-profile.md"}
    expected_context, current_context_views = _revision_responsibility_context(root, publication, item_ids, documents)
    current_manifest = publication["manifest_ref"]
    matches, visited, view = [], set(), current
    while True:
        identity = publication["manifest_ref"]["manifest_sha256"]
        if identity in visited:
            raise EditorialDeltaError("revision publication ancestry contains a cycle")
        visited.add(identity)
        selected = publication["manifest_ref"] == requested if requested else view.version_id == version_id
        if selected:
            if view.version_id != version_id:
                raise EditorialDeltaError("reviewed publication differs from the signed content version")
            context, context_views = ((expected_context, current_context_views)
                                      if publication["manifest_ref"] == current_manifest else
                                      _revision_responsibility_context(root, publication, item_ids, documents))
            if not requested and matches and not _equal(context, matches[0]["reviewed_context"]):
                raise EditorialDeltaError("revision content version has ambiguous literary responsibility; lock the reviewed publication")
            matches.append({"current_view": view, "publication": publication,
                            "reviewed_context": context, "current_context": expected_context,
                            "responsibility_views": [*current_context_views, *context_views]})
            if requested:
                view.verify()
                return matches[-1]
        parent = publication["manifest"].get("parent_manifest_sha256")
        if parent is None:
            break
        if not isinstance(parent, str) or not re.fullmatch(r"[A-F0-9]{64}", parent):
            raise EditorialDeltaError("revision baseline has no verifiable ancestor in the current store")
        reference = {"manifest_path": (store.relative_to(root) / "versions" / parent / "manifest.json").as_posix(),
                     "manifest_sha256": parent}
        publication = _read_editorial_version(root, store, reference)
        manifest = publication["manifest"]
        if (manifest.get("schema") != "editorial-effective-version-v1"
                or manifest.get("scope") != "isolated-migration"
                or manifest.get("default_consumers_switched") is not False
                or manifest.get("current_items_path") != "data/editorial/effective-items.json"
                or not isinstance(manifest.get("inherited_bindings"), list)):
            raise EditorialDeltaError("revision ancestor is not an effective editorial version")
        inherited = manifest["inherited_bindings"]
        PinnedEditorialView(root, inherited)
        bindings = {row["path"]: row for row in inherited}
        bindings.update({row["path"]: row for row in publication["logical_bindings"]})
        view = PinnedEditorialView(root, list(bindings.values()))
    if requested or not matches:
        raise EditorialDeltaError("reviewed publication is not a verifiable current ancestor")
    matches[0]["current_view"].verify()
    return matches[0]


def _read_revision_against_current(loaded: dict, revision_path: Path) -> dict:
    """Resolve declared current inputs from their pinned version, not old files.

    A receipt registry is a new snapshot for each revision. It must not replace
    any previous chain's frozen registry or share its single-path evidence map.
    This only constructs byte bindings; read_revision_chain establishes the
    actual responsibility, hashes, subject and distinct identities.
    """
    view = loaded["current_view"]
    root = view._root
    path = _inside(root, revision_path)
    name = path.relative_to(root).as_posix()
    raw = path.read_bytes()
    document = _json(raw)
    revision_subject_sha256(document)
    bindings = {name: {"path": name, "storage_path": name, "sha256": _sha(raw)}}
    for ref in [document["input_manifest"], *document["evidence_files"]]:
        if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
            raise EditorialDeltaError("revision evidence needs an exact path/hash reference")
        target = _relative(ref["path"]).as_posix()
        if target in view.paths and view._entries[target][1] == ref["sha256"]:
            storage = view._entries[target][0]
        else:
            storage = target
        row = {"path": target, "storage_path": storage, "sha256": ref["sha256"]}
        if target in bindings and bindings[target] != row:
            raise EditorialDeltaError("conflicting revision input binding")
        bindings[target] = row
    registry = "data/governance/task-receipts.tsv"
    registry_raw = _inside(root, registry).read_bytes()
    bindings[registry] = {"path": registry, "storage_path": registry, "sha256": _sha(registry_raw)}
    selected_ids = {document[key] for key in _REVISION_CHAIN_FIELDS if key != "dossier_path"}
    rows = csv.DictReader(io.StringIO(registry_raw.decode("utf-8-sig")), delimiter="\t")
    for row in rows:
        if row.get("receipt_id") not in selected_ids:
            continue
        target = _relative(row["output_path"]).as_posix()
        binding = {"path": target, "storage_path": target, "sha256": row["output_sha256"]}
        if target in bindings and bindings[target] != binding:
            raise EditorialDeltaError("revision output collides with an input binding")
        bindings[target] = binding
    return read_revision_chain(root, path, evidence_view=PinnedEditorialView(root, list(bindings.values())))


def normalize_revision_use_consumer(consumer: dict) -> dict:
    """Normalize existing exact use-domain declarations, without inferring relations.

    Older primary-domain revisions keep their signed spelling. Other current
    record families use their existing asset-scoped keys, not invented IDs.
    This is transport validation, not a literary applicability judgment.
    """
    common = {"item_id", "current_asset", "current_asset_sha256", "operations"}
    if not isinstance(consumer, dict):
        raise EditorialDeltaError("unsupported revision actual-use consumer")
    if set(consumer) == common | {"source_key_sha256s"}:
        kind, keys, selector = "primary", consumer["source_key_sha256s"], "source_key_sha256"
    elif set(consumer) == common | {"use_domain", "use_keys"}:
        kind, keys, selector = consumer["use_domain"], consumer["use_keys"], "use_key"
    else:
        raise EditorialDeltaError("unsupported revision actual-use consumer shape")
    if (not isinstance(kind, str) or kind not in {"primary", "additional", "shared-root", "local", "dependency"}
            or not isinstance(consumer["item_id"], str) or not consumer["item_id"]
            or not isinstance(consumer["current_asset"], str)
            or not consumer["current_asset"].endswith(".jsonl")
            or _relative(consumer["current_asset"]).as_posix() != consumer["current_asset"]
            or not isinstance(consumer["current_asset_sha256"], str)
            or not re.fullmatch(r"[A-F0-9]{64}", consumer["current_asset_sha256"])
            or not isinstance(keys, list) or any(not isinstance(key, str) or not key for key in keys)
            or len(set(keys)) != len(keys)
            or (kind != "local" and any(not re.fullmatch(r"[A-F0-9]{64}", key) for key in keys))
            or not isinstance(consumer["operations"], list)):
        raise EditorialDeltaError("unsupported revision actual-use domain/key/lock")
    rows = []
    for row in consumer["operations"]:
        if (not isinstance(row, dict) or not {selector, "pointer", "before", "after"} <= row.keys()
                or row.keys() - {selector, "pointer", "before", "after", "op", "before_is_absent"}
                or row[selector] not in keys):
            raise EditorialDeltaError("revision use change is outside its exact consumer domain")
        _operation(row)
        rows.append({"use_key": row[selector], **{key: value for key, value in row.items() if key != selector}})
    return {"kind": kind, "current_asset": consumer["current_asset"], "keys": keys, "operations": rows}


def _check_revision_use_identity(kind: str, before: dict, after: dict) -> None:
    """Keep existing identity/provenance while allowing reviewed literary changes.

    Parent replacements receive the same check as narrow pointers. Original
    sources and responsibility are inherited, never relabelled by transport.
    """
    mutable = ({"after_english", "voice_and_conditions"} if kind == "local" else
               {"after_effective_record"} if kind == "shared-root" else {"current_projection"})
    if (not isinstance(after, dict)
            or not _equal({k: v for k, v in before.items() if k not in mutable},
                          {k: v for k, v in after.items() if k not in mutable})):
        raise EditorialDeltaError("revision cannot rewrite use provenance or identity")
    if kind == "local":
        if any(not isinstance(after.get(key), str) or not after[key] for key in mutable):
            raise EditorialDeltaError("revision local use lost its English or complete voice/conditions")
        return
    if kind == "shared-root":
        old, new = before.get("after_effective_record"), after.get("after_effective_record")
        if (not isinstance(old, dict) or not isinstance(new, dict)
                or any((key in old) != (key in new) or not _equal(old.get(key), new.get(key))
                       for key in ("anchor", "issue"))):
            raise EditorialDeltaError("revision cannot change shared-root source identity")
        return
    old, new = before.get("current_projection"), after.get("current_projection")
    if not isinstance(old, dict) or not isinstance(new, dict):
        raise EditorialDeltaError("revision requires the complete current use projection")
    protected = {"item_id", "associated_item_ids", "source_path", "source_sha256", "record_number",
                 "current_original_P_authority", "current_literary_producer_task_id", "original_P_path",
                 "original_P_sha256", "inherited_record_identity_not_current_signature", "historical_N_source",
                 "source_kind", "source_use_id", "paragraph_id", "source_paragraph_id", "source_span",
                 "source_span_zero_based_half_open", "span_zero_based_half_open", "full_zh_critical",
                 "critical_text_sha256", "consumed_zh", "cross_package_dependencies", "canonical_owner_id",
                 "source_tuple", "raw_source", "original_source", "raw_record_sha256", "source_key_sha256",
                 "source_critical_sha256", "critical_sha256", "zh_critical", "source_zh",
                 "producer_task_id", "counter_reviewer_task_id", "adjudicator_task_id",
                 "origin", "use_review_origin", "adjudication_origin", "reviewed_delta", "reviewed_naming"}

    def protected_values(value, prefix=()):
        result = {}
        if isinstance(value, dict):
            for name, child in value.items():
                path = (*prefix, name)
                if name in protected:
                    result["/" + "/".join(part.replace("~", "~0").replace("/", "~1") for part in path)] = child
                else:
                    result.update(protected_values(child, path))
        elif isinstance(value, list):
            for index, child in enumerate(value):
                result.update(protected_values(child, (*prefix, str(index))))
        return result

    if not _equal(protected_values(old), protected_values(new)):
        raise EditorialDeltaError("revision cannot change current use ownership relations or source identity")


def _declared_revision_use_locations(record: dict) -> set[tuple[str, str]]:
    """Read existing explicit relations for propagation, not spelling matches."""
    uses = record.get("actual_uses", {})
    if not isinstance(uses, dict):
        return set()
    domains = {}
    for asset_field, key_field in (("current_use_asset", "source_key_sha256s"),
                                  ("additional_current_source_asset", "additional_source_key_sha256s"),
                                  ("shared_root_component_asset", "shared_root_interface_source_keys")):
        asset, keys = uses.get(asset_field), uses.get(key_field, [])
        if isinstance(asset, str) and isinstance(keys, list):
            domains.setdefault(asset, set()).update(key.upper() for key in keys if isinstance(key, str))
    for overlay in uses.get("current_reviewed_use_assets", []):
        if isinstance(overlay, dict) and isinstance(overlay.get("current_asset"), str):
            values = domains.setdefault(overlay["current_asset"], set())
            values.difference_update(key.upper() for key in overlay.get("reviewed_source_key_sha256s", []))
            values.update(key.upper() for key in overlay.get("source_key_sha256s", []))
    for edge in uses.get("explicit_dependency_edges", []):
        if isinstance(edge, dict) and isinstance(edge.get("source_key_sha256"), str):
            domains.setdefault(uses.get("current_use_asset"), set()).add(edge["source_key_sha256"].upper())
    local = uses.get("current_cultural_transfer_successor", {})
    if isinstance(local, dict) and isinstance(local.get("current_asset_local_path"), str):
        domains.setdefault(local["current_asset_local_path"], set()).update(local.get("local_use_keys", []))
    return {(asset, key) for asset, keys in domains.items() if isinstance(asset, str) for key in keys}


def _check_revision_rendering_use(before: dict, after: dict, replacements: dict) -> None:
    """Check explicit current rendering references, not words or frozen history.

    The caller supplies a current projection (not a whole historical use
    envelope). This detects omitted ID/English propagation without inferring
    that an arbitrary equal string means the same literary object.
    """
    historical = {"origin", "use_review_origin", "adjudication_origin", "reviewed_delta", "reviewed_naming",
                  "frozen_P_payloads", "full_locked_handoff_record", "effective_sources",
                  "effective_inherited_literary_chain", "historical_N_source", "raw_source", "original_source",
                  "rendering_candidates", "candidate_ids"}

    def visit(old, new):
        if isinstance(old, dict):
            if not isinstance(new, dict):
                new = {}
            for name in ("rendering_id", "selected_rendering_id", "standard_rendering_id"):
                previous = old.get(name)
                if isinstance(previous, str) and previous in replacements:
                    replacement = replacements[previous]
                    if new.get(name) != replacement["rendering_id"]:
                        raise EditorialDeltaError("revision omits an explicit current rendering use")
                    for english in ("english_form", "english_main", "selected_english_main"):
                        if english in old and new.get(english) != replacement["english_form"]:
                            raise EditorialDeltaError("revision current rendering use English differs from its candidate")
            ids = old.get("associated_rendering_ids")
            if isinstance(ids, list) and any(isinstance(rid, str) and rid in replacements for rid in ids):
                expected = [replacements[rid]["rendering_id"] if isinstance(rid, str) and rid in replacements else rid
                            for rid in ids]
                if not _equal(new.get("associated_rendering_ids"), expected):
                    raise EditorialDeltaError("revision omits an associated current rendering use")
                if "associated_english_mains" in old:
                    mains = old["associated_english_mains"]
                    if not isinstance(mains, list) or len(mains) != len(ids):
                        raise EditorialDeltaError("current rendering use has inconsistent associated English")
                    expected = [replacements[rid]["english_form"] if isinstance(rid, str) and rid in replacements else value
                                for rid, value in zip(ids, mains)]
                    if not _equal(new.get("associated_english_mains"), expected):
                        raise EditorialDeltaError("revision associated current English differs from its candidate")
            for key, value in old.items():
                if key not in historical:
                    visit(value, new.get(key))
        elif isinstance(old, list):
            following = new if isinstance(new, list) else []
            for index, previous in enumerate(old):
                visit(previous, following[index] if index < len(following) else None)

    visit(before, after)


def _check_revision_item_relations(before: dict, after: dict) -> None:
    """A local content revision cannot silently change existing owner relations."""
    def relations(record):
        projection = record.get("exact_current_projection", {})
        if not isinstance(projection, dict):
            raise EditorialDeltaError("revision current item projection must remain an object")
        result = {}
        for label, holder, keys in (
            ("item", record, ("item_id",)),
            ("canonical", projection.get("item", {}), ("item_id", "canonical_owner_id")),
            ("selection", projection.get("selection", {}), ("item_id", "standard_owner_id")),
            ("system", record.get("n4_system_review", {}), ("canonical_owner_id",)),
            ("promotion", projection.get("promotion", {}), ("owner_id", "owner_table")),
        ):
            if not isinstance(holder, dict):
                raise EditorialDeltaError("revision current owner relations must remain explicit objects")
            result[label] = {key: holder[key] for key in keys if key in holder}
        promotion = projection.get("promotion", {})
        for name, keys in (
            ("owner_rows", ("entity_id", "term_id")),
            ("matching_alias_rows", ("alias_id", "entity_id", "relation_type", "zh_alias", "valid_from_unit", "valid_to_unit")),
        ):
            rows = promotion.get(name, [])
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                raise EditorialDeltaError("revision current owner/alias rows must remain explicit")
            # Physical row order is not a literary identity.
            result[name] = sorted(_encoded({key: row[key] for key in keys if key in row}).decode("utf-8") for row in rows)
        for name in ("entity_relation_rows", "matching_variant_rows"):
            rows = promotion.get(name, [])
            if not isinstance(rows, list):
                raise EditorialDeltaError("revision current relation rows must remain explicit")
            result[name] = sorted(_encoded(row).decode("utf-8") for row in rows)
        return result

    if not _equal(relations(before), relations(after)):
        raise EditorialDeltaError("revision cannot change existing item owner/alias relations")


def _revision_rendering_targets(current: PinnedEditorialView, items: dict, proposals: list) -> dict:
    """Bind the existing owner/alias slot, never choose one by English spelling."""
    if __package__:
        from .novel_pipeline import TERMBASE_TABLE_SCHEMAS
    else:
        from novel_pipeline import TERMBASE_TABLE_SCHEMAS
    targets, tables = {}, {}
    for proposal in proposals:
        item_id = proposal["item_id"]
        record = items[item_id]["item_record"]
        promotion = record.get("exact_current_projection", {}).get("promotion", {})
        if not isinstance(promotion, dict):
            raise EditorialDeltaError("new rendering lacks explicit current promotion relations")
        owner_table, owner_id = promotion.get("owner_table"), promotion.get("owner_id")
        if owner_table not in {"entities", "terms"} or not isinstance(owner_id, str) or not owner_id:
            raise EditorialDeltaError("new rendering lacks an explicit current owner/alias relation")
        target = proposal.get("target")
        if target is None:
            if promotion.get("matching_alias_rows"):
                raise EditorialDeltaError("new rendering with aliases needs its exact reviewed target slot")
            target = {"table": f"data/termbase/{owner_table}.tsv",
                      "row_key": {TERMBASE_TABLE_SCHEMAS[owner_table][0]: owner_id}, "field": "en_preferred"}
        if (not isinstance(target, dict) or set(target) != {"table", "row_key", "field"}
                or not isinstance(target["table"], str)):
            raise EditorialDeltaError("new rendering target requires an exact table, primary row key and English field")
        table = Path(target["table"]).stem
        if (table not in {owner_table, "aliases"} or (table == "aliases" and owner_table != "entities")
                or target["table"] != f"data/termbase/{table}.tsv"
                or target["field"] != ("en_alias" if table == "aliases" else "en_preferred")):
            raise EditorialDeltaError("new rendering target is outside its existing owner/alias relation")
        schema = TERMBASE_TABLE_SCHEMAS[table]
        key, primary = target["row_key"], schema[0]
        if not isinstance(key, dict) or set(key) != {primary} or not isinstance(key[primary], str):
            raise EditorialDeltaError("new rendering target needs one exact existing primary row key")
        mirror = "matching_alias_rows" if table == "aliases" else "owner_rows"
        rows = promotion.get(mirror)
        found = [row for row in rows if isinstance(row, dict) and row.get(primary) == key[primary]] if isinstance(rows, list) else []
        owner_key = TERMBASE_TABLE_SCHEMAS[owner_table][0]
        if (len(found) != 1 or found[0].get(owner_key) != owner_id
                or any(field not in found[0] for field in schema)
                or found[0][target["field"]] != record.get("exact_current_projection", {}).get("selection", {}).get("english_main")):
            raise EditorialDeltaError("new rendering target differs from its current selection or explicit relation")
        name = target["table"]
        if name not in tables:
            tables[name] = list(csv.DictReader(io.StringIO(current.read_text(name)), delimiter="\t"))
        actual = [row for row in tables[name] if row.get(primary) == key[primary]]
        if len(actual) != 1 or actual[0] != {field: found[0][field] for field in schema}:
            raise EditorialDeltaError("new rendering target table differs from its exact current projection")
        targets[item_id] = {**copy.deepcopy(target), "mirror": mirror}
    return targets


def advance_editorial_revision(
    root: Path, store_dir: Path, revision_path: Path, *, expected_pointer_sha256: str,
) -> dict:
    """Apply a real new revision to current objects through the existing outlet.

    This isolated route supports existing objects, explicit existing
    nomenclature rows/actual-use domains and current M4 pilot/style prose.
    No legacy P is edited or reconstructed.
    A domain with no operations inherits its complete current records in one
    declaration, not one new receipt per occurrence. New rendering IDs use
    the existing pure allocator over the exact reviewed current table; other
    new identities/relations cannot silently pass here. Document baselines
    bind effective prose; a derived style baseline is explicitly distinct from
    the physical historical input retained in its exact input manifest.
    Complete conditions and P/C/A remain in the independently frozen revision.
    Successful isolation is not formal installation or a default-route switch.
    """
    if __package__:
        from . import novel_pipeline as pipeline
    else:
        import novel_pipeline as pipeline
    root, store = _editorial_store(root, store_dir)
    if not store.is_relative_to(root / "build") or store == root / "build":
        raise EditorialDeltaError("revision publication is isolated below build")
    loaded = load_editorial_version_inputs(root, store)
    publication, current = loaded["publication"], loaded["current_view"]
    requested_path = _inside(root, revision_path)
    requested_ref = {"path": requested_path.relative_to(root).as_posix(), "sha256": _sha(requested_path.read_bytes())}
    if any(entry.get("revision") == requested_ref for entry in publication["manifest"].get("revision_chains", [])):
        matches = [entry for entry in read_current_successor_chains(loaded)
                   if entry["kind"] == "editorial-revision-v1" and entry["chain"]["revision_ref"] == requested_ref]
        if len(matches) != 1:
            raise EditorialDeltaError("applied revision has ambiguous current responsibility")
        return {"kind": "isolated-editorial-revision", "already_applied": True,
                "pointer": publication, "current_view": current, "version_id": current.version_id,
                "scope_item_ids": matches[0]["successor"]["scope"], "transported_operations": 0,
                "scope_documents": sorted(matches[0]["chain"]["document"]["payload"]["baseline"].get("documents", {})),
                "formal_installation": False, "default_consumers_switched": False, "new_literary_adjudication": False}
    if publication["pointer_sha256"] != expected_pointer_sha256:
        raise EditorialDeltaError("editorial pointer compare-and-swap conflict")
    # A different whole-project version is not itself a new literary fact.
    # Preserve the original signed baseline and exact evidence; never update
    # its subject or infer independence from non-overlapping write locations.
    requested_document = _json(requested_path.read_bytes())
    validate_revision_application_shape(requested_document)
    reviewed_state = _revision_reviewed_state(loaded, store, requested_document)
    reviewed = reviewed_state["current_view"]
    chain = _read_revision_against_current({"current_view": reviewed}, revision_path)
    if chain["revision_ref"] != requested_ref:
        raise EditorialDeltaError("requested revision changed before application")
    document, payload = chain["document"], chain["document"]["payload"]
    shaped = validate_revision_application_shape(document)
    baseline = payload["baseline"]
    if baseline["version_id"] != reviewed.version_id:
        raise EditorialDeltaError("revision baseline must bind its exact reviewed version")
    input_manifest = _json(chain["input_manifest"])
    item_locks = _revision_input_item_locks(document, input_manifest)
    input_hashes = {}
    for ref in input_manifest["files"]:
        if (not isinstance(ref, dict) or set(ref) != {"path", "sha256"}
                or ref["path"] in input_hashes):
            raise EditorialDeltaError("duplicate or malformed revision current input")
        name = _relative(ref["path"]).as_posix()
        if (name != ref["path"] or _sha(current.read_bytes(name)) != ref["sha256"]
                or chain["evidence_view"].read_bytes(name) != current.read_bytes(name)):
            raise EditorialDeltaError("revision current input differs from its actual reviewed bytes")
        input_hashes[name] = ref["sha256"]
    if not _equal(reviewed_state["reviewed_context"], reviewed_state["current_context"]):
        raise EditorialDeltaError("revision applicable literary responsibility changed since review")
    items_path = "data/editorial/effective-items.json"
    effective = current.read_json(items_path)
    by_id = {item["item_id"]: item for item in effective["items"]}
    scope = set(baseline["items"])
    if not scope <= by_id.keys():
        raise EditorialDeltaError("revision cannot allocate new object identities")
    needed_inputs = {items_path} if item_locks is None else set()
    if item_locks is not None:
        reviewed_items = reviewed.read_json(items_path)["items"]
        reviewed_by_id = {item["item_id"]: item for item in reviewed_items}
        if (len(reviewed_by_id) != len(reviewed_items)
                or not item_locks.keys() <= reviewed_by_id.keys() or not item_locks.keys() <= by_id.keys()):
            raise EditorialDeltaError("revision item lock refers to an unknown/ambiguous reviewed or current item")
        for item_id, digest in item_locks.items():
            if (_sha(_encoded(reviewed_by_id[item_id])) != digest
                    or _sha(_encoded(by_id[item_id])) != digest):
                raise EditorialDeltaError("revision complete item binding differs from its reviewed/current lock")
            # Read-only object dependencies retain their entire attachment
            # boundary too; they need no invented write/consumer operations.
            needed_inputs.update(ref["path"] for ref in by_id[item_id]["bindings"])
    rendering_path = "data/nomenclature/rendering-candidates.tsv"
    rendering_plan, rendering_replacements, rendering_targets = None, {}, {}
    if shaped.get("rendering_proposals"):
        needed_inputs.add(rendering_path)
        rendering_targets = _revision_rendering_targets(current, by_id, payload["renderings"])
        needed_inputs.update(target["table"] for target in rendering_targets.values())
        selections = {}
        for proposal in shaped["rendering_proposals"]:
            item_id = proposal["item_id"]
            record = by_id[item_id]["item_record"]
            selections[item_id] = {
                "selected_rendering_id": record.get("selected_rendering_id"),
                "candidate_ids": record.get("n3_rendering_design", {}).get("candidate_ids"),
            }
        rendering_plan = allocate_rendering_rows(current.read_bytes(rendering_path),
                                                 shaped["rendering_proposals"], selections)
        for change in rendering_plan["changes"]:
            rendering_replacements[change["historical_selected_rendering_id"]] = (
                rendering_plan["rendering_rows"][change["rendering_id"]])
    document_files = {}
    pilot_path = "data/editorial/pilot-approval.json"
    style_paths = {"docs/editorial/translation-style-guide.md", "docs/editorial/taste-profile.md"}
    style_documents = {}
    if style_paths.intersection(shaped["document_changes"]):
        # The first native successor may follow already-adjudicated principles
        # whose current text was derived at read time, not stored in the old
        # guide. Compare the complete effective text, never the old physical
        # guide or a fabricated hash that confuses the two.
        accepted = read_accepted_editorial_controls(root, evidence_view=loaded["evidence_view"])
        principles = read_current_document_principles(loaded)
        style_documents = {row["path"]: row for row in pipeline._current_style_context(loaded, accepted, principles)["documents"]}
        needed_inputs.add("data/editorial/style-freeze.json")
    for name, rows in shaped["document_changes"].items():
        before = baseline["documents"][name]
        needed_inputs.add(name)
        if name == pilot_path:
            raw, value = current.read_bytes(name), current.read_json(name)
            needed_inputs.add("build/zh-critical.txt")
        else:
            value = style_documents[name]["text"]
            raw = value.encode("utf-8")
        if _sha(raw) != before["sha256"].upper() or not _equal(value, before["content"]):
            raise EditorialDeltaError("revision document baseline differs from the complete effective current prose")
        projected = project_revision_document(name, value, rows)
        if name == pilot_path:
            # Allowed fields cannot change source/segment identities. Check
            # their actual pinned source as well, before the sole commit.
            try:
                pipeline._current_pilot_sources(current, projected, projected["samples"])
            except pipeline.PipelineError as exc:
                raise EditorialDeltaError(f"revision pilot source/coverage is invalid: {exc}") from exc
            document_files[name] = _encoded(projected)
        else:
            document_files[name] = projected.encode("utf-8")
    domains = {}
    for item_id, before in baseline["items"].items():
        item = by_id[item_id]
        if not _equal(item["item_record"], before):
            raise EditorialDeltaError("revision item baseline differs from the complete current item")
        needed_inputs.update(ref["path"] for ref in item["bindings"])
        uses = item["item_record"].get("actual_uses", {})
        if uses.get("current_use_asset") and "source_key_sha256s" not in uses:
            raise EditorialDeltaError("revision has an unenumerated current use domain")
        try:
            for domain in pipeline.select_current_item_use_domains(current, item):
                identity = (item_id, domain["kind"], domain["current_asset"])
                if identity in domains or len(domain["keys"]) != len(domain["records"]):
                    raise EditorialDeltaError("ambiguous current use domain")
                domains[identity] = domain
        except pipeline.PipelineError as exc:
            raise EditorialDeltaError(f"revision current use domain is invalid: {exc}") from exc
    if not needed_inputs <= input_hashes.keys():
        raise EditorialDeltaError("revision input manifest omits a current object/attachment")
    operations, changes = {}, []

    def queue(target, operation):
        bucket = operations.setdefault(target, [])
        tokens = operation["tokens"]
        if any(tokens[:len(old["tokens"])] == old["tokens"]
               or old["tokens"][:len(tokens)] == tokens for old in bucket):
            raise EditorialDeltaError("conflicting revision operations on the same current object")
        bucket.append(operation)

    operation_fields = {"pointer", "before", "after", "op", "before_is_absent"}
    for change in shaped["item_changes"]:
        if (not isinstance(change, dict) or not {"record_key", "pointer", "before", "after"} <= change.keys()
                or change.keys() - operation_fields - {"record_key"} or change["record_key"] not in scope):
            raise EditorialDeltaError("unsupported revision object change")
        item_id = change["record_key"]
        op = _operation(change)
        if op["tokens"][0] in {"item_id", "actual_uses"}:
            raise EditorialDeltaError("new identity/use relations require their own reviewed application")
        _check_operation(by_id[item_id]["item_record"], op)
        queue(item_id, op)
        changes.append(copy.deepcopy(change))
    fields, table_consumers, carriers, covered = [], [], [], set()
    asset_lines = {}
    changed_locations = set()

    def carrier(item_id, asset, record, row):
        if asset not in input_hashes:
            raise EditorialDeltaError("revision mirror lacks its exact current input lock")
        if asset not in asset_lines:
            indexed = {}
            for index, line in enumerate(current.read_bytes(asset).splitlines(), start=1):
                if line.strip():
                    indexed.setdefault(_sha(_encoded(_json(line))), []).append((index, line))
            asset_lines[asset] = indexed
        matches = asset_lines[asset].get(_sha(_encoded(record)), [])
        if len(matches) != 1:
            raise EditorialDeltaError("revision use has no unique exact current physical record")
        line, raw = matches[0]
        op = _operation(row)
        _check_operation(record, op)
        carriers.append({"item_id": item_id, "asset": asset, "asset_sha256": input_hashes[asset],
                         "line_1_based": line, "raw_line_sha256": _sha(raw),
                         **{key: row[key] for key in ("pointer", "before", "after")},
                         **({"before_is_absent": True} if op["op"] == "add" else {})})

    for consumer in payload["consumers"]:
        if not isinstance(consumer, dict) or consumer.get("item_id") not in scope:
            raise EditorialDeltaError("revision consumer is outside its reviewed object scope")
        item_id = consumer["item_id"]
        if "table" in consumer:
            if set(consumer) != {"item_id", "table", "row_key", "field", "before", "after", "table_sha256"}:
                raise EditorialDeltaError("unsupported revision table consumer")
            name = consumer["table"]
            table = Path(name).stem
            nomenclature = name == f"data/nomenclature/{table}.tsv" and table in pipeline.NOMENCLATURE_TABLE_SCHEMAS
            termbase = name == f"data/termbase/{table}.tsv" and table in {"entities", "terms", "aliases"}
            if (not (nomenclature or termbase) or name not in input_hashes
                    or consumer["table_sha256"] != input_hashes[name]
                    or (rendering_plan is not None and name == rendering_path)):
                raise EditorialDeltaError("revision table is not an exact known current consumer or conflicts with rendering allocation")
            rows = list(csv.DictReader(io.StringIO(current.read_text(name)), delimiter="\t"))
            key = consumer["row_key"]
            if not isinstance(key, dict) or not key:
                raise EditorialDeltaError("revision table consumer requires an exact existing row")
            matches = [row for row in rows if all(row.get(k) == v for k, v in key.items())]
            if len(matches) != 1 or (nomenclature and matches[0].get("item_id") != item_id):
                raise EditorialDeltaError("revision table row does not belong to the reviewed object")
            schema = (pipeline.NOMENCLATURE_TABLE_SCHEMAS if nomenclature else pipeline.TERMBASE_TABLE_SCHEMAS)[table]
            if consumer["field"] in {"item_id", "canonical_owner_id", schema[0]}:
                raise EditorialDeltaError("revision cannot replace formal row identities")
            fields.append({key: value for key, value in consumer.items() if key != "item_id"})
            table_consumers.append(consumer)
            continue
        normalized = normalize_revision_use_consumer(consumer)
        kind, asset, keys = normalized["kind"], normalized["current_asset"], normalized["keys"]
        identity = (item_id, kind, asset)
        if (identity not in domains or identity in covered
                or set(keys) != set(domains[identity]["keys"])):
            raise EditorialDeltaError("revision consumer does not cover its exact current use domain")
        if asset not in input_hashes or consumer["current_asset_sha256"] != input_hashes[asset]:
            raise EditorialDeltaError("revision consumer lacks its exact current asset lock")
        covered.add(identity)
        domain = domains[identity]
        records = dict(zip(domain["keys"], domain["records"]))
        for row in normalized["operations"]:
            op = _operation(row)
            key = row["use_key"]
            original_use = records[key]
            _check_operation(original_use, op)
            changed_use = _apply(original_use, [op])
            _check_revision_use_identity(kind, original_use, changed_use)
            carrier(item_id, asset, original_use, row)
            changed_locations.add((asset, key))
            for mirror in domain.get("mirrors", []):
                if mirror["key"] != key:
                    continue
                source_pointer, target_pointer = mirror["source_projection_pointer"], mirror["projection_pointer"]
                if row["pointer"] != source_pointer and not row["pointer"].startswith(source_pointer + "/"):
                    raise EditorialDeltaError("shared use change is outside its current projection")
                mirrored = {**row, "pointer": target_pointer + row["pointer"][len(source_pointer):]}
                _check_revision_use_identity("additional", mirror["record"],
                                             _apply(mirror["record"], [_operation(mirrored)]))
                carrier(item_id, mirror["current_asset"], mirror["record"], mirrored)
                changed_locations.add((mirror["current_asset"], key))
    if covered != set(domains):
        raise EditorialDeltaError("revision omits an actual current consumer domain")
    affected_items = {item_id for item_id, item in by_id.items()
                      if changed_locations.intersection(_declared_revision_use_locations(item["item_record"]))}
    if not affected_items <= scope:
        raise EditorialDeltaError("revision shared/dependency change omits affected current consumers: "
                                  + ", ".join(sorted(affected_items - scope)))
    mirror_ops, mirror_carriers = project_current_revision_table_mirrors(current, by_id, table_consumers)
    for row in mirror_ops:
        item_id, op = row["record_key"], _operation(row)
        if item_id not in scope:
            raise EditorialDeltaError("revision table mirror omits an affected current object")
        projected = _apply(by_id[item_id]["item_record"], operations.get(item_id, []))
        if _equal(_member(_parent(projected, op["tokens"]), op["tokens"][-1]), op["after"]):
            continue  # The signed item change already supplies this exact mirror.
        _check_operation(projected, op)
        queue(item_id, op)
    carriers.extend(mirror_carriers)
    if scope != set(operations) | {row["item_id"] for row in table_consumers} | affected_items:
        raise EditorialDeltaError("revision scope contains objects with no changed content or affected use")
    for item_id, rows in operations.items():
        before = by_id[item_id]["item_record"]
        after = _apply(before, rows)
        _check_revision_item_relations(before, after)
        by_id[item_id]["item_record"] = after
    # The exact reviewed payload already records scope, changes and P/C/A.
    # Publication history belongs in the manifest, not in the shared literary
    # input. Otherwise an unrelated pilot edit invalidates every pre-signed
    # naming revision solely by appending bookkeeping to effective-items.
    files = dict(document_files)
    if rendering_plan is not None:
        files[rendering_path] = rendering_plan["table_bytes"]
    with tempfile.TemporaryDirectory(prefix=".editorial-revision-", dir=store.parent) as temporary:
        scratch = Path(temporary)
        field_packet, carrier_packet = scratch / "fields.json", scratch / "carriers.jsonl"
        field_packet.write_bytes(_encoded({"field_changes": fields}))
        carrier_packet.write_bytes(b"".join(_encoded(row) + b"\n" for row in carriers))
        if fields or carriers:
            prepared = prepare_editorial_delta(
                root, [field_packet] if fields else [], [], scratch / "prepared", current_view=current,
                carrier_delta_paths=[carrier_packet] if carriers else [])
            for target in prepared["targets"]:
                raw = (scratch / "prepared" / target["candidate"]).read_bytes()
                if _sha(raw) != target["after_sha256"]:
                    raise EditorialDeltaError("prepared revision bytes changed")
                files[target["path"]] = raw
    for item in effective["items"]:
        for binding in item["bindings"]:
            if binding["path"] in files:
                raw = files[binding["path"]]
                binding.update(sha256=_sha(raw), bytes=len(raw))
    # These are current-view locators, not the original signed P/C/A locks.
    # A later local-use revision must update all current locators together;
    # the original evidence and its source identity remain in the frozen chain.
    for successor in effective["local_successors"]:
        refs = list(successor.get("current_payloads", []))
        refs.extend(successor.get("supplemental", {}).get("bindings", []))
        for ref in refs:
            if ref["path"] in files:
                raw = files[ref["path"]]
                ref.update(sha256=_sha(raw), bytes=len(raw))
    if not _equal(effective, current.read_json(items_path)):
        files[items_path] = _encoded(effective)
    # Independently freeze this exact chain. The same logical receipt/table
    # path may legitimately have a different hash in the next revision.
    chain_view = chain["evidence_view"]
    evidence_files = {binding["sha256"]: chain_view.read_bytes(binding["path"]) for binding in chain["bindings"]}
    chain_view.verify()
    current.verify()
    evidence_ref = stage_editorial_version(root, store, {"kind": "revision-evidence"}, evidence_files, reuse_existing=True)
    evidence_version = _read_editorial_version(root, store, evidence_ref)
    storage = {row["sha256"]: row["storage_path"] for row in evidence_version["logical_bindings"]}
    evidence_binding = {"revision": chain["revision_ref"], "successor_source": "reviewed-payload", "bindings": [
        {**row, "storage_path": storage[row["sha256"]]} for row in chain["bindings"]]}
    manifest = copy.deepcopy(publication["manifest"])
    manifest.pop("files")
    manifest.pop("file_layout", None)
    inherited = {row["path"]: row for row in manifest["inherited_bindings"]}
    inherited.update({row["path"]: row for row in publication["logical_bindings"]})
    manifest["inherited_bindings"] = list(inherited.values())
    manifest["parent_manifest_sha256"] = publication["manifest_ref"]["manifest_sha256"]
    manifest.setdefault("revision_chains", []).append(evidence_binding)
    manifest["scope_item_ids"] = sorted(set(manifest["scope_item_ids"]) | scope)
    count = len(changes) + sum(map(len, shaped["document_changes"].values())) + len(fields) + len(carriers)
    manifest["transported_operations"] = manifest.get("transported_operations", 0) + count
    staged = stage_editorial_version(root, store, manifest, files, reuse_existing=True)
    staged_version = _read_editorial_version(root, store, staged)
    inherited.update({row["path"]: row for row in staged_version["logical_bindings"]})
    next_view = PinnedEditorialView(root, list(inherited.values()))
    boundary = manifest["translation_boundary"]
    # A pilot-only text projection has already checked its complete before,
    # allowed fields and pinned source/segment coverage above. Every other
    # consumer was validated by this invocation's baseline load. Inherit that
    # computation only when the complete remaining physical bindings and the
    # declared member boundary are identical, not merely the edited field.
    # This skips neither responsibility checks nor the final physical verifies.
    inherit_unchanged_pilot_inputs = (
        document["stage"] == "M4" and not scope and not shaped["item_changes"]
        and not payload["consumers"] and rendering_plan is None
        and set(shaped["document_changes"]) == {pilot_path} and set(files) == {pilot_path}
        and _equal(boundary, publication["manifest"]["translation_boundary"])
        and _equal(boundary, staged_version["manifest"]["translation_boundary"])
        and current._entries.keys() == next_view._entries.keys()
        and all(binding == next_view._entries[name]
                for name, binding in current._entries.items() if name != pilot_path)
        and next_view.read_bytes(pilot_path) == document_files[pilot_path]
    )
    if inherit_unchanged_pilot_inputs:
        # Unchanged carrier bytes do not imply unchanged dependencies. Mirror
        # every explicit cross-file reference used by the combination reader;
        # a carrier locking the pilot must receive the ordinary full check.
        inputs = loaded["inputs"]
        references = [inputs["nomenclature_manifest"].get("screening_evidence", {})]
        dependent_assets = []
        for item in inputs["effective_items"]["items"]:
            references.extend(item["bindings"])
            record = item["item_record"]
            uses = record.get("actual_uses", {})
            dependent_assets.extend(uses.get(field) for field in (
                "current_use_asset", "additional_current_source_asset", "shared_root_component_asset"))
            directive = uses.get("current_cultural_transfer_successor")
            if isinstance(directive, dict):
                dependent_assets.append(directive.get("current_asset_local_path"))
            naming = record.get("current_reviewed_naming")
            if isinstance(naming, dict):
                references.extend(binding["origin"] for binding in naming["source_bindings"].values())
        for successor in inputs["effective_items"].get("local_successors", []):
            references.extend(successor.get("current_payloads", []))
            supplemental = successor.get("supplemental")
            if isinstance(supplemental, dict):
                references.extend(supplemental["bindings"])
                dependent_assets.extend(supplemental["paths"].get(field) for field in ("uses", "sources", "renderings"))
        try:
            # Use the reader's own resolution, including accepted separator or
            # dot spellings. Never rewrite the locked reference to normalize it.
            dependency_paths = [ref["path"] for ref in references if "path" in ref]
            dependency_paths.extend(path for path in dependent_assets if path is not None)
            inherit_unchanged_pilot_inputs = all(
                current._logical(path) != pilot_path for path in dependency_paths)
        except (EditorialDeltaError, TypeError, ValueError):
            # Unknown references cannot prove an unchanged dependency branch.
            inherit_unchanged_pilot_inputs = False
    if not inherit_unchanged_pilot_inputs:
        consumed = pipeline.load_editorial_current_inputs(
            next_view, translation_members=boundary["unit_members"], metadata_present=boundary["metadata_present"])
        if consumed["errors"] or not consumed["translation_boundary"]["complete"]:
            raise EditorialDeltaError("new revision current consumers are incomplete")
    for item_id in scope:
        try:
            next_domains = pipeline.select_current_item_use_domains(next_view, by_id[item_id])
        except pipeline.PipelineError as exc:
            raise EditorialDeltaError(f"revision use propagation is incomplete: {exc}") from exc
        if rendering_replacements:
            for domain in next_domains:
                original = domains[(item_id, domain["kind"], domain["current_asset"])]
                before_rows = dict(zip(original["keys"], original["records"]))
                projection_field = "after_effective_record" if domain["kind"] == "shared-root" else "current_projection"
                for key, use in zip(domain["keys"], domain["records"]):
                    _check_revision_rendering_use(before_rows[key].get(projection_field, {}),
                                                 use.get(projection_field, {}), rendering_replacements)
        record = by_id[item_id]["item_record"]
        selected = record.get("selected_rendering_id")
        if selected is None:
            if rendering_plan is not None and item_id in selections:
                raise EditorialDeltaError("revision new rendering lacks its exact planned current selection")
            continue  # Older exact baselines may have no structured N3 choice.
        candidates = consumed["nomenclature"]["rendering-candidates"]
        matches = [row for row in candidates if row["rendering_id"] == selected]
        selection = record.get("exact_current_projection", {}).get("selection", {})
        if (len(matches) != 1 or matches[0]["item_id"] != item_id
                or matches[0]["status"] != "approved"
                or selection.get("item_id") != item_id or selection.get("rendering_id") != selected
                or selection.get("english_main") != matches[0]["english_form"]
                or record.get("n3_rendering_design", {}).get("selected_rendering_id") != selected):
            raise EditorialDeltaError("revision current naming selection and consumer table disagree")
        if rendering_plan is not None and item_id in selections:
            planned = [row for row in rendering_plan["changes"] if row["item_id"] == item_id][0]
            rows = [{field: row[field] for field in pipeline.NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]}
                    for row in candidates if row["item_id"] == item_id]
            design = record["n3_rendering_design"]
            projected = record.get("exact_current_projection", {})
            if (selected != planned["rendering_id"]
                    or ("selected_english_main" in record and record["selected_english_main"] != matches[0]["english_form"])
                    or len(design.get("candidate_ids", [])) != len(rows)
                    or set(design.get("candidate_ids", [])) != {row["rendering_id"] for row in rows}
                    or not _equal(projected.get("rendering_candidates"), rows)
                    or ("raw_selected_expression" in selection and selection["raw_selected_expression"] != matches[0]["english_form"])
                    or ("n4_system_review" in record and record["n4_system_review"].get("canonical_rendering") != matches[0]["english_form"])):
                raise EditorialDeltaError("revision rendering plan, current selection or complete candidate projection disagree")
            target = rendering_targets[item_id]
            table = Path(target["table"]).stem
            schema = pipeline.TERMBASE_TABLE_SCHEMAS[table]
            primary, key = schema[0], target["row_key"][schema[0]]
            target_rows = [row for row in consumed["termbase"][table] if row[primary] == key]
            mirror_rows = [row for row in projected.get("promotion", {}).get(target["mirror"], [])
                           if isinstance(row, dict) and row.get(primary) == key]
            if (len(target_rows) != 1 or len(mirror_rows) != 1
                    or target_rows[0][target["field"]] != matches[0]["english_form"]
                    or not _equal(mirror_rows[0], {field: target_rows[0][field] for field in schema})):
                raise EditorialDeltaError("revision rendering target owner/alias table and candidate disagree")
    # All authoritative input views survive until the sole existing CAS outlet.
    loaded["evidence_view"].verify()
    for frozen in loaded.get("revision_evidence_views", []):
        frozen.verify()
    reviewed.verify()
    for frozen in reviewed_state["responsibility_views"]:
        frozen.verify()
    reviewed_ref = reviewed_state["publication"]["manifest_ref"]
    PinnedEditorialView(root, [{"path": reviewed_ref["manifest_path"],
                               "storage_path": reviewed_ref["manifest_path"],
                               "sha256": reviewed_ref["manifest_sha256"]}]).verify()
    chain_view.verify()
    current.verify()
    next_view.verify()
    published = commit_editorial_pointer(root, store, staged, expected_pointer_sha256)
    return {"kind": "isolated-editorial-revision", "pointer": published, "current_view": next_view,
            "version_id": next_view.version_id, "scope_item_ids": sorted(scope), "transported_operations": count,
            "scope_documents": sorted(shaped["document_changes"]),
            "formal_installation": False, "default_consumers_switched": False, "new_literary_adjudication": False}


def read_reviewed_supplemental_payload(chain: dict) -> dict:
    """Keep complete legacy uses/sources/candidates, without inventing a new P.

    These are original, exactly locked records, not rewritten source claims or
    whole translated sentences. Selection is by the keys already reviewed in
    this chain. Their parent item and original conditions remain intact.
    """
    view = chain["evidence_view"]
    files, paths, values = {}, {}, {}
    for key, basename, jsonl in (
        ("uses", "actual-use-successors.jsonl", True),
        ("sources", "sources.json", False),
        ("renderings", "proposed-renderings.jsonl", True),
    ):
        refs = [ref for ref in chain["producer_outputs"] if Path(ref["path"]).name == basename]
        if len(refs) > 1:
            raise EditorialDeltaError(f"ambiguous supplemental payload: {basename}")
        if not refs:
            paths[key], values[key] = None, []
            continue
        name = refs[0]["path"]
        rows = view.read_jsonl(name) if jsonl else view.read_json(name)
        if key == "sources" and isinstance(rows, dict):
            # Older locked Ps used a document envelope. Keep its exact bytes
            # and metadata in files; only the source-key index is unwrapped.
            rows = rows.get("sources")
        if not isinstance(rows, list):
            raise EditorialDeltaError(f"supplemental payload must contain complete records: {basename}")
        seen = set()
        for row in rows:
            identity = row.get("local_use_key" if key == "uses" else "local_key") if isinstance(row, dict) else None
            if not isinstance(identity, str) or not identity or identity in seen:
                raise EditorialDeltaError(f"missing/duplicate supplemental key in {basename}")
            seen.add(identity)
            if key != "sources" and row.get("item_id") not in chain["scope"]:
                raise EditorialDeltaError(f"supplemental object outside adjudicated scope: {basename}")
            if key == "uses":
                text, span = row.get("full_zh_critical"), row.get("span_zero_based_half_open")
                if (not isinstance(text, str) or _sha(text.encode("utf-8")) != row.get("critical_text_sha256")
                        or not isinstance(span, list) or len(span) != 2
                        or any(type(offset) is not int for offset in span)
                        or not 0 <= span[0] < span[1] <= len(text)
                        or text[span[0]:span[1]] != row.get("consumed_zh")
                        or not isinstance(row.get("source_paragraph_id"), str)
                        or not row.get("after_english") or not row.get("voice_and_conditions")):
                    raise EditorialDeltaError("supplemental use lost its source span/conditions")
        paths[key], values[key], files[name] = name, rows, view.read_bytes(name)
    return {**values, "paths": paths, "files": files}


def bind_reviewed_supplemental_payload(baseline: dict, chain: dict, current_items: dict,
                                     supplemental: dict) -> dict | None:
    """Bind original reviewed local records to their current owning objects.

    No inference from the spelling of a Chinese name or a source key. Existing
    local IDs are kept inside their exact reviewed asset; old use history is
    not overwritten. Source paragraph identities come from P's locked reading
    record or exact paragraph-manifest input, not a fresh corpus search or an
    invented reading claim.
    """
    if not any(supplemental[key] for key in ("uses", "sources", "renderings")):
        return None
    paths = supplemental["paths"]
    scope = set(chain["scope"])
    sources = {row["local_key"]: row for row in supplemental["sources"]}
    uses = {}
    for row in supplemental["uses"]:
        uses.setdefault(row["item_id"], []).append(row)
    refs = {name: {"path": name, "sha256": _sha(raw), "bytes": len(raw)}
            for name, raw in supplemental["files"].items()}
    seen_uses = set()
    for binding in current_items["items"]:
        if binding["item_id"] not in scope:
            continue
        record, assets = binding["item_record"], binding["bindings"]
        correspondence = record.get("n2_correspondence")
        local_sources = correspondence.get("source_local_keys", []) if isinstance(correspondence, dict) else []
        if local_sources:
            if (not isinstance(local_sources, list) or len(set(local_sources)) != len(local_sources)
                    or not set(local_sources) <= sources.keys()):
                raise EditorialDeltaError("current correspondence has unresolved reviewed source local keys")
            assets.append(copy.deepcopy(refs[paths["sources"]]))
        rows = uses.get(binding["item_id"], [])
        directive = record.get("actual_uses", {}).get("current_cultural_transfer_successor")
        if rows:
            keys = [row["local_use_key"] for row in rows]
            selected_keys = directive.get("local_use_keys") if isinstance(directive, dict) else None
            if (not isinstance(directive, dict)
                    or directive.get("current_asset_local_path") != paths["uses"]
                    or directive.get("item_selector") != binding["item_id"]
                    or not isinstance(selected_keys, list)
                    or any(not isinstance(key, str) for key in selected_keys)
                    or len(set(selected_keys)) != len(selected_keys) or set(selected_keys) != set(keys)
                    or directive.get("inherit_existing_assets_and_raw") is not True):
                raise EditorialDeltaError("reviewed local uses are not completely bound to their current owner")
            assets.append(copy.deepcopy(refs[paths["uses"]]))
            seen_uses.add(binding["item_id"])
        elif isinstance(directive, dict) and directive.get("current_asset_local_path") == paths["uses"]:
            if (directive.get("local_use_keys") != []
                    or directive.get("item_selector") != binding["item_id"]
                    or directive.get("inherit_existing_assets_and_raw") is not True):
                raise EditorialDeltaError("current owner references missing reviewed local uses")
    if seen_uses != uses.keys():
        raise EditorialDeltaError("reviewed local uses have no current owner")
    source_read_ref = None
    source_paragraph_ref = None
    source_manifest_ref = None
    critical_digest = _sha(baseline["current_view"].read_bytes("build/zh-critical.txt"))
    if uses:
        input_refs = {ref["path"]: ref for ref in chain["producer_input_files"]}
        source_manifest_ref = input_refs.get("data/nomenclature/manifest.json")
        if source_manifest_ref is None:
            raise EditorialDeltaError("local uses lack their reviewed source-version manifest")
        raw = baseline["evidence_view"].read_bytes(source_manifest_ref["path"])
        if _sha(raw) != source_manifest_ref["sha256"]:
            raise EditorialDeltaError("reviewed source-version manifest changed")
        source_manifest = _json(raw)
        if source_manifest.get("source_critical_sha256") != critical_digest:
            raise EditorialDeltaError("reviewed local uses refer to a different current source version")
        source_refs = [ref for ref in chain["producer_outputs"] if Path(ref["path"]).name == "source-read-locks.json"]
        if len(source_refs) > 1:
            raise EditorialDeltaError("ambiguous original source reading record")
        if source_refs:
            source_read_ref = source_refs[0]
            reading = chain["evidence_view"].read_json(source_read_ref["path"])
            records = reading.get("records") if isinstance(reading, dict) else None
            if not isinstance(records, list):
                raise EditorialDeltaError("original source reading record lacks paragraph identities")
            paragraph_ref = input_refs.get(reading.get("paragraph_manifest"))
            reading_digest = reading.get("sha256")
            if (not isinstance(reading_digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", reading_digest)
                    or paragraph_ref is None or not isinstance(paragraph_ref["sha256"], str)
                    or paragraph_ref["sha256"].upper() != reading_digest.upper()):
                raise EditorialDeltaError("source reading record differs from P's original paragraph input lock")
            # This existing reading record can outlive its generated cache;
            # it must still match P's input lock and the accepted source version.
        else:
            source_paragraph_ref = input_refs.get("build/manifests/paragraphs.jsonl")
            if source_paragraph_ref is None:
                raise EditorialDeltaError("local uses require an original reading record or locked paragraph manifest")
            name = source_paragraph_ref["path"]
            paragraph_binding = {"path": name, "storage_path": name,
                                 "sha256": source_paragraph_ref["sha256"]}
            inherited_view = baseline["evidence_view"]
            if name in inherited_view.paths:
                storage, digest = inherited_view._entries[name]
                if digest != source_paragraph_ref["sha256"].upper():
                    raise EditorialDeltaError("inherited paragraph evidence differs from P's original input lock")
                # Reuse the parent's exact storage binding, not an active
                # generated cache with the same logical name. A fresh view
                # below rechecks physical bytes; cached bytes grant no bypass.
                paragraph_binding = {"path": name, "storage_path": storage, "sha256": digest}
            evidence_bindings = _merge_exact_bindings([paragraph_binding], chain["bindings"])
            source_view = PinnedEditorialView(chain["evidence_view"]._root, evidence_bindings)
            raw = source_view.read_bytes(name)
            if "bytes" in source_paragraph_ref and len(raw) != source_paragraph_ref["bytes"]:
                raise EditorialDeltaError("reviewed paragraph manifest byte count differs")
            wanted = {row["source_paragraph_id"] for row in supplemental["uses"]}
            matched = {}
            for line in raw.splitlines():
                record = _json(line)
                if not isinstance(record, dict):
                    raise EditorialDeltaError("reviewed paragraph manifest needs object records")
                paragraph = record.get("paragraph_id")
                if paragraph not in wanted:
                    continue
                text = record.get("zh_critical")
                if (paragraph in matched or not isinstance(text, str)
                        or _sha(text.encode("utf-8")) != record.get("critical_sha256")):
                    raise EditorialDeltaError("reviewed paragraph manifest has ambiguous or invalid source identity")
                matched[paragraph] = record
            for row in supplemental["uses"]:
                record = matched.get(row["source_paragraph_id"])
                if record is None or record["zh_critical"] != row["full_zh_critical"]:
                    raise EditorialDeltaError("local use differs from the original reviewed source paragraph")
            records = list(matched.values())
            source_view.verify()
            # Retain the real portable input reference in review_evidence.
            # Do not synthesize a literary source-read record or copy the cache
            # into the current payloads. The publisher rechecks this view.
            chain["bindings"], chain["evidence_view"] = evidence_bindings, source_view
        paragraph_hashes = {}
        for row in records:
            if not isinstance(row, dict):
                raise EditorialDeltaError("original source reading record needs object records")
            paragraph, digest = row.get("paragraph_id"), row.get("critical_sha256")
            if paragraph in paragraph_hashes and paragraph_hashes[paragraph] != digest:
                raise EditorialDeltaError("conflicting source paragraph identities in reviewed record")
            paragraph_hashes[paragraph] = digest
        for row in supplemental["uses"]:
            if paragraph_hashes.get(row["source_paragraph_id"]) != row["critical_text_sha256"]:
                raise EditorialDeltaError("local use differs from the original reviewed source paragraph")
        if source_read_ref is not None:
            name = source_read_ref["path"]
            raw = chain["evidence_view"].read_bytes(name)
            supplemental["files"][name] = raw
            refs[name] = {"path": name, "sha256": _sha(raw), "bytes": len(raw)}
    return {"paths": paths, "bindings": list(refs.values()),
            "counts": {key: len(supplemental[key]) for key in ("uses", "sources", "renderings")},
            "source_read_record": source_read_ref,
            "source_paragraph_manifest": source_paragraph_ref,
            "source_version_manifest": source_manifest_ref,
            "critical_source_sha256": critical_digest}


def _merge_exact_bindings(*groups: Sequence[dict]) -> list[dict]:
    """Merge equal content identities without reverting a relocated binding.

    A storage route is not a new literary version. Prefer an already relocated
    route over its live logical path; among relocated routes keep the first
    (the inherited parent). PinnedEditorialView still verifies the chosen bytes.
    """
    result = {}
    for rows in groups:
        for row in rows:
            if (not isinstance(row, dict) or set(row) != {"path", "storage_path", "sha256"}
                    or not isinstance(row["sha256"], str)
                    or not re.fullmatch(r"[A-Fa-f0-9]{64}", row["sha256"])):
                raise EditorialDeltaError("evidence binding requires path, storage_path and exact SHA256")
            name = row["path"]
            if name in result:
                if result[name]["sha256"] != row["sha256"].upper():
                    raise EditorialDeltaError("conflicting evidence bindings across current successors")
                if result[name]["storage_path"] != name:
                    continue
            result[name] = {**copy.deepcopy(row), "sha256": row["sha256"].upper()}
    return list(result.values())


def load_editorial_version_inputs(root: Path, store_dir: Path) -> dict:
    """Read one isolated published combination through the actual consumers.

    This is a versioned read, not an acceptance check or a default-route switch.
    It retains the old evidence bindings and the complete local adjudication;
    neither a manifest status nor copied receipt fields grant new authority.
    Missing members never fall back to old workspace files. Check the pointer
    again after reading so a concurrent successor is not reported as current.
    """
    if __package__:
        from .novel_pipeline import load_editorial_current_inputs
    else:
        from novel_pipeline import load_editorial_current_inputs
    root, store = _editorial_store(root, store_dir)
    publication = read_editorial_pointer(root, store)
    if publication is None:
        raise EditorialDeltaError("no isolated current editorial version")
    manifest = publication["manifest"]
    if (manifest.get("schema") != "editorial-effective-version-v1"
            or manifest.get("scope") != "isolated-migration"
            or manifest.get("default_consumers_switched") is not False
            or manifest.get("current_items_path") != "data/editorial/effective-items.json"):
        raise EditorialDeltaError("unsupported effective editorial version")
    inherited = manifest.get("inherited_bindings")
    if not isinstance(inherited, list):
        raise EditorialDeltaError("effective version has no explicit inherited bindings")
    # Validate the list before keying it: duplicate/alias entries may not vanish.
    PinnedEditorialView(root, inherited)
    bindings = {row["path"]: row for row in inherited}
    for row in publication["logical_bindings"]:
        bindings[row["path"]] = row
    view = PinnedEditorialView(root, list(bindings.values()))
    evidence_groups = []
    for field in ("baseline_evidence", "review_evidence"):
        rows = manifest.get(field)
        if not isinstance(rows, list) or not rows:
            raise EditorialDeltaError("effective version has no exact inherited review evidence")
        PinnedEditorialView(root, rows)
        evidence_groups.append(rows)
    evidence_view = PinnedEditorialView(root, _merge_exact_bindings(*evidence_groups))
    revision_views = []
    for entry in manifest.get("revision_chains", []):
        _revision_entry_uses_payload(entry)
        frozen = PinnedEditorialView(root, entry["bindings"])
        if (not isinstance(entry["revision"], dict) or set(entry["revision"]) != {"path", "sha256"}
                or _sha(frozen.read_bytes(entry["revision"]["path"])) != entry["revision"]["sha256"]):
            raise EditorialDeltaError("effective version revision reference differs from its frozen content")
        frozen.verify()
        revision_views.append(frozen)
    boundary = manifest.get("translation_boundary")
    if (not isinstance(boundary, dict) or boundary.get("coverage_complete") is not True
            or boundary.get("unbound_paths") != []):
        raise EditorialDeltaError("effective version has an unresolved translation boundary")
    consumed = load_editorial_current_inputs(
        view, translation_members=boundary.get("unit_members"),
        metadata_present=boundary.get("metadata_present"),
    )
    if consumed["errors"] or not consumed["translation_boundary"]["complete"]:
        raise EditorialDeltaError("effective version current consumers are incomplete")
    if consumed["effective_items"] is None:
        raise EditorialDeltaError("effective version is missing the current naming items")
    evidence_view.verify()
    view.verify()
    if _sha(_inside(root, store / "current.json").read_bytes()) != publication["pointer_sha256"]:
        raise EditorialDeltaError("editorial current version changed while consuming")
    return {"kind": "isolated-editorial-version-inputs", "publication": publication,
            "version_id": view.version_id, "current_view": view, "evidence_view": evidence_view,
            "revision_evidence_views": revision_views,
            "inputs": consumed, "formal_acceptance": False, "default_consumers_switched": False}


def bind_declared_reading_evidence(
    root: Path, store_dir: Path, item_ids: Sequence[str], *, expected_pointer_sha256: str,
) -> dict:
    """Capture only exact report references already in selected locked receipts.

    This is an explicit migration step, never an ordinary read fallback. It
    cannot invent a missing historical hash or change a literary value. Existing
    versions and original reports stay untouched; only the isolated pointer can
    advance through the normal compare-and-swap outlet.
    """
    root, store = _editorial_store(root, store_dir)
    loaded = load_editorial_version_inputs(root, store)
    publication = loaded["publication"]
    if publication["pointer_sha256"] != expected_pointer_sha256:
        raise EditorialDeltaError("editorial pointer compare-and-swap conflict")
    if (isinstance(item_ids, (str, bytes)) or not isinstance(item_ids, Sequence)
            or not item_ids or any(not isinstance(value, str) or not value for value in item_ids)
            or len(set(item_ids)) != len(item_ids)):
        raise EditorialDeltaError("reading evidence requires explicit unique item IDs")
    effective = loaded["inputs"]["effective_items"]
    items = {row["item_id"]: row for row in effective["items"]}
    if set(item_ids) - items.keys():
        raise EditorialDeltaError("reading evidence has unknown current items")
    batches = {items[name]["batch_id"] for name in item_ids}
    evidence = loaded["evidence_view"]
    additions, payloads, unbound, seen_batches = {}, {}, [], set()
    for responsibility in effective["inherited_package_responsibilities"]:
        if responsibility["batch_id"] not in batches:
            continue
        if responsibility["batch_id"] in seen_batches:
            raise EditorialDeltaError("reading evidence has duplicate package responsibility")
        seen_batches.add(responsibility["batch_id"])
        for receipt in responsibility["receipts"]:
            name = receipt["output_path"]
            raw = evidence.read_bytes(name)
            if _sha(raw) != receipt["output_sha256"]:
                raise EditorialDeltaError("declaring receipt differs from its original lock")
            if Path(name).suffix != ".json":
                continue
            primary = _json(raw)
            for field in ("report", "current_C_report"):
                ref = primary.get(field) if isinstance(primary, dict) else None
                if not isinstance(ref, dict):
                    continue
                if "sha256" not in ref:
                    unbound.append({"declared_by": name, "field": field, "reference": copy.deepcopy(ref)})
                    continue  # Today's bytes cannot manufacture a historical lock.
                target = _relative(ref.get("path")).as_posix()
                digest = ref["sha256"]
                if not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest):
                    raise EditorialDeltaError("declared reading evidence has an invalid original hash")
                digest = digest.upper()
                if target in evidence.paths:
                    if _sha(evidence.read_bytes(target)) != digest:
                        raise EditorialDeltaError("declared report conflicts with frozen evidence")
                    continue
                if target in additions:
                    if additions[target] != digest:
                        raise EditorialDeltaError("declared reports disagree on their original lock")
                    continue
                exact = PinnedEditorialView(root, [{"path": target, "storage_path": target, "sha256": digest}])
                report_raw = exact.read_bytes(target)
                if "bytes" in ref and ref["bytes"] != len(report_raw):
                    raise EditorialDeltaError("declared report byte count differs")
                additions[target] = digest
                payloads.setdefault(digest, report_raw)
    if seen_batches != batches:
        raise EditorialDeltaError("reading evidence lacks a selected package responsibility")
    result = {"kind": "declared-reading-evidence-binding", "version_id": loaded["version_id"],
              "scope_item_ids": list(item_ids), "added_paths": sorted(additions),
              "unbound_report_references": unbound, "formal_acceptance": False,
              "new_literary_adjudication": False, "default_consumers_switched": False}
    pointer_path = _inside(root, store / "current.json")
    if _sha(pointer_path.read_bytes()) != expected_pointer_sha256:
        raise EditorialDeltaError("editorial pointer changed while collecting declared evidence")
    if not additions:
        return {**result, "pointer": publication, "already_bound": True}
    committed = _publish_reading_evidence(
        loaded, store, additions, payloads, expected_pointer_sha256=expected_pointer_sha256)
    return {**result, "pointer": committed, "already_bound": False}


def _publish_reading_evidence(
    loaded: dict, store_dir: Path, additions: Mapping[str, str], payloads: Mapping[str, bytes], *,
    expected_pointer_sha256: str, document_principles: dict | None = None,
) -> dict:
    """Reuse the single version outlet for explicit, verified evidence capture.

    Callers establish the original locks. This does not change current literary
    values, re-sign their responsibility or publish any historical text patch.
    """
    view = loaded["current_view"]
    root = view._root
    publication = loaded["publication"]
    _, store = _editorial_store(root, store_dir)
    if publication["pointer_sha256"] != expected_pointer_sha256:
        raise EditorialDeltaError("editorial pointer compare-and-swap conflict")
    payload_ref = stage_editorial_version(root, store, {}, dict(payloads), reuse_existing=True)
    stored = _read_editorial_version(root, store, payload_ref)
    storage = {row["sha256"]: row["storage_path"] for row in stored["logical_bindings"]}
    manifest = copy.deepcopy(publication["manifest"])
    manifest.pop("files")
    manifest.pop("file_layout", None)
    manifest["inherited_bindings"] = [
        {"path": name, "storage_path": path, "sha256": digest}
        for name, (path, digest) in loaded["current_view"]._entries.items()]
    manifest["parent_manifest_sha256"] = publication["manifest_ref"]["manifest_sha256"]
    manifest["baseline_evidence"] = _merge_exact_bindings(manifest["baseline_evidence"], [
        {"path": name, "sha256": digest, "storage_path": storage[digest]}
        for name, digest in additions.items()])
    if document_principles is not None:
        manifest["document_principles"] = copy.deepcopy(document_principles)
    checked = PinnedEditorialView(root, _merge_exact_bindings(
        manifest["baseline_evidence"], manifest["review_evidence"]))
    checked.verify()
    loaded["current_view"].verify()
    staged = stage_editorial_version(root, store, manifest, {}, reuse_existing=True)
    return commit_editorial_pointer(root, store, staged, expected_pointer_sha256=expected_pointer_sha256)


def bind_document_principles(
    root: Path, store_dir: Path, producer_lock: dict, review_lock: dict, adjudication_lock: dict,
    *, expected_pointer_sha256: str,
) -> dict:
    """Capture an already adjudicated document-principle chain, not install it.

    This bounded migration reads the declared original chain once. Subsequent
    reads/replays use frozen evidence only. Scope and text remain those of the
    original adjudicators, not inferred nomenclature membership or new rules.
    """
    root, store = _editorial_store(root, store_dir)
    loaded = load_editorial_version_inputs(root, store)
    publication, evidence = loaded["publication"], loaded["evidence_view"]
    if publication["pointer_sha256"] != expected_pointer_sha256:
        raise EditorialDeltaError("editorial pointer compare-and-swap conflict")
    declared = {"producer_lock": producer_lock, "review_lock": review_lock,
                "adjudication_lock": adjudication_lock}
    existing = publication["manifest"].get("document_principles")
    if existing is not None and not _equal(existing, declared):
        raise EditorialDeltaError("different current document principles require an explicit adjudicated successor")
    chain = read_legacy_locked_review_chain(
        root, producer_lock, review_lock, adjudication_lock,
        evidence_view=evidence if existing is not None else None, scope_profile="document-rules")
    if chain.get("reported_disposition") != "accepted":
        raise EditorialDeltaError("current document principles require their actual accepted successor")
    if existing is None:
        targets = {row["path"] for row in chain["operations"]}
        for native, frozen in zip(publication["manifest"].get("revision_chains", []),
                                  loaded.get("revision_evidence_views", [])):
            document = frozen.read_json(native["revision"]["path"])
            if targets.intersection(validate_revision_application_shape(document)["document_changes"]):
                raise EditorialDeltaError("legacy document principles cannot be inserted before an existing native revision")
    additions, payloads = {}, {}
    for ref in chain["bindings"]:
        name, digest = ref["path"], ref["sha256"]
        if name in evidence.paths:
            if _sha(evidence.read_bytes(name)) != digest:
                raise EditorialDeltaError("document principles conflict with existing frozen evidence")
        else:
            raw = chain["evidence_view"].read_bytes(name)
            additions[name] = digest
            payloads.setdefault(digest, raw)
    if _sha(_inside(root, store / "current.json").read_bytes()) != expected_pointer_sha256:
        raise EditorialDeltaError("editorial pointer changed while collecting document principles")
    result = {"kind": "document-principles-evidence-binding", "version_id": loaded["version_id"],
              "added_paths": sorted(additions), "formal_acceptance": False,
              "new_literary_adjudication": False, "default_consumers_switched": False,
              "document_patch_installed": False}
    if existing is not None and not additions:
        return {**result, "pointer": publication, "already_bound": True}
    committed = _publish_reading_evidence(
        loaded, store, additions, payloads, expected_pointer_sha256=expected_pointer_sha256,
        document_principles=declared)
    return {**result, "pointer": committed, "already_bound": False}


def read_current_document_principles(loaded: dict) -> dict | None:
    """Supply original adjudicated principles, never regenerate a style guide.

    The pointer selects the exact declared chain; mutable caller metadata and
    today's original paths cannot substitute for the frozen chain. Historical
    route instructions inside the evidence do not authorize current dispatch.
    """
    if __package__:
        from .novel_pipeline import _verify_current_literary_pointer
    else:
        from novel_pipeline import _verify_current_literary_pointer
    token = _verify_current_literary_pointer(loaded)
    root = loaded["current_view"]._root
    reference = loaded["publication"]["manifest_ref"]
    store = _relative(reference["manifest_path"]).parents[2]
    publication = read_editorial_pointer(root, store)
    if publication is None or publication["pointer_sha256"] != token:
        raise EditorialDeltaError("editorial pointer changed while selecting document principles")
    declared = publication["manifest"].get("document_principles")
    if declared is None:
        _verify_current_literary_pointer(loaded)
        return None
    if not isinstance(declared, dict) or set(declared) != {
            "producer_lock", "review_lock", "adjudication_lock"}:
        raise EditorialDeltaError("document principles need an exact three-role declaration")
    evidence = PinnedEditorialView(root, _merge_exact_bindings(
        publication["manifest"]["baseline_evidence"], publication["manifest"]["review_evidence"]))
    chain = read_legacy_locked_review_chain(
        root, *(declared[key] for key in ("producer_lock", "review_lock", "adjudication_lock")),
        evidence_view=evidence, scope_profile="document-rules")
    targets = []
    for name in sorted({row["path"] for row in chain["operations"]}):
        current = chain["current"]["roles"][0]["input_files"].get(name)
        inherited = chain["inherited"]["roles"][0]["input_files"].get(name)
        if (current is None or inherited is None
                or current["sha256"] != inherited["sha256"]):
            raise EditorialDeltaError("document principles lack a consistent original target lock")
        targets.append(copy.deepcopy(current))
    result = {
        "kind": "current-adjudicated-document-principles", "version_id": loaded["version_id"],
        "pointer_sha256": token, "operations": chain["operations"],
        "target_documents": targets,
        "accepted_new_operation_indices": chain["accepted_new_operation_indices"],
        "inherited_accepted_operation_indices": chain["inherited_accepted_operation_indices"],
        "inherited_operation4": chain["inherited_operation4"],
        "unaffected_operation4_text_inherited": chain["unaffected_operation4_text_inherited"],
        "acceptance_boundaries": chain["limits"],
        "review_generations": [{
            "generation": key, "reported_disposition": chain[key]["reported_disposition"],
            "delta_reference": chain[key]["delta_ref"],
            "roles": [{"role": role_name, "task_id": role["task_id"], "lock": role["lock"],
                       "report_reference": role["report"], "text": role["report_text"]}
                      for role_name, role in zip(("producer", "counter-reviewer", "adjudicator"),
                                                 chain[key]["roles"])],
        } for key in ("current", "inherited")],
        "formal_acceptance": False, "document_patch_installed": False,
        "limits": ["These are the original adjudicated principles and their complete review prose, not a new judgment.",
                   "The inherited whole-chain rework disposition remains historical; only its explicit accepted components carry forward.",
                   "Specific names, pilot operations and final guide/taste instances retain their own actual responsibility.",
                   "Historical route text is evidence, not permission to resume paused construction or reopen completed stages.",
                   "Original target documents and other historical input references have not been reread or installed here."],
    }
    chain["evidence_view"].verify()
    if _verify_current_literary_pointer(loaded) != token:
        raise EditorialDeltaError("editorial pointer changed while reading document principles")
    return copy.deepcopy(result)


def freeze_editorial_version(root: Path, store_dir: Path, target_store_dir: Path) -> dict:
    """Copy one exact isolated current/evidence closure into a fresh store.

    Existing flat-blob versions provide the storage; the effective manifest
    retains every literary field and logical reference. Only physical bindings
    change. Parent manifests are provenance, not recursively copied inputs.
    No source pointer is written and no new acceptance is granted. A failed
    write may leave unreferenced sealed files in the new, never-reused store.
    """
    root, source = _editorial_store(root, store_dir)
    _, target = _editorial_store(root, target_store_dir)
    if os.path.lexists(target) or target.is_relative_to(source):
        raise EditorialDeltaError("frozen editorial target must be new and outside the source store")
    if not target.parent.is_dir():
        raise EditorialDeltaError("frozen editorial target requires an existing parent")
    loaded = load_editorial_version_inputs(root, source)
    publication = loaded["publication"]
    current, evidence = loaded["current_view"], loaded["evidence_view"]
    manifest = copy.deepcopy(publication["manifest"])
    manifest.pop("files")
    manifest.pop("file_layout", None)
    payloads: dict[str, bytes] = {}

    def retain(raw: bytes, expected: str | None = None) -> str:
        digest = _sha(raw)
        if expected is not None and digest != expected.upper():
            raise EditorialDeltaError("frozen editorial evidence differs from its exact byte lock")
        if digest in payloads and payloads[digest] != raw:
            raise EditorialDeltaError("conflicting bytes share a frozen editorial content identity")
        payloads.setdefault(digest, raw)
        return digest

    current_hashes = {name: retain(current.read_bytes(name)) for name in current.paths}
    for field in ("baseline_evidence", "review_evidence"):
        for binding in manifest[field]:
            # The merged evidence view may already use a frozen replacement for
            # an obsolete cache location. Never fall back to that live location.
            retain(evidence.read_bytes(binding["path"]), binding["sha256"])
    revision_views = []
    for revision in manifest.get("revision_chains", []):
        revision_view = PinnedEditorialView(root, revision["bindings"])
        read_revision_chain(root, revision["revision"]["path"], evidence_view=revision_view)
        for binding in revision["bindings"]:
            retain(revision_view.read_bytes(binding["path"]), binding["sha256"])
        revision_view.verify()
        revision_views.append(revision_view)
    current.verify()
    evidence.verify()

    def check_source_pointer() -> None:
        if _sha(_inside(root, source / "current.json").read_bytes()) != publication["pointer_sha256"]:
            raise EditorialDeltaError("source editorial version changed while freezing")

    check_source_pointer()
    # Exclusive ownership precedes all writes; stage() must not silently reuse
    # a directory another caller created after the initial existence check.
    try:
        target.mkdir()
    except FileExistsError as exc:
        raise EditorialDeltaError("frozen editorial target already exists") from exc
    payload_ref = stage_editorial_version(root, target, {}, payloads)
    payload_version = _read_editorial_version(root, target, payload_ref)
    storage = {binding["sha256"]: binding["storage_path"]
               for binding in payload_version["logical_bindings"]}
    manifest["inherited_bindings"] = [
        {"path": name, "sha256": digest, "storage_path": storage[digest]}
        for name, digest in current_hashes.items()
    ]
    for field in ("baseline_evidence", "review_evidence"):
        manifest[field] = [{**binding, "storage_path": storage[binding["sha256"].upper()]}
                           for binding in manifest[field]]
    for revision in manifest.get("revision_chains", []):
        revision["bindings"] = [{**binding, "storage_path": storage[binding["sha256"].upper()]}
                                for binding in revision["bindings"]]
    if PinnedEditorialView(root, manifest["inherited_bindings"]).version_id != loaded["version_id"]:
        raise EditorialDeltaError("freezing changed the effective editorial content version")
    staged = stage_editorial_version(root, target, manifest, {})
    for revision_view in revision_views:
        revision_view.verify()
    check_source_pointer()
    commit_editorial_pointer(root, target, staged, expected_pointer_sha256=None)
    frozen = load_editorial_version_inputs(root, target)
    check_source_pointer()
    if frozen["version_id"] != loaded["version_id"]:
        raise EditorialDeltaError("frozen editorial consumers changed the content version")
    return {
        "kind": "isolated-editorial-version-freeze", "publication": frozen["publication"],
        "source_manifest_ref": publication["manifest_ref"], "version_id": frozen["version_id"],
        "current_file_count": len(current_hashes), "evidence_file_count": len(evidence.paths),
        "unique_payload_count": len(payloads), "payload_bytes": sum(map(len, payloads.values())),
        "formal_acceptance": False, "publishable": False,
        "default_consumers_switched": False, "new_literary_adjudication": False,
    }


def _tokens(pointer: str) -> tuple[str, ...]:
    if not isinstance(pointer, str) or not pointer.startswith("/"):
        raise EditorialDeltaError("pointer must address a non-root JSON value")
    tokens = pointer[1:].split("/")
    if any(re.search(r"~(?![01])", token) for token in tokens):
        raise EditorialDeltaError(f"invalid JSON pointer escape: {pointer}")
    return tuple(t.replace("~1", "/").replace("~0", "~") for t in tokens)


def _member(parent: Any, key: str) -> Any:
    if isinstance(parent, dict) and key in parent:
        return parent[key]
    if isinstance(parent, list) and re.fullmatch(r"0|[1-9][0-9]*", key) and int(key) < len(parent):
        return parent[int(key)]
    raise EditorialDeltaError(f"JSON pointer does not uniquely locate an existing value: {key}")


def _parent(document: Any, tokens: tuple[str, ...]) -> Any:
    for token in tokens[:-1]:
        document = _member(document, token)
    return document


def _operation(row: dict, *, explicit: bool = False) -> dict:
    if not isinstance(row, dict) or not {"pointer", "before", "after"} <= row.keys():
        raise EditorialDeltaError("operation requires pointer, before and after")
    absent = row.get("before_is_absent", False)
    if type(absent) is not bool:
        raise EditorialDeltaError("before_is_absent must be boolean")
    op = row.get("op", "add" if absent else "replace")
    if explicit and "op" not in row:
        raise EditorialDeltaError("current-use operation requires op")
    if op not in {"replace", "add"} or (absent and op != "add"):
        raise EditorialDeltaError(f"unsupported/inconsistent operation: {op}")
    if op == "add" and row["before"] is not None:
        raise EditorialDeltaError("add requires before=null and an absent object key")
    return {"op": op, "tokens": _tokens(row["pointer"]), "before": row["before"], "after": row["after"]}


def _check_operation(document: Any, operation: dict) -> None:
    tokens = operation["tokens"]
    parent = _parent(document, tokens)
    if operation["op"] == "add":
        if not isinstance(parent, dict) or tokens[-1] in parent:
            raise EditorialDeltaError("add must target an absent object key (no array insertion)")
    elif not _equal(_member(parent, tokens[-1]), operation["before"]):
        raise EditorialDeltaError(f"before mismatch at {tokens}")


def _apply(document: Any, operations: list[dict]) -> Any:
    def ordered(value):
        if isinstance(value, dict):
            return {key: ordered(value[key]) for key in sorted(value)}
        if isinstance(value, list):
            return [ordered(child) for child in value]
        return value

    result = copy.deepcopy(document)
    for op in sorted(operations, key=lambda operation: operation["tokens"]):
        parent = _parent(result, op["tokens"])
        key = int(op["tokens"][-1]) if isinstance(parent, list) else op["tokens"][-1]
        parent[key] = ordered(op["after"])
    return result


_REVISION_CHAIN_FIELDS = frozenset({
    "producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "dossier_path",
})
_REVISION_SUBJECT_FIELDS = frozenset({
    "schema", "stage", "scope_id", "input_manifest", "evidence_files", "payload",
})
_REVISION_PAYLOAD_TYPES = {"baseline": dict, "changes": list, "conditions": dict, "consumers": list}


def revision_subject_sha256(document: dict) -> str:
    """Hash editorial-revision-v1; this hash helper grants no validation/authority.

    Top-level fields are exactly the two field sets above. Payload has complete
    baseline, changes, conditions and consumers; their nested data is opaque and
    retained without recursive metadata stripping. Only the four top-level chain
    links are excluded, so signing the subject does not create a circular digest.
    Existing dossier/receipt formats are neither migrated nor re-signed here.
    """
    if not isinstance(document, dict) or set(document) != _REVISION_SUBJECT_FIELDS | _REVISION_CHAIN_FIELDS:
        raise EditorialDeltaError("editorial revision has missing/unknown top-level fields")
    if document["schema"] != "editorial-revision-v1" or document["stage"] not in {"M2", "M3", "M4"}:
        raise EditorialDeltaError("unsupported editorial revision schema/stage")
    scope = document["scope_id"]
    if not isinstance(scope, str) or not scope or re.search(r"\s", scope):
        raise EditorialDeltaError("revision scope_id must be an explicit nonempty stable identifier")
    payload = document["payload"]
    if (not isinstance(payload, dict) or not set(_REVISION_PAYLOAD_TYPES) <= payload.keys()
            or payload.keys() - set(_REVISION_PAYLOAD_TYPES) - {"renderings"}
            or ("renderings" in payload and not isinstance(payload["renderings"], list))
            or any(not isinstance(payload[name], kind) for name, kind in _REVISION_PAYLOAD_TYPES.items())
            or not payload["baseline"]
            or (not payload["changes"] and not payload.get("renderings") and not any(
                isinstance(row, dict) and (row.get("operations") or "table" in row)
                for row in payload["consumers"]))):
        raise EditorialDeltaError("revision payload requires baseline, changes, conditions and consumers")
    return _sha(_encoded({key: document[key] for key in _REVISION_SUBJECT_FIELDS}))


class _RevisionChainReadError(EditorialDeltaError):
    """Keep the existing diagnostic report without re-reading failed inputs."""

    def __init__(self, errors, subject, revision_hash):
        super().__init__("; ".join(errors))
        self.diagnostics = {"errors": list(errors), "subject_sha256": subject}
        if revision_hash is not None:
            self.diagnostics["revision_sha256"] = revision_hash


def read_revision_chain(
    root: Path, revision_path: Path, *, evidence_view: PinnedEditorialView | None = None,
) -> dict:
    """Read exact registered revision responsibility, not publication semantics.

    The registry, selected outputs and every declared evidence reference share
    one byte cache. A supplied frozen view is their sole source, never a live
    fallback. input_manifest is returned as its exact bytes: its execution
    schema, baseline/operations and consumer coverage belong to the publisher.
    The returned evidence_view binds only the files actually read here and must
    be verified again before a later publication. No historical artifact changes.
    """
    errors, subject, revision_hash = [], None, None
    try:
        root = Path(root).resolve(strict=True)
        if evidence_view is not None and (
                not isinstance(evidence_view, PinnedEditorialView) or evidence_view._root != root):
            raise EditorialDeltaError("frozen revision evidence must belong to the requested project root")
        cache, fingerprints, bindings = {}, {}, {}

        def fingerprint(path):
            stat = path.stat()
            return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)

        def logical(value):
            path = Path(value)
            if path.is_absolute():
                try:
                    path = path.relative_to(root)
                except ValueError as exc:
                    raise EditorialDeltaError("revision input escapes the project root") from exc
            return _relative(path.as_posix()).as_posix()

        def read(value):
            name = logical(value)
            if name not in cache:
                storage = name if evidence_view is None else evidence_view._entries[evidence_view._logical(name)][0]
                path = _inside(root, storage)
                before = fingerprint(path)
                raw = path.read_bytes() if evidence_view is None else evidence_view.read_bytes(name)
                if fingerprint(path) != before or _inside(root, storage) != path:
                    raise EditorialDeltaError(f"revision input changed while reading: {path}")
                digest = _sha(raw)
                if evidence_view is not None and digest != evidence_view._entries[name][1]:
                    raise EditorialDeltaError(f"frozen revision evidence differs from its byte lock: {name}")
                cache[name] = raw
                fingerprints[name] = (path, before)
                bindings[name] = {"path": name, "storage_path": storage, "sha256": digest}
            return cache[name]

        name = logical(revision_path)
        document = _json(read(name))
        subject = revision_subject_sha256(document)
        revision_hash = _sha(cache[name])

        def reference(value):
            if not isinstance(value, dict) or set(value) != {"path", "sha256"}:
                raise EditorialDeltaError("revision reference requires exactly path and sha256")
            target = _relative(value["path"]).as_posix()
            digest = value["sha256"]
            if not isinstance(digest, str) or not re.fullmatch(r"[A-F0-9]{64}", digest) or _sha(read(target)) != digest:
                raise EditorialDeltaError(f"revision evidence SHA256 mismatch: {target}")
            return target, digest

        evidence = document["evidence_files"]
        if not isinstance(evidence, list) or not evidence:
            raise EditorialDeltaError("revision evidence_files must be a nonempty list")
        bound = {}
        for value in evidence:
            target, digest = reference(value)
            if target in bound:
                raise EditorialDeltaError("duplicate revision evidence path")
            bound[target] = digest
        manifest_path, manifest_hash = reference(document["input_manifest"])
        if bound.get(manifest_path) != manifest_hash:
            raise EditorialDeltaError("input_manifest must be bound by evidence_files")
        dossier = _relative(document["dossier_path"]).as_posix()
        registry_path = "data/governance/task-receipts.tsv"
        read(registry_path)
        ids = [document[name] for name in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
        if not all(isinstance(value, str) for value in ids):
            raise EditorialDeltaError("revision chain links must be receipt-ID strings")
        receipts = _governance.validate_selected_task_receipts(ids, workspace_root=root, byte_reader=read)
        errors.extend(receipts["errors"])
        if receipts.get("registry_sha256") != _sha(cache[registry_path]):
            errors.append("revision registry changed during validation")
        errors.extend(_governance.validate_receipt_chain(
            receipts, producer_receipt_id=ids[0], review_receipt_id=ids[1], adjudication_receipt_id=ids[2],
            stage=document["stage"], scope_id=document["scope_id"], dossier_path=document["dossier_path"], subject_sha256=subject,
        ))
        producer = receipts["by_id"].get(ids[0])
        if producer is not None and producer["input_sha256"] != manifest_hash:
            errors.append("producer input_sha256 does not match the actual input manifest bytes")
        reports, selected = [], []
        for receipt_id in ids:
            receipt = receipts["by_id"].get(receipt_id)
            if receipt is None:
                continue
            artifact = _relative(receipt["output_path"]).as_posix()
            if _governance.receipt_output_path_is_staging(receipt["output_path"], workspace_root=root):
                errors.append("revision chain output must not be a staging artifact")
            if artifact == manifest_path:
                errors.append("revision input manifest cannot be a chain output")
            artifact_bytes = read(artifact)
            if _sha(artifact_bytes) != receipt["output_sha256"]:
                errors.append("revision chain output changed during validation")
            if Path(artifact).suffix.lower() == ".json":
                # This new entry point requires unambiguous JSON for every role;
                # do not silently migrate the legacy global dossier parser.
                try:
                    _json(artifact_bytes)
                except EditorialDeltaError as exc:
                    errors.append(f"revision chain JSON {receipt_id} ({receipt['output_path']}): {exc}")
            selected.append({key: value for key, value in receipt.items() if not key.startswith("_")})
            reports.append({"role": receipt["role"], "task_id": receipt["task_id"], "receipt_id": receipt_id,
                            "path": artifact, "sha256": _sha(artifact_bytes), "bytes": len(artifact_bytes),
                            "text": artifact_bytes.decode("utf-8")})
        if producer is not None and dossier != _relative(producer["output_path"]).as_posix():
            errors.append("revision dossier does not resolve to producer output")
        for target_name, (target, before) in fingerprints.items():
            if _inside(root, bindings[target_name]["storage_path"]) != target or fingerprint(target) != before:
                errors.append(f"revision dependency changed during validation: {target}")
        if errors:
            raise _RevisionChainReadError(errors, subject, revision_hash)
        checked = PinnedEditorialView(root, list(bindings.values()))
        checked._bytes.update(cache)
        checked.verify()  # Recheck exact bytes too, including same-size/stat-preserving drift.
        return {
            "kind": "revision-chain-evidence", "document": document,
            "input_manifest": cache[manifest_path], "input_manifest_ref": dict(document["input_manifest"]),
            "subject_sha256": subject, "revision_ref": {"path": name, "sha256": revision_hash},
            "registry_ref": {"path": registry_path, "sha256": _sha(cache[registry_path])},
            "receipts": selected, "recorded_task_ids": [row["task_id"] for row in selected],
            "reports": reports, "bindings": [dict(bindings[key]) for key in sorted(bindings)],
            "evidence_view": checked, "formal_acceptance": False, "publishable": False,
        }
    except _RevisionChainReadError:
        raise
    except (EditorialDeltaError, OSError, ValueError, TypeError, KeyError) as exc:
        errors.append(str(exc))
        raise _RevisionChainReadError(errors, subject, revision_hash) from exc


def validate_revision_chain(root: Path, revision_path: Path) -> dict:
    """Report the actual revision chain, never operation validity/publication.

    The shared reader verifies identity, subject, input manifest and exact
    evidence bytes once. Payload semantics and consumer completeness remain
    explicitly outside this read-only command's acceptance boundary.
    """
    result = {"chain_accepted": False, "formal_acceptance": False, "publishable": False,
              "subject_sha256": None, "errors": [],
              "pending": ["accepted baseline and stage QA adapter", "consumer dependency closure", "unique formal publication adapter"]}
    try:
        chain = read_revision_chain(root, revision_path)
        result.update(chain_accepted=True, subject_sha256=chain["subject_sha256"],
                      revision_sha256=chain["revision_ref"]["sha256"])
    except _RevisionChainReadError as exc:
        result.update(exc.diagnostics)
    return result


def project_revision_document(path: str, content: dict | str, changes: list[dict]) -> dict | str:
    """Project only exact reviewed pilot text or guide/taste fragments.

    Every before is located against the same complete input, never the result
    of an earlier operation. This pure projection neither reads files nor
    validates responsibility, the current version or publication authority.
    """
    pilot = "data/editorial/pilot-approval.json"
    styles = {"docs/editorial/translation-style-guide.md", "docs/editorial/taste-profile.md"}
    if not isinstance(path, str) or (path != pilot and path not in styles):
        raise EditorialDeltaError("unsupported revision document")
    if not isinstance(changes, list) or not changes:
        raise EditorialDeltaError("revision document requires explicit nonempty changes")
    if path == pilot:
        if not isinstance(content, dict) or not isinstance(content.get("samples"), list):
            raise EditorialDeltaError("pilot revision requires the complete JSON sample document")
        operations, pointers = [], set()
        for row in changes:
            if (not isinstance(row, dict) or set(row) != {"document", "pointer", "before", "after"}
                    or row["document"] != path or not isinstance(row["pointer"], str)
                    or not re.fullmatch(r"/samples/(0|[1-9][0-9]*)/(notes|target_segments/(0|[1-9][0-9]*)/en)", row["pointer"])
                    or not isinstance(row["before"], str) or not isinstance(row["after"], str)):
                raise EditorialDeltaError("pilot revision only replaces exact notes or target segment English")
            op = _operation(row)
            tokens = op["tokens"]
            sample = _member(content["samples"], tokens[1])
            if (not isinstance(sample, dict)
                    or (tokens[2] == "target_segments" and not isinstance(sample.get("target_segments"), list))):
                raise EditorialDeltaError("pilot revision requires existing sample/segment structure")
            if tokens in pointers:
                raise EditorialDeltaError("overlapping pilot revision operations")
            _check_operation(content, op)
            pointers.add(tokens)
            operations.append(op)
        try:
            _encoded(content)
            _encoded(changes)
        except (TypeError, ValueError, UnicodeError) as exc:
            raise EditorialDeltaError("pilot revision must contain valid UTF-8 JSON") from exc
        return _apply(content, operations)
    if not isinstance(content, str):
        raise EditorialDeltaError("style revision requires the complete text")
    spans = []
    for row in changes:
        if (not isinstance(row, dict) or set(row) != {"document", "before", "after"}
                or row["document"] != path or not isinstance(row["before"], str) or not row["before"]
                or not isinstance(row["after"], str)):
            raise EditorialDeltaError("style revision requires an exact nonempty before fragment")
        start = content.find(row["before"])
        if start < 0 or content.find(row["before"], start + 1) != -1:
            raise EditorialDeltaError("style revision before must match exactly once")
        spans.append((start, start + len(row["before"]), row["after"]))
    spans.sort()
    if any(left[1] > right[0] for left, right in zip(spans, spans[1:])):
        raise EditorialDeltaError("overlapping style revision fragments")
    try:
        content.encode("utf-8")
        for row in changes:
            row["before"].encode("utf-8")
            row["after"].encode("utf-8")
    except UnicodeError as exc:
        raise EditorialDeltaError("style revision requires valid UTF-8 text") from exc
    parts, cursor = [], 0
    for start, end, after in spans:
        parts.extend((content[cursor:start], after))
        cursor = end
    return "".join([*parts, content[cursor:]])


def validate_revision_application_shape(document: dict) -> dict:
    """Partition a native revision's exact existing-item/document application.

    Document operations also locate against their declared complete baseline.
    The caller must still bind that baseline to the actual current bytes and
    validate consumer coverage and responsibility before any publication.
    """
    try:
        revision_subject_sha256(document)
    except EditorialDeltaError:
        raise
    except (TypeError, ValueError, UnicodeError) as exc:
        raise EditorialDeltaError("revision application must contain valid UTF-8 JSON") from exc
    payload, baseline = document["payload"], document["payload"]["baseline"]
    if (not {"version_id", "items"} <= baseline.keys()
            or baseline.keys() - {"version_id", "items", "documents"}
            or not isinstance(baseline["version_id"], str)
            or not re.fullmatch(r"[A-F0-9]{64}", baseline["version_id"])
            or not isinstance(baseline["items"], dict)
            or any(not isinstance(key, str) or not key or not isinstance(value, dict)
                   for key, value in baseline["items"].items())):
        raise EditorialDeltaError("revision baseline requires version_id and complete selected items")
    documents = baseline.get("documents", {})
    if (not isinstance(documents, dict) or not (baseline["items"] or documents)
            or ("documents" in baseline and document["stage"] != "M4")):
        raise EditorialDeltaError("revision needs a nonempty scope; documents require M4")
    pilot = "data/editorial/pilot-approval.json"
    styles = {"docs/editorial/translation-style-guide.md", "docs/editorial/taste-profile.md"}
    for path, ref in documents.items():
        if (path != pilot and path not in styles
                or not isinstance(ref, dict) or set(ref) != {"sha256", "content"}
                or not isinstance(ref["sha256"], str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", ref["sha256"])
                or not isinstance(ref["content"], dict if path == pilot else str)):
            raise EditorialDeltaError("revision documents require exact supported path/hash/content bindings")
    item_changes, document_changes = [], {}
    operation_fields = {"record_key", "pointer", "before", "after", "op", "before_is_absent"}
    for row in payload["changes"]:
        if not isinstance(row, dict) or ("record_key" in row) == ("document" in row):
            raise EditorialDeltaError("revision change requires exactly one item or document target")
        if "record_key" in row:
            if (not {"record_key", "pointer", "before", "after"} <= row.keys()
                    or row.keys() - operation_fields or not isinstance(row["record_key"], str)
                    or row["record_key"] not in baseline["items"]):
                raise EditorialDeltaError("unsupported revision item change")
            _operation(row)
            item_changes.append(copy.deepcopy(row))
        else:
            path = row["document"]
            if not isinstance(path, str) or path not in documents:
                raise EditorialDeltaError("revision change targets an undeclared document")
            document_changes.setdefault(path, []).append(copy.deepcopy(row))
    consumer_items = {row.get("item_id") for row in payload["consumers"]
                      if isinstance(row, dict) and isinstance(row.get("item_id"), str)}
    # A changed shared use can affect an otherwise unchanged object. Its exact
    # baseline and declared consumer belong in the reviewed scope without a
    # fabricated edit to that object's literary record. The publisher proves
    # actual affectedness before committing, not merely presence in this set.
    rendering_proposals = []
    if payload.get("renderings"):
        if document["stage"] not in {"M3", "M4"}:
            raise EditorialDeltaError("new English rendering candidates require M3 or M4")
        if __package__:
            from .novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS
        else:
            from novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS
        columns = set(NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]) - {"rendering_id"}
        for proposal in payload["renderings"]:
            if (not isinstance(proposal, dict) or not {"local_key", "item_id", "candidate"} <= proposal.keys()
                    or proposal.keys() - {"local_key", "item_id", "candidate", "target"}
                    or not isinstance(proposal["local_key"], str) or not proposal["local_key"]
                    or not isinstance(proposal["item_id"], str) or proposal["item_id"] not in baseline["items"]
                    or not isinstance(proposal["candidate"], dict)):
                raise EditorialDeltaError("new rendering needs an exact local key, existing item and complete candidate")
            candidate = proposal["candidate"]
            if ("rendering_id" in candidate
                    or candidate.get("item_id", proposal["item_id"]) != proposal["item_id"]
                    or candidate.get("local_key", proposal["local_key"]) != proposal["local_key"]
                    or candidate.get("status", "proposed") != "proposed"
                    or candidate.get("review_receipt_id", "") != ""):
                raise EditorialDeltaError("new rendering cannot supply issued identity or inherited approval")
            # Preserve the complete candidate in the signed payload, including
            # nested literary conditions. Only existing TSV columns are projected.
            row = {key: value for key, value in candidate.items() if key in columns}
            row.update(local_key=proposal["local_key"], item_id=proposal["item_id"], status="proposed")
            if "historical_selected_rendering_id" in candidate:
                row["historical_selected_rendering_id"] = candidate["historical_selected_rendering_id"]
            rendering_proposals.append(row)
    # Shared table mirrors may affect an otherwise unchanged item. Exact
    # affectedness is proved by publication after following existing relations.
    changed_items = {row["record_key"] for row in item_changes} | consumer_items | {row["item_id"] for row in rendering_proposals}
    deferred_mirrors = any(isinstance(row, dict) and isinstance(row.get("table"), str)
                          and row["table"].startswith("data/termbase/") for row in payload["consumers"])
    if (not changed_items <= set(baseline["items"])
            or (changed_items != set(baseline["items"]) and not deferred_mirrors)
            or set(document_changes) != set(documents)):
        raise EditorialDeltaError("revision changes must cover exactly its declared items and documents")
    for path, rows in document_changes.items():
        project_revision_document(path, documents[path]["content"], rows)
    return {"item_changes": item_changes, "document_changes": document_changes,
            **({"rendering_proposals": rendering_proposals} if rendering_proposals else {})}


def _revision_entry_uses_payload(entry: dict) -> bool:
    """Select a responsibility representation, never waive chain validation.

    Old entries require their exact embedded current-item declaration. New
    entries derive it from the signed payload and must not duplicate it there.
    The marker is not an acceptance status or permission to omit evidence.
    """
    if (not isinstance(entry, dict) or not isinstance(entry.get("bindings"), list)
            or set(entry) not in ({"revision", "bindings"},
                                  {"revision", "bindings", "successor_source"})):
        raise EditorialDeltaError("revision chain requires its own complete frozen bindings")
    if "successor_source" in entry and entry["successor_source"] != "reviewed-payload":
        raise EditorialDeltaError("unsupported revision successor source")
    return "successor_source" in entry


def read_current_successor_chains(loaded_version: dict) -> list[dict]:
    """Read ordered original/new responsibility, not prove application semantics.

    Each native revision keeps its own frozen registry generation. Legacy
    entries alone consume the legacy lock list. Scope comes from the actual
    locked records, never a supplied accepted flag or inferred word identity.
    """
    if __package__:
        from .novel_pipeline import _verify_current_literary_pointer
    else:
        from novel_pipeline import _verify_current_literary_pointer
    view, supplied_evidence = loaded_version.get("current_view"), loaded_version.get("evidence_view")
    if (not isinstance(view, PinnedEditorialView) or not isinstance(supplied_evidence, PinnedEditorialView)
            or supplied_evidence._root != view._root or loaded_version.get("version_id") != view.version_id):
        raise EditorialDeltaError("successor reading requires one loaded current/evidence version")
    token = _verify_current_literary_pointer(loaded_version)
    root = view._root
    reference = loaded_version["publication"]["manifest_ref"]
    store = _relative(reference["manifest_path"]).parents[2]
    publication = read_editorial_pointer(root, store)
    if publication is None or publication["pointer_sha256"] != token:
        raise EditorialDeltaError("editorial pointer changed while selecting successor chains")
    manifest = publication["manifest"]
    PinnedEditorialView(root, manifest["inherited_bindings"])
    current_bindings = {row["path"]: row for row in manifest["inherited_bindings"]}
    current_bindings.update({row["path"]: row for row in publication["logical_bindings"]})
    if PinnedEditorialView(root, list(current_bindings.values())).version_id != view.version_id:
        raise EditorialDeltaError("loaded current values differ from the published version")
    evidence = PinnedEditorialView(root, _merge_exact_bindings(
        manifest["baseline_evidence"], manifest["review_evidence"]))
    effective = view.read_json("data/editorial/effective-items.json")
    if not isinstance(effective, dict) or not isinstance(effective.get("items"), list):
        raise EditorialDeltaError("successor reading requires complete current items")
    current_ids = [row.get("item_id") if isinstance(row, dict) else None for row in effective["items"]]
    if (any(not isinstance(value, str) or not value for value in current_ids)
            or len(set(current_ids)) != len(current_ids)):
        raise EditorialDeltaError("current items contain missing/duplicate identities")
    successors = effective.get("local_successors")
    legacy = manifest.get("legacy_review_chains", [manifest["legacy_review_locks"]]
                          if "legacy_review_locks" in manifest else [])
    native = manifest.get("revision_chains", [])
    if not isinstance(successors, list) or not isinstance(legacy, list) or not isinstance(native, list):
        raise EditorialDeltaError("successor chains require explicit lists")
    if len({_encoded(locks) for locks in legacy}) != len(legacy):
        raise EditorialDeltaError("duplicate legacy successor chain reference")

    def revision_key(ref):
        if (not isinstance(ref, dict) or set(ref) != {"path", "sha256"}
                or not isinstance(ref["path"], str) or _relative(ref["path"]).as_posix() != ref["path"]
                or not isinstance(ref["sha256"], str) or not re.fullmatch(r"[A-F0-9]{64}", ref["sha256"])):
            raise EditorialDeltaError("revision successor needs an exact canonical path/hash reference")
        return ref["path"], ref["sha256"]

    revisions = {}
    for entry in native:
        _revision_entry_uses_payload(entry)
        key = revision_key(entry["revision"])
        if key in revisions:
            raise EditorialDeltaError("duplicate revision chain reference")
        revisions[key] = entry
    def read_native(key):
        frozen = PinnedEditorialView(root, revisions[key]["bindings"])
        chain = read_revision_chain(root, key[0], evidence_view=frozen)
        if revision_key(chain["revision_ref"]) != key:
            raise EditorialDeltaError("revision successor differs from its frozen reference")
        application = validate_revision_application_shape(chain["document"])
        scope = sorted(chain["document"]["payload"]["baseline"]["items"])
        if not set(scope) <= set(current_ids):
            raise EditorialDeltaError("revision successor scope is outside current items")
        successor = {"scope": scope,
                     "review_chain": {"kind": "editorial-revision-v1", **chain["revision_ref"]},
                     "item_changes": application["item_changes"]}
        frozen.verify()
        return chain, successor

    result, used, legacy_index = [], set(), 0
    for successor in successors:
        scope = successor.get("scope") if isinstance(successor, dict) else None
        if (not isinstance(scope, list)
                or any(not isinstance(value, str) or not value for value in scope)
                or len(set(scope)) != len(scope) or not set(scope) <= set(current_ids)):
            raise EditorialDeltaError("successor scope is missing, duplicate or outside current items")
        if "review_chain" in successor:
            declared = successor["review_chain"]
            if (set(successor) - {"scope", "review_chain", "item_changes"}
                    or ("item_changes" in successor and not isinstance(successor["item_changes"], list))
                    or not isinstance(declared, dict) or set(declared) != {"kind", "path", "sha256"}
                    or declared["kind"] != "editorial-revision-v1"):
                raise EditorialDeltaError("unsupported native revision successor declaration")
            key = revision_key({name: declared[name] for name in ("path", "sha256")})
            if key not in revisions or key in used:
                raise EditorialDeltaError("dangling or repeated revision successor reference")
            if _revision_entry_uses_payload(revisions[key]):
                raise EditorialDeltaError("payload-derived revision duplicates a current-item successor")
            chain, derived = read_native(key)
            if scope != derived["scope"]:
                raise EditorialDeltaError("revision successor scope differs from its complete baseline items")
            if "item_changes" in successor and not _equal(successor["item_changes"], derived["item_changes"]):
                raise EditorialDeltaError("revision successor item_changes differ from its reviewed payload")
            used.add(key)
            result.append({"successor": copy.deepcopy(successor), "kind": "editorial-revision-v1", "chain": chain})
        else:
            if not scope:
                raise EditorialDeltaError("legacy successor requires a nonempty item scope")
            if legacy_index >= len(legacy):
                raise EditorialDeltaError("legacy successor has no matching original lock chain")
            locks = legacy[legacy_index]
            legacy_index += 1
            if not isinstance(locks, list) or len(locks) != 3:
                raise EditorialDeltaError("legacy successor requires exactly three original locks")
            chain = read_legacy_locked_review_chain(root, *locks, evidence_view=evidence)
            if (set(scope) != set(chain["scope"])
                    or successor.get("recorded_task_ids") != chain["recorded_task_ids"]
                    or successor.get("reports") != chain["reports"]
                    or successor.get("field_scope") != chain.get("field_scope")
                    or not isinstance(successor.get("adjudication_text"), str)
                    or successor["adjudication_text"].encode("utf-8") != chain["evidence_view"].read_bytes(chain["reports"][2]["path"])):
                raise EditorialDeltaError("legacy successor differs from its actual locked scope/identity/reports")
            result.append({"successor": copy.deepcopy(successor), "kind": "legacy",
                           "chain": chain, "locks": copy.deepcopy(locks)})
    # Preserve the old embedded order. New publications append immutable
    # entries in manifest order, without rewriting historical declarations.
    for key, entry in revisions.items():
        if _revision_entry_uses_payload(entry):
            chain, successor = read_native(key)
            used.add(key)
            result.append({"successor": successor, "kind": "editorial-revision-v1", "chain": chain})
    if legacy_index != len(legacy) or used != set(revisions):
        raise EditorialDeltaError("unconsumed extra successor chain references")
    for entry in result:
        entry["chain"]["evidence_view"].verify()
    view.verify()
    PinnedEditorialView(root, [{"path": reference["manifest_path"], "storage_path": reference["manifest_path"],
                               "sha256": reference["manifest_sha256"]}]).verify()
    if _verify_current_literary_pointer(loaded_version) != token:
        raise EditorialDeltaError("editorial pointer changed while reading successor chains")
    return result


def resolve_effective_state(
    baseline_objects: Sequence[dict], revisions: Sequence[dict],
    dependencies: Sequence[dict], aliases: Sequence[dict] = (),
) -> dict:
    """Pure, candidate-only experiment over flat explicitly bound objects.

    Every input record has sha256 = SHA256(_encoded(record without sha256)).
    Baselines: record_key, complete content, responsibility_refs (opaque list).
    Revisions: record_key, before_sha256, operations, evidence_refs (opaque list).
    Dependencies: source_key/source_sha256, consumer_key/consumer_sha256.
    Aliases: alias_key, record_key, before_sha256, complete historical carrier.
    These are function arguments, not a new receipt or formal governance format.
    Dependency coverage is only the supplied bindings, never inferred from names,
    file membership, or an assertion that the whole project has been enumerated.
    """
    def locked(row, required):
        if not isinstance(row, dict) or set(row) != set(required) | {"sha256"}:
            raise EditorialDeltaError("effective-state record has missing/unsupported fields")
        payload = {key: value for key, value in row.items() if key != "sha256"}
        if not isinstance(row["sha256"], str) or row["sha256"].upper() != _sha(_encoded(payload)):
            raise EditorialDeltaError("effective-state record SHA256 mismatch")
        return payload

    def key(value):
        if not isinstance(value, str) or not value:
            raise EditorialDeltaError("record/alias keys must be nonempty strings")
        return value

    objects, edges, operation_sets, revision_locks = {}, {}, {}, {}
    for record in baseline_objects:
        item = locked(record, ("record_key", "content", "responsibility_refs"))
        name = key(item["record_key"])
        if name in objects or not isinstance(item["content"], dict) or not isinstance(item["responsibility_refs"], list):
            raise EditorialDeltaError("duplicate/invalid baseline object")
        objects[name] = record

    def bound(name, version):
        if key(name) not in objects:
            raise EditorialDeltaError(f"unknown object binding: {name}")
        if not isinstance(version, str) or version.upper() != objects[name]["sha256"].upper():
            raise EditorialDeltaError(f"old/mismatched object version: {name}")

    for record in dependencies:
        edge = locked(record, ("source_key", "source_sha256", "consumer_key", "consumer_sha256"))
        bound(edge["source_key"], edge["source_sha256"])
        bound(edge["consumer_key"], edge["consumer_sha256"])
        edges.setdefault(edge["source_key"], set()).add(edge["consumer_key"])
    alias_keys = set()
    for record in aliases:
        alias = locked(record, ("alias_key", "record_key", "before_sha256", "carrier"))
        name = key(alias["alias_key"])
        bound(alias["record_key"], alias["before_sha256"])
        if name in alias_keys or name in objects or not isinstance(alias["carrier"], dict):
            raise EditorialDeltaError("duplicate/invalid physical alias")
        alias_keys.add(name)
    for record in revisions:
        revision = locked(record, ("record_key", "before_sha256", "operations", "evidence_refs"))
        name = revision["record_key"]
        bound(name, revision["before_sha256"])
        if not isinstance(revision["operations"], list) or not revision["operations"] or not isinstance(revision["evidence_refs"], list):
            raise EditorialDeltaError("revision requires exact operations and opaque evidence_refs")
        pending = operation_sets.setdefault(name, {})
        revision_locks.setdefault(name, set()).add(record["sha256"].upper())
        for raw in revision["operations"]:
            op = _operation(raw, explicit=True)
            _check_operation(objects[name]["content"], op)
            tokens = op["tokens"]
            if tokens in pending and _equal(pending[tokens], op):
                continue
            if any(tokens[:len(old)] == old or old[:len(tokens)] == tokens for old in pending):
                raise EditorialDeltaError(f"conflicting effective-state revisions: {name} {tokens}")
            pending[tokens] = op
    values, changed = {}, set()
    for name, record in objects.items():
        proposed = _apply(record["content"], list(operation_sets.get(name, {}).values()))
        if not _equal(proposed, record["content"]):
            changed.add(name)
        else:
            proposed = copy.deepcopy(record["content"])  # exact no-op inheritance
        values[name] = proposed
    affected, frontier = set(), list(sorted(changed))
    while frontier:
        source = frontier.pop()
        for consumer in sorted(edges.get(source, ())):
            if consumer not in affected:
                affected.add(consumer)
                frontier.append(consumer)
    result = {}
    for name in sorted(objects):
        is_changed = name in changed
        result[name] = {
            "baseline": copy.deepcopy(objects[name]), "effective_content": values[name],
            "content_sha256": _sha(_encoded(values[name])), "content_changed": is_changed,
            "responsibility_refs": copy.deepcopy(objects[name]["responsibility_refs"]),
            "responsibility_scope": "baseline-only" if is_changed or name in affected else "inherited-unchanged-content",
            "candidate_revision_locks": sorted(revision_locks.get(name, ())) if is_changed else [],
            "dependency_stale": name in affected,
        }
    return {
        "kind": "effective-state-experiment", "status": "candidate-unaccepted",
        "formal_acceptance": False, "publishable": False, "governance_adapter_required": True,
        "objects": result, "changed_keys": sorted(changed), "affected_consumers": sorted(affected),
        "inherited_keys": sorted(set(objects) - changed - affected),
        "aliases": copy.deepcopy(sorted(aliases, key=lambda row: row["alias_key"])),
        "affected_aliases": sorted(row["alias_key"] for row in aliases if row["record_key"] in changed | affected),
        "locked_revisions": copy.deepcopy(sorted(revisions, key=lambda row: row["sha256"])),
        "locked_dependencies": copy.deepcopy(sorted(dependencies, key=lambda row: row["sha256"])),
        "dependency_scope": "supplied explicit bindings only; project closure is not certified",
        "impact_mode": "conservative transitive closure; no consumer re-evaluation or change-pruning",
        "pending": ["validate real P/C/A through existing governance", "verify project dependency coverage", "formal publication is forbidden here"],
    }


class _LosslessPool:
    """Typed, content-addressed JSON value trees with their original lexical layout.

    Object order, numeric spelling, escapes, BOM, whitespace and line endings are
    retained. Every JSON value/subtree is interned; object keys remain in layout.
    This is a lossless representation, not interpretation of editorial changes.
    """

    def __init__(self):
        self.nodes = {}

    def intern(self, node):
        ref = _sha(_encoded(node))
        if ref in self.nodes and self.nodes[ref] != node:
            raise EditorialDeltaError("content-address collision")
        self.nodes[ref] = node
        return ref

    def json_document(self, text, refs, prefix=()):
        value = _json(text.lstrip("\ufeff"))
        decoder = json.JSONDecoder()

        def space(pos):
            while pos < len(text) and text[pos] in " \t\r\n":
                pos += 1
            return pos

        def walk(pos, child, path):
            if isinstance(child, (dict, list)):
                parts, last, cursor = [], pos, space(pos + 1)
                members = child.items() if isinstance(child, dict) else enumerate(child)
                for index, (key, member) in enumerate(members):
                    if index:
                        cursor = space(cursor + 1)  # the validated comma
                    if isinstance(child, dict):
                        _, cursor = decoder.raw_decode(text, cursor)
                        cursor = space(space(cursor) + 1)  # the validated colon
                    ref, end = walk(cursor, member, path + (key,))
                    parts.extend([text[last:cursor], {"ref": ref}])
                    last, cursor = end, space(end)
                end = cursor + 1
                parts.append(text[last:end])
                node = {"type": "object" if isinstance(child, dict) else "array", "parts": parts}
            else:
                _, end = decoder.raw_decode(text, pos)
                kind = "null" if child is None else "boolean" if isinstance(child, bool) else "string" if isinstance(child, str) else "number"
                node = {"type": kind, "lexeme": text[pos:end]}
            ref = self.intern(node)
            refs[path] = ref
            return ref, end

        start = space(1 if text.startswith("\ufeff") else 0)
        ref, end = walk(start, value, prefix)
        return self.intern({"type": "json", "parts": [text[:start], {"ref": ref}, text[end:]]}), value

    def file(self, raw, suffix):
        text, refs = raw.decode("utf-8"), {}
        if suffix == ".json":
            ref, value = self.json_document(text, refs)
        elif suffix == ".jsonl":
            parts, value = [], []
            for line, raw_line in enumerate(raw.splitlines(keepends=True), 1):
                content = raw_line.decode("utf-8")
                if content.strip():
                    ref, row = self.json_document(content, refs, (line,))
                    parts.append({"ref": ref})
                    value.append((line, row))
                else:
                    parts.append(content)
            ref = self.intern({"type": "jsonl", "parts": parts})
        else:
            ref, value = self.intern({"type": "text", "lexeme": text}), None
        return ref, value, refs


def replay_normalized_file(view: dict, path: str) -> bytes:
    """Reconstruct exact original bytes, validating node addresses and file SHA.

    The view is self-contained for its frozen package files, not for upstream
    baseline evidence: upstream files are identified and verified by their locks.
    """
    entries = [entry for entry in view["files"] if entry["path"] == path]
    if len(entries) != 1:
        raise EditorialDeltaError("normalized file must have exactly one descriptor")
    active, cache = set(), {}

    def replay(ref):
        if ref in cache:
            return cache[ref]
        if ref in active or ref not in view["nodes"]:
            raise EditorialDeltaError("cyclic or missing normalized node")
        node = view["nodes"][ref]
        if _sha(_encoded(node)) != ref:
            raise EditorialDeltaError("normalized node SHA256 mismatch")
        active.add(ref)
        if node.get("type") in {"object", "array", "json", "jsonl"}:
            result = "".join(part if isinstance(part, str) else replay(part["ref"]) for part in node["parts"])
        elif node.get("type") in {"string", "number", "boolean", "null", "text"}:
            result = node["lexeme"]
        else:
            raise EditorialDeltaError("unsupported normalized node type")
        active.remove(ref)
        cache[ref] = result
        return result

    entry = entries[0]
    raw = replay(entry["ref"]).encode("utf-8")
    if len(raw) != entry["bytes"] or _sha(raw) != entry["sha256"]:
        raise EditorialDeltaError("replayed file SHA256/length mismatch")
    return raw


def _publish_files(output, files, validate):
    """Publish a new directory atomically; never replace an existing directory."""
    lock = output.with_name(output.name + ".editorial-delta.lock")
    handle = open(lock, "xb")
    try:
        with handle:
            if os.path.lexists(output):
                raise EditorialDeltaError("output appeared during preparation")
            with tempfile.TemporaryDirectory(prefix=".editorial-delta-", dir=output.parent) as temporary:
                staging = Path(temporary)
                for rel, raw in sorted(files.items()):
                    target = staging / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                validate()
                if os.path.lexists(output):
                    raise EditorialDeltaError("output appeared during preparation")
                os.rename(staging, output)
    finally:
        lock.unlink()


def _editorial_store(root: Path, store_dir: Path) -> tuple[Path, Path]:
    root = Path(root).resolve(strict=True)
    store = _inside(root, store_dir)
    build = _inside(root, "build")
    if store == build or not store.is_relative_to(build):
        raise EditorialDeltaError("editorial store must be an isolated directory below build")
    return root, store


def _version_file_rows(files: Mapping[str, bytes]) -> list[dict]:
    rows, names, spelling = [], set(), {}
    for name, raw in files.items():
        if not isinstance(name, str) or _relative(name).as_posix() != name or not isinstance(raw, bytes):
            raise EditorialDeltaError("version files require canonical relative paths and bytes")
        parts = name.split("/")
        for length in range(1, len(parts) + 1):
            prefix = "/".join(parts[:length])
            previous = spelling.setdefault(prefix.casefold(), prefix)
            if previous != prefix:
                raise EditorialDeltaError("ambiguous version path component casing")
        folded = name.casefold()
        if any(folded == old or folded.startswith(old + "/") or old.startswith(folded + "/") for old in names):
            raise EditorialDeltaError("duplicate/ambiguous version file path")
        names.add(folded)
        rows.append({"path": name, "sha256": _sha(raw), "size": len(raw)})
    return sorted(rows, key=lambda row: row["path"])


def _read_editorial_version(root: Path, store: Path, reference: dict) -> dict:
    if not isinstance(reference, dict) or set(reference) != {"manifest_path", "manifest_sha256"}:
        raise EditorialDeltaError("version reference requires manifest_path and manifest_sha256")
    digest = reference["manifest_sha256"]
    if not isinstance(digest, str) or not re.fullmatch(r"[A-F0-9]{64}", digest):
        raise EditorialDeltaError("version reference requires a canonical SHA256")
    relative = (store.relative_to(root) / "versions" / digest / "manifest.json").as_posix()
    if reference["manifest_path"] != relative:
        raise EditorialDeltaError("manifest reference is outside its content-addressed version")
    path = _inside(root, relative)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise EditorialDeltaError("cannot read staged version manifest") from exc
    if _sha(raw) != digest:
        raise EditorialDeltaError("version manifest SHA256 changed")
    manifest = _json(raw)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
        raise EditorialDeltaError("version manifest requires explicit files")
    # The first experimental format had exactly path/SHA/size rows and no
    # layout marker. Its interpretation is fixed, never a filesystem fallback.
    layout = manifest.get("file_layout", "legacy-logical-v1")
    if layout not in {"legacy-logical-v1", "flat-indexed-v1"}:
        raise EditorialDeltaError("unsupported version file layout")
    row_fields = {"path", "sha256", "size"} | ({"member"} if layout == "flat-indexed-v1" else set())
    for row in manifest["files"]:
        if (not isinstance(row, dict) or set(row) != row_fields
                or type(row["size"]) is not int or row["size"] < 0
                or not isinstance(row["sha256"], str) or not re.fullmatch(r"[A-F0-9]{64}", row["sha256"])):
            raise EditorialDeltaError("invalid version file binding")
    members = {sha: f"files/{index:06d}.blob" for index, sha in enumerate(
        sorted({row["sha256"] for row in manifest["files"]}), start=1)}
    bindings = [{"path": relative, "storage_path": relative, "sha256": digest}]
    expected_sizes, names, logical_bindings = {}, {}, []
    for row in manifest["files"]:
        name = row["path"]
        if not isinstance(name, str) or _relative(name).as_posix() != name:
            raise EditorialDeltaError("version file path must be canonical and relative")
        # Reuse the same portable collision/prefix check as staging without reading here.
        if name in names:
            raise EditorialDeltaError("duplicate version file binding")
        names[name] = b""
        member = "files/" + name if layout == "legacy-logical-v1" else members[row["sha256"]]
        if layout == "flat-indexed-v1" and row["member"] != member:
            raise EditorialDeltaError("version member does not match its declared flat layout")
        storage = (path.parent.relative_to(root) / member).as_posix()
        if storage not in expected_sizes:
            bindings.append({"path": storage, "storage_path": storage, "sha256": row["sha256"]})
        elif expected_sizes[storage] != row["size"]:
            raise EditorialDeltaError("shared version member has conflicting sizes")
        logical_bindings.append({"path": name, "storage_path": storage, "sha256": row["sha256"]})
        expected_sizes[storage] = row["size"]
    _version_file_rows(names)
    view = PinnedEditorialView(root, bindings)
    for storage, size in expected_sizes.items():
        if len(view.read_bytes(storage)) != size:
            raise EditorialDeltaError("version file size changed")
    view.verify()  # Includes the manifest bytes just parsed, and every declared member.
    return {"manifest_ref": dict(reference), "manifest": manifest,
            "version_dir": path.parent.relative_to(root).as_posix(),
            "logical_bindings": logical_bindings}


def stage_editorial_version(root: Path, store_dir: Path, manifest: dict,
                           files: Mapping[str, bytes], *, reuse_existing: bool = False) -> dict:
    """Seal mechanical version bytes; this does NOT establish literary acceptance.

    Caller metadata (including parent/evidence) is opaque but fully hash-bound.
    ``files`` and ``file_layout`` are reserved. Logical paths remain in the
    manifest; unique payloads use short, SHA-sorted files/NNNNNN.blob members.
    Returned logical_bindings from read/commit provide the actual storage route.
    Explicit recovery may reuse a complete matching sealed version, never
    overwrite it. This does not commit a pointer or grant literary acceptance.
    """
    root, store = _editorial_store(root, store_dir)
    if (not isinstance(manifest, dict) or {"files", "file_layout"}.intersection(manifest)
            or not isinstance(files, Mapping)):
        raise EditorialDeltaError("manifest must omit reserved files/file_layout; payloads must be a mapping")
    payloads = dict(files)
    document = _json(_encoded(manifest))
    document["files"] = _version_file_rows(payloads)
    document["file_layout"] = "flat-indexed-v1"
    unique = {row["sha256"]: payloads[row["path"]] for row in document["files"]}
    members = {sha: f"files/{index:06d}.blob" for index, sha in enumerate(sorted(unique), start=1)}
    for row in document["files"]:
        row["member"] = members[row["sha256"]]
    raw = _encoded(document) + b"\n"
    digest = _sha(raw)
    versions = _inside(root, store / "versions")
    versions.mkdir(parents=True, exist_ok=True)
    output = _inside(root, versions / digest)
    reference = {"manifest_path": (output / "manifest.json").relative_to(root).as_posix(),
                 "manifest_sha256": digest}
    if reuse_existing and os.path.lexists(output):
        _read_editorial_version(root, store, reference)  # Full manifest/member locks, not existence alone.
        return reference
    publication = {Path(members[sha]): data for sha, data in unique.items()}
    publication[Path("manifest.json")] = raw
    _publish_files(output, publication, lambda: _inside(root, output))
    return reference


def read_editorial_pointer(root: Path, store_dir: Path) -> dict | None:
    """Read one pointer token and its exact version; no acceptance is implied."""
    root, store = _editorial_store(root, store_dir)
    pointer = _inside(root, store / "current.json")
    try:
        raw = pointer.read_bytes()
    except FileNotFoundError:
        return None
    if _inside(root, pointer) != pointer:
        raise EditorialDeltaError("editorial pointer path changed")
    result = _read_editorial_version(root, store, _json(raw))
    return {"pointer_sha256": _sha(raw), **result}


def commit_editorial_pointer(root: Path, store_dir: Path, staged_manifest_ref: dict,
                             expected_pointer_sha256: str | None) -> dict:
    """Mechanical compare-and-swap only; callers must establish literary authority.

    The shared exclusive-create lock is portable across Windows/POSIX. A stale
    lock fails closed; this function never steals or age-expires another lock.
    Unreferenced sealed versions are harmless after a failed pointer commit.
    """
    if _ACTIVE_READ_SCOPE.get() is not None:
        raise EditorialDeltaError("cannot publish inside a deferred read-only scope")
    root, store = _editorial_store(root, store_dir)
    if expected_pointer_sha256 is not None and (
            not isinstance(expected_pointer_sha256, str)
            or not re.fullmatch(r"[A-F0-9]{64}", expected_pointer_sha256)):
        raise EditorialDeltaError("expected pointer token must be a canonical SHA256 or None")
    lock = _inside(root, store / "current.lock")
    handle = open(lock, "xb")
    committed = None
    try:
        with handle:
            current = read_editorial_pointer(root, store)
            if (current["pointer_sha256"] if current is not None else None) != expected_pointer_sha256:
                raise EditorialDeltaError("editorial pointer compare-and-swap conflict")
            result = _read_editorial_version(root, store, staged_manifest_ref)
            raw = _encoded(result["manifest_ref"]) + b"\n"
            # Import lazily: novel_pipeline's command adapters also import this module.
            if __package__:
                from .novel_pipeline import atomic_write_bytes
            else:
                from novel_pipeline import atomic_write_bytes
            atomic_write_bytes(_inside(root, store / "current.json"), raw)
            committed = {"pointer_sha256": _sha(raw), **result}
    finally:
        try:
            lock.unlink()
        except OSError as exc:
            if committed is None:
                raise
            # The replace already committed. Report that fact, retaining a failed
            # cleanup lock to fail closed on the next writer, rather than lying
            # that the old pointer survived or automatically stealing this lock.
            committed["lock_cleanup_error"] = f"{type(exc).__name__}: {exc}"
    return committed


def normalize_bundle(root: Path, bundle_dir: Path, output_dir: Path) -> dict:
    """Losslessly intern one frozen literary bundle, without applying its deltas.

    All input/output locks and their pre-publication file identities are checked.
    The indexes reference complete original records, never summaries. Before/after
    operation semantics, current-view resolution, IDs and acceptance remain pending.
    """
    root = Path(root).resolve(strict=True)
    bundle, output = _inside(root, bundle_dir), _inside(root, output_dir)
    build = _inside(root, "build")
    if output == build or not output.is_relative_to(build) or not output.parent.is_dir() or os.path.lexists(output):
        raise EditorialDeltaError("output must be a new directory below build with an existing parent")
    if output == bundle or output.is_relative_to(bundle):
        raise EditorialDeltaError("normalized output cannot be inside the frozen bundle")
    contents, fingerprints, verified = {}, {}, {}

    def fingerprint(path):
        stat = path.stat()
        return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)

    def read(path, keep=False):
        if path not in verified:
            before = fingerprint(path)
            if keep:
                contents[path] = path.read_bytes()
                digest = _sha(contents[path])
            else:
                with path.open("rb") as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest().upper()
            if fingerprint(path) != before:
                raise EditorialDeltaError(f"input changed while reading: {path}")
            fingerprints[path], verified[path] = before, {"sha256": digest, "bytes": before[2]}
        elif keep and path not in contents:
            raise EditorialDeltaError("internal normalization read-order error")
        return verified[path]

    output_lock_path, input_lock_path = bundle / "output-locks.json", bundle / "input-locks.json"
    for path in (output_lock_path, input_lock_path):
        _inside(root, path)
        read(path, keep=True)
    output_lock, input_lock = _json(contents[output_lock_path]), _json(contents[input_lock_path])
    if not all(isinstance(doc, dict) and isinstance(doc.get("files"), list) for doc in (output_lock, input_lock)):
        raise EditorialDeltaError("bundle locks require files lists")
    def locked_path(row):
        if not isinstance(row, dict) or not {"path", "sha256"} <= row.keys():
            raise EditorialDeltaError("invalid bundle lock entry")
        return _inside(root, _relative(row["path"]))

    output_paths = {locked_path(row) for row in output_lock["files"]}
    if any(not path.is_relative_to(bundle) for path in output_paths):
        raise EditorialDeltaError("output lock refers outside frozen bundle")
    package_paths = output_paths | {output_lock_path}
    # This optional bundle conversion accepts only an actual complete directory.
    # Retired virtual build trees are not reconstructed from historical aliases.
    present = {_inside(root, path) for path in bundle.glob("**/*") if path.is_file()}
    if present != package_paths:
        raise EditorialDeltaError("frozen bundle contains missing or unlocked files")

    def check(row):
        path = locked_path(row)
        actual = read(path, keep=path in package_paths)
        expected = row["sha256"]
        if not isinstance(expected, str) or actual["sha256"] != expected.upper() or ("bytes" in row and row["bytes"] != actual["bytes"]):
            raise EditorialDeltaError(f"bundle file SHA256/length mismatch: {path}")
        return path

    if not isinstance(output_lock.get("input_lock"), dict) or check(output_lock["input_lock"]) != input_lock_path:
        raise EditorialDeltaError("output lock must bind this input-locks.json")
    for row in output_lock["files"]:
        check(row)
    input_paths = {check(row) for row in input_lock["files"]}
    pool, files, parsed, locations = _LosslessPool(), [], {}, {}
    for path in sorted(package_paths):
        if path.name in parsed:
            raise EditorialDeltaError("bundle file basenames must be unique for indexing")
        raw = contents[path]
        ref, value, refs = pool.file(raw, path.suffix.lower())
        name = path.relative_to(root).as_posix()
        files.append({"path": name, "ref": ref, **verified[path]})
        parsed[path.name], locations[path.name] = value, refs

    def rows(name, key):
        doc = parsed.get(name)
        if not isinstance(doc, dict) or not isinstance(doc.get(key), list):
            raise EditorialDeltaError(f"bundle requires {name}:{key} list")
        return doc[key]

    def reference(name, path):
        return {"file": (bundle / name).relative_to(root).as_posix(), "pointer": list(path), "ref": locations[name][path]}

    def bound(name):
        if _inside(root, _relative(name)) not in input_paths:
            raise EditorialDeltaError(f"target is not bound by input locks: {name}")

    indexes = {key: [] for key in ("proposal_items", "primary_uses", "mirror_aliases", "constructions", "carrier_records",
                                  "table_fields", "legacy_projections", "pending_renderings")}
    for index, row in enumerate(rows("proposal.json", "items")):
        indexes["proposal_items"].append({"item_id": row["item_id"], **reference("proposal.json", ("items", index))})
    for index, row in enumerate(rows("exact-field-deltas.json", "field_changes")):
        if ("table" in row) == ("document" in row):
            raise EditorialDeltaError("field change must identify one table or document")
        bound(row.get("table", row.get("document")))
        indexes["table_fields" if "table" in row else "legacy_projections"].append(reference("exact-field-deltas.json", ("field_changes", index)))
    for index, row in enumerate(rows("exact-field-deltas.json", "new_rendering_records")):
        if not row.get("local_key") or row.get("rendering_id"):
            raise EditorialDeltaError("new rendering must retain an unallocated local_key")
        indexes["pending_renderings"].append({"local_key": row["local_key"], **reference("exact-field-deltas.json", ("new_rendering_records", index))})
    uses = parsed.get("current-use-deltas.jsonl")
    if not isinstance(uses, list):
        raise EditorialDeltaError("bundle requires current-use-deltas.jsonl")
    for line, row in uses:
        bound(row["current_asset"])
        primary = reference("current-use-deltas.jsonl", (line,))
        indexes["primary_uses"].append({"source_key_sha256": row["source_key_sha256"], "raw_record_sha256": row["raw_record_sha256"], **primary})
        for index, mirror in enumerate(row.get("cross_asset_mirrors", [])):
            bound(mirror["current_asset"])
            indexes["mirror_aliases"].append({"primary_ref": primary["ref"], **reference("current-use-deltas.jsonl", (line, "cross_asset_mirrors", index))})
    for group in ("literal_bindings", "derived_constructions", "additional_exact_constructions", "new_emptiness_grade_units"):
        for index, _ in enumerate(rows("source-bound-constructions.json", group)):
            indexes["constructions"].append({"group": group, **reference("source-bound-constructions.json", (group, index))})
    for index, row in enumerate(rows("current-carrier-deltas.json", "records")):
        bound(row["asset"])
        indexes["carrier_records"].append(reference("current-carrier-deltas.json", ("records", index)))
    view = {"schema_version": 1, "kind": "lossless-editorial-bundle", "status": "candidate-unaccepted",
            "formal_acceptance": False, "materialized_current_view": False,
            "validation": {"file_locks": "verified", "operation_before_after_semantics": "not interpreted"},
            "pending": ["current-view materialization", "rendering ID allocation", "independent editorial review and adjudication", "standard installation"],
            "files": files, "nodes": pool.nodes, "indexes": indexes,
            "input_evidence": [{"path": path.relative_to(root).as_posix(), **verified[path]} for path in sorted(input_paths)]}
    for entry in files:
        if replay_normalized_file(view, entry["path"]) != contents[root / entry["path"]]:
            raise EditorialDeltaError("lossless roundtrip failed")
    raw_view = _encoded(view) + b"\n"
    summary = {"kind": view["kind"], "status": view["status"], "formal_acceptance": False,
               "materialized_current_view": False, "counts": {name: len(values) for name, values in indexes.items()},
               "input_locks_verified": len(input_lock["files"]), "output_locks_verified": len(output_lock["files"]),
               "files_roundtripped": len(files), "unique_nodes": len(pool.nodes),
               "original_bundle_bytes": sum(entry["bytes"] for entry in files), "normalized_bytes": len(raw_view),
               "view_sha256": _sha(raw_view), "implementation_sha256": _sha(Path(__file__).read_bytes()),
               "pending": view["pending"], "validation": view["validation"]}

    def unchanged():
        for path, before in fingerprints.items():
            if _inside(root, path) != path or fingerprint(path) != before:
                raise EditorialDeltaError(f"input changed before publication: {path}")

    _publish_files(output, {Path("bundle-view.json"): raw_view, Path("summary.json"): _encoded(summary) + b"\n"}, unchanged)
    return summary


def prepare_editorial_delta(
    root: Path, field_delta_paths: Sequence[Path], use_delta_paths: Sequence[Path], output_dir: Path,
    *, baseline_hashes: Mapping[str, str] | None = None,
    current_view: PinnedEditorialView | None = None,
    carrier_delta_paths: Sequence[Path] = (),
) -> dict:
    """Validate a batch and publish candidate/ plus summary.json under a new build directory.

    Inputs and targets are read once per resolved path. The returned hashes bind
    that read snapshot; any future installer must revalidate them. Normal source
    changes during preparation are detected with file identity/size/time checks.
    With an explicit current_view, only target bytes come from its logical
    bindings; delta packets remain historical inputs read from root. Whole-file
    baseline hashes and before values always lock the selected target bytes.
    Carrier packets additionally lock the exact JSONL line bytes (excluding its
    CR/LF terminator), independently of any source-provenance hash in that line.
    No file is installed, no receipt is issued, and no acceptance is inferred.
    """
    root = Path(root).resolve(strict=True)
    output = _inside(root, output_dir)
    build = _inside(root, Path("build"))
    if output == build or not output.is_relative_to(build) or not output.parent.is_dir():
        raise EditorialDeltaError("output must be a new directory below build with an existing parent")
    if os.path.lexists(output):
        raise EditorialDeltaError("output already exists; refusing overwrite")
    locks = {}
    for name, value in (baseline_hashes or {}).items():
        locks[_inside(root, _relative(name))] = value
    cache: dict[Path, bytes] = {}
    target_hashes = {}
    fingerprints = {}
    targets = {}
    inputs = set()
    requests = 0
    duplicates = 0

    def fingerprint(path):
        st = path.stat()
        return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)

    def read(path):
        if path not in cache:
            before = fingerprint(path)
            cache[path] = path.read_bytes()
            if fingerprint(path) != before:
                raise EditorialDeltaError(f"input changed while reading: {path}")
            fingerprints[path] = before
        return cache[path]

    def digest(path, embedded=None, required=False):
        values = [v for v in (embedded, locks.get(path)) if v is not None]
        if required and not values:
            raise EditorialDeltaError(f"missing baseline file SHA256: {path}")
        for value in values:
            if not isinstance(value, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", value) or target_hashes[path] != value.upper():
                raise EditorialDeltaError(f"file SHA256 mismatch: {path}")

    def state(name, kind):
        path = _target(root, name, {"tsv": ".tsv", "json": ".json", "jsonl": ".jsonl"}[kind])
        if output == path or path.is_relative_to(output):
            raise EditorialDeltaError("output cannot contain an input target")
        if path not in targets:
            raw = (read(path) if current_view is None else
                   current_view.read_bytes(path.relative_to(root).as_posix()))
            target_hashes[path] = _sha(raw)
            item = {"kind": kind, "operations": {}, "raw": raw}
            if kind == "json":
                item["value"] = _json(raw)
            elif kind == "jsonl":
                item["lines"] = raw.splitlines(keepends=True)
                item["records"] = {}
            else:
                try:
                    rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True))
                except (UnicodeError, csv.Error) as exc:
                    raise EditorialDeltaError(f"invalid TSV: {path}") from exc
                if not rows or not rows[0] or len(set(rows[0])) != len(rows[0]) or any(len(r) != len(rows[0]) for r in rows):
                    raise EditorialDeltaError(f"invalid/duplicate TSV header or row width: {path}")
                item["rows"] = rows
                item["indexes"] = {}
            targets[path] = item
        return path, targets[path]

    def queue(item, bucket, operation):
        nonlocal requests, duplicates
        requests += 1
        operations = item["operations"].setdefault(bucket, [])
        new = operation["tokens"]
        for old in operations:
            prior = old["tokens"]
            if prior == new and _equal(old, operation):
                duplicates += 1
                return
            if new[:len(prior)] == prior or prior[:len(new)] == new:
                raise EditorialDeltaError(f"conflicting/ancestor-descendant operations: {prior} / {new}")
        operations.append(operation)

    for supplied in field_delta_paths:
        packet = _inside(root, supplied)
        inputs.add(packet)
        doc = _json(read(packet))
        if not isinstance(doc, dict) or not isinstance(doc.get("field_changes"), list):
            raise EditorialDeltaError("field packet requires a field_changes list")
        _check_extensions(doc)
        for row in doc["field_changes"]:
            if not isinstance(row, dict) or ("table" in row) == ("document" in row):
                raise EditorialDeltaError("field change requires exactly one table/document")
            _check_extensions(row)
            if "table" in row:
                if not {"row_key", "field", "before", "after"} <= row.keys():
                    raise EditorialDeltaError("TSV change lacks required fields")
                path, item = state(row["table"], "tsv")
                digest(path, row.get("table_sha256"), required=True)
                header, rows = item["rows"][0], item["rows"][1:]
                key = row["row_key"]
                if (not isinstance(key, dict) or not key or any(k not in header or not isinstance(v, str) for k, v in key.items())
                        or row["field"] not in header or not isinstance(row["before"], str) or not isinstance(row["after"], str)
                        or row.get("op", "replace") != "replace" or row.get("before_is_absent", False)):
                    raise EditorialDeltaError("invalid TSV selector/field/value/operation")
                columns = tuple(sorted(key))
                if columns not in item["indexes"]:
                    index_map = {}
                    positions = [header.index(k) for k in columns]
                    for i, values in enumerate(rows, 1):
                        index_map.setdefault(tuple(values[j] for j in positions), []).append(i)
                    item["indexes"][columns] = index_map
                matches = item["indexes"][columns].get(tuple(key[k] for k in columns), [])
                if len(matches) != 1:
                    raise EditorialDeltaError("TSV row_key must match exactly one baseline row")
                index, column = matches[0], header.index(row["field"])
                if item["rows"][index][column] != row["before"]:
                    raise EditorialDeltaError("TSV before mismatch")
                queue(item, index, {"op": "replace", "tokens": (str(column),), "before": row["before"], "after": row["after"]})
            else:
                path, item = state(row["document"], "json")
                digest(path, row.get("document_sha256"), required=True)
                op = _operation(row)
                _check_operation(item["value"], op)
                queue(item, 0, op)

    for supplied in use_delta_paths:
        packet = _inside(root, supplied)
        inputs.add(packet)
        for raw_row in read(packet).splitlines():
            if not raw_row.strip():
                continue
            row = _json(raw_row)
            required = {"current_asset", "current_line_1_based", "raw_record_sha256", "operations"}
            if not isinstance(row, dict) or not required <= row.keys():
                raise EditorialDeltaError("current-use delta lacks required fields")
            _check_extensions(row)
            path, item = state(row["current_asset"], "jsonl")
            line = row["current_line_1_based"]
            if type(line) is not int or not 1 <= line <= len(item["lines"]):
                raise EditorialDeltaError("current_line_1_based is outside the baseline")
            raw = item["lines"][line - 1].rstrip(b"\r\n")
            if line not in item["records"]:
                item["records"][line] = _json(raw)
            value = item["records"][line]
            provenance = value.get("raw_source") if isinstance(value, dict) else None
            digest(path, row.get("current_asset_sha256"), required=isinstance(provenance, dict))
            expected = row["raw_record_sha256"]
            actual = provenance.get("raw_record_sha256") if isinstance(provenance, dict) else _sha(raw)
            if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected) or not isinstance(actual, str) or actual.upper() != expected.upper():
                raise EditorialDeltaError("raw_record_sha256 mismatch")
            if not isinstance(row["operations"], list) or not row["operations"]:
                raise EditorialDeltaError("current-use operations must be a nonempty list")
            for operation in row["operations"]:
                op = _operation(operation, explicit=True)
                if op["tokens"][0] == "raw_source":
                    raise EditorialDeltaError("raw_source provenance cannot be edited")
                _check_operation(value, op)
                queue(item, line, op)

    for supplied in carrier_delta_paths:
        packet = _inside(root, supplied)
        inputs.add(packet)
        for raw_row in read(packet).splitlines():
            if not raw_row.strip():
                continue
            row = _json(raw_row)
            required = {"item_id", "asset", "asset_sha256", "line_1_based", "raw_line_sha256",
                        "pointer", "before", "after"}
            if not isinstance(row, dict) or not required <= row.keys():
                raise EditorialDeltaError("current-carrier delta lacks required fields")
            _check_extensions(row)
            if (row.keys() - required - {"before_is_absent"}
                    or not isinstance(row["item_id"], str) or not row["item_id"].strip()):
                raise EditorialDeltaError("unsupported current-carrier fields or invalid item_id")
            if (not isinstance(row["asset_sha256"], str)
                    or not re.fullmatch(r"[0-9a-fA-F]{64}", row["asset_sha256"])):
                raise EditorialDeltaError("current-carrier requires an exact asset_sha256")
            path, item = state(row["asset"], "jsonl")
            digest(path, row["asset_sha256"], required=True)
            line = row["line_1_based"]
            if type(line) is not int or not 1 <= line <= len(item["lines"]):
                raise EditorialDeltaError("carrier line_1_based is outside the baseline")
            raw = item["lines"][line - 1].rstrip(b"\r\n")
            expected = row["raw_line_sha256"]
            if (not isinstance(expected, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected)
                    or _sha(raw) != expected.upper()):
                raise EditorialDeltaError("raw_line_sha256 mismatch")
            if line not in item["records"]:
                item["records"][line] = _json(raw)
            op = _operation(row)
            if op["tokens"][0] == "raw_source":
                raise EditorialDeltaError("raw_source provenance cannot be edited")
            _check_operation(item["records"][line], op)
            queue(item, line, op)

    if not requests:
        raise EditorialDeltaError("batch contains no operations")
    generated = {}
    for path, item in targets.items():
        bom = b"\xef\xbb\xbf" if item["raw"].startswith(b"\xef\xbb\xbf") else b""
        if item["kind"] == "json":
            value = _apply(item["value"], item["operations"][0])
            raw = bom + (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
        elif item["kind"] == "jsonl":
            lines = item["lines"][:]
            for line, ops in item["operations"].items():
                old = lines[line - 1]
                eol = b"\r\n" if old.endswith(b"\r\n") else b"\n" if old.endswith(b"\n") else b"\r" if old.endswith(b"\r") else b""
                prefix = bom if line == 1 else b""
                lines[line - 1] = prefix + json.dumps(_apply(item["records"][line], ops), ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8") + eol
            raw = b"".join(lines)
        else:
            rows = copy.deepcopy(item["rows"])
            for index, ops in item["operations"].items():
                for op in ops:
                    rows[index][int(op["tokens"][0])] = op["after"]
            stream = io.StringIO(newline="")
            csv.writer(stream, delimiter="\t", lineterminator="\r\n" if b"\r\n" in item["raw"] else "\n").writerows(rows)
            raw = bom + stream.getvalue().encode("utf-8")
        generated[path.relative_to(root)] = raw
    summary = {
        "schema_version": 1, "kind": "editorial-delta-candidate", "formal_acceptance": False, "publishable": False,
        "scope": {"prepared": ["field_changes", "current-use primary operations", "current-carrier JSONL exact-pointer operations"],
                  "unsupported": ["cross_asset_mirrors", "new_rendering_records", "new_local_rendering_records", "carrier string edits"],
                  "complete_editorial_handoff": False},
        "operation_requests": requests, "unique_operations": requests - duplicates, "duplicates_removed": duplicates,
        "inputs": [{"path": p.relative_to(root).as_posix(), "sha256": _sha(cache[p])} for p in sorted(inputs)],
        "targets": [{"path": p.as_posix(), "candidate": "candidate/" + p.as_posix(),
                     "before_sha256": target_hashes[root / p], "after_sha256": _sha(raw)} for p, raw in sorted(generated.items())],
    }
    if current_view is not None:
        summary["current_view_version_id"] = current_view.version_id

    def unchanged():
        for path, before in fingerprints.items():
            if _inside(root, path) != path or fingerprint(path) != before:
                raise EditorialDeltaError(f"input changed before publication: {path}")
        if current_view is not None:
            current_view.verify()

    files = {Path("candidate") / rel: raw for rel, raw in generated.items()}
    files[Path("summary.json")] = (json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    _publish_files(output, files, unchanged)
    return summary


def normalize_reviewed_carrier_rows(chain: dict, baseline: dict, rows: Sequence[dict]) -> dict:
    """Adapt original exact carrier declarations, including bounded text edits.

    Whole-file input identities and actual before values prove these mechanical
    adaptations. No substring search across the project, new item attribution,
    or edits to immutable source/raw evidence are introduced.
    """
    locks = {ref["path"]: ref["sha256"] for ref in chain["producer_input_files"]}
    old_view, current_view = baseline["evidence_view"], baseline["current_view"]
    cache, fields, uses, hashes = {}, [], [], {}
    original_operations = 0
    for declared in rows:
        row = copy.deepcopy(declared)
        name = row.get("asset")
        if not isinstance(name, str) or name not in locks:
            raise EditorialDeltaError("undeclared carrier: no original reviewed asset lock")
        if "asset_sha256" in row and (not isinstance(row["asset_sha256"], str)
                                      or row["asset_sha256"].upper() != locks[name].upper()):
            raise EditorialDeltaError("carrier inline identity differs from its reviewed input lock")
        if name not in cache:
            old_raw, current_raw = old_view.read_bytes(name), current_view.read_bytes(name)
            if _sha(old_raw) != locks[name]:
                raise EditorialDeltaError("carrier original bytes differ from reviewed input")
            cache[name] = old_raw, current_raw
            hashes[name] = _sha(current_raw)
        old_raw, current_raw = cache[name]
        suffix = Path(name).suffix
        if suffix == ".json":
            if old_raw != current_raw:
                raise EditorialDeltaError("reviewed JSON carrier has changed in the selected parent")
            value = _json(old_raw)
            line = None
        elif suffix == ".jsonl":
            if ("line_1_based" in row and "record_1_based" in row
                    and not _equal(row["line_1_based"], row["record_1_based"])):
                raise EditorialDeltaError("carrier line aliases conflict")
            line = row.get("line_1_based", row.get("record_1_based"))
            old_lines, current_lines = old_raw.splitlines(), current_raw.splitlines()
            if (type(line) is not int or not 1 <= line <= len(old_lines)
                    or line > len(current_lines) or old_lines[line - 1] != current_lines[line - 1]):
                raise EditorialDeltaError("carrier target row changed or is absent")
            if ("raw_line_sha256" in row and "raw_line_sha256_utf8_no_eol" in row
                    and row["raw_line_sha256"] != row["raw_line_sha256_utf8_no_eol"]):
                raise EditorialDeltaError("carrier raw-line hash aliases conflict")
            locked_line = row.get("raw_line_sha256", row.get("raw_line_sha256_utf8_no_eol"))
            if locked_line is not None and locked_line != _sha(old_lines[line - 1]):
                raise EditorialDeltaError("carrier exact raw-line identity differs")
            value = _json(old_lines[line - 1])
        else:
            raise EditorialDeltaError("unsupported exact carrier document type")
        selector = row.get("selector", {})
        if not isinstance(selector, dict) or any(key not in value or not _equal(value[key], expected) for key, expected in selector.items()):
            raise EditorialDeltaError("carrier explicit selector differs")
        if "source_key_sha256" in row and value.get("association", {}).get("source_key_sha256") != row["source_key_sha256"]:
            raise EditorialDeltaError("carrier source association differs")
        if "operations" in row:
            ops = row["operations"]
        else:
            ops = [{key: row[key] for key in ("pointer", "before", "after", "before_is_absent", "before_absent") if key in row}]
            ops[0]["op"] = row.get("operation", "add" if row.get("before_is_absent") else "replace")
        if not isinstance(ops, list) or not ops:
            raise EditorialDeltaError("carrier needs complete exact operations")
        original_operations += len(ops)
        normal, text_ops = [], {}
        for operation in ops:
            op = copy.deepcopy(operation)
            if op.get("op") == "replace-string-occurrence":
                text_ops.setdefault(op["pointer"], []).append(op)
                continue
            if op.pop("before_absent", False):
                if op.get("op") != "add" or op.get("before") is not None:
                    raise EditorialDeltaError("carrier absent spelling conflicts")
                op.update(before=None, before_is_absent=True)
            parsed = _operation(op, explicit=True)
            if parsed["tokens"][0] in {"raw_source", "historical_content_utf8_exact", "content_utf8_exact"}:
                raise EditorialDeltaError("carrier cannot rewrite inherited raw evidence")
            _check_operation(value, parsed)
            normal.append(op)
        for pointer, replacements in text_ops.items():
            tokens = _tokens(pointer)
            if tokens[0] in {"raw_source", "historical_content_utf8_exact", "content_utf8_exact"}:
                raise EditorialDeltaError("carrier text edit targets historical evidence")
            text = _member(_parent(value, tokens), tokens[-1])
            if not isinstance(text, str):
                raise EditorialDeltaError("bounded carrier text edit needs a string field")
            lines, touched = text.splitlines(keepends=True), set()
            for op in replacements:
                number, before, after = op.get("line_1_based"), op.get("before"), op.get("after")
                if (type(number) is not int or not 1 <= number <= len(lines) or number in touched
                        or not isinstance(before, str) or not before or not isinstance(after, str)
                        or op.get("expected_occurrences") != 1 or text.count(before) != 1
                        or lines[number - 1].count(before) != 1):
                    raise EditorialDeltaError("carrier string occurrence is ambiguous or differs")
                touched.add(number)
                lines[number - 1] = lines[number - 1].replace(before, after, 1)
            normal.append({"op": "replace", "pointer": pointer, "before": text, "after": "".join(lines)})
        if suffix == ".json":
            fields.extend({"document": name, "document_sha256": hashes[name], **op} for op in normal)
        else:
            raw_source = value.get("raw_source")
            identity = raw_source.get("raw_record_sha256") if isinstance(raw_source, dict) else _sha(old_lines[line - 1])
            use = {"current_asset": name, "current_line_1_based": line,
                   "raw_record_sha256": identity, "operations": normal}
            if "item_id" in row:
                use["item_id"] = row["item_id"]
            if "source_key_sha256" in row:
                use["source_key_sha256"] = row["source_key_sha256"]
            uses.append(use)
    return {"field_rows": fields, "use_rows": uses, "current_hashes": hashes,
            "original_operations": original_operations}


def normalize_reviewed_use_rows(chain: dict, baseline: dict, rows: Sequence[dict]) -> dict:
    """Resolve explicit physical destinations without inventing occurrences.

    A legacy omitted asset is inherited only from that exact item's accepted
    current_use_asset and P's input lock. Mirror destinations reuse the same
    original operations; the original packet remains the literary evidence.
    """
    items = {binding["item_id"]: binding["item_record"] for binding in baseline["item_bindings"]}
    inputs = {ref["path"]: ref for ref in chain["producer_input_files"]}
    normalized, mappings = [], []
    for index, original in enumerate(rows):
        if not isinstance(original, dict):
            raise EditorialDeltaError("reviewed current-use row must be an object")
        source = copy.deepcopy(original)
        destinations = source.pop("destinations", None)
        if destinations is None:
            destinations = [{key: source[key] for key in ("current_asset", "current_line_1_based", "operations") if key in source}]
        elif (not isinstance(destinations, list) or not destinations
              or any(not isinstance(row, dict) for row in destinations)):
            raise EditorialDeltaError("reviewed use needs its explicit destinations")
        mirrors = source.pop("cross_asset_mirrors", [])
        if not isinstance(mirrors, list):
            raise EditorialDeltaError("reviewed use mirrors must be an explicit list")
        if mirrors:
            if len(destinations) != 1 or not isinstance(destinations[0].get("operations"), list):
                raise EditorialDeltaError("mirror operations are ambiguous")
            for mirror in mirrors:
                if (not isinstance(mirror, dict) or set(mirror) != {"current_asset", "current_line_1_based", "operation"}
                        or mirror["operation"] != "same exact current operations once at this second physical carrier; not a new occurrence"):
                    raise EditorialDeltaError("unsupported explicit mirror operation")
                destinations.append({"current_asset": mirror["current_asset"],
                                     "current_line_1_based": mirror["current_line_1_based"],
                                     "operations": copy.deepcopy(destinations[0]["operations"])})
        for position, destination in enumerate(destinations):
            row = {key: source[key] for key in ("item_id", "source_key_sha256", "raw_record_sha256", "unchanged", "disposition") if key in source}
            row.update(destination)
            if "current_asset" not in row:
                item_id = row.get("item_id")
                item = items.get(item_id)
                asset = item.get("actual_uses", {}).get("current_use_asset") if isinstance(item, dict) else None
                if not isinstance(asset, str) or asset not in inputs:
                    raise EditorialDeltaError("legacy use has no unambiguous reviewed current asset")
                row["current_asset"] = asset
            ops = row.get("operations")
            if (not isinstance(ops, list) or (not ops and not (
                    isinstance(row.get("disposition"), str) and row["disposition"].strip()
                    and isinstance(row.get("source_key_sha256"), str)
                    and isinstance(row.get("raw_record_sha256"), str)))):
                raise EditorialDeltaError("reviewed destination has no operations")
            for op in ops:
                if not isinstance(op, dict):
                    raise EditorialDeltaError("reviewed use operation must be an object")
                old_absent = op.pop("before_absent", None)
                if old_absent is not None:
                    if old_absent is not True or op.get("op") != "add" or op.get("before") is not None:
                        raise EditorialDeltaError("legacy absent-key spelling conflicts with operation")
                    op["before"] = None
                    op["before_is_absent"] = True
                _operation(op, explicit=True)
            normalized.append(row)
            mappings.append({"source_row": index, "destination": position,
                             "current_asset": row["current_asset"], "current_line_1_based": row.get("current_line_1_based")})
    return {"rows": normalized, "physical_destinations": mappings, "original_rows": len(rows)}


def normalize_reviewed_astral_use_rows(
    chain: dict, baseline: dict, rows: Sequence[dict], rendering_keys: Mapping[str, str],
    *, naming_rows: Sequence[dict] | None = None,
) -> dict:
    """Route locked flat astral before/after records into exact current slots.

    This is a mechanical candidate adapter, not a source reading or acceptance.
    The complete original delta (including spans, reason and preservation
    limits) becomes a new current overlay; inherited payload/raw/history are
    untouched. PENDING keys remain unallocated for the single rendering outlet.
    Explicit naming_rows additionally inherit the locked use-review's complete
    source-key domain and change only the retained owner's four selection slots.
    The already-validated literary chain supplies its disposition; prose is not
    reclassified by a new keyword/acceptance parser here.
    """
    old_view, current_view = baseline["evidence_view"], baseline["current_view"]
    if not all(isinstance(view, PinnedEditorialView) for view in (old_view, current_view)):
        raise EditorialDeltaError("astral routing requires pinned original/current views")
    if (not isinstance(rows, (list, tuple)) or not isinstance(rendering_keys, Mapping)
            or any(not isinstance(item, str) or not isinstance(key, str)
                   or not key.startswith(f"PENDING:{item}:") or not key[len(f"PENDING:{item}:"):]
                   for item, key in rendering_keys.items())):
        raise EditorialDeltaError("astral routing needs original rows and unallocated rendering keys")
    locks, items = {}, {}
    for ref in chain["producer_input_files"]:
        name, digest = ref.get("path"), ref.get("sha256")
        if (not isinstance(name, str) or _relative(name).as_posix() != name or name in locks
                or not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest)):
            raise EditorialDeltaError("ambiguous/invalid astral reviewed input lock")
        locks[name] = digest.upper()
    for binding in baseline["item_bindings"]:
        item = binding["item_id"]
        if item in items:
            raise EditorialDeltaError("duplicate astral current item binding")
        items[item] = binding
    routes = {key: f"/association/{key}" for key in ("direct_item_ids", "linked_item_ids", "packages")}
    routes.update({key: f"/current_projection/{'item_id' if key == 'current_item_id' else key}"
                   for key in ("current_item_id", "standard_rendering_id", "selected_english_main",
                               "associated_item_ids", "associated_rendering_ids", "associated_english_mains")})
    originals = _factor_json_copy(list(rows))
    outputs = chain.get("effective_producer_outputs", chain.get("producer_outputs", []))
    delta_refs = [ref for ref in outputs if Path(ref["path"]).name == "exact-use-delta.jsonl"]
    evidence = chain.get("evidence_view")
    if len(delta_refs) != 1 or not isinstance(evidence, PinnedEditorialView):
        raise EditorialDeltaError("astral routing needs one locked exact-use output")
    delta_ref = delta_refs[0]
    delta_raw = evidence.read_bytes(delta_ref["path"])
    if _sha(delta_raw) != delta_ref["sha256"].upper():
        raise EditorialDeltaError("astral exact-use output differs from its lock")
    locked_rows = [_json(raw) for raw in delta_raw.splitlines()]
    if not _equal(originals, locked_rows):
        raise EditorialDeltaError("astral rows differ from the complete locked exact-use output")
    selected, seen, targets = [], set(), {}
    for row in originals:
        if not isinstance(row, dict):
            raise EditorialDeltaError("astral exact-use row must be an object")
        key, before, after = row.get("source_key_sha256"), row.get("before"), row.get("after")
        if (not isinstance(key, str) or not re.fullmatch(r"[A-F0-9]{64}", key) or key in seen
                or not isinstance(before, dict) or set(before) != set(routes)
                or not isinstance(after, dict) or set(after) != set(routes) | {"spans"}
                or not isinstance(row.get("anchor"), str)
                or not isinstance(row.get("critical_sha256"), str)
                or not re.fullmatch(r"[A-F0-9]{64}", row["critical_sha256"])
                or not isinstance(after["spans"], list) or not after["spans"]):
            raise EditorialDeltaError("invalid/duplicate astral source key or unsupported exact row shape")
        seen.add(key)
        for state in (before, after):
            for field in routes:
                value = state[field]
                if field in {"current_item_id", "standard_rendering_id", "selected_english_main"}:
                    valid = isinstance(value, str)
                else:
                    valid = isinstance(value, list) and all(isinstance(part, str) and part for part in value)
                if not valid:
                    raise EditorialDeltaError("invalid astral exact relation field")
            ids = state["associated_item_ids"]
            if (not ids or len(ids) != len(set(ids)) or len(ids) != len(state["associated_rendering_ids"])
                    or len(ids) != len(state["associated_english_mains"])
                    or state["current_item_id"] != (ids[0] if len(ids) == 1 else "")
                    or (len(ids) > 1 and (state["standard_rendering_id"] != "" or state["selected_english_main"] != ""))
                    or (len(ids) == 1 and (state["standard_rendering_id"] != state["associated_rendering_ids"][0]
                                          or state["selected_english_main"] != state["associated_english_mains"][0]))):
                raise EditorialDeltaError("astral singleton/associated relation conflicts")
        pending = {}
        for item, rendering in zip(after["associated_item_ids"], after["associated_rendering_ids"]):
            if item not in items:
                raise EditorialDeltaError("astral destination item is not in the current baseline")
            if rendering.startswith("PENDING:"):
                if rendering_keys.get(item) != rendering:
                    raise EditorialDeltaError("astral pending rendering differs from its original local key")
                pending[item] = rendering
            elif rendering != items[item]["item_record"].get("selected_rendering_id"):
                raise EditorialDeltaError("astral inherited rendering differs from the current item")
        destinations = set()
        for item in before["direct_item_ids"]:
            binding = items.get(item, {})
            use = binding.get("item_record", {}).get("actual_uses", {})
            name = use.get("current_use_asset")
            if key in use.get("source_key_sha256s", []):
                refs = [ref for ref in binding.get("bindings", [])
                        if ref.get("field") == "current_use_asset" and ref.get("path") == name]
                if (not isinstance(name, str) or name not in locks or Path(name).suffix != ".jsonl"
                        or len(refs) != 1):
                    raise EditorialDeltaError("astral current dependency lacks an exact reviewed asset binding")
                destinations.add(name)
        if len(destinations) != 1:
            raise EditorialDeltaError("astral source key has no unique current dependency asset")
        name = next(iter(destinations))
        targets.setdefault(name, set()).add(key)
        selected.append((row, name, pending))
    retained, review_rows, reviewed_domain = None, {}, {}
    if naming_rows is not None:
        if not isinstance(naming_rows, (list, tuple)) or not naming_rows:
            raise EditorialDeltaError("astral retained selections need original naming rows")
        naming_origins = {}
        for ref in outputs:
            if Path(ref["path"]).name != "exact-naming-delta.jsonl":
                continue
            raw = evidence.read_bytes(ref["path"])
            if _sha(raw) != ref["sha256"].upper():
                raise EditorialDeltaError("astral naming output differs from its lock")
            for line, content in enumerate(raw.splitlines(), 1):
                value = _json(content)
                naming_origins.setdefault(_encoded(value), []).append(
                    {"path": ref["path"], "sha256": ref["sha256"].upper(), "line_1_based": line})
        naming = {}
        for row in _factor_json_copy(list(naming_rows)):
            origins = naming_origins.get(_encoded(row), [])
            item = row.get("item_id") if isinstance(row, dict) else None
            if not isinstance(item, str) or item in naming or len(origins) != 1:
                raise EditorialDeltaError("astral naming row lacks one exact locked origin")
            naming[item] = (row, origins[0])
        owners = set(naming)
        for row in originals:
            owners.intersection_update(row["before"]["direct_item_ids"])
        if len(owners) != 1:
            raise EditorialDeltaError("astral retained uses lack one explicit original owner")
        owner = next(iter(owners))
        chosen, naming_origin = naming[owner]
        before, after = chosen.get("before", {}), chosen.get("after", {})
        if (not all(isinstance(value.get(key), str) and value[key] for value in (before, after)
                    for key in ("selected_rendering_id", "english_main"))
                or after["selected_rendering_id"] != rendering_keys.get(owner)):
            raise EditorialDeltaError("astral retained naming selection has no exact original local key")
        binding = items[owner]
        receipts = [receipt for package in baseline.get("package_responsibilities", [])
                    if package.get("batch_id") == binding.get("batch_id")
                    for receipt in package.get("receipts", []) if receipt.get("role") == "producer"]
        if len(receipts) != 1:
            raise EditorialDeltaError("astral original owner lacks one inherited producer reference")
        receipt = receipts[0]
        path, digest = receipt["output_path"], receipt["output_sha256"]
        if not isinstance(digest, str) or locks.get(path) != digest.upper():
            raise EditorialDeltaError("astral original owner producer differs from P's input lock")
        raw = old_view.read_bytes(path)
        if _sha(raw) != digest.upper():
            raise EditorialDeltaError("astral original owner producer bytes differ")
        document = _json(raw)
        original_items = [item for item in document.get("item_records", []) if item.get("item_id") == owner]
        if (document.get("batch_id") != binding.get("batch_id") or len(original_items) != 1
                or original_items[0].get("selected_rendering_id") != before["selected_rendering_id"]
                or binding["item_record"].get("selected_rendering_id") != before["selected_rendering_id"]):
            raise EditorialDeltaError("astral original/current owner identity or selection differs")
        uses = original_items[0].get("actual_uses", {})
        domain, asset = uses.get("source_key_sha256s"), uses.get("current_use_asset")
        current_uses = binding["item_record"].get("actual_uses", {})
        if (not isinstance(domain, list) or not domain or len(domain) != len(set(domain))
                or any(not isinstance(key, str) or not re.fullmatch(r"[A-F0-9]{64}", key) for key in domain)
                or current_uses.get("source_key_sha256s") != domain or current_uses.get("current_use_asset") != asset
                or set(targets) != {asset} or not seen <= set(domain)):
            raise EditorialDeltaError("astral original/current use domain differs")
        review_refs = [ref for ref in outputs if Path(ref["path"]).name == "actual-use-review.md"]
        reports = chain.get("reports", [])
        if len(review_refs) != 1 or len(reports) != 3 or owner not in chain.get("scope", []):
            raise EditorialDeltaError("astral complete use review/adjudication references are missing")
        review_ref = {key: review_refs[0][key] for key in ("path", "sha256")}
        adjudication_ref = {key: reports[2][key] for key in ("path", "sha256")}
        for ref in (review_ref, adjudication_ref):
            if _sha(evidence.read_bytes(ref["path"])) != ref["sha256"].upper():
                raise EditorialDeltaError("astral use review/adjudication bytes differ")
        for line, text in enumerate(evidence.read_bytes(review_ref["path"]).decode("utf-8-sig").splitlines(), 1):
            match = re.fullmatch(r"\|\s*(SU-[^|\s]+)\s*\|\s*([A-F0-9]{64})\s*\|(.+)\|\s*", text)
            if match:
                anchor, key, _ = match.groups()
                if key in review_rows:
                    raise EditorialDeltaError("astral use-review contains a duplicate source key")
                review_rows[key] = {"anchor": anchor, "origin": {**review_ref, "line_1_based": line}}
        if set(review_rows) != set(domain) or any(review_rows[row["source_key_sha256"]]["anchor"] != row["anchor"] for row in originals):
            raise EditorialDeltaError("astral complete use-review domain/anchors differ from original uses")
        reviewed_domain[asset] = domain
        targets[asset].update(domain)
        retained = {"item_id": owner, "naming": chosen, "origin": naming_origin, "asset": asset,
                    "keys": [key for key in domain if key not in seen], "adjudication_origin": adjudication_ref}
    # Only the already-frozen P input may supply text for the exact spans.
    paragraph_path = "build/manifests/paragraphs.jsonl"
    if paragraph_path not in locks:
        raise EditorialDeltaError("astral spans lack P's exact paragraph input lock")
    paragraph_raw = old_view.read_bytes(paragraph_path)
    if _sha(paragraph_raw) != locks[paragraph_path]:
        raise EditorialDeltaError("astral paragraph evidence differs from P's input lock")
    wanted_anchors, paragraphs = ({row["anchor"] for row in originals}
                                  | {row["anchor"] for row in review_rows.values()}), {}
    for raw in paragraph_raw.splitlines():
        paragraph = _json(raw)
        anchor = paragraph.get("paragraph_id") if isinstance(paragraph, dict) else None
        if anchor in wanted_anchors:
            if anchor in paragraphs:
                raise EditorialDeltaError("astral paragraph anchor is duplicated")
            paragraphs[anchor] = paragraph
    for row in originals:
        paragraph = paragraphs.get(row["anchor"], {})
        text = paragraph.get("zh_critical")
        if (not isinstance(text, str) or _sha(text.encode("utf-8")) != row["critical_sha256"]
                or paragraph.get("critical_sha256") != row["critical_sha256"]):
            raise EditorialDeltaError("astral source paragraph/critical SHA differs")
        spans = []
        for span in row["after"]["spans"]:
            if (not isinstance(span, dict) or type(span.get("start")) is not int or type(span.get("end")) is not int
                    or not 0 <= span["start"] < span["end"] <= len(text)
                    or text[span["start"]:span["end"]] != span.get("text")
                    or span.get("item_id") not in row["after"]["associated_item_ids"]
                    or any(span["start"] < end and start < span["end"] for start, end in spans)):
                raise EditorialDeltaError("astral span differs from exact source text or overlaps")
            position = row["after"]["associated_item_ids"].index(span["item_id"])
            if (span.get("english") != row["after"]["associated_english_mains"][position]
                    or ("rendering_id" in span and span["rendering_id"] != row["after"]["associated_rendering_ids"][position])):
                raise EditorialDeltaError("astral span conflicts with its exact current relation")
            spans.append((span["start"], span["end"]))
    cache, hashes = {}, {}
    for name, wanted in targets.items():
        old, current = old_view.read_bytes(name), current_view.read_bytes(name)
        if _sha(old) != locks[name]:
            raise EditorialDeltaError("astral original asset differs from P's input lock")
        hashes[name] = _sha(current)
        for binding in items.values():
            for ref in binding.get("bindings", []):
                if ref.get("field") == "current_use_asset" and ref.get("path") == name and ref.get("sha256") != hashes[name]:
                    raise EditorialDeltaError("astral current item dependency hash differs")
        current_lines, matches = current.splitlines(), {}
        for line, raw in enumerate(old.splitlines(), 1):
            record = _json(raw)
            key = record.get("association", {}).get("source_key_sha256") if isinstance(record, dict) else None
            if key not in wanted:
                continue
            if key in matches or line > len(current_lines) or raw != current_lines[line - 1]:
                raise EditorialDeltaError("astral source key is duplicated or its current record changed")
            matches[key] = (line, record)
        if set(matches) != wanted:
            raise EditorialDeltaError("astral source key is missing from its reviewed asset")
        if old != current:
            current_matches = {}
            for line, raw in enumerate(current_lines, 1):
                record = _json(raw)
                key = record.get("association", {}).get("source_key_sha256") if isinstance(record, dict) else None
                if key in wanted:
                    if key in current_matches or line != matches[key][0]:
                        raise EditorialDeltaError("astral source key is not unique at its current destination")
                    current_matches[key] = line
        cache[name] = matches
    normalized, mappings = [], []
    for index, (row, name, pending) in enumerate(selected):
        line, record = cache[name][row["source_key_sha256"]]
        projection = record.get("current_projection", {})
        if projection.get("payload", {}).get("source_record", {}).get("anchor") != row["anchor"]:
            raise EditorialDeltaError("astral current source anchor differs")
        identity = record.get("raw_source", {}).get("raw_record_sha256")
        if not isinstance(identity, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", identity):
            raise EditorialDeltaError("astral current record has no exact raw source identity")
        operations = [{"op": "replace", "pointer": pointer, "before": row["before"][key], "after": row["after"][key]}
                      for key, pointer in routes.items()]
        overlay = {"reviewed_delta": row, "rendering_local_keys": pending,
                   "origin": {"path": delta_ref["path"], "sha256": delta_ref["sha256"].upper(), "line_1_based": index + 1}}
        if retained:
            overlay.update(use_review_origin=review_rows[row["source_key_sha256"]]["origin"],
                           adjudication_origin=retained["adjudication_origin"])
        operations.append({"op": "add", "pointer": "/current_projection/current_reviewed_use", "before": None,
                           "before_is_absent": True, "after": overlay})
        for operation in operations:
            _check_operation(record, _operation(operation, explicit=True))
        normalized.append({"source_key_sha256": row["source_key_sha256"], "current_asset": name,
                           "current_line_1_based": line, "current_asset_sha256": hashes[name],
                           "raw_record_sha256": identity, "operations": operations})
        mappings.append({"source_row": index, "destination": 0, "current_asset": name, "current_line_1_based": line})
    if retained:
        owner, name, naming = retained["item_id"], retained["asset"], retained["naming"]
        before, after = naming["before"], naming["after"]
        selection = {"standard_rendering_id": (before["selected_rendering_id"], after["selected_rendering_id"]),
                     "selected_english_main": (before["english_main"], after["english_main"]),
                     "associated_rendering_ids": ([before["selected_rendering_id"]], [after["selected_rendering_id"]]),
                     "associated_english_mains": ([before["english_main"]], [after["english_main"]])}
        for key in retained["keys"]:
            line, record = cache[name][key]
            projection, association = record.get("current_projection", {}), record.get("association", {})
            anchor = review_rows[key]["anchor"]
            paragraph = paragraphs.get(anchor, {})
            text, critical = paragraph.get("zh_critical"), paragraph.get("critical_sha256")
            if (association.get("direct_item_ids") != [owner] or association.get("linked_item_ids") != [owner]
                    or projection.get("item_id") != owner or projection.get("associated_item_ids") != [owner]
                    or projection.get("payload", {}).get("source_record", {}).get("anchor") != anchor
                    or not isinstance(text, str) or _sha(text.encode("utf-8")) != critical):
                raise EditorialDeltaError("astral retained owner/source identity differs")
            identity = record.get("raw_source", {}).get("raw_record_sha256")
            if not isinstance(identity, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", identity):
                raise EditorialDeltaError("astral retained record lacks raw source identity")
            operations = [{"op": "replace", "pointer": f"/current_projection/{field}", "before": values[0], "after": values[1]}
                          for field, values in selection.items()]
            overlay = {"reviewed_naming": naming, "origin": retained["origin"], "rendering_local_keys": {owner: after["selected_rendering_id"]},
                       "source_key_sha256": key, "use_review_origin": review_rows[key]["origin"],
                       "adjudication_origin": retained["adjudication_origin"],
                       "source_paragraph": {"path": paragraph_path, "sha256": locks[paragraph_path], "paragraph_id": anchor, "critical_sha256": critical}}
            operations.append({"op": "add", "pointer": "/current_projection/current_reviewed_use", "before": None,
                               "before_is_absent": True, "after": overlay})
            for operation in operations:
                _check_operation(record, _operation(operation, explicit=True))
            normalized.append({"source_key_sha256": key, "current_asset": name, "current_line_1_based": line,
                               "current_asset_sha256": hashes[name], "raw_record_sha256": identity, "operations": operations})
            mappings.append({"source_key_sha256": key, "naming_origin": retained["origin"],
                             "destination": 0, "current_asset": name, "current_line_1_based": line})
    item_keys = {}
    for row, name, _ in selected:
        for item in row["after"]["associated_item_ids"]:
            item_keys.setdefault(item, {}).setdefault(name, set()).add(row["source_key_sha256"])
        for item in row["before"]["associated_item_ids"]:
            item_keys.setdefault(item, {}).setdefault(name, set())
    if retained:
        item_keys.setdefault(retained["item_id"], {})[retained["asset"]].update(retained["keys"])
    item_use_bindings = []
    for item, assets in sorted(item_keys.items()):
        if item not in items:
            raise EditorialDeltaError("astral previous use owner is absent from the current baseline")
        overlays = []
        for asset, keys in sorted(assets.items()):
            domain = reviewed_domain.get(asset, [row["source_key_sha256"] for row, name, _ in selected if name == asset])
            overlays.append({"current_asset": asset, "source_key_sha256s": [key for key in domain if key in keys],
                             "reviewed_source_key_sha256s": list(domain)})
        item_use_bindings.append({"item_id": item, "current_reviewed_use_assets": overlays,
                                  "original_actual_uses": copy.deepcopy(items[item]["item_record"].get("actual_uses", {}))})
    return {"kind": "reviewed-astral-current-use-candidate", "formal_acceptance": False, "publishable": False,
            "rows": normalized, "physical_destinations": mappings, "current_hashes": hashes,
            "original_rows": len(originals), "reviewed_rows": originals,
            "retained_rows": len(retained["keys"]) if retained else 0, "item_use_bindings": item_use_bindings}


def rebase_legacy_current_use_rows(original_view: PinnedEditorialView, current_view: PinnedEditorialView,
                                   rows: Sequence[dict], input_files: Sequence[dict]) -> dict:
    """Reuse P's exact source identity while re-locking unchanged current rows.

    Whole physical files may already contain another package's changes. A
    touched complete record must still equal its reviewed predecessor here;
    real same-record conflicts are not silently decided by a mechanical merge.
    """
    locks = {ref["path"]: ref["sha256"] for ref in input_files}
    snapshots, hashes, rebased = {}, {}, []
    for source in rows:
        row = copy.deepcopy(source)
        name, line = row.get("current_asset"), row.get("current_line_1_based")
        if (not isinstance(name, str) or _relative(name).as_posix() != name
                or type(line) is not int or line < 1 or name not in locks):
            raise EditorialDeltaError("current-use destination lacks an exact reviewed asset/line lock")
        if name not in snapshots:
            old, current = original_view.read_bytes(name), current_view.read_bytes(name)
            if not isinstance(locks[name], str) or _sha(old) != locks[name].upper():
                raise EditorialDeltaError("original current-use asset differs from P's reviewed input")
            snapshots[name] = (old.splitlines(), current.splitlines())
            hashes[name] = _sha(current)
        old_lines, current_lines = snapshots[name]
        if line > len(old_lines) or line > len(current_lines):
            raise EditorialDeltaError("current-use record is absent")
        old_raw, current_raw = old_lines[line - 1], current_lines[line - 1]
        if old_raw != current_raw:
            raise EditorialDeltaError("current-use record changed since its original review")
        record = _json(old_raw)
        raw_source = record.get("raw_source") if isinstance(record, dict) else None
        identity = raw_source.get("raw_record_sha256") if isinstance(raw_source, dict) else _sha(old_raw)
        expected = row.get("raw_record_sha256")
        if (not isinstance(expected, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", expected)
                or not isinstance(identity, str) or identity.upper() != expected.upper()):
            raise EditorialDeltaError("reviewed use raw source identity differs")
        source_key = row.get("source_key_sha256")
        if source_key is not None and record.get("association", {}).get("source_key_sha256") != source_key:
            raise EditorialDeltaError("reviewed use association identity differs")
        for operation in row.get("operations", []):
            op = _operation(operation, explicit=True)
            if op["tokens"][0] == "raw_source":
                raise EditorialDeltaError("current-use edits cannot rewrite raw provenance")
            _check_operation(record, op)
        row["current_asset_sha256"] = hashes[name]
        rebased.append(row)
    return {"rows": rebased, "current_hashes": hashes}


def rebase_legacy_current_rows(
    original_view: PinnedEditorialView, current_view: PinnedEditorialView,
    field_rows: Sequence[dict], carrier_rows: Sequence[dict], input_files: Sequence[dict],
) -> dict:
    """Re-lock unchanged TSV/carrier rows against a pinned current file version.

    This mechanical helper grants no acceptance and never consumes an already
    applied after as success. Historical packet rows remain unchanged. The
    caller establishes the real review chain and verifies its views before CAS.
    """
    if not isinstance(original_view, PinnedEditorialView) or not isinstance(current_view, PinnedEditorialView):
        raise EditorialDeltaError("legacy rebase requires pinned original and current views")
    if any(not isinstance(rows, (list, tuple)) for rows in (field_rows, carrier_rows, input_files)):
        raise EditorialDeltaError("legacy rebase requires explicit row/input sequences")
    fields, carriers, inputs = (_factor_json_copy(list(rows)) for rows in (field_rows, carrier_rows, input_files))
    locks, spelling = {}, {}
    for ref in inputs:
        if not isinstance(ref, dict) or not {"path", "sha256"} <= ref.keys():
            raise EditorialDeltaError("malformed reviewed input lock")
        name, digest = ref["path"], ref["sha256"]
        if (not isinstance(name, str) or _relative(name).as_posix() != name
                or not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest)
                or name.casefold() in spelling):
            raise EditorialDeltaError("ambiguous/invalid reviewed input lock")
        locks[name], spelling[name.casefold()] = ref, name
    raw_cache, table_cache, current_hashes, mappings = {}, {}, {}, []

    def snapshots(name, inline_hash, suffix):
        if not isinstance(name, str) or _relative(name).as_posix() != name or Path(name).suffix != suffix:
            raise EditorialDeltaError("legacy rebase target must be a canonical typed path")
        inherited = locks.get(name, {})
        expected = inherited.get("sha256") if inline_hash is None else inline_hash
        if not isinstance(expected, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", expected):
            raise EditorialDeltaError("legacy rebase needs a reviewed whole-file SHA256")
        if inherited and expected.upper() != inherited["sha256"].upper():
            raise EditorialDeltaError("packet and reviewed input hashes disagree")
        if name not in raw_cache:
            raw_cache[name] = (original_view.read_bytes(name), current_view.read_bytes(name))
        old, current = raw_cache[name]
        if _sha(old) != expected.upper():
            raise EditorialDeltaError("original file differs from reviewed whole-file lock")
        if "bytes" in inherited and (type(inherited["bytes"]) is not int or len(old) != inherited["bytes"]):
            raise EditorialDeltaError("original file differs from reviewed byte count")
        current_hashes[name] = _sha(current)
        return old, current

    def table(raw):
        try:
            lines, records, start = raw.splitlines(keepends=True), [], 0
            reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True)
            for values in reader:
                records.append((values, b"".join(lines[start:reader.line_num])))
                start = reader.line_num
        except (UnicodeError, csv.Error) as exc:
            raise EditorialDeltaError("invalid legacy rebase TSV") from exc
        if (not records or not records[0][0] or len(set(records[0][0])) != len(records[0][0])
                or any(len(values) != len(records[0][0]) for values, _ in records)):
            raise EditorialDeltaError("invalid/duplicate TSV header or row width")
        return records[0][0], records[1:]

    def record_mapping(kind, index, original, name, old, row_bytes):
        mappings.append({"kind": kind, "index": index, "original_row": original,
                         "original_file_sha256": _sha(old), "current_file_sha256": current_hashes[name],
                         "unchanged_target_row_sha256": _sha(row_bytes)})

    rebased_fields, rebased_carriers = [], []
    for index, row in enumerate(fields):
        required = {"item_id", "table", "row_key", "field", "before", "after"}
        if (not isinstance(row, dict) or not required <= row.keys()
                or row.keys() - required - {"table_sha256", "op", "before_is_absent"}
                or not isinstance(row["item_id"], str) or not row["item_id"].strip()):
            raise EditorialDeltaError("legacy rebase supports only explicit TSV field rows")
        name = row["table"]
        old, current = snapshots(name, row.get("table_sha256"), ".tsv")
        if name not in table_cache:
            table_cache[name] = table(old), table(current)
        (header, old_rows), (current_header, current_rows) = table_cache[name]
        key = row["row_key"]
        if (header != current_header or not isinstance(key, dict) or not key
                or any(k not in header or not isinstance(v, str) for k, v in key.items())
                or not isinstance(row["field"], str) or row["field"] not in header or row["field"] in key
                or not isinstance(row["before"], str) or not isinstance(row["after"], str)
                or row.get("op", "replace") != "replace" or row.get("before_is_absent", False) is not False):
            raise EditorialDeltaError("invalid TSV selector/field/value or changed header")
        selected = []
        for records in (old_rows, current_rows):
            matches = [(values, raw) for values, raw in records
                       if all(values[header.index(k)] == value for k, value in key.items())]
            if len(matches) != 1:
                raise EditorialDeltaError("TSV row_key must match one original and one current row")
            selected.append(matches[0])
        (values, old_row), (_, current_row) = selected
        if values[header.index(row["field"])] != row["before"]:
            raise EditorialDeltaError("original TSV before mismatch")
        if current_row != old_row:
            raise EditorialDeltaError("current TSV target row changed; rebase conflict")
        rebased_fields.append({**copy.deepcopy(row), "table_sha256": current_hashes[name]})
        record_mapping("field_rows", index, row, name, old, old_row)

    for index, row in enumerate(carriers):
        required = {"item_id", "asset", "line_1_based", "raw_line_sha256", "pointer", "before", "after"}
        if (not isinstance(row, dict) or not required <= row.keys()
                or row.keys() - required - {"asset_sha256", "before_is_absent"}
                or not isinstance(row["item_id"], str) or not row["item_id"].strip()):
            raise EditorialDeltaError("legacy rebase supports only explicit carrier rows")
        name = row["asset"]
        old, current = snapshots(name, row.get("asset_sha256"), ".jsonl")
        old_lines, current_lines = old.splitlines(keepends=True), current.splitlines(keepends=True)
        line, expected = row["line_1_based"], row["raw_line_sha256"]
        if type(line) is not int or not 1 <= line <= min(len(old_lines), len(current_lines)):
            raise EditorialDeltaError("carrier line is missing from original/current file")
        old_row, current_row = old_lines[line - 1], current_lines[line - 1]
        if (not isinstance(expected, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", expected)
                or _sha(old_row.rstrip(b"\r\n")) != expected.upper()):
            raise EditorialDeltaError("original carrier raw line SHA256 mismatch")
        operation = _operation(row)
        if operation["tokens"][0] == "raw_source":
            raise EditorialDeltaError("raw_source provenance cannot be rebased")
        _check_operation(_json(old_row), operation)
        if current_row != old_row:
            raise EditorialDeltaError("current carrier target row changed; rebase conflict")
        rebased_carriers.append({**copy.deepcopy(row), "asset_sha256": current_hashes[name]})
        record_mapping("carrier_rows", index, row, name, old, old_row)
    return {"kind": "legacy-current-row-rebase", "formal_acceptance": False,
            "field_rows": rebased_fields, "carrier_rows": rebased_carriers,
            "current_hashes": current_hashes, "original_mappings": mappings}


def allocate_rendering_rows(
    table_bytes: bytes, proposals: Sequence[dict], current_selections: Mapping[str, dict],
) -> dict:
    """Plan IDs and current table markers only; no I/O or literary acceptance.

    ``current_selections`` maps each affected existing item to its exact old
    selected_rendering_id and complete candidate_ids. Proposals use existing
    candidate columns plus a local_key and optional historical selected ID.
    Missing literary columns remain empty; callers retain the complete source
    candidate and authenticate its responsibility and application semantics.

    ``entries`` contains independent old row/raw-byte pairs, before demotion;
    ``rendering_rows`` contains the complete final table. No input is mutated.
    Approved here means the sole current table selection, never a new receipt.
    """
    if __package__:
        from .novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS
    else:
        from novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS
    if (not isinstance(table_bytes, bytes) or not isinstance(proposals, (list, tuple))
            or not isinstance(current_selections, Mapping)):
        raise EditorialDeltaError("rendering allocation requires table bytes, proposals and exact current selections")
    schema = NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]
    try:
        lines = table_bytes.splitlines(keepends=True)
        reader = csv.reader(io.StringIO(table_bytes.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True)
        parsed, start = [], 0
        for values in reader:
            parsed.append((values, b"".join(lines[start:reader.line_num])))
            start = reader.line_num
    except (UnicodeError, csv.Error) as exc:
        raise EditorialDeltaError("invalid rendering allocation TSV") from exc
    if not parsed or parsed[0][0] != list(schema) or any(len(row) != len(schema) for row, _ in parsed):
        raise EditorialDeltaError("rendering allocation TSV header/width mismatch")
    entries = [(dict(zip(schema, values)), raw) for values, raw in parsed[1:]]
    rendering_rows, numbers = {}, []
    for row, _ in entries:
        rid = row["rendering_id"]
        if not re.fullmatch(r"REND-[0-9]{6}", rid) or rid in rendering_rows:
            raise EditorialDeltaError("current rendering IDs are malformed or duplicated")
        rendering_rows[rid] = copy.deepcopy(row)
        numbers.append(int(rid[5:]))
    next_number = max(numbers, default=0)
    allowed = set(schema) - {"rendering_id"} | {"local_key", "historical_selected_rendering_id", "competitive_alternatives"}
    seen_keys, seen_items = set(), set()
    for proposal in proposals:
        if (not isinstance(proposal, dict) or set(proposal) - allowed
                or any(not isinstance(value, str) for value in proposal.values())
                or not all(proposal.get(key) for key in ("local_key", "item_id", "english_form", "strategy"))
                or proposal.get("status") != "proposed" or proposal.get("review_receipt_id", "") != ""
                or proposal["local_key"] in seen_keys or proposal["item_id"] in seen_items):
            raise EditorialDeltaError("unsupported or duplicate rendering candidate")
        seen_keys.add(proposal["local_key"])
        seen_items.add(proposal["item_id"])
    allocations, changes, changed_ids = {}, [], set()
    for proposal in sorted(proposals, key=lambda row: row["local_key"]):
        item_id = proposal["item_id"]
        selection = current_selections.get(item_id)
        current_ids = [row["rendering_id"] for row, _ in entries if row["item_id"] == item_id]
        approved = [rid for rid in current_ids if rendering_rows[rid]["status"] == "approved"]
        if (not isinstance(selection, dict) or set(selection) != {"selected_rendering_id", "candidate_ids"}
                or not isinstance(selection["selected_rendering_id"], str)
                or not isinstance(selection["candidate_ids"], list)
                or any(not isinstance(rid, str) for rid in selection["candidate_ids"])
                or len(selection["candidate_ids"]) != len(current_ids)
                or set(selection["candidate_ids"]) != set(current_ids)
                or approved != [selection["selected_rendering_id"]]):
            raise EditorialDeltaError("rendering allocation differs from the complete current item selection")
        old_id = proposal.get("historical_selected_rendering_id", selection["selected_rendering_id"])
        if old_id != selection["selected_rendering_id"]:
            raise EditorialDeltaError("rendering candidate differs from its exact selected predecessor")
        next_number += 1
        if next_number > 999999:
            raise EditorialDeltaError("six-digit rendering ID space is exhausted")
        new_id = f"REND-{next_number:06d}"
        new = {key: proposal.get(key, "") for key in schema}
        new.update(rendering_id=new_id, status="approved", review_receipt_id="")
        rendering_rows[old_id]["status"] = "shortlisted"
        rendering_rows[new_id] = new
        allocations[proposal["local_key"]] = new_id
        changed_ids.add(old_id)
        changes.append({"item_id": item_id, "local_key": proposal["local_key"],
                        "historical_selected_rendering_id": old_id, "rendering_id": new_id})

    def line(row):
        stream = io.StringIO(newline="")
        csv.writer(stream, delimiter="\t", lineterminator="\n").writerow([row[key] for key in schema])
        return stream.getvalue().encode("utf-8")

    output = table_bytes
    if proposals:
        output = parsed[0][1] + b"".join(
            line(rendering_rows[row["rendering_id"]]) if row["rendering_id"] in changed_ids else raw
            for row, raw in entries)
        if output and not output.endswith((b"\r", b"\n")):
            output += b"\n"
        output += b"".join(line(rendering_rows[allocations[key]]) for key in sorted(allocations))
    return {"table_bytes": output, "allocations": allocations, "rendering_rows": rendering_rows,
            "entries": entries, "changes": changes}


def project_reviewed_rendering_candidates(
    current_view: PinnedEditorialView, item_bindings: Sequence[dict],
    proposed_rows: Sequence[dict], chain: dict, *,
    current_files: Mapping[str, bytes] | None = None, proposed_path: str | None = None,
    precedent_rows: Sequence[dict] = (),
) -> dict:
    """Materialize already-reviewed local rendering keys, without acceptance.

    Call after the exact field/carrier edits. Inputs and historical evidence are
    never changed; the caller authenticates the P/C/A chain and publishes the
    complete combination. ``approved`` below is the legacy table's current
    selection marker, not a new receipt or adjudication. Missing literary
    columns stay empty, and no old package reviewer is assigned to a new row.

    Only explicit current selectors, handoff fields and use-item relations
    are projected. Inherited chains, effective_sources, frozen_P_payloads and
    arbitrary nested strings remain original evidence, not replacement targets.
    Additional legacy candidates use {row, origin: {path, sha256, pointer OR
    line_1_based}, item_id}. The row is the exact original object, not a new
    literary normalization. A missing child item_id is read from its enclosing
    locked item. ENPR aliases below are finite mechanical column mappings;
    complete original records and source-local keys remain alongside the IDs.
    A JSONL naming candidate also carries the exact outer local_key and both
    physical line_1_based and /after/candidate; neither locator is discarded.
    """
    if __package__:
        from .novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS, TERMBASE_TABLE_SCHEMAS
    else:
        from novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS, TERMBASE_TABLE_SCHEMAS
    if not isinstance(current_view, PinnedEditorialView) or not isinstance(chain, dict):
        raise EditorialDeltaError("rendering projection requires pinned current inputs and chain references")
    evidence = chain.get("evidence_view")
    identities, reports, scope = (chain.get(key) for key in ("recorded_task_ids", "reports", "scope"))
    if (not isinstance(evidence, PinnedEditorialView) or not isinstance(identities, list)
            or len(identities) != 3 or any(not isinstance(value, str)
                or not _governance.is_canonical_codex_task_id(value) for value in identities)
            or len(set(identities)) != 3 or not isinstance(reports, list) or len(reports) != 3
            or not isinstance(scope, list) or any(not isinstance(value, str) for value in scope)
            or len(set(scope)) != len(scope)):
        raise EditorialDeltaError("rendering projection needs three distinct recorded roles and exact scope")

    def locked(ref):
        if (not isinstance(ref, dict) or not {"path", "sha256"} <= ref.keys()
                or not isinstance(ref["path"], str) or _relative(ref["path"]).as_posix() != ref["path"]
                or not isinstance(ref["sha256"], str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", ref["sha256"])):
            raise EditorialDeltaError("rendering chain has an invalid output reference")
        raw = evidence.read_bytes(ref["path"])
        if _sha(raw) != ref["sha256"].upper() or ("bytes" in ref and
                (type(ref["bytes"]) is not int or ref["bytes"] != len(raw))):
            raise EditorialDeltaError("rendering chain output differs from its exact lock")
        return raw

    for ref in reports:
        locked(ref)
    if len({ref["path"] for ref in reports}) != 3:
        raise EditorialDeltaError("rendering chain reports must be distinct")
    if any(not isinstance(rows, (list, tuple)) for rows in (item_bindings, proposed_rows, precedent_rows)):
        raise EditorialDeltaError("rendering projection requires complete item/candidate sequences")
    items, proposals = _factor_json_copy(list(item_bindings)), _factor_json_copy(list(proposed_rows))
    if current_files is not None and not isinstance(current_files, Mapping):
        raise EditorialDeltaError("current replacements must be an explicit path-to-bytes mapping")
    files = dict(current_files or {})
    spellings = set()
    for name, raw in files.items():
        if (not isinstance(name, str) or _relative(name).as_posix() != name
                or name.casefold() in spellings or not isinstance(raw, bytes)):
            raise EditorialDeltaError("current replacements require unique canonical paths and bytes")
        spellings.add(name.casefold())
    by_item = {}
    for binding in items:
        if (not isinstance(binding, dict) or not isinstance(binding.get("item_id"), str)
                or binding["item_id"] in by_item or not isinstance(binding.get("item_record"), dict)
                or binding["item_record"].get("item_id") != binding["item_id"]
                or not isinstance(binding.get("bindings"), list)):
            raise EditorialDeltaError("complete current items have an ambiguous identity")
        by_item[binding["item_id"]] = binding
    if not proposals and not precedent_rows:
        return {"kind": "reviewed-rendering-candidate-projection", "candidate_only": True,
                "formal_acceptance": False, "publishable": False, "parent_version_id": current_view.version_id,
                "item_bindings": items, "files": files, "allocations": {}, "rendering_changes": [],
                "precedent_allocations": {}, "precedent_changes": []}
    refs = chain.get("producer_outputs")
    if not isinstance(refs, list):
        raise EditorialDeltaError("rendering candidates need their original locked producer output")
    documents, naming_contexts = {}, {}

    def normalize(rows, *, direct=False):
        normalized, origins, originals = [], {}, {}
        if direct and rows and all(isinstance(row, dict) and "row" not in row for row in rows):
            candidates = [ref for ref in refs if isinstance(ref, dict) and
                          (ref.get("path") == proposed_path if proposed_path is not None
                           else isinstance(ref.get("path"), str) and Path(ref["path"]).suffix == ".jsonl")]
            matches = []
            for ref in candidates:
                raw = locked(ref)
                if _equal([_json(line) for line in raw.splitlines() if line.strip()], rows):
                    matches.append((ref, [index + 1 for index, line in enumerate(raw.splitlines()) if line.strip()]))
            if len(matches) != 1:
                raise EditorialDeltaError("proposed rows must equal one complete locked producer payload")
            for index, row in enumerate(rows):
                key = row.get("local_key")
                if not isinstance(key, str) or not key or key in origins:
                    raise EditorialDeltaError("missing/duplicate original candidate key")
                normalized.append(_factor_json_copy(row))
                origins[key] = {**_factor_json_copy(matches[0][0]), "line_1_based": matches[0][1][index]}
                originals[key] = _factor_json_copy(row)
            return normalized, origins, originals
        for envelope in rows:
            if (not isinstance(envelope, dict)
                    or set(envelope) not in ({"row", "origin", "item_id"}, {"row", "origin", "item_id", "local_key"})):
                raise EditorialDeltaError("candidate envelope requires original row, origin and item_id")
            row, origin, item_id = (envelope[key] for key in ("row", "origin", "item_id"))
            nested_naming = "local_key" in envelope
            if (not isinstance(row, dict) or not isinstance(origin, dict)
                    or (set(origin) != {"path", "sha256", "line_1_based", "pointer"} if nested_naming else
                        set(origin) not in ({"path", "sha256", "pointer"}, {"path", "sha256", "line_1_based"}))
                    or (nested_naming and (not direct or origin.get("pointer") != "/after/candidate"))
                    or not isinstance(item_id, str) or item_id not in by_item or item_id not in scope):
                raise EditorialDeltaError("candidate envelope has an invalid exact selector or item")
            matches = [ref for ref in refs if isinstance(ref, dict) and ref.get("path") == origin["path"]]
            if len(matches) != 1 or origin["sha256"] != matches[0].get("sha256"):
                raise EditorialDeltaError("candidate origin is not one exact locked producer output")
            raw = locked(origin)
            parent, enclosing = None, None
            if nested_naming:
                line, lines = origin["line_1_based"], raw.splitlines()
                if type(line) is not int or not 1 <= line <= len(lines):
                    raise EditorialDeltaError("candidate origin line is out of range")
                enclosing = _json(lines[line - 1])
                tokens = _tokens(origin["pointer"])
                parent = _parent(enclosing, tokens)
                selected = _member(parent, tokens[-1])
            elif "pointer" in origin:
                if origin["path"] not in documents:
                    documents[origin["path"]] = _json(raw)
                tokens = _tokens(origin["pointer"])
                parent = _parent(documents[origin["path"]], tokens)
                selected = _member(parent, tokens[-1])
            else:
                line, lines = origin["line_1_based"], raw.splitlines()
                if type(line) is not int or not 1 <= line <= len(lines):
                    raise EditorialDeltaError("candidate origin line is out of range")
                selected = _json(lines[line - 1])
            if not _equal(selected, row):
                raise EditorialDeltaError("candidate row differs from its locked selector")
            owner = (enclosing.get("item_id") if isinstance(enclosing, dict) else
                     row.get("item_id", parent.get("item_id") if isinstance(parent, dict) else None))
            if owner != item_id:
                raise EditorialDeltaError("candidate item does not match its original enclosing owner")
            key = envelope["local_key"] if nested_naming else row.get("local_key")
            if not isinstance(key, str) or not key or key in origins:
                raise EditorialDeltaError("missing/duplicate original candidate key")
            value = {**_factor_json_copy(row), "item_id": item_id}
            if nested_naming:
                literary_fields = {"english_form", "strategy", "register", "semantic_review", "ecological_review",
                    "phonology_review", "morphology_review", "false_association_review", "derivatives", "notes"}
                before = enclosing.get("before")
                if (set(row) != literary_fields or not isinstance(before, dict)
                        or not isinstance(before.get("selected_rendering_id"), str)
                        or not re.fullmatch(r"REND-[0-9]{6}", before["selected_rendering_id"])
                        or not key.startswith(f"PENDING:{item_id}:") or not key[len(f"PENDING:{item_id}:"):]
                        or parent.get("selected_rendering_id") != key or parent.get("english_main") != row["english_form"]):
                    raise EditorialDeltaError("nested naming candidate differs from its explicit local selection")
                # These are mechanical context columns, never additions to the
                # frozen ten-field literary candidate retained in originals.
                value.update(local_key=key, status="proposed", historical_selected_rendering_id=before["selected_rendering_id"])
                naming_contexts[key] = _factor_json_copy(enclosing)
            normalized.append(value)
            origins[key], originals[key] = _factor_json_copy(origin), _factor_json_copy(row)
        return normalized, origins, originals

    proposals, proposal_origins, original_proposals = normalize(proposals, direct=True)
    precedents, precedent_origins, original_precedents = normalize(_factor_json_copy(list(precedent_rows)))

    def source_locator(origin):
        return (origin["path"] + (":" + str(origin["line_1_based"]) if "line_1_based" in origin else "")
                + ("#" + origin["pointer"] if "pointer" in origin else ""))

    def read(name):
        return files[name] if name in files else current_view.read_bytes(name)

    def table(name, schema):
        raw = read(name)
        try:
            lines = raw.splitlines(keepends=True)
            reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True)
            entries, start = [], 0
            for values in reader:
                entries.append((values, b"".join(lines[start:reader.line_num])))
                start = reader.line_num
        except (UnicodeError, csv.Error) as exc:
            raise EditorialDeltaError("invalid rendering projection TSV") from exc
        if not entries or entries[0][0] != list(schema) or any(len(values) != len(schema) for values, _ in entries):
            raise EditorialDeltaError("rendering projection TSV header/width mismatch")
        return entries[0][1], [(dict(zip(schema, values)), original) for values, original in entries[1:]]

    rendering_path = "data/nomenclature/rendering-candidates.tsv"
    schema = NOMENCLATURE_TABLE_SCHEMAS["rendering-candidates"]
    _, entries = table(rendering_path, schema)
    current_selections = {}
    for proposal in proposals:
        if (not isinstance(proposal, dict) or not isinstance(proposal.get("item_id"), str)
                or proposal["item_id"] not in by_item or proposal["item_id"] not in scope):
            raise EditorialDeltaError("out-of-scope rendering candidate")
        item_id = proposal["item_id"]
        item = by_item[item_id]["item_record"]
        design = item.get("n3_rendering_design")
        approved = [row["rendering_id"] for row, _ in entries
                    if row["item_id"] == item_id and row["status"] == "approved"]
        selected_id = item.get("selected_rendering_id")
        # The already-supported legacy null transition is still checked below
        # against its actual local-key declarations before this plan is used.
        if selected_id is None and len(approved) == 1:
            selected_id = approved[0]
        current_selections[item_id] = {"selected_rendering_id": selected_id,
                                      "candidate_ids": design.get("candidate_ids") if isinstance(design, dict) else None}
    allocation = allocate_rendering_rows(read(rendering_path), proposals, current_selections)
    entries = allocation["entries"]
    # Do not expose planned demotions to the original predecessor checks.
    rendering_rows = {row["rendering_id"]: copy.deepcopy(row) for row, _ in entries}
    allocations, changes, carrier_cache = allocation["allocations"], [], {}
    owner_tables = {}
    for proposal in sorted(proposals, key=lambda row: row["local_key"]):
        item_id = proposal["item_id"]
        item = by_item[item_id]["item_record"]
        design, projection = item.get("n3_rendering_design"), item.get("exact_current_projection")
        selection = projection.get("selection") if isinstance(projection, dict) else None
        current_ids = [row["rendering_id"] for row, _ in entries if row["item_id"] == item_id]
        approved = [rid for rid in current_ids if rendering_rows[rid]["status"] == "approved"]
        old_id = proposal.get("historical_selected_rendering_id", approved[0] if len(approved) == 1 else None)
        old = rendering_rows.get(old_id)
        local_key = proposal["local_key"]
        transition_keys = []
        if isinstance(selection, dict) and "current_local_candidate_key" in selection:
            transition_keys.append(selection["current_local_candidate_key"])
        if isinstance(design, dict):
            for field, key in (("current_cultural_transfer", "current_local_key"),
                               ("current_literary_successor", "local_candidate_key"),
                               ("cultural_transfer_successor", "current_candidate_local_key")):
                value = design.get(field)
                if isinstance(value, dict) and key in value:
                    transition_keys.append(value[key])
        def selected(value):
            return value == old_id or (value is None and bool(transition_keys)
                                       and all(key == local_key for key in transition_keys))
        if (old is None or old["item_id"] != item_id or old["status"] != "approved"
                or not selected(item.get("selected_rendering_id")) or not isinstance(design, dict)
                or not selected(design.get("selected_rendering_id")) or not isinstance(design.get("candidate_ids"), list)
                or len(design["candidate_ids"]) != len(current_ids) or set(design["candidate_ids"]) != set(current_ids)
                or not isinstance(selection, dict) or not selected(selection.get("rendering_id"))
                or selection.get("item_id") != item_id
                or approved != [old_id] or any(key != local_key for key in transition_keys)):
            raise EditorialDeltaError("current rendering selection conflicts with the reviewed predecessor")
        # Literary English/strategy/owner changes must already have arrived via
        # their exact reviewed deltas; allocating an ID does not invent them.
        if (selection.get("english_main") != proposal["english_form"]
                or selection.get("raw_selected_expression") != proposal["english_form"]
                or item.get("n4_system_review", {}).get("canonical_rendering") != proposal["english_form"]):
            raise EditorialDeltaError("reviewed current English fields must be applied before ID projection")
        successor = design.get("cultural_transfer_successor", {})
        if (not isinstance(successor, dict) or ("current_candidate_local_key" in successor
                and successor["current_candidate_local_key"] != proposal["local_key"])):
            raise EditorialDeltaError("current design points at another reviewed local candidate")
        promotion = projection.get("promotion", {})
        owner_rows = promotion.get("owner_rows")
        if not isinstance(owner_rows, list) or not owner_rows:
            raise EditorialDeltaError("rendering projection lacks explicit current owner rows")
        context = naming_contexts.get(local_key, {})
        alias_id = context.get("before", {}).get("alias_id")
        if alias_id is not None:
            owner_id = context.get("owner_id")
            aliases = promotion.get("matching_alias_rows")
            if (not isinstance(alias_id, str) or not re.fullmatch(r"ALIAS-[0-9]+", alias_id)
                    or not isinstance(owner_id, str) or not owner_id
                    or context.get("after", {}).get("alias_en_alias") != proposal["english_form"]
                    or promotion.get("owner_id") != owner_id or promotion.get("owner_table") != "entities"
                    or selection.get("standard_owner_id") != owner_id or not isinstance(aliases, list)
                    or len(owner_rows) != 1 or not isinstance(owner_rows[0], dict)
                    or owner_rows[0].get("entity_id") != owner_id):
                raise EditorialDeltaError("reviewed alias lacks its explicit current owner relation")
            matched = [row for row in aliases if isinstance(row, dict) and row.get("alias_id") == alias_id]
            if (len(matched) != 1 or matched[0].get("entity_id") != owner_id
                    or matched[0].get("en_alias") != proposal["english_form"]):
                raise EditorialDeltaError("current alias projection differs from its reviewed selection")
            if "aliases" not in owner_tables:
                _, alias_entries = table("data/termbase/aliases.tsv", TERMBASE_TABLE_SCHEMAS["aliases"])
                owner_tables["aliases"] = [row for row, _ in alias_entries]
            table_alias = [row for row in owner_tables["aliases"] if row["alias_id"] == alias_id]
            if len(table_alias) != 1 or table_alias[0] != matched[0]:
                raise EditorialDeltaError("current alias table differs from its exact projection")
        for owner in owner_rows:
            if not isinstance(owner, dict):
                raise EditorialDeltaError("current owner projection must contain explicit rows")
            keys = [key for key in ("entity_id", "term_id") if key in owner]
            if len(keys) != 1 or (alias_id is None and owner.get("en_preferred") != proposal["english_form"]):
                raise EditorialDeltaError("current owner projection disagrees with the reviewed rendering")
            key = keys[0]
            name = "entities" if key == "entity_id" else "terms"
            if name not in owner_tables:
                _, owner_entries = table(f"data/termbase/{name}.tsv", TERMBASE_TABLE_SCHEMAS[name])
                owner_tables[name] = [row for row, _ in owner_entries]
            matched = [row for row in owner_tables[name] if row[key] == owner[key]]
            if (len(matched) != 1 or matched[0]["en_preferred"] != owner.get("en_preferred")
                    or (alias_id is None and matched[0]["en_preferred"] != proposal["english_form"])):
                raise EditorialDeltaError("current owner table disagrees with its item projection")
        new_id = allocations[proposal["local_key"]]
        new = copy.deepcopy(allocation["rendering_rows"][new_id])
        old["status"] = "shortlisted"
        rendering_rows[new_id] = new
        proposal_ref = proposal_origins[local_key]
        reference = {"local_key": local_key, "candidate_source": proposal_ref,
                     "recorded_task_ids": _factor_json_copy(identities), "reports": _factor_json_copy(reports),
                     "historical_selected_rendering_id": old_id, "rendering_id": new_id,
                     "reviewed_candidate": original_proposals[local_key]}
        item["selected_rendering_id"] = design["selected_rendering_id"] = selection["rendering_id"] = new_id
        design["candidate_ids"].append(new_id)
        projection["rendering_candidates"] = [_factor_json_copy(rendering_rows[rid]) for rid in [*current_ids, new_id]]
        locator = source_locator(proposal_ref)
        selection.update(selection_locator=locator, selection_source_sha256=proposal_ref["sha256"],
                         selection_route="locked-local-rendering-projection", candidate_local_key=proposal["local_key"],
                         selection_state="reviewed local candidate materialization; no formal receipt",
                         effective_A_path=reports[2]["path"], effective_A_sha256=reports[2]["sha256"])
        item["current_rendering_selection_chain"] = _factor_json_copy(reference)
        asset = item.get("actual_uses", {}).get("exact_scope_handoff_asset")
        if asset is not None:
            if not isinstance(asset, str) or _relative(asset).as_posix() != asset:
                raise EditorialDeltaError("invalid explicit current handoff asset")
            if asset not in {ref.get("path") for ref in by_item[item_id]["bindings"]}:
                raise EditorialDeltaError("current handoff asset has no item binding")
            if asset not in carrier_cache:
                carrier_cache[asset] = [[_json(line), line] for line in read(asset).splitlines(keepends=True)]
            matches = [entry for entry in carrier_cache[asset] if isinstance(entry[0], dict) and entry[0].get("item_id") == item_id]
            if len(matches) != 1:
                raise EditorialDeltaError("current handoff must uniquely identify its item")
            carrier = matches[0][0]
            if isinstance(carrier.get("proposed_main"), dict):
                main, fields = carrier["proposed_main"], carrier.get("selected_rendering_fields")
                if (main.get("rendering_id") not in (old_id, None) or main.get("english_main") != proposal["english_form"]
                        or not isinstance(fields, dict) or fields.get("rendering_id") not in (old_id, None)
                        or fields.get("english_form") != proposal["english_form"]
                        or fields.get("strategy") != proposal["strategy"]):
                    raise EditorialDeltaError("nested current handoff conflicts with reviewed rendering/strategy")
                main.update(rendering_id=new_id, effective_A_path=reports[2]["path"], effective_A_sha256=reports[2]["sha256"],
                            selection_locator=locator, selection_source_sha256=proposal_ref["sha256"],
                            selection_route="locked-local-rendering-projection",
                            selection_state="reviewed local candidate materialization; no formal receipt")
                carrier["selected_rendering_fields"] = _factor_json_copy(new)
                exact = carrier.get("exact_current_selection")
                if isinstance(exact, dict) and "rendering_id" in exact:
                    if exact["rendering_id"] not in (old_id, None):
                        raise EditorialDeltaError("current handoff exact selection has a conflicting ID")
                    exact.update(rendering_id=new_id, effective_A_path=reports[2]["path"], effective_A_sha256=reports[2]["sha256"],
                                 selection_locator=locator, selection_source_sha256=proposal_ref["sha256"],
                                 selection_route="locked-local-rendering-projection",
                                 selection_state="reviewed local candidate materialization; no formal receipt")
            else:
                if (carrier.get("rendering_id") != old_id or carrier.get("proposed_main") != proposal["english_form"]
                        or carrier.get("strategy") != proposal["strategy"]):
                    raise EditorialDeltaError("current handoff conflicts with reviewed rendering/strategy")
                carrier["rendering_id"] = new_id
            carrier["current_rendering_selection_chain"] = _factor_json_copy(reference)
            matches[0][1] = _encoded(carrier) + b"\n"
        changes.append(_factor_json_copy(reference))
    def tsv_line(row, columns=schema):
        stream = io.StringIO(newline="")
        csv.writer(stream, delimiter="\t", lineterminator="\n").writerow([row[key] for key in columns])
        return stream.getvalue().encode("utf-8")
    if proposals:
        files[rendering_path] = allocation["table_bytes"]
    precedent_allocations, precedent_changes = {}, []
    if precedents:
        path, columns = "data/nomenclature/english-precedents.tsv", NOMENCLATURE_TABLE_SCHEMAS["english-precedents"]
        p_header, p_entries = table(path, columns)
        seen, maximum = set(), 0
        for row, _ in p_entries:
            pid = row["precedent_id"]
            if not re.fullmatch(r"ENPR-[0-9]{6}", pid) or pid in seen:
                raise EditorialDeltaError("current precedent IDs are malformed or duplicated")
            seen.add(pid)
            maximum = max(maximum, int(pid[5:]))
        allowed = set(columns) - {"precedent_id"} | {"local_key", "source_local_keys", "correspondence_type", "scope", "limits", "review_receipt_id"}
        added = []
        for row in sorted(precedents, key=lambda value: value.get("local_key", "")):
            if (set(row) - allowed or not all(row.get(key) for key in ("local_key", "item_id", "english_form"))
                    or row["item_id"] not in scope or row["item_id"] not in by_item
                    or row["local_key"] in precedent_allocations or row.get("review_receipt_id", "") != ""
                    or row.get("status") not in {"proposed", "recorded"}
                    or any(not isinstance(value, str) for key, value in row.items() if key != "source_local_keys")
                    or not isinstance(row.get("source_local_keys", []), list)
                    or any(not isinstance(key, str) or not key for key in row.get("source_local_keys", []))
                    or len(set(row.get("source_local_keys", []))) != len(row.get("source_local_keys", []))):
                raise EditorialDeltaError("unsupported, duplicate or out-of-scope precedent candidate")
            maximum += 1
            if maximum > 999999:
                raise EditorialDeltaError("six-digit precedent ID space is exhausted")
            pid, key = f"ENPR-{maximum:06d}", row["local_key"]
            origin = precedent_origins[key]
            new = {column: row.get(column, "") for column in columns}
            new.update(precedent_id=pid, status="recorded")
            for column, aliases in (("evidence_type", ("correspondence_type",)), ("sense_scope", ("scope", "limits"))):
                values = [row[name] for name in (column, *aliases) if row.get(name)]
                if values and any(value != values[0] for value in values):
                    raise EditorialDeltaError("conflicting precedent column aliases")
                new[column] = values[0] if values else ""
            if not new["evidence_type"]:
                raise EditorialDeltaError("precedent candidate lacks its stated evidence type")
            if not new["locator"]:
                new["locator"] = source_locator(origin)
            reference = {"local_key": key, "precedent_id": pid, "candidate_source": origin,
                         "recorded_task_ids": _factor_json_copy(identities), "reports": _factor_json_copy(reports),
                         "reviewed_candidate": original_precedents[key]}
            item = by_item[row["item_id"]]["item_record"]
            projection = item.get("exact_current_projection", {}).get("english_precedents")
            if not isinstance(projection, list):
                raise EditorialDeltaError("current item lacks its complete precedent projection")
            if any(isinstance(value, dict) and value.get("precedent_id") == pid for value in projection):
                raise EditorialDeltaError("current precedent projection already contains the newly allocated ID")
            projection.append(_factor_json_copy(new))
            item.setdefault("current_english_precedent_chains", []).append(_factor_json_copy(reference))
            precedent_allocations[key] = pid
            precedent_changes.append(reference)
            added.append(new)
        raw = p_header + b"".join(original for _, original in p_entries)
        if raw and not raw.endswith((b"\r", b"\n")):
            raw += b"\n"
        files[path] = raw + b"".join(tsv_line(row, columns) for row in added)
    for asset, entries in carrier_cache.items():
        files[asset] = b"".join(raw for _, raw in entries)
    if changes:
        # The complete candidate lives once in the current item. Uses need the
        # exact reference, not another copy of its literary paragraphs.
        references = {change["local_key"]: {key: value for key, value in change.items() if key != "reviewed_candidate"}
                      for change in changes}
        item_references = {rendering_rows[ref["rendering_id"]]["item_id"]: ref for ref in references.values()}
        approved_by_item = {}
        for row in rendering_rows.values():
            if row["status"] == "approved":
                approved_by_item.setdefault(row["item_id"], []).append(row["rendering_id"])

        def explicit_reference(key):
            if not isinstance(key, str) or key not in references:
                raise EditorialDeltaError("current consumer has an unresolved rendering local key")
            return references[key]

        reviewed_use_documents = {}

        def reviewed_use_line(origin):
            if not isinstance(origin, dict) or set(origin) != {"path", "sha256", "line_1_based"}:
                raise EditorialDeltaError("current reviewed use needs an exact original row origin")
            outputs = chain.get("effective_producer_outputs", chain.get("producer_outputs", []))
            matches = [entry for entry in outputs if isinstance(entry, dict) and entry.get("path") == origin["path"]]
            if len(matches) != 1 or origin["sha256"] != matches[0].get("sha256"):
                raise EditorialDeltaError("current reviewed-use origin is not one locked producer output")
            path = origin["path"]
            if path not in reviewed_use_documents:
                reviewed_use_documents[path] = locked(matches[0]).splitlines()
            lines, line = reviewed_use_documents[path], origin["line_1_based"]
            if type(line) is not int or not 1 <= line <= len(lines):
                raise EditorialDeltaError("current reviewed-use origin line is out of range")
            return lines[line - 1]

        def project_reviewed_use(record, projection):
            # This exact successor, not the retained payload's historical
            # owner, controls this use. Original naming/use evidence stays raw.
            overlay = projection["current_reviewed_use"]
            route_fields = {"reviewed_delta", "rendering_local_keys", "origin"}
            review_fields = {"use_review_origin", "adjudication_origin"}
            naming_fields = {"reviewed_naming", "rendering_local_keys", "origin", "source_key_sha256", "source_paragraph"}
            if not isinstance(overlay, dict) or set(overlay) not in (route_fields, route_fields | review_fields, naming_fields | review_fields):
                raise EditorialDeltaError("unsupported current reviewed-use metadata")
            naming = "reviewed_naming" in overlay
            original, keys, origin = (overlay["reviewed_naming" if naming else "reviewed_delta"],
                                      overlay["rendering_local_keys"], overlay["origin"])
            if not isinstance(original, dict) or not isinstance(keys, dict):
                raise EditorialDeltaError("current reviewed use needs an exact original row and local-key map")
            if not _equal(_json(reviewed_use_line(origin)), original):
                raise EditorialDeltaError("current reviewed use differs from its exact locked row")
            association, after = record.get("association"), original.get("after")
            source_key = overlay.get("source_key_sha256") if naming else original.get("source_key_sha256")
            anchor = projection.get("payload", {}).get("source_record", {}).get("anchor")
            if (not isinstance(association, dict) or not isinstance(after, dict)
                    or not isinstance(source_key, str) or not re.fullmatch(r"[A-F0-9]{64}", source_key)
                    or association.get("source_key_sha256") != source_key):
                raise EditorialDeltaError("current reviewed-use destination differs from its explicit after relation")
            if "use_review_origin" in overlay:
                adjudication = overlay["adjudication_origin"]
                if (not isinstance(adjudication, dict) or set(adjudication) != {"path", "sha256"}
                        or adjudication != {key: reports[2][key] for key in ("path", "sha256")}):
                    raise EditorialDeltaError("current reviewed use has a different adjudication origin")
                text = reviewed_use_line(overlay["use_review_origin"]).decode("utf-8-sig")
                match = re.fullmatch(r"\|\s*(SU-[^|\s]+)\s*\|\s*([A-F0-9]{64})\s*\|(.+)\|\s*", text)
                if not match or match.group(1) != anchor or match.group(2) != source_key:
                    raise EditorialDeltaError("current reviewed-use review line differs from its source key/anchor")
            if naming:
                owner, local = original.get("item_id"), after.get("selected_rendering_id")
                paragraph = overlay["source_paragraph"]
                inputs = chain.get("producer_input_files", [])
                if (not isinstance(paragraph, dict) or set(paragraph) != {"path", "sha256", "paragraph_id", "critical_sha256"}
                        or not isinstance(paragraph.get("path"), str) or _relative(paragraph["path"]).as_posix() != paragraph["path"]
                        or paragraph["paragraph_id"] != anchor
                        or not isinstance(paragraph.get("critical_sha256"), str)
                        or not re.fullmatch(r"[A-F0-9]{64}", paragraph["critical_sha256"])
                        or len([ref for ref in inputs if isinstance(ref, dict) and ref.get("path") == paragraph["path"]
                                and ref.get("sha256") == paragraph["sha256"]]) != 1):
                    raise EditorialDeltaError("current reviewed-use paragraph differs from its validated input/anchor")
                if (not isinstance(owner, str) or not isinstance(local, str) or keys != {owner: local}
                        or not _equal(naming_contexts.get(local), original)
                        or association.get("direct_item_ids") != [owner] or association.get("linked_item_ids") != [owner]
                        or projection.get("item_id") != owner or projection.get("associated_item_ids") != [owner]):
                    raise EditorialDeltaError("current reviewed naming differs from its exact candidate/owner relation")
                # Only these four selection slots change for the retained
                # singleton. The normalizer already verified source and domain;
                # no absent spans or new literary interpretation are fabricated.
                after = {"current_item_id": owner, "associated_item_ids": [owner],
                         "standard_rendering_id": local, "associated_rendering_ids": [local],
                         "selected_english_main": after.get("english_main"),
                         "associated_english_mains": [after.get("english_main")]}
            routes = {key: key for key in ("standard_rendering_id", "selected_english_main", "associated_item_ids",
                                            "associated_rendering_ids", "associated_english_mains")}
            routes["current_item_id"] = "item_id"
            if (any(key not in after or not _equal(projection.get(target), after[key]) for key, target in routes.items())
                    or (not naming and (anchor != original.get("anchor") or any(
                        key not in after or not _equal(association.get(key), after[key])
                        for key in ("direct_item_ids", "linked_item_ids", "packages"))))):
                raise EditorialDeltaError("current reviewed-use destination differs from its explicit after relation")
            item_ids, old_ids, mains = (after[key] for key in ("associated_item_ids", "associated_rendering_ids", "associated_english_mains"))
            if (not isinstance(item_ids, list) or not item_ids or any(not isinstance(item, str) for item in item_ids)
                    or len(set(item_ids)) != len(item_ids) or not isinstance(old_ids, list) or not isinstance(mains, list)
                    or len(old_ids) != len(item_ids) or len(mains) != len(item_ids)
                    or any(not isinstance(value, str) for value in old_ids)
                    or after["current_item_id"] != (item_ids[0] if len(item_ids) == 1 else "")
                    or after["standard_rendering_id"] != (old_ids[0] if len(item_ids) == 1 else "")
                    or after["selected_english_main"] != (mains[0] if len(item_ids) == 1 else "")):
                raise EditorialDeltaError("current reviewed-use singleton/associated selection conflicts")
            expected_keys = {item: value for item, value in zip(item_ids, old_ids) if value.startswith("PENDING:")}
            if keys != expected_keys:
                raise EditorialDeltaError("current reviewed-use local keys differ from the original after selection")
            resolved_ids, local_allocations, selected_refs = [], {}, []
            for item, old_id, main in zip(item_ids, old_ids, mains):
                current_id = old_id
                if item in keys:
                    reference = explicit_reference(keys[item])
                    current_id = reference["rendering_id"]
                    if rendering_rows[current_id]["item_id"] != item:
                        raise EditorialDeltaError("current reviewed-use local key belongs to another item")
                    local_allocations[keys[item]] = current_id
                    selected_refs.append(reference)
                if (approved_by_item.get(item) != [current_id] or item not in by_item
                        or by_item[item]["item_record"].get("selected_rendering_id") != current_id
                        or rendering_rows[current_id]["english_form"] != main):
                    raise EditorialDeltaError("current reviewed-use relation differs from its effective item selection")
                resolved_ids.append(current_id)
            resolved = _factor_json_copy({key: after[key] for key in ("standard_rendering_id", "associated_rendering_ids",
                "selected_english_main", "associated_english_mains")} if naming else after)
            resolved["associated_rendering_ids"] = resolved_ids
            resolved["standard_rendering_id"] = resolved_ids[0] if len(item_ids) == 1 else ""
            if not naming and (not isinstance(resolved.get("spans"), list) or not resolved["spans"]):
                raise EditorialDeltaError("current reviewed use lacks its original spans")
            for span in resolved.get("spans", []):
                if not isinstance(span, dict) or span.get("item_id") not in item_ids:
                    raise EditorialDeltaError("current reviewed-use span has an unknown item")
                index = item_ids.index(span["item_id"])
                if span.get("english") != mains[index] or ("rendering_id" in span and span["rendering_id"] != old_ids[index]):
                    raise EditorialDeltaError("current reviewed-use span conflicts with its explicit selection")
                if "rendering_id" in span:
                    span["rendering_id"] = resolved_ids[index]
            projection["standard_rendering_id"] = resolved["standard_rendering_id"]
            projection["associated_rendering_ids"] = resolved_ids
            projection["current_rendering_selection_chains"] = _factor_json_copy(selected_refs)
            overlay["rendering_allocations"] = local_allocations
            overlay["resolved_after"] = resolved

        def current_record(record):
            """Finite current slots only; never walk raw/frozen/history children."""
            if not isinstance(record, dict):
                return
            projection = record.get("current_projection")
            if isinstance(projection, dict) and "current_reviewed_use" in projection:
                project_reviewed_use(record, projection)
                projection = None  # Retained older payloads cannot override the explicit successor.
            if isinstance(projection, dict):
                ref, semantic_items = None, None
                if "current_rendering_local_key" in projection:
                    ref = explicit_reference(projection["current_rendering_local_key"])
                    semantic_items = [rendering_rows[ref["rendering_id"]]["item_id"]]
                payload = projection.get("payload")
                transfer = payload.get("current_cultural_transfer_consumer") if isinstance(payload, dict) else None
                consumer = transfer.get("consumer") if isinstance(transfer, dict) else None
                if isinstance(transfer, dict):
                    declared = consumer.get("proposed_semantic_item_ids") if isinstance(consumer, dict) else None
                    if declared is None and "item_id" in transfer:
                        declared = [transfer["item_id"]]
                    if declared is not None:
                        if semantic_items is not None and declared != semantic_items:
                            raise EditorialDeltaError("current consumer local key conflicts with its explicit item relation")
                        semantic_items = declared
                literary = payload.get("current_literary_record") if isinstance(payload, dict) else None
                if (semantic_items is None and isinstance(literary, dict)
                        and not (isinstance(consumer, dict) and "preserve_original_target_ids" in consumer)):
                    # These are whole current item/selection indexes, not uses
                    # inferred from their spelling. Require the explicit item,
                    # selected main and complete current literary choice to
                    # agree before attaching its already allocated reference.
                    item_id = literary.get("item_id")
                    projection_item = projection.get("item_id")
                    if ((isinstance(item_id, str) and item_id in item_references)
                            or (isinstance(projection_item, str) and projection_item in item_references)):
                        if (not isinstance(item_id, str) or item_id not in item_references
                                or projection_item != item_id or payload.get("item_id") != item_id
                                or projection.get("associated_item_ids") != [item_id]
                                or (isinstance(consumer, dict) and "item_id" in consumer
                                    and consumer["item_id"] != item_id)):
                            raise EditorialDeltaError("current literary index has conflicting explicit item identities")
                        main = rendering_rows[item_references[item_id]["rendering_id"]]["english_form"]
                        if literary.get("producer_choice") != main or projection.get("selected_english_main") != main:
                            raise EditorialDeltaError("current literary index choice conflicts with its allocated rendering")
                        semantic_items = [item_id]
                if semantic_items is not None:
                    if (not isinstance(semantic_items, list)
                            or any(not isinstance(value, str) for value in semantic_items)
                            or len(set(semantic_items)) != len(semantic_items)
                            or any(len(approved_by_item.get(value, [])) != 1 for value in semantic_items)):
                        raise EditorialDeltaError("current consumer item relation has no unique effective rendering")
                    if not semantic_items:
                        # An explicit empty relation is a reviewed lexical use,
                        # not a missing item: e.g. a command must not become a
                        # realm/art name. Only already-unbound slots may remain
                        # empty; this helper never clears an unexplained old ID.
                        if (projection.get("standard_rendering_id") not in (None, "")
                                or projection.get("associated_rendering_ids", []) != []
                                or projection.get("current_rendering_selection_chains", []) != []):
                            raise EditorialDeltaError("current consumer empty item relation retains a rendering ID")
                        return
                    ids = [approved_by_item[value][0] for value in semantic_items]
                    refs = [item_references[value] for value in semantic_items if value in item_references]
                    if not refs:
                        return  # No changed candidate belongs to this explicit relation.
                    # Legacy structural-route records encode an unallocated
                    # standard ID as ""; a nonempty unrelated ID still conflicts.
                    permitted = {None, *ids, *(value["historical_selected_rendering_id"] for value in refs)}
                    if "standard_rendering_id" in projection:
                        if projection["standard_rendering_id"] != "" and projection["standard_rendering_id"] not in permitted:
                            raise EditorialDeltaError("current consumer standard ID conflicts with explicit item relation")
                        projection["standard_rendering_id"] = ids[0] if len(ids) == 1 else None
                    if "associated_rendering_ids" in projection:
                        old_ids = projection["associated_rendering_ids"]
                        if not isinstance(old_ids, list) or any(value not in permitted for value in old_ids):
                            raise EditorialDeltaError("current consumer associated IDs conflict with explicit item relation")
                        projection["associated_rendering_ids"] = ids
                    projection["current_rendering_selection_chains"] = _factor_json_copy(refs)
            transfer = record.get("current_cultural_transfer")
            if isinstance(transfer, dict):
                keys = [transfer[key] for key in ("local_key", "current_local_key") if key in transfer]
                if keys:
                    if any(key != keys[0] for key in keys):
                        raise EditorialDeltaError("current carrier has conflicting rendering local keys")
                    ref = explicit_reference(keys[0])
                    if "selected_rendering_id" in record:
                        if record["selected_rendering_id"] not in (None, ref["historical_selected_rendering_id"], ref["rendering_id"]):
                            raise EditorialDeltaError("current carrier has a conflicting selected ID")
                        record["selected_rendering_id"] = ref["rendering_id"]
                        record["current_rendering_selection_chain"] = _factor_json_copy(ref)

        # Only caller-supplied changed active files are considered. Merely
        # mentioning a key inside an immutable producer/source file is not a
        # consumer. No file-tree scan, arbitrary recursive replacement or
        # inference from English spelling occurs here.
        for name in list(files):
            if name not in current_view.paths or Path(name).suffix not in {".json", ".jsonl"}:
                continue
            raw = files[name]
            if not any(token in raw for token in (b'"current_rendering_local_key"', b'"current_cultural_transfer"',
                                                  b'"current_cultural_transfer_consumer"', b'"current_literary_record"',
                                                  b'"current_reviewed_use"')):
                continue
            if Path(name).suffix == ".jsonl":
                updated = []
                inherited_lines = current_view.read_bytes(name).splitlines(keepends=True)
                for index, line in enumerate(raw.splitlines(keepends=True)):
                    if index < len(inherited_lines) and line == inherited_lines[index]:
                        updated.append(line)
                        continue
                    record = _json(line)
                    before = _encoded(record)
                    current_record(record)
                    updated.append(line if _encoded(record) == before else _encoded(record) + b"\n")
                files[name] = b"".join(updated)
            else:
                document = _json(raw)
                inherited = _json(current_view.read_bytes(name))
                before = _encoded(document)
                current_record(document)
                if isinstance(document, dict) and isinstance(document.get("bindings"), list):
                    old_bindings = inherited.get("bindings", []) if isinstance(inherited, dict) else []
                    for index, record in enumerate(document["bindings"]):
                        if index >= len(old_bindings) or not _equal(record, old_bindings[index]):
                            current_record(record)
                if _encoded(document) != before:
                    files[name] = _encoded(document)
    # Shared physical carriers acquire the same new byte lock for all referring
    # objects, including objects whose literary judgment is unchanged.
    for binding in items:
        for ref in binding["bindings"]:
            if ref.get("path") in files:
                raw = files[ref["path"]]
                ref.update(sha256=_sha(raw), bytes=len(raw))
    return {"kind": "reviewed-rendering-candidate-projection", "candidate_only": True,
            "formal_acceptance": False, "publishable": False, "parent_version_id": current_view.version_id,
            "item_bindings": items, "files": files, "allocations": allocations, "rendering_changes": changes,
            "precedent_allocations": precedent_allocations, "precedent_changes": precedent_changes}


def project_reviewed_naming_rows(baseline: dict, payload: dict, chain: dict) -> dict:
    """Project exact reviewed naming rows, without allocating IDs or acceptance.

    Original P records prove the explicit English before-values, not equality
    with an entire current item: a separately reviewed Chinese repair survives.
    Only named current mirrors are changed. Old candidates, N2 correspondence,
    inherited decisions and embedded historical handoffs remain evidence.
    """
    if not all(isinstance(value, dict) for value in (baseline, payload, chain)):
        raise EditorialDeltaError("naming projection requires baseline, payload and chain objects")
    current, evidence, reviewed = baseline.get("current_view"), baseline.get("evidence_view"), chain.get("evidence_view")
    if any(not isinstance(view, PinnedEditorialView) for view in (current, evidence, reviewed)):
        raise EditorialDeltaError("naming projection requires pinned current and original views")
    rows, origins = payload.get("naming_rows"), payload.get("row_origins", {}).get("naming_rows")
    scope, identities, reports = (chain.get(key) for key in ("scope", "recorded_task_ids", "reports"))
    if (not isinstance(rows, list) or not rows or not isinstance(origins, list) or len(rows) != len(origins)
            or not isinstance(scope, list) or any(not isinstance(value, str) for value in scope) or len(set(scope)) != len(scope)
            or not isinstance(identities, list) or len(identities) != 3
            or any(not isinstance(value, str) or not _governance.is_canonical_codex_task_id(value) for value in identities)
            or len(set(identities)) != 3 or not isinstance(reports, list) or len(reports) != 3):
        raise EditorialDeltaError("naming projection needs exact rows, scope and distinct recorded roles")

    def index(refs):
        result, spellings = {}, set()
        if not isinstance(refs, list):
            raise EditorialDeltaError("naming projection needs explicit input/output locks")
        for ref in refs:
            if (not isinstance(ref, dict) or not isinstance(ref.get("path"), str)
                    or _relative(ref["path"]).as_posix() != ref["path"] or ref["path"].casefold() in spellings
                    or not isinstance(ref.get("sha256"), str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", ref["sha256"])):
                raise EditorialDeltaError("naming projection has invalid/duplicate file locks")
            result[ref["path"]] = ref
            spellings.add(ref["path"].casefold())
        return result

    def locked(view, ref):
        raw = view.read_bytes(ref["path"])
        if (_sha(raw) != ref["sha256"].upper() or ("bytes" in ref and
                (type(ref["bytes"]) is not int or ref["bytes"] != len(raw)))):
            raise EditorialDeltaError("naming projection bytes differ from their exact lock")
        return raw

    inputs = index(chain.get("producer_input_files"))
    outputs = index(chain.get("effective_producer_outputs", chain.get("producer_outputs")))
    for ref in index(reports).values():
        locked(reviewed, ref)
    items = _factor_json_copy(baseline.get("item_bindings"))
    if not isinstance(items, list):
        raise EditorialDeltaError("naming projection requires complete current item bindings")
    by_item = {}
    for binding in items:
        if (not isinstance(binding, dict) or not isinstance(binding.get("item_id"), str)
                or binding["item_id"] in by_item or not isinstance(binding.get("item_record"), dict)
                or binding["item_record"].get("item_id") != binding["item_id"]
                or not isinstance(binding.get("bindings"), list)
                or any(not isinstance(ref, dict) for ref in binding["bindings"])):
            raise EditorialDeltaError("naming projection has ambiguous current items")
        by_item[binding["item_id"]] = binding
    packages = {}
    for package in baseline.get("package_responsibilities", []):
        batch = package.get("batch_id") if isinstance(package, dict) else None
        producers = [ref for ref in package.get("receipts", []) if isinstance(ref, dict) and ref.get("role") == "producer"] if isinstance(package, dict) else []
        if not isinstance(batch, str) or batch in packages or len(producers) != 1:
            raise EditorialDeltaError("naming projection needs unique original package producers")
        packages[batch] = producers[0]
    documents, source_rows, changes, files, proposals, keys = {}, {}, [], {}, [], {}
    edits, contexts = {}, {}
    candidate_fields = set("english_form strategy register semantic_review ecological_review phonology_review morphology_review false_association_review derivatives notes".split())

    def one(values, key, value):
        if not isinstance(values, list):
            raise EditorialDeltaError("naming projection requires an explicit current row list")
        matches = [row for row in values if isinstance(row, dict) and row.get(key) == value]
        if len(matches) != 1:
            raise EditorialDeltaError("naming projection row identity is missing or ambiguous")
        return matches[0]

    def require(obj, field, value):
        if not isinstance(obj, dict) or field not in obj or not _equal(obj[field], value):
            raise EditorialDeltaError(f"naming projection explicit before mismatch: {field}")

    def plan(table, key, identity, field, before, after):
        selector = (table, key, identity, field)
        values = (before, after)
        if selector in edits and edits[selector] != values:
            raise EditorialDeltaError("naming projection has conflicting shared-owner instructions")
        edits[selector] = values

    for row, origin in zip(rows, origins):
        if not isinstance(row, dict) or not isinstance(origin, dict):
            raise EditorialDeltaError("naming projection needs exact original objects")
        item_id, before, after = row.get("item_id"), row.get("before"), row.get("after")
        if (not isinstance(item_id, str) or item_id not in by_item or item_id not in scope or item_id in keys
                or not isinstance(before, dict) or not isinstance(after, dict) or not isinstance(row.get("n2"), dict)
                or set(before) - {"selected_rendering_id", "english_main", "owner_en_preferred", "owner_en_forbidden",
                                  "alias_id", "alias_en_alias", "name_analysis_id", "recommended_strategy", "pinyin_form"}
                or set(after) - {"selected_rendering_id", "english_main", "owner_en_preferred", "owner_en_forbidden",
                                 "alias_en_alias", "recommended_strategy", "pinyin_form", "candidate"}
                or not {"selected_rendering_id", "english_main"} <= before.keys()
                or not {"selected_rendering_id", "english_main", "candidate"} <= after.keys()
                or any(not isinstance(value, str) for value in before.values())
                or any(not isinstance(value, str) for key, value in after.items() if key != "candidate")):
            raise EditorialDeltaError("unsupported, duplicate or out-of-scope naming row")
        candidate, local_key = after["candidate"], after["selected_rendering_id"]
        if (not isinstance(candidate, dict) or set(candidate) != candidate_fields
                or any(not isinstance(value, str) for value in candidate.values())
                or candidate["english_form"] != after["english_main"] or not candidate["strategy"]
                or not local_key.startswith(f"PENDING:{item_id}:") or not local_key[len(f"PENDING:{item_id}:"):]
                or not re.fullmatch(r"REND-[0-9]{6}", before["selected_rendering_id"])):
            raise EditorialDeltaError("naming candidate differs from its explicit local selection")
        for values in (before, after):
            main_field = "alias_en_alias" if "alias_en_alias" in values else "owner_en_preferred"
            if values.get(main_field) != values["english_main"]:
                raise EditorialDeltaError("naming main differs from its explicit owner/alias value")
        path, line = origin.get("path"), origin.get("line_1_based")
        if (set(origin) != {"path", "sha256", "line_1_based", "pointer"}
                or not isinstance(path, str) or path not in outputs or origin["sha256"] != outputs[path]["sha256"]
                or type(line) is not int or line < 1 or not path.endswith(".jsonl")):
            raise EditorialDeltaError("naming row lacks an exact locked JSONL origin")
        if path not in source_rows:
            source_rows[path] = locked(reviewed, outputs[path]).splitlines()
        lines = source_rows[path]
        if (line > len(lines) or not _equal(_json(lines[line - 1]), row)
                or origin["pointer"] != "/" + str(sum(bool(value.strip()) for value in lines[:line]) - 1)):
            raise EditorialDeltaError("naming row differs from its original physical line/pointer")
        binding, pointer = by_item[item_id], row.get("current_P_pointer")
        match = re.fullmatch(r"([A-Z][A-Z0-9_]*):/item_records/(0|[1-9][0-9]*)", pointer) if isinstance(pointer, str) else None
        batch, receipt = binding.get("batch_id"), packages.get(binding.get("batch_id"))
        if not match or not isinstance(batch, str) or batch.rsplit("-", 1)[-1] != match[1] or receipt is None:
            raise EditorialDeltaError("naming original P family differs from current package")
        p_path = receipt.get("output_path")
        if p_path not in inputs or receipt.get("output_sha256", "").upper() != inputs[p_path]["sha256"].upper():
            raise EditorialDeltaError("naming original P is not the exact reviewed input")
        if p_path not in documents:
            document = _json(locked(evidence, inputs[p_path]))
            records = document.get("item_records") if isinstance(document, dict) else None
            if (not isinstance(document, dict) or document.get("batch_id") != batch or not isinstance(records, list)
                    or any(not isinstance(value, dict) or not isinstance(value.get("item_id"), str) for value in records)
                    or len({value["item_id"] for value in records}) != len(records)):
                raise EditorialDeltaError("naming original P has ambiguous records/package")
            documents[p_path] = records
        records, position = documents[p_path], int(match[2])
        if position >= len(records) or records[position]["item_id"] != item_id:
            raise EditorialDeltaError("naming original P index and item identity differ")
        original, record = records[position], binding["item_record"]
        owner_id = row.get("owner_id")
        if not isinstance(owner_id, str) or not owner_id:
            raise EditorialDeltaError("naming row needs its explicit owner identity")
        owner_kind = None
        for item in (original, record):
            projection = item.get("exact_current_projection", {})
            selection, promotion = projection.get("selection"), projection.get("promotion")
            require(item, "selected_rendering_id", before["selected_rendering_id"])
            require(item.get("n3_rendering_design"), "selected_rendering_id", before["selected_rendering_id"])
            ids = item["n3_rendering_design"].get("candidate_ids")
            if not isinstance(ids, list) or before["selected_rendering_id"] not in ids:
                raise EditorialDeltaError("naming original/current candidate membership differs")
            require(selection, "rendering_id", before["selected_rendering_id"])
            for field in ("english_main", "raw_selected_expression"):
                require(selection, field, before["english_main"])
            require(selection, "standard_owner_id", owner_id)
            require(item.get("n4_system_review"), "canonical_owner_id", owner_id)
            require(item["n4_system_review"], "canonical_rendering", before["english_main"])
            require(promotion, "owner_id", owner_id)
            kind = promotion.get("owner_table")
            if kind not in {"entities", "terms"} or (owner_kind is not None and kind != owner_kind):
                raise EditorialDeltaError("naming owner table is unsupported or changed")
            owner_kind = kind
            owner_key = "entity_id" if kind == "entities" else "term_id"
            owner = one(promotion.get("owner_rows"), owner_key, owner_id)
            selected = one(projection.get("rendering_candidates"), "rendering_id", before["selected_rendering_id"])
            require(selected, "english_form", before["english_main"])
            for field in ("owner_en_preferred", "owner_en_forbidden"):
                if (field in before) != (field in after):
                    raise EditorialDeltaError("naming owner field needs explicit before and after")
                if field in before:
                    require(owner, field[6:], before[field])
            alias_mode = "alias_en_alias" in before
            if alias_mode != ("alias_en_alias" in after) or alias_mode != ("alias_id" in before) or alias_mode == ("owner_en_preferred" in before):
                raise EditorialDeltaError("naming row must distinguish owner and title alias")
            if alias_mode:
                alias = one(promotion.get("matching_alias_rows"), "alias_id", before["alias_id"])
                require(alias, "entity_id", owner_id)
                require(alias, "en_alias", before["alias_en_alias"])
            if "name_analysis_id" in before:
                name = one(projection.get("name_analysis"), "name_analysis_id", before["name_analysis_id"])
                require(name, "item_id", item_id)
                for field in ("recommended_strategy", "pinyin_form"):
                    if field not in before or field not in after:
                        raise EditorialDeltaError("naming NAME operation lacks its before/after")
                    require(name, field, before[field])
            elif any(field in before or field in after for field in ("recommended_strategy", "pinyin_form")):
                raise EditorialDeltaError("naming NAME fields lack their original row identity")
        table, owner_key = f"data/termbase/{owner_kind}.tsv", "entity_id" if owner_kind == "entities" else "term_id"
        for field in ("owner_en_preferred", "owner_en_forbidden"):
            if field in before:
                plan(table, owner_key, owner_id, field[6:], before[field], after[field])
        if "alias_id" in before:
            plan("data/termbase/aliases.tsv", "alias_id", before["alias_id"], "en_alias", before["alias_en_alias"], after["alias_en_alias"])
        if "name_analysis_id" in before:
            for field in ("recommended_strategy", "pinyin_form"):
                plan("data/nomenclature/name-analysis.tsv", "name_analysis_id", before["name_analysis_id"], field, before[field], after[field])
        keys[item_id] = local_key
        contexts[item_id] = (row, origin, original, table, owner_key)
        proposals.append({"row": copy.deepcopy(candidate), "item_id": item_id, "local_key": local_key,
                          "origin": {"path": path, "sha256": origin["sha256"], "line_1_based": line, "pointer": "/after/candidate"}})
    if set(keys) != set(scope):
        raise EditorialDeltaError("naming rows do not cover their exact reviewed scope")

    # Validate current tables once; preserve every untouched physical row byte.
    tables = {}
    for table, key, identity, field in edits:
        if table not in tables:
            raw = current.read_bytes(table)
            try:
                reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True)
                lines, entries, start = raw.splitlines(keepends=True), [], 0
                for values in reader:
                    entries.append((values, b"".join(lines[start:reader.line_num])))
                    start = reader.line_num
            except (UnicodeError, csv.Error) as exc:
                raise EditorialDeltaError("invalid naming current TSV") from exc
            if (not entries or len(set(entries[0][0])) != len(entries[0][0])
                    or any(len(values) != len(entries[0][0]) for values, _ in entries)):
                raise EditorialDeltaError("invalid naming TSV header/width")
            tables[table] = (entries[0], [(dict(zip(entries[0][0], values)), raw) for values, raw in entries[1:]])
        (columns, _), entries = tables[table]
        if key not in columns or field not in columns:
            raise EditorialDeltaError("naming current TSV lacks its explicit column")
        target = one([value for value, _ in entries], key, identity)
        require(target, field, edits[(table, key, identity, field)][0])
        if table.endswith("aliases.tsv"):
            require(target, "entity_id", next(row[0]["owner_id"] for row in contexts.values() if row[0]["before"].get("alias_id") == identity))
        if table.endswith("name-analysis.tsv"):
            require(target, "item_id", next(item for item, ctx in contexts.items() if ctx[0]["before"].get("name_analysis_id") == identity))

    def mirror(value, table, key):
        if not isinstance(value, dict) or key not in value:
            raise EditorialDeltaError("naming current mirror lacks its row identity")
        for (name, primary, identity, field), (before, after) in edits.items():
            if name == table and primary == key and value[key] == identity:
                require(value, field, before)
                value[field] = after

    def selection(value, row):
        require(value, "item_id", row["item_id"])
        require(value, "rendering_id", row["before"]["selected_rendering_id"])
        require(value, "standard_owner_id", row["owner_id"])
        for field in ("english_main", "raw_selected_expression"):
            require(value, field, row["before"]["english_main"])
            value[field] = row["after"]["english_main"]
        if "current_local_candidate_key" in value:
            raise EditorialDeltaError("naming current selection already has a local successor")
        value["current_local_candidate_key"] = row["after"]["selected_rendering_id"]

    carriers = {}
    before_items = {item["item_id"]: copy.deepcopy(item["item_record"]) for item in items}
    for binding in items:
        item_id, item = binding["item_id"], binding["item_record"]
        projection = item.get("exact_current_projection", {})
        promotion = projection.get("promotion", {})
        kind = promotion.get("owner_table")
        if kind in {"entities", "terms"}:
            for value in promotion.get("owner_rows", []):
                mirror(value, f"data/termbase/{kind}.tsv", "entity_id" if kind == "entities" else "term_id")
        for value in promotion.get("matching_alias_rows", []):
            mirror(value, "data/termbase/aliases.tsv", "alias_id")
        for value in projection.get("name_analysis", []):
            mirror(value, "data/nomenclature/name-analysis.tsv", "name_analysis_id")
        if item_id not in contexts:
            if not _equal(item, before_items[item_id]):
                raise EditorialDeltaError("naming shared current mirror extends beyond the explicit scope")
            continue
        row, origin, original, owner_table, owner_key = contexts[item_id]
        if "current_reviewed_naming" in item:
            raise EditorialDeltaError("naming current item already has a reviewed successor")
        selection(projection["selection"], row)
        item["n4_system_review"]["canonical_rendering"] = row["after"]["english_main"]
        item["current_reviewed_naming"] = {"reviewed_delta": copy.deepcopy(row), "origin": copy.deepcopy(origin),
            "recorded_task_ids": copy.deepcopy(identities), "reports": copy.deepcopy(reports)}
        asset = item.get("actual_uses", {}).get("exact_scope_handoff_asset")
        if asset is None:
            continue
        if not isinstance(asset, str) or _relative(asset).as_posix() != asset or not asset.endswith(".jsonl"):
            raise EditorialDeltaError("naming handoff asset must be a canonical JSONL path")
        if asset not in carriers:
            raw = current.read_bytes(asset)
            carriers[asset] = [(_json(line), line) for line in raw.splitlines(keepends=True)]
        entries = carriers[asset]
        carrier = one([value for value, _ in entries], "item_id", item_id)
        refs = [ref for ref in binding["bindings"] if ref.get("path") == asset]
        if (len(refs) != 1 or _sha(current.read_bytes(asset)) != refs[0].get("sha256")
                or ("bytes" in refs[0] and (type(refs[0]["bytes"]) is not int
                    or refs[0]["bytes"] != len(current.read_bytes(asset))))):
            raise EditorialDeltaError("naming handoff differs from its current item byte binding")
        old_projection = original["exact_current_projection"]
        old_candidate = one(old_projection["rendering_candidates"], "rendering_id", row["before"]["selected_rendering_id"])
        require(carrier, "strategy", old_candidate["strategy"])
        carrier["strategy"] = row["after"]["candidate"]["strategy"]
        if isinstance(carrier.get("proposed_main"), dict):
            selection(carrier["proposed_main"], row)
            selected = carrier.get("selected_rendering_fields")
            require(selected, "rendering_id", row["before"]["selected_rendering_id"])
            require(selected, "english_form", row["before"]["english_main"])
            for field, value in row["after"]["candidate"].items():
                selected[field] = value
        else:
            require(carrier, "proposed_main", row["before"]["english_main"])
            require(carrier, "rendering_id", row["before"]["selected_rendering_id"])
            carrier["proposed_main"] = row["after"]["english_main"]
        if "exact_current_selection" in carrier:
            selection(carrier["exact_current_selection"], row)
        if "current_owner_row" in carrier:
            require(carrier["current_owner_row"], owner_key, row["owner_id"])
            mirror(carrier["current_owner_row"], owner_table, owner_key)
        if "standard_owner" in carrier:
            standard = carrier["standard_owner"]
            require(standard, "table", owner_table.removeprefix("data/"))
            require(standard, "row_key", {owner_key: row["owner_id"]})
            mirror(standard["fields"], owner_table, owner_key)
        for value in carrier.get("current_NAME_English_carriers", []):
            mirror(value, "data/nomenclature/name-analysis.tsv", "name_analysis_id")
        for value in carrier.get("aliases", []):
            mirror(value, "data/termbase/aliases.tsv", "alias_id")
        if "owner_main_relation" in carrier:
            relation = carrier["owner_main_relation"]
            old_owner = one(old_projection["promotion"]["owner_rows"], owner_key, row["owner_id"])
            new_owner = one(promotion["owner_rows"], owner_key, row["owner_id"])
            require(relation, "owner_english", old_owner["en_preferred"])
            require(relation, "main_english", row["before"]["english_main"])
            relation.update(owner_english=new_owner["en_preferred"], main_english=row["after"]["english_main"],
                            same_bytes=new_owner["en_preferred"] == row["after"]["english_main"])
    for table, ((columns, header), entries) in tables.items():
        result = [header]
        for value, raw in entries:
            old = copy.deepcopy(value)
            for (name, key, identity, field), (_, after) in edits.items():
                if name == table and value[key] == identity:
                    value[field] = after
            if value == old:
                result.append(raw)
            else:
                stream = io.StringIO(newline="")
                csv.writer(stream, delimiter="\t", lineterminator="\n").writerow([value[column] for column in columns])
                result.append(stream.getvalue().encode("utf-8"))
        updated = b"".join(result)
        if updated != current.read_bytes(table):
            files[table] = updated
    for asset, entries in carriers.items():
        updated = b"".join(raw if _equal(value, _json(raw)) else _encoded(value) + b"\n" for value, raw in entries)
        if updated != current.read_bytes(asset):
            files[asset] = updated

    def differences(item_id, old, new, pointer=""):
        if _equal(old, new):
            return
        if isinstance(old, dict) and isinstance(new, dict) and old.keys() <= new.keys():
            for key in sorted(new):
                target = pointer + "/" + key.replace("~", "~0").replace("/", "~1")
                if key in old:
                    differences(item_id, old[key], new[key], target)
                else:
                    changes.append({"item_id": item_id, "pointer": target, "before": None,
                                    "before_is_absent": True, "after": copy.deepcopy(new[key])})
        elif isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
            for number, (before, after) in enumerate(zip(old, new)):
                differences(item_id, before, after, pointer + f"/{number}")
        else:
            changes.append({"item_id": item_id, "pointer": pointer, "before": copy.deepcopy(old), "after": copy.deepcopy(new)})
    for binding in items:
        differences(binding["item_id"], before_items[binding["item_id"]], binding["item_record"])
        for ref in binding["bindings"]:
            if ref.get("path") in files:
                raw = files[ref["path"]]
                ref.update(sha256=_sha(raw), bytes=len(raw))
    return {"kind": "reviewed-naming-projection", "candidate_only": True, "formal_acceptance": False,
            "publishable": False, "item_bindings": items, "item_changes": changes, "files": files,
            "rendering_rows": proposals, "rendering_keys": keys}


def project_current_revision_table_mirrors(
    current_view: PinnedEditorialView, items_by_id: dict, field_changes: Sequence[dict],
) -> tuple[list[dict], list[dict]]:
    """Return exact existing current mirrors, never approval or new identities.

    Only established item/NAME and explicit promotion owner/alias projections,
    plus declared NAME handoffs, are known here. Shared promotion mirrors are
    returned for every explicitly related item; the caller must bind all their
    responsibilities. An absent relation is not invented or guessed by name.
    The caller merges these edits with reviewed item operations and revalidates
    pinned inputs before its single publication outlet.
    """
    if __package__:
        from .novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS, TERMBASE_TABLE_SCHEMAS
    else:
        from novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS, TERMBASE_TABLE_SCHEMAS
    if (not isinstance(current_view, PinnedEditorialView) or not isinstance(items_by_id, dict)
            or not isinstance(field_changes, (list, tuple))):
        raise EditorialDeltaError("current table mirrors need a pinned view, item map and field sequence")
    tables, assets, seen = {}, {}, set()
    item_ops, carriers = [], []
    required = {"item_id", "table", "row_key", "field", "before", "after", "table_sha256"}
    for row in field_changes:
        if (not isinstance(row, dict) or set(row) != required
                or any(not isinstance(row[key], str) for key in ("item_id", "table", "field", "before", "after"))):
            raise EditorialDeltaError("unsupported current table mirror operation")
        name, field, item_id = row["table"], row["field"], row["item_id"]
        table = Path(name).stem
        termbase = name == f"data/termbase/{table}.tsv" and table in {"entities", "terms", "aliases"}
        if not termbase and (name != f"data/nomenclature/{table}.tsv" or table not in NOMENCLATURE_TABLE_SCHEMAS):
            raise EditorialDeltaError("current table mirror needs a known canonical table")
        schema = (TERMBASE_TABLE_SCHEMAS if termbase else NOMENCLATURE_TABLE_SCHEMAS)[table]
        primary = schema[0]
        key = row["row_key"]
        if (not isinstance(key, dict) or set(key) != {primary}
                or not isinstance(key[primary], str) or not key[primary]):
            raise EditorialDeltaError("current table mirror needs one exact primary row key")
        protected = {primary, "item_id", "canonical_owner_id"}
        if termbase:
            protected.update({"entity_id", "term_id", "relation_type", "zh_canonical", "zh", "zh_alias",
                              "category", "first_source_unit", "valid_from_unit", "valid_to_unit"})
        if field not in schema or field in protected:
            raise EditorialDeltaError("current table mirror cannot change identity or ownership")
        selector = (name, key[primary], field)
        if selector in seen:
            raise EditorialDeltaError("conflicting or duplicate current table mirror operations")
        seen.add(selector)
        if name not in tables:
            raw = current_view.read_bytes(name)
            try:
                values = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True))
            except (UnicodeError, csv.Error) as exc:
                raise EditorialDeltaError("current mirror table is invalid TSV") from exc
            if (not values or tuple(values[0]) != schema
                    or any(len(value) != len(schema) for value in values[1:])):
                raise EditorialDeltaError("current mirror table has invalid headers or row widths")
            tables[name] = (_sha(raw), [dict(zip(schema, value)) for value in values[1:]])
        digest, records = tables[name]
        if not isinstance(row["table_sha256"], str) or row["table_sha256"].upper() != digest:
            raise EditorialDeltaError("current mirror table differs from its exact input hash")
        matches = [value for value in records if value[primary] == key[primary]]
        if (len(matches) != 1 or (not termbase and matches[0]["item_id"] != item_id)
                or matches[0][field] != row["before"]):
            raise EditorialDeltaError("current mirror table row before/owner is absent, duplicated or changed")
        binding = items_by_id.get(item_id)
        if (not isinstance(binding, dict) or binding.get("item_id") != item_id
                or not isinstance(binding.get("item_record"), dict) or binding["item_record"].get("item_id") != item_id):
            raise EditorialDeltaError("current mirror item identity is absent or inconsistent")
        if termbase:
            owner_table = "entities" if table == "aliases" else table
            owner_key = "entity_id" if owner_table == "entities" else "term_id"
            owner_id = matches[0][owner_key]
            mirror_name = "matching_alias_rows" if table == "aliases" else "owner_rows"
            matched_items = set()
            for related_id, related in items_by_id.items():
                record = related.get("item_record", {}) if isinstance(related, dict) else {}
                projection = record.get("exact_current_projection", {}) if isinstance(record, dict) else {}
                promotion = projection.get("promotion", {}) if isinstance(projection, dict) else {}
                if not isinstance(promotion, dict):
                    if related_id == item_id:
                        raise EditorialDeltaError("current termbase mirror lacks explicit promotion relations")
                    continue
                mirrors = promotion.get(mirror_name, [])
                found = [(index, value) for index, value in enumerate(mirrors)
                         if isinstance(value, dict) and value.get(primary) == key[primary]] if isinstance(mirrors, list) else []
                declares_owner = promotion.get("owner_id") == owner_id
                # An alias belongs only to its explicitly listed alias users,
                # not every item that shares the underlying entity owner.
                if not found and (table == "aliases" or not declares_owner) and related_id != item_id:
                    continue
                if (related.get("item_id") != related_id or record.get("item_id") != related_id
                        or not declares_owner or promotion.get("owner_table") != owner_table
                        or not isinstance(mirrors, list) or any(not isinstance(value, dict) for value in mirrors)
                        or len(found) != 1):
                    raise EditorialDeltaError("current termbase mirror owner/row relation is absent or ambiguous")
                owners = promotion.get("owner_rows")
                if (not isinstance(owners, list) or len(owners) != 1 or not isinstance(owners[0], dict)
                        or owners[0].get(owner_key) != owner_id):
                    raise EditorialDeltaError("current termbase mirror lacks its unique explicit owner")
                for holder, identity_field in ((projection.get("item", {}), "canonical_owner_id"),
                                                (projection.get("selection", {}), "standard_owner_id"),
                                                (record.get("n4_system_review", {}), "canonical_owner_id")):
                    if not isinstance(holder, dict) or (identity_field in holder and holder[identity_field] != owner_id):
                        raise EditorialDeltaError("current termbase mirror has conflicting owner identity")
                index, target = found[0]
                if target.get(owner_key) != owner_id or field not in target or not _equal(target[field], row["before"]):
                    raise EditorialDeltaError("current termbase mirror before/owner differs")
                item_ops.append({"record_key": related_id,
                    "pointer": f"/exact_current_projection/promotion/{mirror_name}/{index}/{field}",
                    "before": row["before"], "after": row["after"]})
                matched_items.add(related_id)
            if item_id not in matched_items:
                raise EditorialDeltaError("current termbase consumer lacks its explicit item projection")
            continue
        if table not in {"items", "name-analysis"}:
            continue
        projection = binding["item_record"].get("exact_current_projection", {})
        if not isinstance(projection, dict):
            raise EditorialDeltaError("current mirror projection is not an object")
        target, pointer = None, None
        if table == "items":
            target = projection.get("item")
            pointer = f"/exact_current_projection/item/{field}"
            if target is not None and not isinstance(target, dict):
                raise EditorialDeltaError("current item mirror is malformed")
        elif "name_analysis" in projection:
            names = projection["name_analysis"]
            if not isinstance(names, list) or any(not isinstance(value, dict) for value in names):
                raise EditorialDeltaError("current NAME mirror list is malformed")
            found = [(i, value) for i, value in enumerate(names) if value.get(primary) == key[primary]]
            if len(found) > 1:
                raise EditorialDeltaError("current NAME mirror identity is ambiguous")
            if found:
                index, target = found[0]
                pointer = f"/exact_current_projection/name_analysis/{index}/{field}"
        if target is not None:
            if target.get("item_id") != item_id:
                raise EditorialDeltaError("current item mirror owner differs")
            if field in target:
                if not _equal(target[field], row["before"]):
                    raise EditorialDeltaError("current item mirror before differs")
                item_ops.append({"record_key": item_id, "pointer": pointer, "before": row["before"], "after": row["after"]})
        if table != "name-analysis":
            continue
        refs, uses = binding.get("bindings", []), binding["item_record"].get("actual_uses", {})
        if not isinstance(refs, list) or any(not isinstance(ref, dict) for ref in refs) or not isinstance(uses, dict):
            raise EditorialDeltaError("current NAME handoff declarations are malformed")
        declared_paths = [ref.get("path") for ref in refs if ref.get("field") == "exact_scope_handoff_asset"]
        if uses.get("exact_scope_handoff_asset") is not None:
            declared_paths.append(uses["exact_scope_handoff_asset"])
        if any(not isinstance(path, str) for path in declared_paths):
            raise EditorialDeltaError("current NAME handoff declaration needs exact paths")
        paths = set(declared_paths)
        if not paths:
            continue
        if len(paths) != 1:
            raise EditorialDeltaError("current NAME handoff declaration is ambiguous")
        asset = next(iter(paths))
        if not isinstance(asset, str) or not asset.endswith(".jsonl") or _relative(asset).as_posix() != asset:
            raise EditorialDeltaError("current NAME handoff needs a canonical JSONL path")
        if asset not in assets:
            raw = current_view.read_bytes(asset)
            assets[asset] = (raw, [(i, line, _json(line)) for i, line in enumerate(raw.splitlines(), 1) if line.strip()])
        raw, lines = assets[asset]
        locks = [ref for ref in refs if ref.get("path") == asset]
        if not locks or any(not isinstance(ref.get("sha256"), str) or ref["sha256"].upper() != _sha(raw)
                            or ("bytes" in ref and (type(ref["bytes"]) is not int or ref["bytes"] != len(raw))) for ref in locks):
            raise EditorialDeltaError("current NAME handoff differs from its exact item binding")
        matches = [(i, line, value) for i, line, value in lines if isinstance(value, dict) and value.get("item_id") == item_id]
        if len(matches) != 1:
            raise EditorialDeltaError("current NAME handoff item record is absent or ambiguous")
        number, line, carrier = matches[0]
        if "current_NAME_English_carriers" not in carrier:
            continue
        names = carrier["current_NAME_English_carriers"]
        if not isinstance(names, list) or any(not isinstance(value, dict) for value in names):
            raise EditorialDeltaError("current NAME handoff mirror list is malformed")
        found = [(i, value) for i, value in enumerate(names) if value.get(primary) == key[primary]]
        if len(found) > 1:
            raise EditorialDeltaError("current NAME handoff mirror identity is ambiguous")
        if not found:
            continue
        index, target = found[0]
        if target.get("item_id") != item_id:
            raise EditorialDeltaError("current NAME handoff mirror owner differs")
        if field in target:
            if not _equal(target[field], row["before"]):
                raise EditorialDeltaError("current NAME handoff mirror before differs")
            carriers.append({"item_id": item_id, "asset": asset, "asset_sha256": _sha(raw),
                "line_1_based": number, "raw_line_sha256": _sha(line),
                "pointer": f"/current_NAME_English_carriers/{index}/{field}", "before": row["before"], "after": row["after"]})
    return item_ops, carriers


def project_reviewed_table_fields(baseline: dict, fields: Sequence[dict], chain: dict) -> dict:
    """Project locked table-field judgments into copied current item records.

    This finite legacy adapter creates neither literary approval nor receipts.
    Historical evidence stays immutable; NAME mirrors are returned as exact
    carrier operations for the existing carrier normalizer, not written here.
    """
    if __package__:
        from .novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS
    else:
        from novel_pipeline import NOMENCLATURE_TABLE_SCHEMAS
    if not isinstance(baseline, dict) or not isinstance(chain, dict) or not isinstance(fields, (list, tuple)):
        raise EditorialDeltaError("reviewed table projection requires a baseline, chain and field sequence")
    current, evidence, reviewed = (baseline.get("current_view"), baseline.get("evidence_view"), chain.get("evidence_view"))
    if any(not isinstance(view, PinnedEditorialView) for view in (current, evidence, reviewed)):
        raise EditorialDeltaError("reviewed table projection requires pinned current and original evidence views")
    scopes = chain.get("field_scope")
    if not isinstance(scopes, list) or len(scopes) != len(fields):
        raise EditorialDeltaError("reviewed table fields must cover the exact field scope")
    items = _factor_json_copy(baseline.get("item_bindings"))
    if not isinstance(items, list):
        raise EditorialDeltaError("reviewed table projection requires complete current items")
    by_id = {}
    for item in items:
        if (not isinstance(item, dict) or not isinstance(item.get("item_id"), str)
                or item["item_id"] in by_id or not isinstance(item.get("item_record"), dict)
                or item["item_record"].get("item_id") != item["item_id"]
                or not isinstance(item.get("bindings"), list)
                or any(not isinstance(ref, dict) for ref in item["bindings"])):
            raise EditorialDeltaError("reviewed table projection has ambiguous current items")
        by_id[item["item_id"]] = item

    def locks(rows):
        if not isinstance(rows, list):
            raise EditorialDeltaError("reviewed table projection requires original producer locks")
        result = {}
        for ref in rows:
            if (not isinstance(ref, dict) or not isinstance(ref.get("path"), str)
                    or _relative(ref["path"]).as_posix() != ref["path"] or ref["path"] in result
                    or not isinstance(ref.get("sha256"), str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", ref["sha256"])):
                raise EditorialDeltaError("reviewed table projection has invalid/duplicate producer locks")
            result[ref["path"]] = ref
        return result

    inputs = locks(chain.get("producer_input_files"))
    outputs = locks(chain.get("effective_producer_outputs", chain.get("producer_outputs")))
    old_bytes, current_bytes, source_bytes = {}, {}, {}

    def original(name):
        if name not in inputs:
            raise EditorialDeltaError("reviewed table/carrier has no producer input lock")
        if name not in old_bytes:
            raw = evidence.read_bytes(name)
            if _sha(raw) != inputs[name]["sha256"].upper():
                raise EditorialDeltaError("reviewed table/carrier original bytes differ from producer input lock")
            old_bytes[name] = raw
        return old_bytes[name]

    def active(name):
        if name not in current_bytes:
            current_bytes[name] = current.read_bytes(name)
        return current_bytes[name]

    selectors, scope_by_key = set(), {}
    for scope in scopes:
        if not isinstance(scope, dict) or set(scope) != {"item_id", "table", "row_key", "field", "origin"}:
            raise EditorialDeltaError("reviewed table field scope has an unsupported shape")
        key = _encoded({name: scope[name] for name in ("item_id", "table", "row_key", "field")})
        if key in scope_by_key:
            raise EditorialDeltaError("reviewed table field scope has duplicate selectors")
        scope_by_key[key] = scope
    table_cache, carrier_cache, carrier_rows, changes = {}, {}, {}, []
    for row in fields:
        required = {"item_id", "table", "row_key", "field", "before", "after"}
        if (not isinstance(row, dict) or not required <= row.keys() or row.keys() - required - {"basis"}
                or any(not isinstance(row[name], str) for name in ("item_id", "table", "field", "before", "after"))):
            raise EditorialDeltaError("reviewed table field has an unsupported operation shape")
        key = _encoded({name: row[name] for name in ("item_id", "table", "row_key", "field")})
        if key not in scope_by_key or key in selectors or row["item_id"] not in by_id:
            raise EditorialDeltaError("reviewed table field is outside scope or duplicated")
        selectors.add(key)
        origin = scope_by_key[key]["origin"]
        if (not isinstance(origin, dict) or set(origin) != {"path", "sha256", "line_1_based"}
                or not isinstance(origin.get("path"), str) or not isinstance(origin.get("sha256"), str)
                or origin.get("path") not in outputs or origin.get("sha256") != outputs[origin["path"]]["sha256"]
                or type(origin.get("line_1_based")) is not int or origin["line_1_based"] < 1):
            raise EditorialDeltaError("reviewed table field lacks its exact producer output origin")
        name = origin["path"]
        if name not in source_bytes:
            source_bytes[name] = reviewed.read_bytes(name)
            if _sha(source_bytes[name]) != origin["sha256"].upper():
                raise EditorialDeltaError("reviewed table field origin bytes differ")
        lines = source_bytes[name].splitlines()
        if origin["line_1_based"] > len(lines):
            raise EditorialDeltaError("reviewed table field origin line is absent")
        source = _json(lines[origin["line_1_based"] - 1])
        if (not isinstance(source, dict) or any(not _equal(source.get(name), row[name]) for name in
                ("table", "row_key", "field", "before", "after"))
                or ("item_id" in source and source["item_id"] != row["item_id"])
                or ("basis" in row and not _equal(row["basis"], source.get("basis")))):
            raise EditorialDeltaError("reviewed table operation differs from its locked original row")
        table, field, item_id = row["table"], row["field"], row["item_id"]
        if table == "data/nomenclature/items.tsv" and field == "notes":
            table_key = "item_id"
        elif table == "data/nomenclature/name-analysis.tsv" and field in set(NOMENCLATURE_TABLE_SCHEMAS["name-analysis"]) - {"item_id", "name_analysis_id"}:
            table_key = "name_analysis_id"
        else:
            raise EditorialDeltaError("unsupported reviewed table/field projection")
        if not isinstance(row["row_key"], dict) or set(row["row_key"]) != {table_key}:
            raise EditorialDeltaError("reviewed table projection needs one exact primary key")
        identity = row["row_key"][table_key]
        if not isinstance(identity, str) or not identity:
            raise EditorialDeltaError("reviewed table primary key is empty")
        if table not in table_cache:
            tables = []
            for raw in (original(table), active(table)):
                try:
                    records = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t", strict=True))
                except (UnicodeError, csv.Error) as exc:
                    raise EditorialDeltaError("reviewed table is invalid TSV") from exc
                if (not records or len(set(records[0])) != len(records[0]) or not {table_key, "item_id", field} <= set(records[0])
                        or any(len(values) != len(records[0]) for values in records[1:])):
                    raise EditorialDeltaError("reviewed table has ambiguous headers/row widths")
                tables.append([dict(zip(records[0], values)) for values in records[1:]])
            table_cache[table] = tables
        for records in table_cache[table]:
            matches = [value for value in records if value[table_key] == identity]
            if len(matches) != 1 or matches[0].get("item_id") != item_id or matches[0].get(field) != row["before"]:
                raise EditorialDeltaError("reviewed table before/owner is absent, duplicated or changed")
        binding = by_id[item_id]
        projection = binding["item_record"].get("exact_current_projection", {})
        if not isinstance(projection, dict):
            raise EditorialDeltaError("current item requires an exact projection object")
        if table_key == "item_id":
            target, pointer = projection.get("item"), "/exact_current_projection/item/notes"
        else:
            names = projection.get("name_analysis")
            if not isinstance(names, list):
                raise EditorialDeltaError("current NAME projection is absent or ambiguous")
            found = [(i, value) for i, value in enumerate(names) if isinstance(value, dict) and value.get(table_key) == identity]
            if len(found) != 1:
                raise EditorialDeltaError("current NAME projection is absent or ambiguous")
            index, target = found[0]
            pointer = f"/exact_current_projection/name_analysis/{index}/{field}"
        if not isinstance(target, dict) or target.get("item_id") != item_id or target.get(field) != row["before"]:
            raise EditorialDeltaError("current item projection differs from reviewed field before")
        target[field] = row["after"]
        changes.append({"item_id": item_id, "pointer": pointer, "before": row["before"], "after": row["after"], "origin": _factor_json_copy(origin)})
        if table_key == "item_id":
            continue
        paths = {ref.get("path") for ref in binding["bindings"] if ref.get("field") == "exact_scope_handoff_asset"}
        declared = binding["item_record"].get("actual_uses", {}).get("exact_scope_handoff_asset")
        if declared is not None:
            paths.add(declared)
        if len(paths) != 1:
            raise EditorialDeltaError("NAME projection requires one explicit current handoff")
        asset = next(iter(paths))
        if not isinstance(asset, str) or not asset.endswith(".jsonl") or _relative(asset).as_posix() != asset:
            raise EditorialDeltaError("NAME handoff must be a canonical JSONL path")
        refs = [ref for ref in binding["bindings"] if ref.get("path") == asset]
        raw = active(asset)
        if not refs or any(ref.get("sha256") != _sha(raw) or ref.get("bytes") != len(raw) for ref in refs):
            raise EditorialDeltaError("NAME handoff differs from its current item binding")
        if asset not in carrier_cache:
            carrier_cache[asset] = [blob.splitlines() for blob in (original(asset), raw)]
        selected = []
        for carrier_lines in carrier_cache[asset]:
            records = [(i, _json(line)) for i, line in enumerate(carrier_lines, 1)]
            matches = [(i, value) for i, value in records if isinstance(value, dict) and value.get("item_id") == item_id]
            if len(matches) != 1:
                raise EditorialDeltaError("NAME handoff item record is absent or ambiguous")
            number, carrier = matches[0]
            names = carrier.get("current_NAME_English_carriers")
            if not isinstance(names, list):
                raise EditorialDeltaError("NAME handoff mirror before/identity is absent, duplicated or changed")
            found = [(i, value) for i, value in enumerate(names) if isinstance(value, dict) and value.get(table_key) == identity]
            if len(found) != 1 or found[0][1].get("item_id") != item_id or found[0][1].get(field) != row["before"]:
                raise EditorialDeltaError("NAME handoff mirror before/identity is absent, duplicated or changed")
            selected.append((number, found[0][0]))
        if selected[0] != selected[1]:
            raise EditorialDeltaError("NAME handoff physical item/NAME locator changed")
        number, index = selected[0]
        carrier = carrier_rows.setdefault((asset, number), {"asset": asset, "asset_sha256": inputs[asset]["sha256"],
            "record_1_based": number, "raw_line_sha256": _sha(carrier_cache[asset][0][number - 1]),
            "selector": {"item_id": item_id}, "item_id": item_id, "operations": []})
        carrier["operations"].append({"op": "replace", "pointer": f"/current_NAME_English_carriers/{index}/{field}",
                                      "before": row["before"], "after": row["after"]})
    return {"kind": "reviewed-table-field-projection", "candidate_only": True, "formal_acceptance": False,
            "publishable": False, "item_bindings": items, "item_changes": changes,
            "carrier_rows": list(carrier_rows.values())}


def adapt_legacy_item_field_changes(accepted_baseline: dict, field_rows: Sequence[dict]) -> dict:
    """Convert locked producer-array locators into candidate current-item edits.

    This is a mechanical legacy adapter, not an acceptance check. Existing P
    files remain evidence; only copied current item records receive changes.
    The caller must bind the actual local P/C/A and its complete disposition,
    including any qualifications, before a candidate can become current.
    Non-document field rows are returned unexecuted for their own adapter.
    """
    if not isinstance(accepted_baseline, dict):
        raise EditorialDeltaError("legacy item adaptation requires a baseline object")
    view = accepted_baseline.get("evidence_view")
    if not callable(getattr(view, "read_bytes", None)) or not callable(getattr(view, "read_json", None)):
        raise EditorialDeltaError("legacy item adaptation requires the pinned evidence view")
    version = accepted_baseline.get("version_id")
    if not isinstance(version, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", version):
        raise EditorialDeltaError("legacy item adaptation requires an exact baseline version")
    if not isinstance(field_rows, (list, tuple)):
        raise EditorialDeltaError("legacy field rows must be a sequence")
    responsibilities = _factor_json_copy(accepted_baseline.get("package_responsibilities"))
    items = _factor_json_copy(accepted_baseline.get("item_bindings"))
    if not isinstance(responsibilities, list) or not responsibilities or not isinstance(items, list) or not items:
        raise EditorialDeltaError("legacy baseline requires responsibilities and complete item bindings")
    producers, batches = {}, set()
    for package in responsibilities:
        if not isinstance(package, dict) or not isinstance(package.get("receipts"), list):
            raise EditorialDeltaError("malformed legacy package responsibility")
        batch = package.get("batch_id")
        rows = [row for row in package["receipts"] if isinstance(row, dict) and row.get("role") == "producer"]
        if not isinstance(batch, str) or not batch or batch in batches or len(rows) != 1:
            raise EditorialDeltaError("legacy package needs one unambiguous producer")
        row = rows[0]
        path, digest = row.get("output_path"), row.get("output_sha256")
        if _relative(path).as_posix() != path or not path.endswith(".json"):
            raise EditorialDeltaError("legacy producer path must be canonical JSON evidence")
        if not isinstance(digest, str) or not re.fullmatch(r"[A-Fa-f0-9]{64}", digest) or path in producers:
            raise EditorialDeltaError("ambiguous legacy producer path/hash")
        producers[path] = {"batch_id": batch, "sha256": digest.upper(), "receipt": row}
        batches.add(batch)
    by_id = {}
    for binding in items:
        if not isinstance(binding, dict) or not isinstance(binding.get("item_record"), dict):
            raise EditorialDeltaError("malformed current item binding")
        item_id = binding.get("item_id")
        if (not isinstance(item_id, str) or not item_id or item_id in by_id
                or binding.get("batch_id") not in batches
                or binding["item_record"].get("item_id") != item_id):
            raise EditorialDeltaError("missing/duplicate current item identity or package")
        by_id[item_id] = binding

    loaded, operations, changes, remaining = {}, {}, [], []
    required = {"item_id", "document", "document_sha256", "pointer", "before", "after"}
    for row in _factor_json_copy(list(field_rows)):
        if not isinstance(row, dict):
            raise EditorialDeltaError("legacy field row must be an object")
        if "document" not in row:
            if "table" not in row:
                raise EditorialDeltaError("unrecognized legacy field locator")
            remaining.append(row)
            continue
        if (not required <= row.keys() or row.keys() - required - {"before_is_absent"}
                or not isinstance(row["document"], str)
                or row["document"] not in producers):
            raise EditorialDeltaError("unknown producer path or legacy document-row shape")
        path, item_id = row["document"], row["item_id"]
        producer = producers[path]
        digest = row["document_sha256"]
        if not isinstance(digest, str) or digest.upper() != producer["sha256"]:
            raise EditorialDeltaError("legacy document hash differs from its original producer")
        if path not in loaded:
            raw = view.read_bytes(path)
            if _sha(raw) != producer["sha256"]:
                raise EditorialDeltaError("legacy producer evidence bytes differ")
            document = view.read_json(path)
            records = document.get("item_records") if isinstance(document, dict) else None
            if not isinstance(records, list) or document.get("batch_id") != producer["batch_id"]:
                raise EditorialDeltaError("legacy producer records/package differ")
            positions = {}
            for index, record in enumerate(records):
                key = record.get("item_id") if isinstance(record, dict) else None
                if not isinstance(key, str) or not key or key in positions:
                    raise EditorialDeltaError("legacy producer item identity is not unique")
                positions[key] = index
            loaded[path] = records, positions
        records, positions = loaded[path]
        tokens = _tokens(row["pointer"])
        if (len(tokens) < 3 or tokens[0] != "item_records"
                or not re.fullmatch(r"0|[1-9][0-9]*", tokens[1])
                or not isinstance(item_id, str) or item_id not in by_id
                or positions.get(item_id) != int(tokens[1])):
            raise EditorialDeltaError("legacy item index/ID does not uniquely match its locked producer")
        binding = by_id[item_id]
        if (binding["batch_id"] != producer["batch_id"]
                or not _equal(binding["item_record"], records[int(tokens[1])])):
            raise EditorialDeltaError("current item differs from its locked original producer record")
        relative = "/" + "/".join(token.replace("~", "~0").replace("/", "~1") for token in tokens[2:])
        operation = _operation({"pointer": relative, "before": row["before"], "after": row["after"],
                                "before_is_absent": row.get("before_is_absent", False)})
        if operation["tokens"][0] == "item_id":
            raise EditorialDeltaError("legacy field adaptation cannot change item identity")
        _check_operation(binding["item_record"], operation)
        prior_operations = operations.setdefault(item_id, [])
        for prior in prior_operations:
            old, new = prior["tokens"], operation["tokens"]
            if old[:len(new)] == new or new[:len(old)] == old:
                raise EditorialDeltaError("duplicate or overlapping legacy item changes")
        prior_operations.append(operation)
        changes.append({"batch_id": binding["batch_id"], "item_id": item_id,
                        "pointer": relative, "before": row["before"], "after": row["after"],
                        **({"before_is_absent": row["before_is_absent"]} if "before_is_absent" in row else {}),
                        "legacy_locator": {key: row[key] for key in ("document", "document_sha256", "pointer")}})
    for item_id, pending in operations.items():
        by_id[item_id]["item_record"] = _apply(by_id[item_id]["item_record"], pending)
    return {"kind": "legacy-item-field-change-candidate", "candidate_only": True,
            "formal_acceptance": False, "publishable": False, "baseline_version_id": version,
            "item_bindings": items, "item_changes": sorted(changes, key=lambda row: (row["item_id"], row["pointer"])),
            "remaining_field_rows": remaining, "package_responsibilities": responsibilities,
            "original_producer_bindings": [{"path": path, "sha256": producers[path]["sha256"]}
                                           for path in sorted(loaded)],
            "pending": ["bind existing local P/C/A and complete adjudication conditions",
                        "handle remaining field rows and current carriers", "publication"]}


def m3_active_consumer_bindings(producers: Sequence[dict]) -> dict:
    """Select the explicit current-use attachments of already locked M3 Ps.

    The caller must verify the P/C/A chain and each producer's exact bytes.
    This pure selector neither opens attachments nor grants acceptance. The
    finite field contract below describes the installed 18-package schema:
    add a selector deliberately when that schema changes, never recurse over
    attachments or promote embedded baseline/source/evidence references to
    current files. Inline conditions and provenance stay intact in item_record.
    """
    direct = set("""
        actual_A_required_current_successor_bindings additional_current_source_asset
        complete_current_BC_local_rules_asset complete_owner_chain_interface_asset
        complete_package_condition_asset current_alias_copy_operation_asset
        current_condition_successor_asset current_effective_representation_asset
        current_interpretation_asset current_legacy_prose_priority_asset
        current_local_source_index_asset current_original_P_priority_asset
        current_owner_successor_asset current_package_1518_source_binding_asset
        current_source_rebinding_asset current_use_asset exact_scope_handoff_asset
        explicit_current_Nie_consumption_asset nine_source_form_current_limits_asset
        shared_additional_asset shared_record_asset shared_root_component_asset
    """.split())
    nested = {
        "current_exact_map_override_asset": ({"path", "sha256"}, ("path",)),
        "current_exact_map_source_index": ({"path", "sha256"}, ("path",)),
        "current_original_P_interface_asset": ({"path", "sha256"}, ("path",)),
        "current_inherited_AA_exact_bindings":
            ({"asset", "source_key_sha256s", "count"}, ("asset",)),
        "current_1931_numeral_return":
            ({"original_producer_task_id", "delta_asset", "source_asset",
              "source_key_sha256s", "new_P_not_old_A"}, ("delta_asset", "source_asset")),
        "R038_routing_not_new_identity":
            ({"source_key_sha256", "carrier_asset", "direct_item_ids",
              "routing_item_ids", "limit"}, ("carrier_asset",)),
    }
    inline = set("""
        additional_source_key_sha256s counts_are_aggregate_records_not_unique_occurrences
        current_condition_successor_source_key current_condition_successor_source_keys
        current_effective_original_P_successor current_exact_map_override_source_keys
        current_exact_map_overrides current_exact_map_priority
        current_original_P_confirmation_correction current_original_P_interface_successor
        current_source_bindings explicit_dependency_edges same_existing_use_no_extra_occurrence
        scope_limit shared_root_interface_rule shared_root_interface_source_keys source_key_sha256s
    """.split())
    known = direct | set(nested) | inline | {"conditional_carrier"}
    if not isinstance(producers, (list, tuple)) or not producers:
        raise EditorialDeltaError("current M3 producers must be a nonempty sequence")
    bindings, items, batches, owners, aliases = {}, [], set(), set(), {}

    def logical(value):
        path = _relative(value).as_posix()
        if value != path:
            raise EditorialDeltaError("current attachment paths must use canonical forward slashes")
        prior = aliases.setdefault(path.casefold(), path)
        if prior != path:
            raise EditorialDeltaError(f"case-aliased current attachment: {path}")
        return path

    for producer in producers:
        if not isinstance(producer, dict):
            raise EditorialDeltaError("current M3 producer must be an object")
        batch = producer.get("batch_id")
        records, attachments = producer.get("item_records"), producer.get("attachments")
        if not isinstance(batch, str) or not batch or batch in batches:
            raise EditorialDeltaError("missing or duplicate current M3 batch_id")
        if not isinstance(records, list) or not records or not isinstance(attachments, list):
            raise EditorialDeltaError("current M3 producer requires item_records and attachments")
        batches.add(batch)
        lock_index = {}
        for attachment in attachments:
            if isinstance(attachment, dict) and isinstance(attachment.get("formal_target_path"), str):
                lock_index.setdefault(attachment["formal_target_path"], []).append(attachment)
        for original in records:
            item = _factor_json_copy(original)
            item_id = item.get("item_id") if isinstance(item, dict) else None
            uses = item.get("actual_uses") if isinstance(item, dict) else None
            if not isinstance(item_id, str) or not item_id or item_id in owners:
                raise EditorialDeltaError("missing or duplicate current M3 item_id")
            if not isinstance(uses, dict) or set(uses) - known:
                raise EditorialDeltaError(f"unrecognized current actual_uses fields: {item_id}")
            owners.add(item_id)
            selected = []

            def select(field, value, explicit_hash=None):
                path = logical(value)
                locks = lock_index.get(path, [])
                if len(locks) != 1:
                    raise EditorialDeltaError(f"current attachment needs exactly one lock: {path}")
                lock = locks[0]
                digest, size = lock.get("sha256"), lock.get("bytes")
                if not isinstance(digest, str) or not re.fullmatch(r"[0-9A-Fa-f]{64}", digest):
                    raise EditorialDeltaError(f"invalid current attachment SHA256: {path}")
                if type(size) is not int or size < 0:
                    raise EditorialDeltaError(f"invalid current attachment byte count: {path}")
                digest = digest.upper()
                if explicit_hash is not None and (not isinstance(explicit_hash, str)
                        or explicit_hash.upper() != digest):
                    raise EditorialDeltaError(f"current reference/attachment hash conflict: {path}")
                binding = {"path": path, "sha256": digest, "bytes": size}
                if path in bindings and bindings[path] != binding:
                    raise EditorialDeltaError(f"conflicting current attachment locks: {path}")
                bindings[path] = binding
                selected.append({"field": field, **binding})

            for field in sorted(uses):
                value = uses[field]
                if field in direct:
                    select(field, value)
                elif field in nested:
                    allowed, paths = nested[field]
                    if not isinstance(value, dict) or set(value) != allowed:
                        raise EditorialDeltaError(f"unrecognized current reference shape: {field}")
                    for key in paths:
                        select(f"{field}.{key}", value[key], value.get("sha256"))
                elif field == "conditional_carrier":
                    if isinstance(value, str):
                        select(field, value)
                    elif value is not None and not isinstance(value, dict):
                        raise EditorialDeltaError("conditional_carrier must be a path, object or null")
            items.append({"batch_id": batch, "item_id": item_id,
                          "item_record": item, "bindings": selected})
    return {"kind": "m3-explicit-current-consumer-bindings", "valid": True,
            "formal_acceptance": False, "publishable": False,
            "attachment_bytes_verified": False, "dependency_closure_proven": False,
            "producer_count": len(batches), "item_count": len(items),
            "bindings": [bindings[path] for path in sorted(bindings)],
            "item_bindings": sorted(items, key=lambda row: (row["batch_id"], row["item_id"])),
            "gaps": []}


def _factor_json_copy(value: Any) -> Any:
    """Read raw JSON strictly, or copy an already-parsed JSON-only value."""
    if isinstance(value, (str, bytes)):
        return _json(value)

    def check(node):
        if type(node) is dict:
            if any(type(key) is not str for key in node):
                raise EditorialDeltaError("factor input requires string JSON object keys")
            for child in node.values():
                check(child)
        elif type(node) is list:
            for child in node:
                check(child)
        elif type(node) not in (str, int, float, bool, type(None)):
            raise EditorialDeltaError("factor input requires JSON values, not Python coercions")

    check(value)
    try:
        return _json(_encoded(value))
    except (TypeError, ValueError) as exc:
        raise EditorialDeltaError(f"invalid factor JSON: {exc}") from exc


def plan_exact_use_errata(
    current_rows: Sequence[dict | str | bytes], value_pool: dict | str | bytes,
    assignments: Sequence[dict | str | bytes],
) -> dict:
    """Compile explicit shared values/targets into candidate exact operations.

    Current rows contain current_asset, current_asset_sha256, source_key_sha256,
    record_sha256 and the complete record; current_line_1_based is optional.
    record_sha256 locks _encoded(record), not its original physical line bytes.
    Each assignment contains binding (the four identities/hashes), row (all
    original non-operations metadata), operations and an opaque unresolved list.
    Operations supply pointer/op/after_ref, optionally expected_before, plus any
    complete original metadata. Values are keyed by SHA256(_encoded(value)).
    Before values come from the one locked record, never an earlier operation.

    The caller must verify physical asset bytes/locators and literary scope.
    This pure function checks their consistency, not their external truth or
    the applicability of prose conditions. It neither installs nor accepts.
    """
    if any(not isinstance(value, (list, tuple)) for value in (current_rows, assignments)):
        raise EditorialDeltaError("errata rows and assignments must be ordered sequences")
    fields = {"current_asset", "current_asset_sha256", "source_key_sha256", "record_sha256"}

    def digest(value):
        if not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value):
            raise EditorialDeltaError("errata requires canonical exact SHA256 identities")
        return value

    def binding(value):
        if not isinstance(value, dict) or set(value) != fields:
            raise EditorialDeltaError("errata binding requires exact asset/source/record identities")
        if _relative(value["current_asset"]).as_posix() != value["current_asset"]:
            raise EditorialDeltaError("errata asset must be a canonical project-relative path")
        for name in fields - {"current_asset"}:
            digest(value[name])
        return value["current_asset"], value["source_key_sha256"]

    pool = _factor_json_copy(value_pool)
    if not isinstance(pool, dict):
        raise EditorialDeltaError("errata value pool must be an object")
    for key, value in pool.items():
        if digest(key) != _sha(_encoded(value)):
            raise EditorialDeltaError("errata value pool hash mismatch")
    records, asset_hashes = {}, {}
    for supplied in current_rows:
        row = _factor_json_copy(supplied)
        if (not isinstance(row, dict) or not fields | {"record"} <= row.keys()
                or row.keys() - fields - {"record", "current_line_1_based"}):
            raise EditorialDeltaError("errata current row requires a complete locked record")
        lock = {key: row[key] for key in fields}
        identity = binding(lock)
        record = row["record"]
        if (identity in records or not isinstance(record, dict)
                or _sha(_encoded(record)) != row["record_sha256"]):
            raise EditorialDeltaError("duplicate errata target or record hash mismatch")
        association = record.get("association")
        if not isinstance(association, dict) or association.get("source_key_sha256") != identity[1]:
            raise EditorialDeltaError("errata source key differs from the complete current record")
        if ("current_line_1_based" in row and (type(row["current_line_1_based"]) is not int
                or row["current_line_1_based"] < 1)):
            raise EditorialDeltaError("errata current line must be a positive integer")
        asset, expected = row["current_asset"], row["current_asset_sha256"]
        if asset in asset_hashes and asset_hashes[asset] != expected:
            raise EditorialDeltaError("errata rows disagree on their current asset hash")
        asset_hashes[asset], records[identity] = expected, row
    output, unresolved, locks, pending = [], [], [], {}
    for supplied in assignments:
        assignment = _factor_json_copy(supplied)
        if (not isinstance(assignment, dict) or set(assignment) != {"binding", "row", "operations", "unresolved"}
                or not isinstance(assignment["row"], dict) or "operations" in assignment["row"]
                or not isinstance(assignment["operations"], list) or not isinstance(assignment["unresolved"], list)
                or not (assignment["operations"] or assignment["unresolved"])):
            raise EditorialDeltaError("errata assignment requires explicit operations or unresolved material")
        lock, metadata = assignment["binding"], assignment["row"]
        identity = binding(lock)
        if identity not in records or any(records[identity][key] != lock[key] for key in fields):
            raise EditorialDeltaError("errata assignment is outside its exact current scope/hash")
        current = records[identity]
        for key in fields:
            if key in metadata and metadata[key] != lock[key]:
                raise EditorialDeltaError("errata row metadata conflicts with its target binding")
        if "current_line_1_based" in metadata and (
                type(metadata["current_line_1_based"]) is not int
                or metadata["current_line_1_based"] != current.get("current_line_1_based")):
            raise EditorialDeltaError("errata row line differs from its supplied current locator")
        if "raw_record_sha256" in metadata:
            provenance = current["record"].get("raw_source")
            if not isinstance(provenance, dict) or metadata["raw_record_sha256"] != provenance.get("raw_record_sha256"):
                raise EditorialDeltaError("errata source provenance hash differs from its current record")
        operations = []
        for target in assignment["operations"]:
            if (not isinstance(target, dict) or not {"pointer", "op", "after_ref"} <= target.keys()
                    or {"before", "after"}.intersection(target)):
                raise EditorialDeltaError("errata operation needs pointer/op/after_ref, not repeated values")
            value_ref = digest(target["after_ref"])
            if value_ref not in pool:
                raise EditorialDeltaError("errata operation refers to a missing locked value")
            tokens = _tokens(target["pointer"])
            before = (None if target["op"] == "add" else
                      _member(_parent(current["record"], tokens), tokens[-1]))
            if "expected_before" in target and not _equal(target["expected_before"], before):
                raise EditorialDeltaError("errata expected before differs from the locked current record")
            operation = {key: value for key, value in target.items() if key not in {"after_ref", "expected_before"}}
            operation.update(before=copy.deepcopy(before), after=copy.deepcopy(pool[value_ref]))
            checked = _operation(operation, explicit=True)
            _check_operation(current["record"], checked)
            bucket = pending.setdefault(identity, {})
            for prior, previous in bucket.items():
                if prior == tokens and _equal(previous, operation):
                    continue  # Preserve identical occurrences and their order.
                if tokens[:len(prior)] == prior or prior[:len(tokens)] == tokens:
                    raise EditorialDeltaError("conflicting/ancestor-descendant errata targets")
            bucket[tokens] = operation
            operations.append(operation)
        output.append({**metadata, "operations": operations})
        locks.append(copy.deepcopy(lock))
        if assignment["unresolved"]:
            unresolved.append({"binding": copy.deepcopy(lock), "row": copy.deepcopy(metadata),
                               "unresolved": copy.deepcopy(assignment["unresolved"])})
    return {"status": "candidate-only", "formal_acceptance": False, "publishable": False,
            "asset_bytes_verified": False, "applicability_proven": False,
            "unresolved": unresolved, "all_assignments_resolved": not unresolved,
            "bindings": locks, "factored": factor_exact_operations(output)}


def factor_exact_operations(rows: Sequence[dict | str | bytes]) -> dict:
    """Factor only identical complete operation objects; retain every binding.

    Raw JSON rows are parsed with duplicate-key rejection. Already-parsed dicts
    must originate from an equally strict parser: discarded duplicates cannot be
    recovered. JSON object key order is immaterial; array/row/operation order and
    scalar types remain exact. This is an in-memory candidate representation,
    not operation validation, baseline proof, literary acceptance or a manifest.
    """
    if not isinstance(rows, (list, tuple)):
        raise EditorialDeltaError("factor rows must be an ordered list or tuple")
    original, factored, pool = [], [], {}
    for value in rows:
        row = _factor_json_copy(value)
        if not isinstance(row, dict) or not isinstance(row.get("operations"), list):
            raise EditorialDeltaError("factor row requires an operations array")
        original.append(row)
        references = []
        for operation in row["operations"]:
            if not isinstance(operation, dict):
                raise EditorialDeltaError("factor operations must be JSON objects")
            encoded = _encoded(operation)
            key = _sha(encoded)
            if key in pool and _encoded(pool[key]) != encoded:
                raise EditorialDeltaError("factor operation digest collision")
            pool[key] = operation
            references.append(key)
        factored.append({**row, "operations": references})
    return {"status": "candidate-only", "formal_acceptance": False, "publishable": False,
            "rows_sha256": _sha(_encoded(original)), "rows": factored,
            "operation_pool": {key: pool[key] for key in sorted(pool)}}


def expand_exact_operations(factored: dict | str | bytes) -> list[dict]:
    """Verify and reverse factoring without accepting or applying any operation."""
    document = _factor_json_copy(factored)
    fields = {"status", "formal_acceptance", "publishable", "rows_sha256", "rows", "operation_pool"}
    if (not isinstance(document, dict) or set(document) != fields
            or document["status"] != "candidate-only" or document["formal_acceptance"] is not False
            or document["publishable"] is not False or not isinstance(document["rows"], list)
            or not isinstance(document["operation_pool"], dict)):
        raise EditorialDeltaError("invalid candidate-only operation factor")
    pool = document["operation_pool"]
    for key, operation in pool.items():
        if (not re.fullmatch(r"[A-F0-9]{64}", key) or not isinstance(operation, dict)
                or _sha(_encoded(operation)) != key):
            raise EditorialDeltaError("factor operation pool digest mismatch")
    rows, used = [], set()
    for row in document["rows"]:
        if not isinstance(row, dict) or not isinstance(row.get("operations"), list):
            raise EditorialDeltaError("factored row requires an operations reference array")
        operations = []
        for key in row["operations"]:
            if not isinstance(key, str) or key not in pool:
                raise EditorialDeltaError("missing/invalid factor operation reference")
            used.add(key)
            operations.append(copy.deepcopy(pool[key]))
        rows.append({**row, "operations": operations})
    if used != set(pool):
        raise EditorialDeltaError("factor operation pool contains unreferenced entries")
    if _sha(_encoded(rows)) != document["rows_sha256"]:
        raise EditorialDeltaError("factor expanded rows digest mismatch")
    return rows


def read_evidence_selection(
    root: Path, path: str, sha256: str, *, commit_oid: str | None = None,
    line_1_based: int | None = None, pointer: str | None = None,
    record_bundle: str | None = None, record_version: str | None = None,
    judgment_view: str | None = None,
) -> dict:
    """Read one exact original or an exact excerpt, without copying a bundle.

    The original file is verified before selection. A Git revision is explicit,
    never HEAD or a fallback search. Selecting an excerpt neither changes the
    locked original nor claims that its whole literary scope has been reviewed.
    """
    name = _relative(path).as_posix()
    binding = [{"path": name, "storage_path": name, "sha256": sha256}]
    if sum(value is not None for value in (commit_oid, record_bundle, judgment_view)) > 1:
        raise EditorialDeltaError("choose one explicit evidence storage representation")
    if (record_bundle is None) != (record_version is None):
        raise EditorialDeltaError("record bundle and version must be selected together")
    document = None
    if record_bundle is not None or judgment_view is not None:
        try:
            from .evidence_views import SelectedEvidenceViews
        except ImportError:
            from evidence_views import SelectedEvidenceViews
        view = SelectedEvidenceViews(root,
            record_bundles=[record_bundle] if record_bundle else (),
            judgment_views=[judgment_view] if judgment_view else ())
        selection = view.selected.get(name)
        if selection is None or (record_bundle and selection[3] != record_version):
            raise EditorialDeltaError("explicit representation/version does not contain the selected original")
        reference = {"path": name, "sha256": sha256}
        raw = view.read_bytes(reference)
        if judgment_view is not None and pointer is not None and line_1_based is None:
            document = view.read_document(reference)
    else:
        view = (GitPinnedEditorialView(root, binding, commit_oid=commit_oid)
                if commit_oid is not None else PinnedEditorialView(root, binding))
        raw = view.read_bytes(name)
    selected = raw
    if line_1_based is not None:
        lines = raw.splitlines()
        if type(line_1_based) is not int or not 1 <= line_1_based <= len(lines):
            raise EditorialDeltaError("evidence line must identify an existing one-based line")
        selected = lines[line_1_based - 1]
    if pointer is not None:
        content = document if document is not None else _json(selected)
        if pointer != "":
            for token in _tokens(pointer):
                content = _member(content, token)
    else:
        content = selected.decode("utf-8-sig")
    source = {"path": name, "sha256": _sha(raw)}
    if commit_oid is not None:
        source["commit"] = commit_oid
    if record_bundle is not None:
        source.update(record_bundle=record_bundle, record_version=record_version)
    if judgment_view is not None:
        source["judgment_view"] = judgment_view
    return {"source": source, "selection": {"line_1_based": line_1_based, "pointer": pointer},
            "content": content}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--field-deltas", type=Path, action="append", default=[])
    parser.add_argument("--use-deltas", type=Path, action="append", default=[])
    parser.add_argument("--baseline-hashes", type=Path, help="JSON object mapping repository-relative targets to SHA256")
    parser.add_argument("--normalize-bundle", type=Path, help="Losslessly normalize a frozen bundle; no delta application or acceptance")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--read-evidence", help="Read one repository-relative original without writing or granting acceptance")
    parser.add_argument("--evidence-sha256", help="Exact original SHA256, required with --read-evidence")
    parser.add_argument("--evidence-commit", help="Full immutable Git commit for the selected historical original")
    parser.add_argument("--record-bundle", help="Explicit base/changes representation of the selected JSONL original")
    parser.add_argument("--record-version", help="Exact version ID within --record-bundle")
    parser.add_argument("--judgment-view", help="Complete-equivalent reading representation; signature still uses the original Git bytes")
    parser.add_argument("--line", type=int, help="Read this one-based line of the verified original")
    parser.add_argument("--json-pointer", help="Read this exact JSON value, optionally within --line; empty means the root")
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve(strict=True)
        if args.read_evidence is not None:
            if args.output or args.field_deltas or args.use_deltas or args.baseline_hashes or args.normalize_bundle:
                raise EditorialDeltaError("read-evidence cannot be combined with preparation or output options")
            result = read_evidence_selection(
                root, args.read_evidence, args.evidence_sha256,
                commit_oid=args.evidence_commit, line_1_based=args.line, pointer=args.json_pointer,
                record_bundle=args.record_bundle, record_version=args.record_version,
                judgment_view=args.judgment_view,
            )
            print(json.dumps(result, ensure_ascii=False))
            return 0
        if any(value is not None for value in (args.evidence_sha256, args.evidence_commit, args.line,
                args.json_pointer, args.record_bundle, args.record_version, args.judgment_view)):
            raise EditorialDeltaError("evidence selection options require --read-evidence")
        if args.output is None:
            raise EditorialDeltaError("preparation requires --output")
        if args.normalize_bundle:
            if args.field_deltas or args.use_deltas or args.baseline_hashes:
                raise EditorialDeltaError("normalize-bundle cannot be combined with delta preparation options")
            result = normalize_bundle(root, args.normalize_bundle, args.output)
            print(json.dumps({"output": str(args.output), **result}, ensure_ascii=False))
            return 0
        hashes = _json(_inside(root, args.baseline_hashes).read_bytes()) if args.baseline_hashes else None
        if hashes is not None and not isinstance(hashes, dict):
            raise EditorialDeltaError("baseline hashes must be a JSON object")
        result = prepare_editorial_delta(root, args.field_deltas, args.use_deltas, args.output, baseline_hashes=hashes)
        print(json.dumps({"output": str(args.output), "targets": len(result["targets"]), "unique_operations": result["unique_operations"], "formal_acceptance": False}))
        return 0
    except (EditorialDeltaError, OSError, TypeError, ValueError) as exc:
        print(f"editorial-delta: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
