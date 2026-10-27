#!/usr/bin/env python3
"""Regenerate the terminal-M2 recall projection from locked literary ledgers.

The existing projection contains the last accepted mechanical topology and the
legacy-only payloads that no longer have a live Python declaration.  The
current producer ledgers are authoritative for all fields they own.  This
script therefore performs a strict reconstruction rather than editing shards
in place:

* validate every authority ledger and all known M1/M2 repair sentinels;
* retain only legacy payloads for which no literary authority ledger exists;
* overlay producer-reviewed N0/N1, addition, form, correction, source,
  retirement, and upstream records without inventing literary prose;
* rebuild stable keys, payload hashes, shards, manifest, and loader constants;
* emit a complete producer-adoption review queue, but never adopt on the
  producer's behalf.

Dry-run is the default and never writes.  ``--execute`` is the only writing
mode.  It is fail-closed, rechecks every input hash immediately before commit,
and replaces the projection directory and loader with rollback protection.
The old producer-adoption record is deliberately left untouched so the strict
loader continues to reject the new manifest until the named producer reviews
and adopts the emitted queue.
"""

from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import pprint
import re
import shutil
import tempfile
from typing import Any, Iterable, Mapping, Sequence
import uuid


ROOT = Path(__file__).resolve().parents[2]
DISCOVERY = ROOT / "data/nomenclature/discovery"
PROJECTION_DIR = DISCOVERY / "m2-recall-mechanical-projection"
MANIFEST_PATH = PROJECTION_DIR / "manifest.json"
LOADER_PATH = ROOT / "scripts/m2_recall_projection.py"
ADOPTION_PATH = (
    DISCOVERY / "m2-recall-mechanical-projection-producer-adoption.json"
)
ADOPTION_DOSSIER_RELATIVE_PATH = (
    "data/nomenclature/discovery/"
    "m2-recall-mechanical-projection-producer-adoption.md"
)
ADOPTION_REQUEST_PATH = (
    ROOT
    / "build/staging/"
    "m2-recall-projection-producer-adoption-request-20260831.json"
)
PRODUCER_REVIEW_QUEUE_PATH = (
    ROOT
    / "build/staging/"
    "m2-recall-projection-producer-review-queue-20260831.jsonl"
)

MIGRATION_HELPER_TASK_ID = "/root/m2_projection_regenerator"
PRODUCER_TASK_ID = "/root/m2_178_200_close_read"
STATUS = "mechanically-extracted"
SHARD_SIZE = 50

AUTHORITY_RELATIVE_PATHS = {
    "additions": (
        "data/nomenclature/discovery/"
        "m2-post-n0-accepted-additions-literary-ledger.jsonl"
    ),
    "forms": (
        "data/nomenclature/discovery/"
        "m2-post-n0-accepted-forms-literary-ledger.jsonl"
    ),
    "corrections": (
        "data/nomenclature/discovery/"
        "m2-post-n0-existing-item-corrections-literary-ledger.jsonl"
    ),
    "n0_literary": (
        "data/nomenclature/discovery/"
        "m2-n0-final-producer-literary-ledger.jsonl"
    ),
    "n0_routing": (
        "data/nomenclature/discovery/"
        "m2-n0-final-producer-routing-ledger.jsonl"
    ),
    "n1_literary": (
        "data/nomenclature/discovery/"
        "m2-n1-final-producer-literary-ledger.jsonl"
    ),
    "upstream": (
        "data/nomenclature/discovery/"
        "m2-upstream-contract-producer-ledger.jsonl"
    ),
    "retirements": (
        "data/nomenclature/discovery/"
        "m2-final-producer-retirement-literary-ledger.jsonl"
    ),
    "form_retirements": (
        "data/nomenclature/discovery/"
        "m2-post-n0-form-retirements-literary-ledger.jsonl"
    ),
    "sources": (
        "data/nomenclature/discovery/"
        "m2-post-n0-source-additions-literary-ledger.jsonl"
    ),
}

EXPECTED_AUTHORITY_COUNTS = {
    "additions": 1353,
    "forms": 297,
    "corrections": 316,
    "n0_literary": 1626,
    "n0_routing": 1626,
    "n1_literary": 3298,
    "upstream": 1791,
    "retirements": 19,
    "form_retirements": 1,
    "sources": 16,
}

EXPECTED_FAMILY_COUNTS = {
    "batch_scope": 139,
    "existing_item_correction": 316,
    "existing_name_correction": 118,
    "extension_batch_scope": 21,
    "extension_n0_change": 51,
    "form": 477,
    "form_rejection": 31,
    "form_retirement": 1,
    "n0_change": 139,
    "name_analysis": 438,
    "new_item": 1791,
    "relation": 206,
    "source_addition": 19,
}

NEW_N0_BATCH_SENTINELS = {
    "M2-N0-V06-07": "SU-000530",
    "M2-N0-V11-14": "SU-001770",
    "M2-N0-V12-09": "SU-001882",
}
FIRST_SCOPE_ITEM_SENTINELS = {
    "NOM-001984": "SU-000530",
    "NOM-003336": "SU-001882",
    "NOM-003337": "SU-001770",
}

ITEM_FIELDS = (
    "item_id",
    "zh_form",
    "kind",
    "batch_id",
    "first_source_unit",
    "context_anchor",
    "depth",
    "cultural_density",
    "recurrence_scope",
    "mistranslation_risk",
    "novel_sense",
    "boundary",
    "morphology",
    "search_scope",
    "upstream_decision",
    "n1_batch",
)
FORM_FIELDS = (
    "item_id",
    "zh_form",
    "relation_type",
    "anchor",
    "unit",
    "boundary",
)
SOURCE_FIELDS = (
    "source_id",
    "tier",
    "language",
    "source_kind",
    "authority_level",
    "title",
    "publisher_or_owner",
    "locator",
    "accessed_at",
    "allowed_use",
    "notes",
)
FORM_RETIREMENT_FIELDS = ("form_id", "item_id", "zh_form", "reason")
RELATION_FIELDS = ("subject_id", "relation", "object_id", "anchor", "rationale")
NAME_FIELDS = {
    "structure_type",
    "surname_zh",
    "given_name_zh",
    "literal_elements",
    "allusion_or_resonance",
    "relationship_scope",
    "disclosure_constraint",
    "notes",
}
NAME_KINDS = {"person-name", "nickname", "alias", "title", "epithet"}
N0_MODES = ("additions", "relabels", "removals", "rejections")

ROW_KEYS = {
    "family",
    "stable_key",
    "source_module",
    "source_line_family",
    "authority_ledgers",
    "canonical_payload",
    "payload_sha256",
    "migration_helper_task_id",
    "status",
    "requires_producer_adoption",
}

HEX64_RE = re.compile(r"[0-9A-F]{64}\Z")


class PreflightError(RuntimeError):
    """Raised only after a complete, user-readable blocker report is built."""


@dataclass(frozen=True)
class Snapshot:
    """Byte-level prestate used to prevent a mixed concurrent commit."""

    files: dict[str, str | None]


@dataclass
class BuildResult:
    rows_by_family: dict[str, list[dict[str, Any]]]
    shard_bytes: dict[str, bytes]
    manifest: dict[str, Any]
    manifest_bytes: bytes
    loader_bytes: bytes
    adoption_request_bytes: bytes
    review_queue_bytes: bytes
    pending_adoption: dict[str, Any]
    diff: dict[str, Any]
    input_snapshot: Snapshot


def canonical_json(value: object) -> str:
    """Return the byte-canonical JSON representation used by the loader."""

    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def canonical_sha256(value: object) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest().upper()


def raw_sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def pretty_json_bytes(value: object) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")


def _object_without_duplicate_keys(
    pairs: list[tuple[str, Any]],
) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def strict_json(text: str, *, context: str) -> Any:
    try:
        return json.loads(text, object_pairs_hook=_object_without_duplicate_keys)
    except (json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"{context} is not strict JSON: {exc}") from exc


def _validate_text_bytes(raw: bytes, *, context: str) -> None:
    if raw.startswith(b"\xef\xbb\xbf") or b"\r" in raw or not raw.endswith(b"\n"):
        raise ValueError(f"{context} must be UTF-8 LF with trailing LF and no BOM")


def read_jsonl(path: Path) -> tuple[bytes, list[dict[str, Any]]]:
    raw = path.read_bytes()
    _validate_text_bytes(raw, context=path.relative_to(ROOT).as_posix())
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            raise ValueError(f"blank JSONL line: {path}:{line_number}")
        row = strict_json(line, context=f"{path}:{line_number}")
        if not isinstance(row, dict):
            raise ValueError(f"JSONL row is not an object: {path}:{line_number}")
        rows.append(row)
    return raw, rows


def stable_key(family: str, payload: Mapping[str, Any]) -> str:
    """Compute the public stable key.  Kept independent for direct unit tests."""

    try:
        if family == "source_addition":
            return str(payload["source_id"])
        if family in {"batch_scope", "n0_change"}:
            return str(payload["batch_id"])
        if family == "new_item":
            return str(payload["item_id"])
        if family == "form":
            return "|".join(
                (str(payload["item_id"]), str(payload["zh_form"]), str(payload["anchor"]))
            )
        if family == "form_retirement":
            return str(payload["form_id"])
        if family == "relation":
            return "|".join(
                (
                    str(payload["subject_id"]),
                    str(payload["relation"]),
                    str(payload["object_id"]),
                )
            )
        if family == "form_rejection":
            return "|".join((str(payload["surface"]), str(payload["anchor"])))
        if family in {
            "name_analysis",
            "existing_item_correction",
            "existing_name_correction",
        }:
            return str(payload["item_id"])
        if family in {"extension_batch_scope", "extension_n0_change"}:
            return "|".join(
                (str(payload["source_module"]), str(payload["batch_id"]))
            )
    except KeyError as exc:
        raise ValueError(f"{family} payload lacks stable-key field: {exc}") from exc
    raise ValueError(f"unknown projection family: {family!r}")


def item_number(item_id: str) -> int:
    if not re.fullmatch(r"NOM-\d{6}", item_id):
        raise ValueError(f"invalid nomenclature item ID: {item_id!r}")
    return int(item_id.rsplit("-", 1)[1])


def make_authority(relative: str, hashes: Mapping[str, str]) -> dict[str, str]:
    try:
        digest = hashes[relative]
    except KeyError as exc:
        raise ValueError(f"authority hash was not captured: {relative}") from exc
    return {"path": relative, "sha256": digest}


def make_row(
    family: str,
    payload: dict[str, Any],
    *,
    source_module: str,
    source_line_family: str,
    authority_paths: Sequence[str],
    authority_hashes: Mapping[str, str],
    requires_producer_adoption: bool,
) -> dict[str, Any]:
    row = {
        "family": family,
        "stable_key": stable_key(family, payload),
        "source_module": source_module,
        "source_line_family": source_line_family,
        "authority_ledgers": [
            make_authority(path, authority_hashes) for path in authority_paths
        ],
        "canonical_payload": payload,
        "payload_sha256": canonical_sha256(payload),
        "migration_helper_task_id": MIGRATION_HELPER_TASK_ID,
        "status": STATUS,
        "requires_producer_adoption": requires_producer_adoption,
    }
    return row


def load_existing_projection() -> tuple[dict[str, Any], dict[str, list[dict[str, Any]]]]:
    """Load the old projection without trusting its now-stale authority hashes."""

    manifest_raw = MANIFEST_PATH.read_bytes()
    _validate_text_bytes(manifest_raw, context="existing projection manifest")
    manifest = strict_json(
        manifest_raw.decode("utf-8"), context="existing projection manifest"
    )
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
        raise ValueError("existing projection manifest schema is unusable")
    rows_by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_paths: set[str] = set()
    for entry in manifest["files"]:
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256", "line_count"}:
            raise ValueError("existing projection manifest file schema drift")
        relative = entry["path"]
        if relative in seen_paths:
            raise ValueError(f"duplicate existing projection shard: {relative}")
        seen_paths.add(relative)
        path = ROOT / relative
        if path.parent != PROJECTION_DIR or path.suffix != ".jsonl":
            raise ValueError(f"existing projection shard escapes target: {relative}")
        raw, rows = read_jsonl(path)
        if raw_sha256(raw) != entry["sha256"] or len(rows) != entry["line_count"]:
            raise ValueError(f"existing projection shard metadata drift: {relative}")
        for line_number, row in enumerate(rows, 1):
            if set(row) != ROW_KEYS:
                raise ValueError(f"existing row schema drift: {relative}:{line_number}")
            family = row["family"]
            payload = row["canonical_payload"]
            if (
                not isinstance(family, str)
                or not isinstance(payload, dict)
                or row["stable_key"] != stable_key(family, payload)
                or row["payload_sha256"] != canonical_sha256(payload)
            ):
                raise ValueError(f"existing projection row integrity drift: {relative}:{line_number}")
            rows_by_family[family].append(row)
    actual = {
        path.relative_to(ROOT).as_posix() for path in PROJECTION_DIR.glob("*.jsonl")
    }
    if actual != seen_paths:
        raise ValueError("existing projection shard census differs from its manifest")
    return manifest, dict(rows_by_family)


def index_unique(
    rows: Iterable[dict[str, Any]], key: str, *, label: str
) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for row in rows:
        value = row.get(key)
        if not isinstance(value, str) or not value or value in result:
            raise ValueError(f"invalid or duplicate {label} key: {value!r}")
        result[value] = row
    return result


def _authority_paths() -> list[Path]:
    return [ROOT / relative for relative in AUTHORITY_RELATIVE_PATHS.values()]


def capture_snapshot(extra_paths: Iterable[Path] = ()) -> Snapshot:
    paths = {
        *(_authority_paths()),
        LOADER_PATH,
        MANIFEST_PATH,
        ADOPTION_PATH,
        ADOPTION_REQUEST_PATH,
        PRODUCER_REVIEW_QUEUE_PATH,
        *extra_paths,
    }
    if MANIFEST_PATH.is_file():
        try:
            manifest = strict_json(
                MANIFEST_PATH.read_text(encoding="utf-8"),
                context="snapshot projection manifest",
            )
            for entry in manifest.get("files", []):
                if isinstance(entry, dict) and isinstance(entry.get("path"), str):
                    paths.add(ROOT / entry["path"])
        except (OSError, ValueError):
            pass
    state: dict[str, str | None] = {}
    for path in sorted(paths, key=lambda value: str(value).casefold()):
        relative = path.resolve().relative_to(ROOT.resolve()).as_posix()
        state[relative] = raw_sha256(path.read_bytes()) if path.is_file() else None
    return Snapshot(files=state)


def verify_snapshot(snapshot: Snapshot) -> None:
    changed: list[str] = []
    for relative, expected in snapshot.files.items():
        path = ROOT / relative
        actual = raw_sha256(path.read_bytes()) if path.is_file() else None
        if actual != expected:
            changed.append(relative)
    if changed:
        raise RuntimeError(
            "input prestate changed after preflight; refusing mixed commit: "
            + ", ".join(changed)
        )


def validate_authority_ledgers(
    authorities: Mapping[str, list[dict[str, Any]]],
    blockers: list[str],
) -> None:
    for label, expected_count in EXPECTED_AUTHORITY_COUNTS.items():
        actual = len(authorities[label])
        if actual != expected_count:
            blockers.append(
                f"authority {label} is not final: {actual} rows != {expected_count}"
            )
    for label, rows in authorities.items():
        for line_number, row in enumerate(rows, 1):
            if row.get("producer_task_id") != PRODUCER_TASK_ID:
                blockers.append(
                    f"authority {label}:{line_number} has non-producer task ID "
                    f"{row.get('producer_task_id')!r}"
                )
                break
            if row.get("status") != "producer-reviewed":
                blockers.append(
                    f"authority {label}:{line_number} is not producer-reviewed"
                )
                break


def group_final_n0(
    literary_rows: Sequence[dict[str, Any]],
    routing_rows: Sequence[dict[str, Any]],
    old_batch_ids: set[str],
    old_scope_ids: set[str],
    blockers: list[str],
) -> tuple[dict[str, tuple[str, ...]], dict[str, str], dict[str, set[str]]]:
    """Validate and return the exact N0 topology; independently unit-testable."""

    def index(rows: Sequence[dict[str, Any]], label: str) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for line_number, row in enumerate(rows, 1):
            scope = row.get("scope_id")
            if not isinstance(scope, str) or not scope:
                blockers.append(f"{label}:{line_number} lacks scope_id")
                continue
            if scope in result:
                blockers.append(f"{label} repeats scope_id {scope}")
                continue
            result[scope] = row
        return result

    literary = index(literary_rows, "N0 literary")
    routing = index(routing_rows, "N0 routing")
    if set(literary) != set(routing):
        blockers.append("N0 literary/routing scope censuses differ")
    for scope in sorted(set(literary) & set(routing)):
        left = literary[scope]
        right = routing[scope]
        comparison_fields = (
            "batch_id",
            "source_critical_sha256",
            "inventory_status",
            "item_ids",
            "producer_task_id",
            "status",
        )
        if any(left.get(field) != right.get(field) for field in comparison_fields):
            blockers.append(f"N0 literary/routing identity drift at {scope}")
            break

    grouped: dict[str, list[str]] = defaultdict(list)
    item_ids_by_scope: dict[str, set[str]] = {}
    for row in literary_rows:
        batch = row.get("batch_id")
        scope = row.get("scope_id")
        items = row.get("item_ids")
        if not isinstance(batch, str) or not batch or not isinstance(scope, str):
            continue
        if not isinstance(items, list) or any(not isinstance(item, str) for item in items):
            blockers.append(f"N0 literary item_ids are invalid at {scope}")
            items = []
        grouped[batch].append(scope)
        item_ids_by_scope[scope] = set(items)

    expected_batches = old_batch_ids | set(NEW_N0_BATCH_SENTINELS)
    if set(grouped) != expected_batches:
        blockers.append(
            "N0 final batch topology differs from old topology plus the three "
            f"approved batches: missing={sorted(expected_batches - set(grouped))}; "
            f"extra={sorted(set(grouped) - expected_batches)}"
        )
    final_scopes = set(literary)
    added_scopes = final_scopes - old_scope_ids
    approved_new_scopes = {
        scope
        for batch in NEW_N0_BATCH_SENTINELS
        for scope in grouped.get(batch, [])
    }
    repeat_projection_baseline = (
        set(NEW_N0_BATCH_SENTINELS).issubset(old_batch_ids)
        and len(approved_new_scopes) == 36
        and approved_new_scopes.issubset(old_scope_ids)
    )
    effective_added_scopes = (
        approved_new_scopes if repeat_projection_baseline else added_scopes
    )
    if len(final_scopes) != 1626 or len(effective_added_scopes) != 36:
        blockers.append(
            "N0 final scope topology is not ready: "
            f"total={len(final_scopes)} (expected 1626), "
            f"new={len(effective_added_scopes)} (expected 36)"
        )
    if old_scope_ids - final_scopes:
        blockers.append(
            "N0 final topology dropped old scopes: "
            + ", ".join(sorted(old_scope_ids - final_scopes)[:12])
        )
    for batch, sentinel in NEW_N0_BATCH_SENTINELS.items():
        scopes = grouped.get(batch, [])
        if len(scopes) != 12 or sentinel not in scopes:
            blockers.append(
                f"{batch} is incomplete: {len(scopes)} scopes; "
                f"sentinel {sentinel} present={sentinel in scopes}"
            )
        if set(scopes) - effective_added_scopes:
            blockers.append(f"{batch} contains scopes already owned by the old projection")

    batch_scopes = {batch: tuple(grouped[batch]) for batch in sorted(grouped)}
    scope_to_batch = {
        scope: batch for batch, scopes in batch_scopes.items() for scope in scopes
    }
    return batch_scopes, scope_to_batch, item_ids_by_scope


def paragraph_unit(anchor: str) -> str:
    match = re.match(r"(SU-\d{6})(?:-P\d{4}|#heading)\Z", anchor)
    if not match:
        raise ValueError(f"unsupported first-context anchor: {anchor!r}")
    return match.group(1)


def validate_repair_sentinels(
    additions: Mapping[str, dict[str, Any]],
    forms: Sequence[dict[str, Any]],
    n1: Mapping[str, dict[str, Any]],
    blockers: list[str],
) -> None:
    molihai = n1.get("NOM-001984")
    if not molihai or molihai.get("context_anchor") != "SU-000530-P0012":
        blockers.append(
            "NOM-001984 is still anchored before the approved M1 repair; expected "
            "SU-000530-P0012"
        )
    for item_id in ("NOM-003336", "NOM-003337"):
        row = additions.get(item_id)
        if not row:
            blockers.append(f"accepted additions are missing {item_id}")
        elif set(row.get("name_analysis", {})) != NAME_FIELDS:
            blockers.append(
                f"{item_id} lacks a complete producer-authored Chinese name_analysis"
            )
    for item_id in ("NOM-002214", "NOM-002217"):
        row = additions.get(item_id)
        if row and "墨厉海" in canonical_json(row):
            blockers.append(f"{item_id} still contains the stale form 墨厉海")

    actual_huangquan = {
        (row.get("zh_form"), row.get("anchor"))
        for row in forms
        if row.get("item_id") == "NOM-002757"
    }
    expected_huangquan = {
        ("黄泉一指", "SU-000548-P0105"),
        ("一指黄泉", "SU-000548-P0103"),
    }
    if actual_huangquan != expected_huangquan:
        blockers.append(
            "NOM-002757 accepted forms are not the two text-attested restricted "
            f"forms: actual={sorted(actual_huangquan)!r}"
        )
    else:
        for row in forms:
            marker = (row.get("zh_form"), row.get("anchor"))
            if row.get("item_id") != "NOM-002757" or marker not in expected_huangquan:
                continue
            exact_candidate_key = "|".join(
                (str(row["zh_form"]), str(row["anchor"]), str(row.get("unit", "")))
            )
            if exact_candidate_key not in row.get("candidate_keys", []):
                blockers.append(
                    "NOM-002757 form row lacks its exact corrected candidate key: "
                    + exact_candidate_key
                )
        prose_row = next(
            (
                row
                for row in forms
                if row.get("item_id") == "NOM-002757"
                and row.get("anchor") == "SU-000548-P0105"
            ),
            None,
        )
        if prose_row and "黄泉一指" not in prose_row.get("anchor_excerpt", ""):
            blockers.append(
                "NOM-002757 SU-000548-P0105 form row still has a stale anchor_excerpt"
            )


def active_additions(
    additions_by_id: Mapping[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Apply only the producer's explicit formalization exclusions.

    The accepted-additions literary ledger intentionally retains sixteen
    readable negative judgments with reserved IDs.  They are evidence, not
    active owners, and must not be inferred from the filename alone.
    """

    result: dict[str, dict[str, Any]] = {}
    excluded = 0
    for item_id, row in additions_by_id.items():
        disposition = row.get("formalization_disposition")
        if disposition is None:
            result[item_id] = row
            continue
        if disposition != "exclude":
            raise ValueError(
                "unsupported accepted-addition formalization disposition: "
                f"{item_id}={disposition!r}"
            )
        reason = row.get("formalization_exclusion_reason") or row.get(
            "formalization_reason"
        )
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"formalization exclusion lacks a readable reason: {item_id}")
        excluded += 1
    if excluded != 16 or len(result) != 1337:
        raise ValueError(
            "accepted-addition active/excluded census drift: "
            f"active={len(result)}, excluded={excluded}; expected 1337/16"
        )
    return result


def _copy_fields(row: Mapping[str, Any], fields: Sequence[str], *, label: str) -> dict[str, Any]:
    missing = [field for field in fields if field not in row]
    if missing:
        raise ValueError(f"{label} lacks fields: {missing}")
    return {field: deepcopy(row[field]) for field in fields}


def _old_row_map(
    rows_by_family: Mapping[str, list[dict[str, Any]]], family: str
) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for row in rows_by_family[family]:
        key = row["stable_key"]
        if key in result:
            raise ValueError(f"old projection repeats {family}:{key}")
        result[key] = row
    return result


def _authority_hashes(raw_by_label: Mapping[str, bytes]) -> dict[str, str]:
    return {
        AUTHORITY_RELATIVE_PATHS[label]: raw_sha256(raw)
        for label, raw in raw_by_label.items()
    }


def _rebuild_new_items(
    old_rows: Mapping[str, list[dict[str, Any]]],
    additions_by_id: Mapping[str, dict[str, Any]],
    n1_by_id: Mapping[str, dict[str, Any]],
    upstream_by_id: Mapping[str, dict[str, Any]],
    retired_ids: set[str],
    scope_to_batch: Mapping[str, str],
    item_ids_by_scope: Mapping[str, set[str]],
    authority_hashes: Mapping[str, str],
) -> tuple[list[dict[str, Any]], set[str]]:
    base = _old_row_map(old_rows, "new_item")
    active_ids = (set(base) | set(additions_by_id)) - retired_ids
    if len(active_ids) != EXPECTED_FAMILY_COUNTS["new_item"]:
        raise ValueError(
            f"active new-item census is {len(active_ids)}, expected "
            f"{EXPECTED_FAMILY_COUNTS['new_item']}"
        )
    if set(upstream_by_id) != active_ids:
        raise ValueError(
            "upstream ledger item census does not equal the active new-item census"
        )

    rows: list[dict[str, Any]] = []
    for item_id in sorted(active_ids, key=item_number):
        n1 = n1_by_id.get(item_id)
        if n1 is None:
            raise ValueError(f"final N1 producer ledger lacks {item_id}")
        if item_id in additions_by_id:
            addition = additions_by_id[item_id]
            payload = _copy_fields(addition, ITEM_FIELDS, label=item_id)
            shared = {
                "zh_form": "zh_form",
                "kind": "kind",
                "context_anchor": "context_anchor",
                "morphology": "morphology",
                "novel_sense": "novel_sense",
                "n1_batch": "batch_id",
            }
            for payload_field, n1_field in shared.items():
                if payload[payload_field] != n1.get(n1_field):
                    raise ValueError(
                        f"accepted addition/final N1 drift at {item_id}.{payload_field}"
                    )
            source_module = "recall_post_n0_extension.py"
            source_line = "build(): locked accepted-additions ledger projection"
            authority_paths = (
                AUTHORITY_RELATIVE_PATHS["additions"],
                AUTHORITY_RELATIVE_PATHS["upstream"],
            )
            adoption = False
        else:
            old = base.get(item_id)
            if old is None:
                raise ValueError(f"new item {item_id} has neither old nor addition payload")
            payload = deepcopy(old["canonical_payload"])
            payload.update(
                {
                    "zh_form": n1.get("zh_form"),
                    "kind": n1.get("kind"),
                    "context_anchor": n1.get("context_anchor"),
                    "morphology": n1.get("morphology"),
                    "novel_sense": n1.get("novel_sense"),
                    "boundary": n1.get("counterexamples"),
                    "n1_batch": n1.get("batch_id"),
                }
            )
            source_module = old["source_module"]
            source_line = old["source_line_family"]
            authority_paths = (
                AUTHORITY_RELATIVE_PATHS["upstream"],
                AUTHORITY_RELATIVE_PATHS["n1_literary"],
            )
            adoption = bool(old["requires_producer_adoption"])

        unit = paragraph_unit(payload["context_anchor"])
        if unit not in scope_to_batch:
            raise ValueError(f"{item_id} first unit is outside final N0 topology: {unit}")
        payload["first_source_unit"] = unit
        payload["batch_id"] = scope_to_batch[unit]
        if (
            item_id in FIRST_SCOPE_ITEM_SENTINELS
            and item_id not in item_ids_by_scope.get(unit, set())
        ):
            raise ValueError(
                f"final N0 repaired first scope {unit} does not inventory {item_id}"
            )

        upstream = upstream_by_id[item_id]
        payload["upstream_decision"] = deepcopy(upstream.get("upstream_decision"))
        depth_override = upstream.get("depth_override")
        if depth_override:
            payload["depth"] = depth_override
        if set(payload) != set(ITEM_FIELDS):
            raise ValueError(f"new-item payload schema drift at {item_id}")
        rows.append(
            make_row(
                "new_item",
                payload,
                source_module=source_module,
                source_line_family=source_line,
                authority_paths=authority_paths,
                authority_hashes=authority_hashes,
                requires_producer_adoption=adoption,
            )
        )
    return rows, active_ids


def rebuild_n0_changes(
    old_change_rows: Sequence[dict[str, Any]],
    batch_scopes: Mapping[str, tuple[str, ...]],
    new_item_payloads: Sequence[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Redistribute old history by scope and rebuild active owner additions."""

    scope_to_batch = {
        scope: batch for batch, scopes in batch_scopes.items() for scope in scopes
    }
    changes: dict[str, dict[str, dict[str, Any]]] = {
        batch: {mode: {} for mode in N0_MODES} for batch in batch_scopes
    }
    seen_mode_scopes: set[tuple[str, str]] = set()
    for row in old_change_rows:
        change = row["canonical_payload"].get("change")
        if not isinstance(change, dict) or set(change) != set(N0_MODES):
            raise ValueError(f"old N0 change schema drift: {row['stable_key']}")
        for mode in N0_MODES:
            by_scope = change[mode]
            if not isinstance(by_scope, dict):
                raise ValueError(f"old N0 change mode is not an object: {mode}")
            for scope, value in by_scope.items():
                if scope not in scope_to_batch:
                    raise ValueError(f"old N0 history refers to absent final scope: {scope}")
                marker = (mode, scope)
                if marker in seen_mode_scopes:
                    raise ValueError(f"old N0 history repeats {mode}/{scope}")
                seen_mode_scopes.add(marker)
                changes[scope_to_batch[scope]][mode][scope] = deepcopy(value)

    # All post-1527 owners are reconstructed from the final active item census.
    for change in changes.values():
        for scope, item_ids in list(change["additions"].items()):
            if not isinstance(item_ids, list):
                raise ValueError(f"N0 additions are not a list at {scope}")
            retained = [item for item in item_ids if item_number(item) < 1528]
            if retained:
                change["additions"][scope] = retained
            else:
                del change["additions"][scope]

    for payload in new_item_payloads:
        item_id = payload["item_id"]
        scope = payload["first_source_unit"]
        batch = scope_to_batch[scope]
        changes[batch]["additions"].setdefault(scope, []).append(item_id)

    for batch, change in changes.items():
        scope_order = {scope: index for index, scope in enumerate(batch_scopes[batch])}
        for mode in N0_MODES:
            ordered: dict[str, Any] = {}
            for scope in sorted(change[mode], key=lambda value: scope_order[value]):
                value = change[mode][scope]
                if mode in {"additions", "relabels", "removals"}:
                    value = sorted(dict.fromkeys(value), key=item_number)
                ordered[scope] = value
            change[mode] = ordered
    return changes


def _retained_legacy_rows(
    old_rows: Mapping[str, list[dict[str, Any]]], family: str
) -> list[dict[str, Any]]:
    return [deepcopy(row) for row in old_rows[family] if not row["authority_ledgers"]]


def _refresh_retained_row(row: dict[str, Any]) -> dict[str, Any]:
    row["migration_helper_task_id"] = MIGRATION_HELPER_TASK_ID
    row["status"] = STATUS
    row["payload_sha256"] = canonical_sha256(row["canonical_payload"])
    row["stable_key"] = stable_key(row["family"], row["canonical_payload"])
    return row


def build_rows(
    old_rows: Mapping[str, list[dict[str, Any]]],
    authorities: Mapping[str, list[dict[str, Any]]],
    authority_hashes: Mapping[str, str],
    batch_scopes: Mapping[str, tuple[str, ...]],
    scope_to_batch: Mapping[str, str],
    item_ids_by_scope: Mapping[str, set[str]],
) -> dict[str, list[dict[str, Any]]]:
    all_additions = index_unique(
        authorities["additions"], "item_id", label="addition"
    )
    additions = active_additions(all_additions)
    n1 = index_unique(authorities["n1_literary"], "item_id", label="N1")
    upstream = index_unique(authorities["upstream"], "item_id", label="upstream")
    corrections = index_unique(
        authorities["corrections"], "item_id", label="correction"
    )
    retired_ids = {
        row["item_id"] for row in authorities["retirements"] if row.get("item_id")
    }
    new_item_rows, active_ids = _rebuild_new_items(
        old_rows,
        additions,
        n1,
        upstream,
        retired_ids,
        scope_to_batch,
        item_ids_by_scope,
        authority_hashes,
    )
    new_payloads = [row["canonical_payload"] for row in new_item_rows]

    rows: dict[str, list[dict[str, Any]]] = {}
    n0_authorities = (
        AUTHORITY_RELATIVE_PATHS["n0_literary"],
        AUTHORITY_RELATIVE_PATHS["n0_routing"],
    )
    rows["batch_scope"] = [
        make_row(
            "batch_scope",
            {"batch_id": batch, "scope_ids": list(scopes)},
            source_module="regenerate_m2_recall_projection_20260831.py",
            source_line_family="final producer N0 topology reconstruction",
            authority_paths=n0_authorities,
            authority_hashes=authority_hashes,
            requires_producer_adoption=False,
        )
        for batch, scopes in batch_scopes.items()
    ]
    rows["new_item"] = new_item_rows

    rows["form"] = [
        _refresh_retained_row(row) for row in _retained_legacy_rows(old_rows, "form")
    ]
    rows["form"].extend(
        make_row(
            "form",
            _copy_fields(row, FORM_FIELDS, label=f"accepted form {index}"),
            source_module="recall_post_n0_extension.py",
            source_line_family="build(): locked accepted-forms ledger projection",
            authority_paths=(AUTHORITY_RELATIVE_PATHS["forms"],),
            authority_hashes=authority_hashes,
            requires_producer_adoption=False,
        )
        for index, row in enumerate(authorities["forms"], 1)
    )

    rows["form_retirement"] = [
        make_row(
            "form_retirement",
            _copy_fields(row, FORM_RETIREMENT_FIELDS, label="form retirement"),
            source_module="recall_post_n0_extension.py",
            source_line_family="build(): locked form-retirements ledger projection",
            authority_paths=(AUTHORITY_RELATIVE_PATHS["form_retirements"],),
            authority_hashes=authority_hashes,
            requires_producer_adoption=False,
        )
        for row in authorities["form_retirements"]
    ]

    rows["relation"] = [
        _refresh_retained_row(row)
        for row in _retained_legacy_rows(old_rows, "relation")
    ]
    for item_id in sorted(active_ids, key=item_number):
        addition = additions.get(item_id)
        if not addition:
            continue
        relation_values = addition.get("relations", [])
        if not isinstance(relation_values, list):
            raise ValueError(f"accepted addition relations are not a list: {item_id}")
        for relation in relation_values:
            if not isinstance(relation, dict):
                raise ValueError(f"accepted addition relation is not an object: {item_id}")
            rows["relation"].append(
                make_row(
                    "relation",
                    _copy_fields(relation, RELATION_FIELDS, label=f"relation {item_id}"),
                    source_module="recall_post_n0_extension.py",
                    source_line_family="build(): locked accepted-additions relation projection",
                    authority_paths=(AUTHORITY_RELATIVE_PATHS["additions"],),
                    authority_hashes=authority_hashes,
                    requires_producer_adoption=False,
                )
            )

    rows["form_rejection"] = [
        _refresh_retained_row(row)
        for row in _retained_legacy_rows(old_rows, "form_rejection")
    ]

    old_name_rows = _old_row_map(old_rows, "name_analysis")
    new_by_id = {payload["item_id"]: payload for payload in new_payloads}
    name_rows: list[dict[str, Any]] = []
    for item_id in sorted(
        (item for item, payload in new_by_id.items() if payload["kind"] in NAME_KINDS),
        key=item_number,
    ):
        addition = additions.get(item_id)
        correction = corrections.get(item_id)
        if correction and "name_correction" in correction:
            analysis = deepcopy(correction["name_correction"])
            source_module = "recall_post_n0_extension.py"
            source_line = "build(): locked existing-item-corrections name-analysis projection"
            authority_paths = (AUTHORITY_RELATIVE_PATHS["corrections"],)
            adoption = False
        elif addition and "name_analysis" in addition:
            analysis = deepcopy(addition["name_analysis"])
            source_module = "recall_post_n0_extension.py"
            source_line = "build(): locked accepted-additions name-analysis projection"
            authority_paths = (AUTHORITY_RELATIVE_PATHS["additions"],)
            adoption = False
        elif item_id in old_name_rows:
            old = old_name_rows[item_id]
            analysis = deepcopy(old["canonical_payload"]["analysis"])
            source_module = old["source_module"]
            source_line = old["source_line_family"]
            authority_paths = tuple(
                authority["path"] for authority in old["authority_ledgers"]
            )
            adoption = bool(old["requires_producer_adoption"])
        else:
            raise ValueError(f"name-like active item lacks name analysis: {item_id}")
        if set(analysis) != NAME_FIELDS:
            raise ValueError(f"name analysis schema drift: {item_id}")
        name_rows.append(
            make_row(
                "name_analysis",
                {"item_id": item_id, "analysis": analysis},
                source_module=source_module,
                source_line_family=source_line,
                authority_paths=authority_paths,
                authority_hashes=authority_hashes,
                requires_producer_adoption=adoption,
            )
        )
    rows["name_analysis"] = name_rows

    rows["existing_item_correction"] = [
        make_row(
            "existing_item_correction",
            {"item_id": row["item_id"], "correction": deepcopy(row["correction"])},
            source_module="recall_post_n0_extension.py",
            source_line_family="build(): locked existing-item-corrections ledger projection",
            authority_paths=(AUTHORITY_RELATIVE_PATHS["corrections"],),
            authority_hashes=authority_hashes,
            requires_producer_adoption=False,
        )
        for row in authorities["corrections"]
    ]
    rows["existing_name_correction"] = [
        make_row(
            "existing_name_correction",
            {"item_id": row["item_id"], "correction": deepcopy(row["name_correction"])},
            source_module="recall_post_n0_extension.py",
            source_line_family="build(): locked existing-item-corrections ledger projection",
            authority_paths=(AUTHORITY_RELATIVE_PATHS["corrections"],),
            authority_hashes=authority_hashes,
            requires_producer_adoption=False,
        )
        for row in authorities["corrections"]
        if "name_correction" in row
    ]

    n0_changes = rebuild_n0_changes(
        old_rows["n0_change"], batch_scopes, new_payloads
    )
    rows["n0_change"] = [
        make_row(
            "n0_change",
            {"batch_id": batch, "change": n0_changes[batch]},
            source_module="regenerate_m2_recall_projection_20260831.py",
            source_line_family="old recall history redistributed over final producer N0 topology",
            authority_paths=n0_authorities,
            authority_hashes=authority_hashes,
            requires_producer_adoption=True,
        )
        for batch in batch_scopes
    ]

    for family in ("extension_batch_scope", "extension_n0_change"):
        rows[family] = [
            _refresh_retained_row(deepcopy(row)) for row in old_rows[family]
        ]

    rows["source_addition"] = [
        _refresh_retained_row(row)
        for row in _retained_legacy_rows(old_rows, "source_addition")
    ]
    rows["source_addition"].extend(
        make_row(
            "source_addition",
            _copy_fields(row, SOURCE_FIELDS, label="source addition"),
            source_module="recall_post_n0_extension.py",
            source_line_family="build(): locked source-additions ledger projection",
            authority_paths=(AUTHORITY_RELATIVE_PATHS["sources"],),
            authority_hashes=authority_hashes,
            requires_producer_adoption=False,
        )
        for row in authorities["sources"]
    )
    return rows


def validate_projection_rows(rows_by_family: Mapping[str, list[dict[str, Any]]]) -> None:
    """Full in-memory validation used both before and after shard rendering."""

    if set(rows_by_family) != set(EXPECTED_FAMILY_COUNTS):
        raise ValueError(
            "projection family census drift: "
            f"missing={sorted(set(EXPECTED_FAMILY_COUNTS) - set(rows_by_family))}; "
            f"extra={sorted(set(rows_by_family) - set(EXPECTED_FAMILY_COUNTS))}"
        )
    all_keys: dict[str, set[str]] = defaultdict(set)
    for family, expected in EXPECTED_FAMILY_COUNTS.items():
        rows = rows_by_family[family]
        if len(rows) != expected:
            raise ValueError(f"projection {family} count {len(rows)} != {expected}")
        for row in rows:
            if set(row) != ROW_KEYS or row["family"] != family:
                raise ValueError(f"projection row schema/family drift in {family}")
            payload = row["canonical_payload"]
            key = stable_key(family, payload)
            if row["stable_key"] != key or row["payload_sha256"] != canonical_sha256(payload):
                raise ValueError(f"projection key/payload hash drift: {family}:{key}")
            if key in all_keys[family]:
                raise ValueError(f"duplicate projection key: {family}:{key}")
            all_keys[family].add(key)
            if row["migration_helper_task_id"] != MIGRATION_HELPER_TASK_ID:
                raise ValueError(f"migration task drift: {family}:{key}")
            if row["status"] != STATUS:
                raise ValueError(f"projection status drift: {family}:{key}")
            if not isinstance(row["requires_producer_adoption"], bool):
                raise ValueError(f"projection adoption flag is not bool: {family}:{key}")
            for authority in row["authority_ledgers"]:
                if set(authority) != {"path", "sha256"} or not HEX64_RE.fullmatch(
                    authority["sha256"]
                ):
                    raise ValueError(f"projection authority schema drift: {family}:{key}")
                path = ROOT / authority["path"]
                if raw_sha256(path.read_bytes()) != authority["sha256"]:
                    raise ValueError(f"projection authority hash drift: {family}:{key}")

    batch_scopes = {
        row["canonical_payload"]["batch_id"]: tuple(
            row["canonical_payload"]["scope_ids"]
        )
        for row in rows_by_family["batch_scope"]
    }
    scope_to_batch: dict[str, str] = {}
    for batch, scopes in batch_scopes.items():
        if not scopes:
            raise ValueError(f"empty batch scope: {batch}")
        for scope in scopes:
            if scope in scope_to_batch:
                raise ValueError(f"overlapping final batch scope: {scope}")
            scope_to_batch[scope] = batch

    items = [row["canonical_payload"] for row in rows_by_family["new_item"]]
    item_ids = [row["item_id"] for row in items]
    if item_ids != sorted(item_ids, key=item_number) or item_ids[0] != "NOM-001528":
        raise ValueError("new-item allocation order drift")
    owners = set(item_ids) | {f"NOM-{number:06d}" for number in range(1, 1528)}
    for item in items:
        unit = item["first_source_unit"]
        if (
            scope_to_batch.get(unit) != item["batch_id"]
            or not item["context_anchor"].startswith(unit)
        ):
            raise ValueError(f"new-item topology drift: {item['item_id']}")

    name_ids = {
        row["canonical_payload"]["item_id"]
        for row in rows_by_family["name_analysis"]
    }
    expected_name_ids = {
        item["item_id"] for item in items if item["kind"] in NAME_KINDS
    }
    if name_ids != expected_name_ids:
        raise ValueError("name-analysis coverage does not equal name-like new items")

    for family, endpoint_fields in (
        ("form", ("item_id",)),
        ("form_retirement", ("item_id",)),
        ("relation", ("subject_id", "object_id")),
    ):
        for row in rows_by_family[family]:
            payload = row["canonical_payload"]
            if any(payload[field] not in owners for field in endpoint_fields):
                raise ValueError(f"unknown owner/endpoint in {family}:{row['stable_key']}")

    n0_payloads = {
        row["canonical_payload"]["batch_id"]: row["canonical_payload"]["change"]
        for row in rows_by_family["n0_change"]
    }
    if set(n0_payloads) != set(batch_scopes):
        raise ValueError("N0 change coverage differs from final batch scopes")
    counts: Counter[str] = Counter()
    for batch, change in n0_payloads.items():
        if set(change) != set(N0_MODES):
            raise ValueError(f"N0 change mode schema drift: {batch}")
        for mode, by_scope in change.items():
            if not isinstance(by_scope, dict) or not set(by_scope).issubset(
                batch_scopes[batch]
            ):
                raise ValueError(f"N0 scope ownership drift: {batch}/{mode}")
        for values in change["additions"].values():
            counts.update(values)
    failures = {item: counts[item] for item in item_ids if counts[item] != 1}
    if failures:
        raise ValueError(
            "active new items do not occur exactly once in N0 additions: "
            + repr(list(failures.items())[:12])
        )
    if not set(counts).issubset(owners):
        raise ValueError("N0 additions contain retired or unknown owners")


def render_projection(
    rows_by_family: Mapping[str, list[dict[str, Any]]]
) -> tuple[dict[str, bytes], dict[str, Any], bytes]:
    shard_bytes: dict[str, bytes] = {}
    file_entries: list[dict[str, Any]] = []
    family_hashes: dict[str, str] = {}
    for family in sorted(rows_by_family):
        rows = rows_by_family[family]
        family_hashes[family] = canonical_sha256(
            [row["canonical_payload"] for row in rows]
        )
        for shard_number, start in enumerate(range(0, len(rows), SHARD_SIZE)):
            shard_rows = rows[start : start + SHARD_SIZE]
            name = f"{family}-{shard_number:04d}.jsonl"
            raw = (
                "".join(canonical_json(row) + "\n" for row in shard_rows)
            ).encode("utf-8")
            shard_bytes[name] = raw
            relative = (PROJECTION_DIR / name).relative_to(ROOT).as_posix()
            file_entries.append(
                {"path": relative, "sha256": raw_sha256(raw), "line_count": len(shard_rows)}
            )
    manifest = {
        "schema_version": 1,
        "migration_helper_task_id": MIGRATION_HELPER_TASK_ID,
        "status": STATUS,
        "files": file_entries,
        "family_counts": dict(sorted(EXPECTED_FAMILY_COUNTS.items())),
        "family_payload_sha256": family_hashes,
    }
    manifest_bytes = pretty_json_bytes(manifest)
    return shard_bytes, manifest, manifest_bytes


def pending_adoption(
    rows_by_family: Mapping[str, list[dict[str, Any]]]
) -> dict[str, Any]:
    selected: dict[str, list[dict[str, Any]]] = {}
    for family in sorted(rows_by_family):
        payloads = [
            row["canonical_payload"]
            for row in rows_by_family[family]
            if row["requires_producer_adoption"]
        ]
        if payloads:
            selected[family] = payloads
    counts = {family: len(payloads) for family, payloads in selected.items()}
    hashes = {
        family: canonical_sha256(payloads) for family, payloads in selected.items()
    }
    return {
        "record_count": sum(counts.values()),
        "family_counts": counts,
        "family_payload_sha256": hashes,
    }


def projection_diff(
    old_rows: Mapping[str, list[dict[str, Any]]],
    new_rows: Mapping[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for family in sorted(set(old_rows) | set(new_rows)):
        old = {row["stable_key"]: row for row in old_rows.get(family, [])}
        new = {row["stable_key"]: row for row in new_rows.get(family, [])}
        shared = set(old) & set(new)
        result[family] = {
            "old_count": len(old),
            "new_count": len(new),
            "added_keys": sorted(set(new) - set(old)),
            "removed_keys": sorted(set(old) - set(new)),
            "payload_changed_keys": sorted(
                key
                for key in shared
                if old[key]["payload_sha256"] != new[key]["payload_sha256"]
            ),
            "metadata_changed_count": sum(
                old[key] != new[key]
                and old[key]["payload_sha256"] == new[key]["payload_sha256"]
                for key in shared
            ),
        }
    return result


def patch_loader(
    raw: bytes,
    *,
    manifest_sha256: str,
    family_hashes: Mapping[str, str],
    pending_count: int,
) -> bytes:
    """Patch only declared trust constants; raises on any loader shape drift."""

    _validate_text_bytes(raw, context="M2 recall loader")
    text = raw.decode("utf-8")
    tree = ast.parse(text)
    values: dict[str, Any] = {
        "MANIFEST_SHA256": manifest_sha256,
        "MIGRATION_HELPER_TASK_ID": MIGRATION_HELPER_TASK_ID,
        "EXPECTED_FAMILY_COUNTS": dict(sorted(EXPECTED_FAMILY_COUNTS.items())),
        "EXPECTED_FAMILY_PAYLOAD_SHA256": dict(sorted(family_hashes.items())),
    }
    assignments: dict[str, ast.Assign] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id in values:
                assignments[target.id] = node
    if set(assignments) != set(values):
        raise ValueError(
            "loader trust-constant assignments changed: "
            f"missing={sorted(set(values) - set(assignments))}"
        )

    lines = text.splitlines(keepends=True)
    replacements: list[tuple[int, int, str]] = []
    for name, value in values.items():
        node = assignments[name]
        rendered = pprint.pformat(value, sort_dicts=True, width=88)
        replacements.append((node.lineno - 1, node.end_lineno, f"{name} = {rendered}\n"))
    for start, end, replacement in sorted(replacements, reverse=True):
        lines[start:end] = [replacement]
    patched = "".join(lines)

    pattern = re.compile(
        r"(?P<if>\s+if total != )(?P<a>\d+)(?P<mid>:\n\s+raise ValueError\(\n"
        r"\s+f\"M2 recall projection pending-adoption census drift: \{total\} != )"
        r"(?P<b>\d+)(?P<tail>\"\n\s+\)\n)"
    )
    matches = list(pattern.finditer(patched))
    if len(matches) != 1:
        raise ValueError("loader pending-adoption count guard shape drift")
    patched = pattern.sub(
        lambda match: (
            match.group("if")
            + str(pending_count)
            + match.group("mid")
            + str(pending_count)
            + match.group("tail")
        ),
        patched,
    )
    compile(patched, str(LOADER_PATH), "exec")
    return patched.encode("utf-8")


def render_adoption_materials(
    rows_by_family: Mapping[str, list[dict[str, Any]]],
    old_rows: Mapping[str, list[dict[str, Any]]],
    manifest_bytes: bytes,
    pending: Mapping[str, Any],
    diff: Mapping[str, Any],
) -> tuple[bytes, bytes]:
    old_by_family = {
        family: {row["stable_key"]: row for row in rows}
        for family, rows in old_rows.items()
    }
    queue: list[dict[str, Any]] = []
    for family in sorted(rows_by_family):
        for row in rows_by_family[family]:
            if not row["requires_producer_adoption"]:
                continue
            old = old_by_family.get(family, {}).get(row["stable_key"])
            if old is None:
                change = "added"
                old_payload_sha = ""
            elif old["payload_sha256"] != row["payload_sha256"]:
                change = "payload-changed"
                old_payload_sha = old["payload_sha256"]
            else:
                change = "metadata-only-or-unchanged"
                old_payload_sha = old["payload_sha256"]
            queue.append(
                {
                    "family": family,
                    "stable_key": row["stable_key"],
                    "change_from_previous": change,
                    "previous_payload_sha256": old_payload_sha,
                    "payload_sha256": row["payload_sha256"],
                    "canonical_payload": row["canonical_payload"],
                    "authority_ledgers": row["authority_ledgers"],
                }
            )
    queue_bytes = "".join(canonical_json(row) + "\n" for row in queue).encode("utf-8")
    manifest_sha = raw_sha256(manifest_bytes)
    request = {
        "schema_version": 1,
        "status": "awaiting-producer-review",
        "producer_task_id": PRODUCER_TASK_ID,
        "projection_manifest_path": MANIFEST_PATH.relative_to(ROOT).as_posix(),
        "projection_manifest_sha256": manifest_sha,
        "pending_record_count": pending["record_count"],
        "pending_family_counts": pending["family_counts"],
        "pending_family_payload_sha256": pending["family_payload_sha256"],
        "review_queue_path": PRODUCER_REVIEW_QUEUE_PATH.relative_to(ROOT).as_posix(),
        "review_queue_sha256": raw_sha256(queue_bytes),
        "review_queue_line_count": len(queue),
        "projection_diff": diff,
        "mandatory_review_focus": [
            "NOM-001984: SU-000530-P0012 / M2-N0-V06-07 first-anchor migration",
            "NOM-003336 and NOM-003337: new item plus complete Chinese name analysis",
            "NOM-002757: restricted 黄泉一指 and 一指黄泉 form rows",
            "M2-N0-V06-07, M2-N0-V11-14, M2-N0-V12-09: complete twelve-scope N0 batches",
        ],
        "required_adoption_record": {
            "schema_version": 1,
            "projection_manifest_path": MANIFEST_PATH.relative_to(ROOT).as_posix(),
            "projection_manifest_sha256": manifest_sha,
            "adopted_record_count": pending["record_count"],
            "adopted_family_counts": pending["family_counts"],
            "adopted_family_payload_sha256": pending["family_payload_sha256"],
            "producer_dossier_path": ADOPTION_DOSSIER_RELATIVE_PATH,
            "producer_dossier_sha256": "<producer supplies after substantive review>",
            "producer_task_id": PRODUCER_TASK_ID,
            "status": "producer-reviewed",
        },
        "warning": (
            "This request is mechanical review material, not producer adoption. "
            "The producer must inspect the locked queue, write/update the readable "
            "dossier, then replace the tracked adoption JSON with the exact record."
        ),
    }
    return pretty_json_bytes(request), queue_bytes


def preflight() -> tuple[BuildResult | None, dict[str, Any]]:
    blockers: list[str] = []
    try:
        old_manifest, old_rows = load_existing_projection()
    except (OSError, ValueError) as exc:
        return None, {"ready": False, "blockers": [str(exc)]}

    raw_by_label: dict[str, bytes] = {}
    authorities: dict[str, list[dict[str, Any]]] = {}
    for label, relative in AUTHORITY_RELATIVE_PATHS.items():
        path = ROOT / relative
        try:
            raw, rows = read_jsonl(path)
        except (OSError, ValueError) as exc:
            blockers.append(f"cannot load authority {label}: {exc}")
            raw, rows = b"", []
        raw_by_label[label] = raw
        authorities[label] = rows
    validate_authority_ledgers(authorities, blockers)

    try:
        additions = index_unique(authorities["additions"], "item_id", label="addition")
        n1 = index_unique(authorities["n1_literary"], "item_id", label="N1")
        validate_repair_sentinels(additions, authorities["forms"], n1, blockers)
    except ValueError as exc:
        blockers.append(str(exc))

    old_batch_ids = {
        row["canonical_payload"]["batch_id"] for row in old_rows["batch_scope"]
    }
    old_scope_ids = {
        scope
        for row in old_rows["batch_scope"]
        for scope in row["canonical_payload"]["scope_ids"]
    }
    batch_scopes, scope_to_batch, item_ids_by_scope = group_final_n0(
        authorities["n0_literary"],
        authorities["n0_routing"],
        old_batch_ids,
        old_scope_ids,
        blockers,
    )
    if blockers:
        report = {
            "ready": False,
            "mode": "dry-run",
            "write_performed": False,
            "blocker_count": len(blockers),
            "blockers": blockers,
            "observed_authority_counts": {
                label: len(rows) for label, rows in authorities.items()
            },
            "expected_authority_counts": EXPECTED_AUTHORITY_COUNTS,
            "expected_family_counts": EXPECTED_FAMILY_COUNTS,
        }
        return None, report

    authority_hashes = _authority_hashes(raw_by_label)
    try:
        rows = build_rows(
            old_rows,
            authorities,
            authority_hashes,
            batch_scopes,
            scope_to_batch,
            item_ids_by_scope,
        )
        validate_projection_rows(rows)
        shards, manifest, manifest_bytes = render_projection(rows)
        pending = pending_adoption(rows)
        diff = projection_diff(old_rows, rows)
        loader_bytes = patch_loader(
            LOADER_PATH.read_bytes(),
            manifest_sha256=raw_sha256(manifest_bytes),
            family_hashes=manifest["family_payload_sha256"],
            pending_count=pending["record_count"],
        )
        adoption_request, review_queue = render_adoption_materials(
            rows, old_rows, manifest_bytes, pending, diff
        )
        snapshot = capture_snapshot()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, {
            "ready": False,
            "mode": "dry-run",
            "write_performed": False,
            "blocker_count": 1,
            "blockers": [f"candidate reconstruction failed closed: {exc}"],
            "observed_authority_counts": {
                label: len(rows_value) for label, rows_value in authorities.items()
            },
            "expected_family_counts": EXPECTED_FAMILY_COUNTS,
        }

    result = BuildResult(
        rows_by_family=rows,
        shard_bytes=shards,
        manifest=manifest,
        manifest_bytes=manifest_bytes,
        loader_bytes=loader_bytes,
        adoption_request_bytes=adoption_request,
        review_queue_bytes=review_queue,
        pending_adoption=pending,
        diff=diff,
        input_snapshot=snapshot,
    )
    report = {
        "ready": True,
        "mode": "dry-run",
        "write_performed": False,
        "projection_manifest_sha256": raw_sha256(manifest_bytes),
        "family_counts": manifest["family_counts"],
        "family_payload_sha256": manifest["family_payload_sha256"],
        "pending_producer_adoption": pending,
        "diff": diff,
        "planned_outputs": {
            "projection_directory": PROJECTION_DIR.relative_to(ROOT).as_posix(),
            "loader": LOADER_PATH.relative_to(ROOT).as_posix(),
            "producer_adoption_request": ADOPTION_REQUEST_PATH.relative_to(ROOT).as_posix(),
            "producer_review_queue": PRODUCER_REVIEW_QUEUE_PATH.relative_to(ROOT).as_posix(),
        },
        "adoption_status": (
            "old adoption remains intentionally stale until producer review"
        ),
    }
    return result, report


def _atomic_replace_file(path: Path, raw: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def execute(result: BuildResult) -> None:
    """Commit all generated artifacts with exact-target rollback protection."""

    verify_snapshot(result.input_snapshot)
    parent = PROJECTION_DIR.parent
    stage = Path(
        tempfile.mkdtemp(prefix=".m2-recall-projection-stage-", dir=parent)
    )
    backup = parent / f".m2-recall-projection-backup-{uuid.uuid4().hex}"
    old_loader = LOADER_PATH.read_bytes()
    old_request = ADOPTION_REQUEST_PATH.read_bytes() if ADOPTION_REQUEST_PATH.is_file() else None
    old_queue = (
        PRODUCER_REVIEW_QUEUE_PATH.read_bytes()
        if PRODUCER_REVIEW_QUEUE_PATH.is_file()
        else None
    )
    target_moved = False
    stage_installed = False
    try:
        for name, raw in result.shard_bytes.items():
            (stage / name).write_bytes(raw)
        (stage / "manifest.json").write_bytes(result.manifest_bytes)
        if {
            path.name for path in stage.iterdir() if path.is_file()
        } != set(result.shard_bytes) | {"manifest.json"}:
            raise RuntimeError("staged projection file census drift")
        if raw_sha256((stage / "manifest.json").read_bytes()) != raw_sha256(
            result.manifest_bytes
        ):
            raise RuntimeError("staged projection manifest hash drift")

        # A final guard immediately before the first mutation closes the race
        # between expensive candidate construction and commit.
        verify_snapshot(result.input_snapshot)
        os.replace(PROJECTION_DIR, backup)
        target_moved = True
        os.replace(stage, PROJECTION_DIR)
        stage_installed = True
        _atomic_replace_file(LOADER_PATH, result.loader_bytes)
        _atomic_replace_file(ADOPTION_REQUEST_PATH, result.adoption_request_bytes)
        _atomic_replace_file(PRODUCER_REVIEW_QUEUE_PATH, result.review_queue_bytes)

        if raw_sha256(MANIFEST_PATH.read_bytes()) != raw_sha256(result.manifest_bytes):
            raise RuntimeError("installed projection manifest hash drift")
        compile(LOADER_PATH.read_text(encoding="utf-8"), str(LOADER_PATH), "exec")
        shutil.rmtree(backup)
        target_moved = False
    except Exception:
        if stage_installed and PROJECTION_DIR.exists():
            failed = parent / f".m2-recall-projection-failed-{uuid.uuid4().hex}"
            os.replace(PROJECTION_DIR, failed)
            if backup.exists():
                os.replace(backup, PROJECTION_DIR)
                target_moved = False
            shutil.rmtree(failed)
        elif target_moved and backup.exists():
            os.replace(backup, PROJECTION_DIR)
            target_moved = False
        _atomic_replace_file(LOADER_PATH, old_loader)
        if old_request is None:
            if ADOPTION_REQUEST_PATH.exists():
                ADOPTION_REQUEST_PATH.unlink()
        else:
            _atomic_replace_file(ADOPTION_REQUEST_PATH, old_request)
        if old_queue is None:
            if PRODUCER_REVIEW_QUEUE_PATH.exists():
                PRODUCER_REVIEW_QUEUE_PATH.unlink()
        else:
            _atomic_replace_file(PRODUCER_REVIEW_QUEUE_PATH, old_queue)
        raise
    finally:
        if stage.exists():
            shutil.rmtree(stage)
        if target_moved and backup.exists():
            # This branch is reachable only if rollback itself failed.  Keep the
            # recoverable backup and surface its explicit path instead of
            # deleting evidence.
            raise RuntimeError(f"projection rollback backup retained at {backup}")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Strictly regenerate the M2 recall projection. Default is a no-write "
            "dry-run; pass --execute only after all producer ledgers are final."
        )
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="write only after every preflight check passes (default: no writes)",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    result, report = preflight()
    if result is None:
        report["requested_mode"] = "execute" if args.execute else "dry-run"
        print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
        return 2
    if args.execute:
        execute(result)
        report["mode"] = "execute"
        report["write_performed"] = True
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
