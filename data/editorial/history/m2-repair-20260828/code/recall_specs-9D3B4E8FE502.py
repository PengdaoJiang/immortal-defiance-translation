#!/usr/bin/env python3
"""Strict read-only interface to the terminal-M2 mechanical projection.

Literary payloads live in a provenance- and hash-locked data ledger.  This
module performs only loading, structural validation, upstream-authority
verification, and compatibility projection for the candidate preparation
scripts.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any

from recall_projection_loader import (
    load_effective_projection,
    producer_adoption_root_lock,
    projection_family_keys,
    validate_producer_adoption,
)


MOE = "SRC-MOE-REVISED"
CTEXT = "SRC-CTEXT-CLASSICS"
CBETA = "SRC-CBETA-CANON"
DAOINFO = "SRC-DAOINFO-DB"
WUDUN = "SRC-NAER-EDU-WUDUN"
CCDI = "SRC-CCDI-RENZOUCHALIANG"
MATSU_MUYU = "SRC-MATSU-DAILY-MUYU-20161221"

ROOT = Path(__file__).resolve().parents[3]
UPSTREAM_CONTRACT_LEDGER_PATH = (
    ROOT / "data/nomenclature/discovery/m2-upstream-contract-producer-ledger.jsonl"
)
PENDING_UPSTREAM_PRODUCER_LEDGER_PATH = (
    ROOT
    / "data/nomenclature/discovery/"
    "m2-pending-upstream-producer-literary-ledger.jsonl"
)
PENDING_UPSTREAM_PRODUCER_LEDGER_SHA256 = (
    "23CF74679A45E69397C32DEC90EB0112D472E0195843FECBC05398F68D6B9D1C"
)

NOMENCLATURE_NAME_KINDS = {
    "person-name",
    "nickname",
    "alias",
    "title",
    "epithet",
}

NOMENCLATURE_ITEM_KINDS = {
    "person-name",
    "nickname",
    "alias",
    "title",
    "epithet",
    "place",
    "organization",
    "realm",
    "technique",
    "ability",
    "formation",
    "artifact",
    "material",
    "species",
    "institution",
    "measure",
    "time-expression",
    "scripture-or-text",
    "allusion",
    "cultural-concept",
    "poetic-compound",
    "ordinary-noun",
    "other",
}

GOVERNED_REOPEN_N1_PACKAGES = tuple(
    f"M2-N1-{number:04d}" for number in range(1, 101)
)

_PROJECTION = load_effective_projection()
SOURCE_ADDITIONS: tuple[dict[str, str], ...] = _PROJECTION["source_additions"]
BATCH_SCOPES: dict[str, tuple[str, ...]] = _PROJECTION["batch_scopes"]
NEW_ITEMS: list[dict[str, Any]] = _PROJECTION["new_items"]
FORMS: list[dict[str, Any]] = _PROJECTION["forms"]
FORM_RETIREMENTS: list[dict[str, Any]] = _PROJECTION["form_retirements"]
RELATIONS: list[dict[str, Any]] = _PROJECTION["relations"]
FORM_REJECTIONS: list[dict[str, str]] = _PROJECTION["rejections"]
NAME_ANALYSES: dict[str, dict[str, str]] = _PROJECTION["name_analyses"]
EXISTING_ITEM_CORRECTIONS: dict[str, dict[str, str]] = (
    _PROJECTION["existing_item_corrections"]
)
EXISTING_NAME_CORRECTIONS: dict[str, dict[str, str]] = (
    _PROJECTION["existing_name_corrections"]
)
N0_CHANGES: dict[str, dict[str, Any]] = _PROJECTION["n0_changes"]
del _PROJECTION


def n1_batch_for_item(spec: dict[str, Any]) -> str:
    """Return the established natural twenty-ID M2-N1 package."""
    number = int(spec["item_id"].rsplit("-", 1)[1])
    package = ((number - 1) // 20) + 1
    return f"M2-N1-{package:04d}"


N1_HISTORICAL_MEMBERS: dict[str, tuple[str, ...]] = {
    "M2-N1-0077": tuple(f"NOM-{number:06d}" for number in range(1522, 1528)),
}
N1_MEMBERSHIP: dict[str, str] = {
    **{
        item_id: batch_id
        for batch_id, item_ids in N1_HISTORICAL_MEMBERS.items()
        for item_id in item_ids
    },
    **{row["item_id"]: row["n1_batch"] for row in NEW_ITEMS},
}

FORMAL_UPSTREAM_DISPOSITIONS = {
    "supported-upstream",
    "local-authorial-recombination",
    "no-upstream-after-search",
    "unresolvable-source",
}


def _canonical_sha256(value: object) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def load_upstream_contract_ledger() -> dict[str, dict[str, Any]]:
    """Load and provenance-check producer-owned upstream judgments."""
    raw = UPSTREAM_CONTRACT_LEDGER_PATH.read_bytes()
    if (
        not raw.endswith(b"\n")
        or b"\r\n" in raw
        or raw.startswith(b"\xef\xbb\xbf")
    ):
        raise ValueError(
            "M2 upstream contract ledger must be UTF-8 LF with trailing LF and no BOM"
        )
    expected_keys = {
        "item_id",
        "depth_override",
        "upstream_decision",
        "source_artifact_path",
        "source_artifact_sha256",
        "source_record_sha256",
        "depth_source_path",
        "depth_source_sha256",
        "producer_task_id",
        "status",
    }
    entries: dict[str, dict[str, Any]] = {}
    artifact_cache: dict[Path, tuple[str, dict[str, object]]] = {}
    root = ROOT.resolve()
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        row = json.loads(line)
        if not isinstance(row, dict) or set(row) != expected_keys:
            raise ValueError(
                f"M2 upstream contract schema drift at line {line_number}"
            )
        item_id = row["item_id"]
        if item_id in entries:
            raise ValueError(f"duplicate M2 upstream contract item: {item_id}")
        if (
            row["producer_task_id"] != "/root/m2_178_200_close_read"
            or row["status"] != "producer-reviewed"
        ):
            raise ValueError(
                f"M2 upstream producer responsibility drift: {item_id}"
            )
        upstream = row["upstream_decision"]
        if not isinstance(upstream, dict):
            raise ValueError(f"M2 upstream decision is not structured: {item_id}")
        decision = upstream.get("decision")
        if decision not in FORMAL_UPSTREAM_DISPOSITIONS:
            raise ValueError(f"M2 upstream disposition drift: {item_id}")
        if not isinstance(upstream.get("source_ids"), list):
            raise ValueError(f"M2 upstream source_ids drift: {item_id}")
        if not isinstance(upstream.get("claim"), str) or not upstream["claim"].strip():
            raise ValueError(f"M2 upstream producer claim is blank: {item_id}")
        if not isinstance(upstream.get("locator"), str):
            raise ValueError(f"M2 upstream locator drift: {item_id}")
        if decision == "supported-upstream" and (
            not upstream["source_ids"] or not upstream["locator"].strip()
        ):
            raise ValueError(
                f"supported M2 upstream evidence is incomplete: {item_id}"
            )

        source_path = (ROOT / row["source_artifact_path"]).resolve()
        try:
            source_path.relative_to(root)
        except ValueError as exc:
            raise ValueError(
                f"M2 upstream source escapes repository: {item_id}"
            ) from exc
        if source_path not in artifact_cache:
            source_raw = source_path.read_bytes()
            source_sha = hashlib.sha256(source_raw).hexdigest().upper()
            if source_path.suffix == ".jsonl":
                if (
                    not source_raw.endswith(b"\n")
                    or b"\r\n" in source_raw
                    or source_raw.startswith(b"\xef\xbb\xbf")
                ):
                    raise ValueError(
                        f"M2 upstream source encoding drift: {item_id}"
                    )
                source_rows = {
                    value["item_id"]: value
                    for value in (
                        json.loads(source_line)
                        for source_line in source_raw.decode("utf-8").splitlines()
                    )
                }
            else:
                source_artifact = json.loads(source_raw.decode("utf-8"))
                source_rows = {
                    value["item_id"]: value
                    for value in source_artifact.get("item_records", [])
                }
            artifact_cache[source_path] = (source_sha, source_rows)
        source_sha, source_rows = artifact_cache[source_path]
        if source_sha != row["source_artifact_sha256"]:
            raise ValueError(
                f"M2 upstream source artifact hash drift: {item_id}"
            )
        source_row = source_rows.get(item_id)
        if source_row is None:
            raise ValueError(f"M2 upstream source record missing: {item_id}")
        if source_path == PENDING_UPSTREAM_PRODUCER_LEDGER_PATH.resolve():
            snapshot_keys = {
                "item_id",
                "upstream_decision",
                "depth_override",
                "depth_rationale",
                "producer_task_id",
                "status",
            }
            if (
                source_sha != PENDING_UPSTREAM_PRODUCER_LEDGER_SHA256
                or set(source_row) != snapshot_keys
                or source_row["producer_task_id"]
                != "/root/m2_178_200_close_read"
                or source_row["status"] != "producer-reviewed"
            ):
                raise ValueError(
                    f"M2 pending upstream producer snapshot drift: {item_id}"
                )
            if upstream != source_row["upstream_decision"]:
                raise ValueError(
                    f"M2 upstream projection changes producer snapshot: {item_id}"
                )
            # The preserved record hash predates normalized source_ids/locator
            # fields and locks the exact producer package's original
            # upstream_or_no_source object.
            locked_source = {
                "disposition": upstream["decision"],
                "rationale": upstream["claim"],
            }
        elif "upstream_decision" in source_row:
            locked_source = source_row["upstream_decision"]
            if upstream != locked_source:
                raise ValueError(
                    f"M2 upstream projection changes producer record: {item_id}"
                )
        else:
            locked_source = source_row.get("upstream_or_no_source")
            if not isinstance(locked_source, dict) or (
                upstream["decision"] != locked_source.get("disposition")
                or upstream["claim"] != locked_source.get("rationale")
            ):
                raise ValueError(
                    f"M2 upstream projection changes formal producer record: {item_id}"
                )
        if _canonical_sha256(locked_source) != row["source_record_sha256"]:
            raise ValueError(f"M2 upstream source record hash drift: {item_id}")

        depth_override = row["depth_override"]
        if depth_override:
            if depth_override not in {"A", "B", "C", "D"}:
                raise ValueError(f"M2 upstream depth override drift: {item_id}")
            depth_path = (ROOT / row["depth_source_path"]).resolve()
            try:
                depth_path.relative_to(root)
            except ValueError as exc:
                raise ValueError(
                    f"M2 depth source escapes repository: {item_id}"
                ) from exc
            depth_sha = hashlib.sha256(depth_path.read_bytes()).hexdigest().upper()
            if depth_sha != row["depth_source_sha256"]:
                raise ValueError(f"M2 depth source hash drift: {item_id}")
            if depth_path == PENDING_UPSTREAM_PRODUCER_LEDGER_PATH.resolve() and (
                source_row.get("depth_override") != depth_override
                or not isinstance(source_row.get("depth_rationale"), str)
                or not source_row["depth_rationale"].strip()
            ):
                raise ValueError(
                    f"M2 depth snapshot projection drift: {item_id}"
                )
        elif row["depth_source_path"] or row["depth_source_sha256"]:
            raise ValueError(
                f"M2 blank depth override has stray provenance: {item_id}"
            )
        entries[item_id] = row
    return entries


def project_upstream_contract() -> None:
    """Verify and idempotently project exact producer-ledger values."""
    entries = load_upstream_contract_ledger()
    specs = {row["item_id"]: row for row in NEW_ITEMS}
    if set(entries) != set(specs):
        raise ValueError(
            "M2 upstream contract coverage drift: "
            f"missing={sorted(set(specs) - set(entries))}; "
            f"extra={sorted(set(entries) - set(specs))}"
        )
    for item_id, entry in entries.items():
        spec = specs[item_id]
        if spec["upstream_decision"] != entry["upstream_decision"]:
            raise ValueError(
                f"M2 mechanical projection differs from upstream authority: {item_id}"
            )
        if entry["depth_override"] and spec["depth"] != entry["depth_override"]:
            raise ValueError(
                f"M2 mechanical projection differs from depth authority: {item_id}"
            )
        spec["upstream_decision"] = entry["upstream_decision"]
        if entry["depth_override"]:
            spec["depth"] = entry["depth_override"]


project_upstream_contract()


def validate_specs() -> dict[str, int]:
    """Fail fast on projection topology, identity, anchor, and linkage drift."""
    validate_producer_adoption()
    expected_reopen_packages = tuple(
        f"M2-N1-{number:04d}" for number in range(1, 101)
    )
    if GOVERNED_REOPEN_N1_PACKAGES != expected_reopen_packages:
        raise ValueError("governed N1 reopen package topology drift")
    if not BATCH_SCOPES or len(BATCH_SCOPES) != len(set(BATCH_SCOPES)):
        raise ValueError("terminal recall N0 topology is empty or duplicated")
    all_scopes = [
        scope_id
        for scope_ids in BATCH_SCOPES.values()
        for scope_id in scope_ids
    ]
    if len(all_scopes) != len(set(all_scopes)):
        duplicated_scopes = sorted(
            scope_id
            for scope_id, count in Counter(all_scopes).items()
            if count > 1
        )
        raise ValueError(
            f"terminal recall N0 scopes overlap across batches: {duplicated_scopes[:12]}"
        )

    ids = [row["item_id"] for row in NEW_ITEMS]
    if len(ids) != len(set(ids)):
        raise ValueError(
            f"duplicate item IDs: {[key for key, value in Counter(ids).items() if value > 1]}"
        )
    numbers = [int(item_id.rsplit("-", 1)[1]) for item_id in ids]
    if not ids or ids[0] != "NOM-001528" or numbers != sorted(numbers):
        raise ValueError(
            "owner IDs must remain in ascending editorial allocation order from NOM-001528"
        )
    owners = set(ids) | {f"NOM-{number:06d}" for number in range(1, 1528)}
    known_upstream_sources = {
        MOE,
        CTEXT,
        CBETA,
        DAOINFO,
        *(row["source_id"] for row in SOURCE_ADDITIONS),
    }
    for row in NEW_ITEMS:
        if row.get("kind") not in NOMENCLATURE_ITEM_KINDS:
            raise ValueError(
                f"{row['item_id']} has invalid nomenclature kind {row.get('kind')!r}"
            )
        for field in (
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
        ):
            if not row.get(field):
                raise ValueError(f"{row['item_id']} missing {field}")
        if row["batch_id"] not in BATCH_SCOPES:
            raise ValueError(f"{row['item_id']} has unknown batch {row['batch_id']}")
        if row["first_source_unit"] not in BATCH_SCOPES[row["batch_id"]]:
            raise ValueError(
                f"{row['item_id']} unit is outside {row['batch_id']}"
            )
        if not row["context_anchor"].startswith(row["first_source_unit"]):
            raise ValueError(f"{row['item_id']} anchor/unit mismatch")
        upstream = row["upstream_decision"]
        if upstream.get("decision") not in FORMAL_UPSTREAM_DISPOSITIONS:
            raise ValueError(f"{row['item_id']} has invalid upstream decision")
        if (
            not upstream.get("claim")
            or "source_ids" not in upstream
            or "locator" not in upstream
        ):
            raise ValueError(f"{row['item_id']} has incomplete upstream decision")
        decision = upstream["decision"]
        if decision == "supported-upstream":
            if not upstream["source_ids"] or not upstream["locator"]:
                raise ValueError(
                    f"{row['item_id']} supported upstream lacks source/locator"
                )
            if not set(upstream["source_ids"]).issubset(known_upstream_sources):
                raise ValueError(
                    f"{row['item_id']} cites undeclared upstream source"
                )
        elif decision == "local-authorial-recombination":
            if row["depth"] not in {"C", "D"}:
                raise ValueError(
                    f"{row['item_id']} A/B item cannot use local-authorial-recombination"
                )
            if upstream["source_ids"] or upstream["locator"]:
                raise ValueError(
                    f"{row['item_id']} local recombination carries external source fields"
                )
        elif decision == "no-upstream-after-search":
            search_record = upstream.get("search_record")
            if (
                upstream["source_ids"]
                or upstream["locator"]
                or not isinstance(search_record, dict)
                or any(
                    not isinstance(search_record.get(field), str)
                    or not search_record[field].strip()
                    for field in (
                        "question",
                        "research_note",
                        "researcher_task_id",
                    )
                )
            ):
                raise ValueError(
                    f"{row['item_id']} negative-search disposition lacks bounded search account"
                )
        elif decision == "unresolvable-source":
            if bool(upstream["source_ids"]) != bool(upstream["locator"]):
                raise ValueError(
                    f"{row['item_id']} unresolved source fields must be both present or both blank"
                )
            if upstream["source_ids"] and not set(
                upstream["source_ids"]
            ).issubset(known_upstream_sources):
                raise ValueError(
                    f"{row['item_id']} unresolved disposition cites undeclared source"
                )
        if N1_MEMBERSHIP.get(row["item_id"]) != n1_batch_for_item(row):
            raise ValueError(f"{row['item_id']} N1 package drift")

    package_counts = Counter(N1_MEMBERSHIP.values())
    expected_membership = {
        **{
            item_id: batch_id
            for batch_id, item_ids in N1_HISTORICAL_MEMBERS.items()
            for item_id in item_ids
        },
        **{row["item_id"]: n1_batch_for_item(row) for row in NEW_ITEMS},
    }
    if dict(package_counts) != dict(Counter(expected_membership.values())):
        raise ValueError("natural twenty-ID package counts drifted")

    form_keys: set[tuple[str, str, str]] = set()
    for row in FORMS:
        if (
            row.get("item_id") not in owners
            or not row.get("zh_form")
            or not row.get("anchor")
        ):
            raise ValueError(f"invalid form declaration: {row}")
        if row.get("relation_type") not in {
            "orthographic-variant",
            "alias-surface",
            "abbreviation",
            "title-surface",
            "other",
        } or not row.get("boundary"):
            raise ValueError(f"incomplete form declaration: {row}")
        if row.get("unit") and not row["anchor"].startswith(row["unit"]):
            raise ValueError(f"form anchor/unit mismatch: {row}")
        key = (row["item_id"], row["zh_form"], row["anchor"])
        if key in form_keys:
            raise ValueError(f"duplicate form declaration: {key}")
        form_keys.add(key)

    retirement_ids: set[str] = set()
    for row in FORM_RETIREMENTS:
        if (
            not row.get("form_id")
            or not row.get("item_id")
            or not row.get("zh_form")
            or not row.get("reason")
        ):
            raise ValueError(f"incomplete form retirement declaration: {row}")
        if row["form_id"] in retirement_ids:
            raise ValueError(
                f"duplicate form retirement declaration: {row['form_id']}"
            )
        retirement_ids.add(row["form_id"])

    name_kind_ids = {
        row["item_id"]
        for row in NEW_ITEMS
        if row["kind"] in NOMENCLATURE_NAME_KINDS
    }
    if set(NAME_ANALYSES) != name_kind_ids:
        raise ValueError("new name-kind owners and name analyses must be an exact match")
    item_by_id = {row["item_id"]: row for row in NEW_ITEMS}
    forms_by_item: dict[str, set[str]] = {}
    for row in FORMS:
        forms_by_item.setdefault(row["item_id"], set()).add(row["zh_form"])
    for item_id, row in NAME_ANALYSES.items():
        for field in (
            "structure_type",
            "literal_elements",
            "allusion_or_resonance",
            "relationship_scope",
            "disclosure_constraint",
            "notes",
        ):
            if not row.get(field):
                raise ValueError(f"{item_id} name analysis missing {field}")
        if row["structure_type"] in {
            "han-surname-given",
            "compound-surname-given",
        }:
            governed_surfaces = {
                item_by_id[item_id]["zh_form"],
                *forms_by_item.get(item_id, set()),
            }
            if (
                row.get("surname_zh", "") + row.get("given_name_zh", "")
                not in governed_surfaces
            ):
                raise ValueError(
                    f"{item_id} name segmentation does not reconstruct a governed surface"
                )

    relation_keys: set[tuple[str, str, str]] = set()
    for row in RELATIONS:
        if (
            row.get("subject_id") not in owners
            or row.get("object_id") not in owners
            or not row.get("relation")
            or not row.get("anchor")
            or not row.get("rationale")
        ):
            raise ValueError(f"invalid relation declaration: {row}")
        key = (row["subject_id"], row["relation"], row["object_id"])
        if key in relation_keys:
            raise ValueError(f"duplicate relation declaration: {key}")
        relation_keys.add(key)

    if set(EXISTING_ITEM_CORRECTIONS) != projection_family_keys(
        "existing_item_correction"
    ):
        raise ValueError("existing-item correction projection census drift")
    if set(EXISTING_NAME_CORRECTIONS) != projection_family_keys(
        "existing_name_correction"
    ):
        raise ValueError("existing-name correction projection census drift")

    addition_counts: Counter[str] = Counter()
    for batch_id, change in N0_CHANGES.items():
        if batch_id not in BATCH_SCOPES:
            raise ValueError(f"unknown N0 change batch {batch_id}")
        for mode in ("additions", "relabels", "removals", "rejections"):
            for scope_id in change.get(mode, {}):
                if scope_id not in BATCH_SCOPES[batch_id]:
                    raise ValueError(
                        f"{batch_id} maps {mode} outside topology: {scope_id}"
                    )
        for item_ids in change["additions"].values():
            addition_counts.update(item_ids)
    missing_or_repeated = {
        item_id: addition_counts[item_id]
        for item_id in ids
        if addition_counts[item_id] != 1
    }
    if missing_or_repeated:
        raise ValueError(
            "N0 additions must cover every projected owner exactly once: "
            f"{list(missing_or_repeated.items())[:10]}"
        )
    if not set(addition_counts).issubset(owners):
        raise ValueError("N0 additions cite unknown owners")

    return {
        "items": len(NEW_ITEMS),
        "new_items": len(NEW_ITEMS) - 6,
        "forms": len(FORMS),
        "form_retirements": len(FORM_RETIREMENTS),
        "n0_batches": len(BATCH_SCOPES),
        "max_item": max(int(value.rsplit("-", 1)[1]) for value in ids),
    }


if __name__ == "__main__":
    print(validate_specs())
