#!/usr/bin/env python3
"""Strict loader for the mechanically extracted terminal-M2 recall projection.

The ledger stores data only.  Its rows do not claim literary production,
counter-review, or adjudication.  This loader verifies byte-level and structural
integrity, authority-ledger hashes, stable keys, counts, and cross-references;
it never composes or evaluates literary prose.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
from functools import lru_cache
import re
from typing import Any

try:
    from scripts.project_paths import Path
except ModuleNotFoundError:
    from project_paths import Path


ROOT = Path(__file__).resolve().parents[1]
PROJECTION_DIR = (
    ROOT / "data/nomenclature/discovery/m2-recall-mechanical-projection"
)
MANIFEST_PATH = PROJECTION_DIR / "manifest.json"
MANIFEST_SHA256 = '629B451169FC68B17C4A21A9954CD3573DC77CDF2F9EBB2BB6CAD113C6E41B3D'
MIGRATION_HELPER_TASK_ID = '/root/m2_projection_regenerator'
PRODUCER_TASK_ID = "/root/m2_178_200_close_read"
PRODUCER_ADOPTION_PATH = (
    ROOT
    / "data/nomenclature/discovery/"
    "m2-recall-mechanical-projection-producer-adoption.json"
)
PRODUCER_ADOPTION_DOSSIER_RELATIVE_PATH = (
    "data/nomenclature/discovery/"
    "m2-recall-mechanical-projection-producer-adoption.md"
)
PROJECTION_MANIFEST_RELATIVE_PATH = (
    "data/nomenclature/discovery/m2-recall-mechanical-projection/manifest.json"
)

EXPECTED_FAMILY_COUNTS = {'batch_scope': 139,
 'existing_item_correction': 316,
 'existing_name_correction': 118,
 'extension_batch_scope': 21,
 'extension_n0_change': 51,
 'form': 477,
 'form_rejection': 31,
 'form_retirement': 1,
 'n0_change': 139,
 'name_analysis': 438,
 'new_item': 1791,
 'relation': 206,
 'source_addition': 19}

EXPECTED_FAMILY_PAYLOAD_SHA256 = {'batch_scope': '1E291168435F13770A1AD077B6B4A2D77CA69DAE1D20468D086A7E21274510E4',
 'existing_item_correction': 'B83ACA6683D5B16787CCD36040A7BE03ADF9CA774FBAF9872F90F062D0C8E5E1',
 'existing_name_correction': 'E438C7A11F3ADB570A383D5468B8983204821DF5C1ED174D7A36FD084B577734',
 'extension_batch_scope': '0D7CFE0F6126F36A15ED3E542F554699EF1CA07B05BE265C4DBADCD72398AD50',
 'extension_n0_change': 'C859F63E64D2A3341BE97A9063DAE780BF05C65CE0704711DC3E3C78BA6B8097',
 'form': '058EDCFA235E6C95E62A3482E2D60732186C2E43C264591073CB0C3F09AF55DA',
 'form_rejection': 'DD620307B5CB043DDFF20F9BEECF3BCF868DF7336CCD376738A8A9C9DDC099FB',
 'form_retirement': '30379DB65B8F6434F94AA20499F189A53F5DD98E68FF5EFDA12B2628BAE4E967',
 'n0_change': '40B3B44086673C734F2C5E3A265D8F7DB57D84D0246BA66BE448E11E7ADD8F2E',
 'name_analysis': 'BD27331E8831F705F433077727032EDA9FEBE6529B1F324C35A94A10C47A6E46',
 'new_item': 'B76847B254788617E8B79FE3F0E6BF4E601B1AD729FA07D55455EC3D7319ADED',
 'relation': '9D5C1166A8628E61D719B72659BB5E00935AFA7B7A46F12BBADF6298A8A22901',
 'source_addition': 'B3A84A77E3767755EDDD5AE77FBEC3EA12D19B6AA5C3D96A039F4F06DFE19738'}

_MANIFEST_KEYS = {
    "schema_version",
    "migration_helper_task_id",
    "status",
    "files",
    "family_counts",
    "family_payload_sha256",
}
_FILE_KEYS = {"path", "sha256", "line_count"}
_ROW_KEYS = {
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
_AUTHORITY_KEYS = {"path", "sha256"}
_ADOPTION_KEYS = {
    "schema_version",
    "projection_manifest_path",
    "projection_manifest_sha256",
    "adopted_record_count",
    "adopted_family_counts",
    "adopted_family_payload_sha256",
    "producer_dossier_path",
    "producer_dossier_sha256",
    "producer_task_id",
    "status",
}
_SHARD_RE = re.compile(r"(?P<family>[a-z0-9_]+)-(?P<shard>\d{4})\.jsonl\Z")
_HEX64_RE = re.compile(r"[0-9A-F]{64}\Z")


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def canonical_sha256(value: object) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest().upper()


def _json_object_without_duplicate_keys(
    pairs: list[tuple[str, Any]],
) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, member in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        value[key] = member
    return value


def _decode_json(text: str, *, context: str) -> Any:
    try:
        return json.loads(
            text,
            object_pairs_hook=_json_object_without_duplicate_keys,
        )
    except (json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"{context} is not strict JSON: {exc}") from exc


def _repo_path(relative: str, *, context: str) -> Path:
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise ValueError(f"{context} must be a non-empty repository-relative POSIX path")
    path = (ROOT / relative).resolve()
    try:
        path.relative_to(ROOT.resolve())
    except ValueError as exc:
        raise ValueError(f"{context} escapes repository: {relative!r}") from exc
    return path


def _load_manifest() -> dict[str, Any]:
    raw = MANIFEST_PATH.read_bytes()
    if hashlib.sha256(raw).hexdigest().upper() != MANIFEST_SHA256:
        raise ValueError("M2 recall projection manifest hash drift")
    if not raw.endswith(b"\n") or b"\r\n" in raw or raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("M2 recall projection manifest must be UTF-8 LF with trailing LF and no BOM")
    manifest = _decode_json(
        raw.decode("utf-8"), context="M2 recall projection manifest"
    )
    if not isinstance(manifest, dict) or set(manifest) != _MANIFEST_KEYS:
        raise ValueError("M2 recall projection manifest schema drift")
    if (
        manifest["schema_version"] != 1
        or manifest["migration_helper_task_id"] != MIGRATION_HELPER_TASK_ID
        or manifest["status"] != "mechanically-extracted"
    ):
        raise ValueError("M2 recall projection manifest responsibility/status drift")
    if manifest["family_counts"] != EXPECTED_FAMILY_COUNTS:
        raise ValueError("M2 recall projection manifest family-count drift")
    if manifest["family_payload_sha256"] != EXPECTED_FAMILY_PAYLOAD_SHA256:
        raise ValueError("M2 recall projection manifest family-payload hash drift")
    if not isinstance(manifest["files"], list) or not manifest["files"]:
        raise ValueError("M2 recall projection manifest has no data files")
    return manifest


def _expected_stable_key(family: str, payload: dict[str, Any]) -> str:
    try:
        if family == "source_addition":
            return payload["source_id"]
        if family == "batch_scope":
            return payload["batch_id"]
        if family == "new_item":
            return payload["item_id"]
        if family == "form":
            return "|".join((payload["item_id"], payload["zh_form"], payload["anchor"]))
        if family == "form_retirement":
            return payload["form_id"]
        if family == "relation":
            return "|".join((payload["subject_id"], payload["relation"], payload["object_id"]))
        if family == "form_rejection":
            return "|".join((payload["surface"], payload["anchor"]))
        if family in {
            "name_analysis",
            "existing_item_correction",
            "existing_name_correction",
        }:
            return payload["item_id"]
        if family == "n0_change":
            return payload["batch_id"]
        if family in {"extension_batch_scope", "extension_n0_change"}:
            return "|".join((payload["source_module"], payload["batch_id"]))
    except (KeyError, TypeError) as exc:
        raise ValueError(f"{family} canonical payload cannot produce a stable key") from exc
    raise ValueError(f"unknown M2 recall projection family: {family!r}")


def _validate_authorities(
    row: dict[str, Any],
    *,
    context: str,
    hash_cache: dict[Path, str],
) -> None:
    authorities = row["authority_ledgers"]
    if not isinstance(authorities, list):
        raise ValueError(f"{context} authority_ledgers must be a list")
    if not row["requires_producer_adoption"] and not authorities:
        raise ValueError(f"{context} adopted projection lacks an authority ledger")
    seen: set[str] = set()
    for authority in authorities:
        if not isinstance(authority, dict) or set(authority) != _AUTHORITY_KEYS:
            raise ValueError(f"{context} authority schema drift")
        relative = authority["path"]
        expected_hash = authority["sha256"]
        if relative in seen:
            raise ValueError(f"{context} repeats authority {relative!r}")
        seen.add(relative)
        if not isinstance(expected_hash, str) or not _HEX64_RE.fullmatch(expected_hash):
            raise ValueError(f"{context} authority hash is not uppercase SHA-256")
        path = _repo_path(relative, context=f"{context} authority path")
        if path not in hash_cache:
            hash_cache[path] = hashlib.sha256(path.read_bytes()).hexdigest().upper()
        if hash_cache[path] != expected_hash:
            raise ValueError(f"{context} authority ledger hash drift: {relative}")


@lru_cache(maxsize=1)
def _load_projection_records() -> dict[str, tuple[dict[str, Any], ...]]:
    manifest = _load_manifest()
    manifest_files: dict[str, dict[str, Any]] = {}
    for index, entry in enumerate(manifest["files"], 1):
        if not isinstance(entry, dict) or set(entry) != _FILE_KEYS:
            raise ValueError(f"M2 recall projection manifest file schema drift at entry {index}")
        relative = entry["path"]
        if relative in manifest_files:
            raise ValueError(f"duplicate M2 recall projection manifest path: {relative}")
        if (
            not isinstance(entry["line_count"], int)
            or entry["line_count"] <= 0
            or not isinstance(entry["sha256"], str)
            or not _HEX64_RE.fullmatch(entry["sha256"])
        ):
            raise ValueError(f"invalid M2 recall projection file metadata: {relative!r}")
        path = _repo_path(relative, context="projection shard path")
        if path.parent != PROJECTION_DIR or not _SHARD_RE.fullmatch(path.name):
            raise ValueError(f"projection shard path/name drift: {relative!r}")
        manifest_files[relative] = entry

    actual_files = {
        path.relative_to(ROOT).as_posix()
        for path in PROJECTION_DIR.glob("*.jsonl")
    }
    if actual_files != set(manifest_files):
        raise ValueError(
            "M2 recall projection shard census drift: "
            f"missing={sorted(set(manifest_files) - actual_files)}; "
            f"extra={sorted(actual_files - set(manifest_files))}"
        )

    rows_by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    stable_keys: dict[str, set[str]] = defaultdict(set)
    authority_hash_cache: dict[Path, str] = {}
    for relative in sorted(manifest_files):
        metadata = manifest_files[relative]
        path = ROOT / relative
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest().upper() != metadata["sha256"]:
            raise ValueError(f"M2 recall projection shard hash drift: {relative}")
        if not raw.endswith(b"\n") or b"\r\n" in raw or raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"M2 recall projection shard must be UTF-8 LF/no-BOM: {relative}")
        lines = raw.decode("utf-8").splitlines()
        if len(lines) != metadata["line_count"]:
            raise ValueError(f"M2 recall projection shard line-count drift: {relative}")
        shard_family = _SHARD_RE.fullmatch(path.name).group("family")
        for line_number, line in enumerate(lines, 1):
            context = f"{relative}:{line_number}"
            row = _decode_json(line, context=context)
            if not isinstance(row, dict) or set(row) != _ROW_KEYS:
                raise ValueError(f"M2 recall projection row schema drift at {context}")
            family = row["family"]
            if family != shard_family or family not in EXPECTED_FAMILY_COUNTS:
                raise ValueError(f"M2 recall projection family/shard drift at {context}")
            if (
                row["migration_helper_task_id"] != MIGRATION_HELPER_TASK_ID
                or row["status"] != "mechanically-extracted"
                or not isinstance(row["requires_producer_adoption"], bool)
            ):
                raise ValueError(f"M2 recall projection responsibility/status drift at {context}")
            if not isinstance(row["source_module"], str) or not row["source_module"].strip():
                raise ValueError(f"M2 recall projection source_module is blank at {context}")
            if not isinstance(row["source_line_family"], str) or not row["source_line_family"].strip():
                raise ValueError(f"M2 recall projection source_line_family is blank at {context}")
            payload = row["canonical_payload"]
            if not isinstance(payload, dict):
                raise ValueError(f"M2 recall projection canonical_payload is not an object at {context}")
            if row["payload_sha256"] != canonical_sha256(payload):
                raise ValueError(f"M2 recall projection payload hash drift at {context}")
            expected_key = _expected_stable_key(family, payload)
            if row["stable_key"] != expected_key:
                raise ValueError(f"M2 recall projection stable-key drift at {context}")
            if expected_key in stable_keys[family]:
                raise ValueError(f"duplicate M2 recall projection key {family}:{expected_key}")
            stable_keys[family].add(expected_key)
            _validate_authorities(row, context=context, hash_cache=authority_hash_cache)
            rows_by_family[family].append(row)

    if set(rows_by_family) != set(EXPECTED_FAMILY_COUNTS):
        raise ValueError("M2 recall projection family census drift")
    for family, expected_count in EXPECTED_FAMILY_COUNTS.items():
        rows = rows_by_family[family]
        if len(rows) != expected_count:
            raise ValueError(f"M2 recall projection {family} count drift")
        payload_hash = canonical_sha256([row["canonical_payload"] for row in rows])
        if payload_hash != EXPECTED_FAMILY_PAYLOAD_SHA256[family]:
            raise ValueError(f"M2 recall projection {family} aggregate payload hash drift")

    _validate_cross_references(rows_by_family)
    return {family: tuple(rows) for family, rows in rows_by_family.items()}


def _validate_cross_references(rows_by_family: dict[str, list[dict[str, Any]]]) -> None:
    payloads = {
        family: [row["canonical_payload"] for row in rows]
        for family, rows in rows_by_family.items()
    }
    batch_scopes = {
        row["batch_id"]: tuple(row["scope_ids"])
        for row in payloads["batch_scope"]
    }
    all_scopes = [scope for scopes in batch_scopes.values() for scope in scopes]
    if any(not isinstance(scopes, tuple) or not scopes for scopes in batch_scopes.values()):
        raise ValueError("M2 recall projection contains an empty/invalid batch scope")
    if len(all_scopes) != len(set(all_scopes)):
        raise ValueError("M2 recall projection batch scopes overlap")

    items = payloads["new_item"]
    item_ids = [row.get("item_id") for row in items]
    if any(not isinstance(item_id, str) for item_id in item_ids):
        raise ValueError("M2 recall projection has an invalid item ID")
    numbers = [int(item_id.rsplit("-", 1)[1]) for item_id in item_ids]
    if item_ids[0] != "NOM-001528" or numbers != sorted(numbers):
        raise ValueError("M2 recall projection item allocation order drift")
    item_by_id = {row["item_id"]: row for row in items}
    owners = set(item_ids) | {f"NOM-{number:06d}" for number in range(1, 1528)}
    for row in items:
        batch_id = row.get("batch_id")
        source_unit = row.get("first_source_unit")
        anchor = row.get("context_anchor")
        if batch_id not in batch_scopes or source_unit not in batch_scopes[batch_id]:
            raise ValueError(f"M2 recall projection item topology drift: {row['item_id']}")
        if not isinstance(anchor, str) or not anchor.startswith(source_unit):
            raise ValueError(f"M2 recall projection item anchor drift: {row['item_id']}")

    for row in payloads["form"]:
        if row.get("item_id") not in owners:
            raise ValueError(f"M2 recall projection form owner drift: {row}")
    for row in payloads["form_retirement"]:
        if row.get("item_id") not in owners:
            raise ValueError(f"M2 recall projection retirement owner drift: {row}")
    for row in payloads["relation"]:
        if row.get("subject_id") not in owners or row.get("object_id") not in owners:
            raise ValueError(f"M2 recall projection relation endpoint drift: {row}")

    name_ids = {row["item_id"] for row in payloads["name_analysis"]}
    name_item_ids = {
        row["item_id"]
        for row in items
        if row.get("kind") in {"person-name", "nickname", "alias", "title", "epithet"}
    }
    if name_ids != name_item_ids:
        raise ValueError("M2 recall projection name-analysis coverage drift")

    n0_changes = {row["batch_id"]: row["change"] for row in payloads["n0_change"]}
    if set(n0_changes) != set(batch_scopes):
        raise ValueError("M2 recall projection N0 batch coverage drift")
    additions: Counter[str] = Counter()
    for batch_id, change in n0_changes.items():
        if not isinstance(change, dict) or set(change) != {
            "additions", "relabels", "removals", "rejections"
        }:
            raise ValueError(f"M2 recall projection N0 change schema drift: {batch_id}")
        for mode, by_scope in change.items():
            if not isinstance(by_scope, dict):
                raise ValueError(f"M2 recall projection N0 mode drift: {batch_id}/{mode}")
            if not set(by_scope).issubset(batch_scopes[batch_id]):
                raise ValueError(f"M2 recall projection N0 scope reference drift: {batch_id}/{mode}")
        for values in change["additions"].values():
            additions.update(values)
    missing_or_repeated = {
        item_id: additions[item_id]
        for item_id in item_ids
        if additions[item_id] != 1
    }
    if missing_or_repeated:
        raise ValueError(
            "M2 recall projection new-owner N0 coverage drift: "
            f"{list(missing_or_repeated.items())[:10]}"
        )
    if not set(additions).issubset(owners):
        raise ValueError("M2 recall projection N0 additions cite unknown owners")


def load_effective_projection() -> dict[str, Any]:
    """Return fresh mutable containers with the exact effective recall payloads."""
    validate_producer_adoption()
    records = _load_projection_records()
    payloads = {
        family: [deepcopy(row["canonical_payload"]) for row in rows]
        for family, rows in records.items()
    }
    return {
        "source_additions": tuple(payloads["source_addition"]),
        "batch_scopes": {
            row["batch_id"]: tuple(row["scope_ids"])
            for row in payloads["batch_scope"]
        },
        "new_items": payloads["new_item"],
        "forms": payloads["form"],
        "form_retirements": payloads["form_retirement"],
        "relations": payloads["relation"],
        "rejections": payloads["form_rejection"],
        "name_analyses": {
            row["item_id"]: row["analysis"]
            for row in payloads["name_analysis"]
        },
        "existing_item_corrections": {
            row["item_id"]: row["correction"]
            for row in payloads["existing_item_correction"]
        },
        "existing_name_corrections": {
            row["item_id"]: row["correction"]
            for row in payloads["existing_name_correction"]
        },
        "n0_changes": {
            row["batch_id"]: row["change"]
            for row in payloads["n0_change"]
        },
    }


def projection_family_keys(family: str) -> frozenset[str]:
    records = _load_projection_records()
    if family not in records:
        raise KeyError(family)
    return frozenset(row["stable_key"] for row in records[family])


def pending_producer_adoption() -> dict[str, Any]:
    """Return the exact mechanically extracted subset awaiting producer adoption."""
    records = _load_projection_records()
    family_payloads: dict[str, list[dict[str, Any]]] = {}
    for family, rows in records.items():
        selected = [
            row["canonical_payload"]
            for row in rows
            if row["requires_producer_adoption"]
        ]
        if selected:
            family_payloads[family] = selected
    counts = {
        family: len(payloads)
        for family, payloads in sorted(family_payloads.items())
    }
    hashes = {
        family: canonical_sha256(payloads)
        for family, payloads in sorted(family_payloads.items())
    }
    total = sum(counts.values())
    if total != 1082:
        raise ValueError(
            f"M2 recall projection pending-adoption census drift: {total} != 1082"
        )
    return {
        "record_count": total,
        "family_counts": counts,
        "family_payload_sha256": hashes,
    }


def validate_producer_adoption() -> None:
    """Fail closed until the original producer adopts the exact pending subset."""
    expected = pending_producer_adoption()
    if not PRODUCER_ADOPTION_PATH.is_file():
        raise ValueError(
            "M2 recall mechanical projection awaits explicit producer adoption: "
            f"{PRODUCER_ADOPTION_PATH.relative_to(ROOT).as_posix()}"
        )
    raw = PRODUCER_ADOPTION_PATH.read_bytes()
    if (
        not raw.endswith(b"\n")
        or b"\r\n" in raw
        or raw.startswith(b"\xef\xbb\xbf")
    ):
        raise ValueError(
            "M2 recall producer-adoption ledger must be UTF-8 LF with trailing LF and no BOM"
        )
    row = _decode_json(
        raw.decode("utf-8"), context="M2 recall producer-adoption ledger"
    )
    if not isinstance(row, dict) or set(row) != _ADOPTION_KEYS:
        raise ValueError("M2 recall producer-adoption ledger schema drift")
    if (
        row["schema_version"] != 1
        or row["projection_manifest_path"] != PROJECTION_MANIFEST_RELATIVE_PATH
        or row["projection_manifest_sha256"] != MANIFEST_SHA256
        or row["adopted_record_count"] != expected["record_count"]
        or row["adopted_family_counts"] != expected["family_counts"]
        or row["adopted_family_payload_sha256"]
        != expected["family_payload_sha256"]
        or row["producer_dossier_path"]
        != PRODUCER_ADOPTION_DOSSIER_RELATIVE_PATH
        or row["producer_task_id"] != PRODUCER_TASK_ID
        or row["status"] != "producer-reviewed"
    ):
        raise ValueError(
            "M2 recall producer adoption does not match the exact pending projection"
        )
    dossier_path = _repo_path(
        row["producer_dossier_path"],
        context="M2 recall producer-adoption dossier path",
    )
    dossier_hash = row["producer_dossier_sha256"]
    if not isinstance(dossier_hash, str) or not _HEX64_RE.fullmatch(dossier_hash):
        raise ValueError("M2 recall producer-adoption dossier hash is invalid")
    dossier_raw = dossier_path.read_bytes()
    if (
        not dossier_raw
        or not dossier_raw.endswith(b"\n")
        or b"\r\n" in dossier_raw
        or dossier_raw.startswith(b"\xef\xbb\xbf")
        or hashlib.sha256(dossier_raw).hexdigest().upper() != dossier_hash
    ):
        raise ValueError("M2 recall producer-adoption dossier hash/format drift")


def producer_adoption_root_lock() -> dict[str, str]:
    """Return the exact root lock copied through producer/review/adjudication."""
    validate_producer_adoption()
    return {
        "projection_manifest_path": PROJECTION_MANIFEST_RELATIVE_PATH,
        "projection_manifest_sha256": MANIFEST_SHA256,
        "producer_adoption_path": PRODUCER_ADOPTION_PATH.relative_to(ROOT).as_posix(),
        "producer_adoption_sha256": hashlib.sha256(
            PRODUCER_ADOPTION_PATH.read_bytes()
        ).hexdigest().upper(),
    }


def load_extension_projection(source_module: str) -> dict[str, Any]:
    """Reconstruct one legacy extension's public build payload from the ledger."""
    if source_module not in {
        "recall_early_extension.py",
        "recall_middle_extension.py",
        "recall_late_extension.py",
    }:
        raise ValueError(f"unsupported M2 recall extension projection: {source_module}")
    validate_producer_adoption()
    records = _load_projection_records()

    def selected(family: str) -> list[dict[str, Any]]:
        return [
            deepcopy(row["canonical_payload"])
            for row in records[family]
            if row["source_module"] == source_module
        ]

    batch_rows = [
        row
        for row in selected("extension_batch_scope")
        if row["source_module"] == source_module
    ]
    n0_rows = [
        row
        for row in selected("extension_n0_change")
        if row["source_module"] == source_module
    ]
    return {
        "batch_scopes": {
            row["batch_id"]: tuple(row["scope_ids"])
            for row in batch_rows
        },
        "new_items": selected("new_item"),
        "forms": selected("form"),
        "relations": selected("relation"),
        "rejections": selected("form_rejection"),
        "name_analyses": {
            row["item_id"]: row["analysis"]
            for row in selected("name_analysis")
        },
        "existing_item_corrections": {},
        "existing_name_corrections": {},
        "n0_changes": {
            row["batch_id"]: row["change"]
            for row in n0_rows
        },
    }
