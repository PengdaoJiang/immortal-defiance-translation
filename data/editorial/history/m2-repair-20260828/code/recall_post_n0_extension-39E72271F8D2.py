#!/usr/bin/env python3
"""Load the post-N0 literary extension from tracked editorial ledgers.

The large Chinese judgments stay in ``data/nomenclature/discovery``.  This
module only validates their producer identity and projects the accepted fields
into the temporary recall interface used by the M2 assembler.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any, Callable


ROOT = Path(__file__).resolve().parents[3]
DISCOVERY = ROOT / "data" / "nomenclature" / "discovery"
PRODUCER_TASK_ID = "/root/m2_178_200_close_read"

DISPOSITIONS = DISCOVERY / "m2-post-n0-candidate-dispositions-literary-ledger.jsonl"
DISPOSITIONS_SHA256 = "1E0E06555CE081F4E043AF8D12951A268C41DCF748A67D8BD2C6969DAEBEA627"
ADDITIONS = DISCOVERY / "m2-post-n0-accepted-additions-literary-ledger.jsonl"
ADDITIONS_SHA256 = "67BE31E643F26759F55B610CF926D8AD7E8B031CDDB3EFFAC40C8CB2EC71AA8E"
FORMS = DISCOVERY / "m2-post-n0-accepted-forms-literary-ledger.jsonl"
FORMS_SHA256 = "CA0C50C02B181AD8161D447144ED4508C2AD0FD5D82CC75998DE37289B32BD7E"
CORRECTIONS = DISCOVERY / "m2-post-n0-existing-item-corrections-literary-ledger.jsonl"
CORRECTIONS_SHA256 = "ABF0FB3CC05222A69791AD7FDED5A33F07DA58BD0366834B47520C0C04902D7C"
SOURCES = DISCOVERY / "m2-post-n0-source-additions-literary-ledger.jsonl"
SOURCES_SHA256 = "F3CF90B88D162A913C799D5B70D1E9C47918E66960CA1A14D985610AD56D8B7B"
FORM_RETIREMENTS = DISCOVERY / "m2-post-n0-form-retirements-literary-ledger.jsonl"
FORM_RETIREMENTS_SHA256 = "89BEE4889A2B10240F567B5531438E53EF5496A446787B68A9BD0DF379547B23"
RETIREMENTS = DISCOVERY / "m2-final-producer-retirement-literary-ledger.jsonl"
RETIREMENTS_SHA256 = "69052F0C9793D992B0659C122CE825895B8AD613CDAD67D9F33832D46E3C9293"

DISPOSITIONS_COUNT = 1669
ADDITIONS_COUNT = 1353
FORMS_COUNT = 297
CORRECTIONS_COUNT = 316
SOURCES_COUNT = 16
FORM_RETIREMENTS_COUNT = 1
RETIREMENTS_COUNT = 19

ITEM_FIELDS = {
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
}
LITERARY_ITEM_FIELDS = {
    "anchor_excerpt",
    "morphology_rationale",
    "counterexamples",
    "uncertainty_confidence",
    "candidate_keys",
}
FORM_FIELDS = {"item_id", "zh_form", "relation_type", "anchor", "unit", "boundary"}
FORM_RETIREMENT_FIELDS = {"form_id", "item_id", "zh_form", "reason"}
SOURCE_FIELDS = {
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
}
CORRECTION_ROW_KEYS = {
    frozenset({"item_id", "correction", "source_records", "producer_task_id", "status"}),
    frozenset({
        "item_id", "correction", "source_records", "producer_task_id", "status",
        "name_correction", "name_correction_reason", "name_helper_task_id",
    }),
}
CORRECTION_FIELDS = {
    "zh_form", "kind", "first_source_unit", "context_anchor", "morphology",
    "novel_sense", "search_scope", "counterexamples", "uncertainty_confidence",
    "upstream_decision", "upstream_or_no_source", "notes",
}
UPSTREAM_DECISION_FIELDS = {"decision", "source_ids", "claim", "locator"}
UPSTREAM_OR_NO_SOURCE_FIELDS = {"disposition", "rationale"}
NAME_CORRECTION_FIELDS = {
    "structure_type", "surname_zh", "given_name_zh", "literal_elements",
    "allusion_or_resonance", "relationship_scope", "disclosure_constraint", "notes",
}
RETIREMENT_ROW_KEYS = {
    "item_id",
    "zh_form",
    "disposition",
    "target_item_id",
    "target_zh_form",
    "governing_batch_id",
    "source_anchors",
    "evidence",
    "boundary",
    "historical_id_preservation",
    "source_helper_task_id",
    "producer_task_id",
    "status",
}


def _read_jsonl(
    path: Path,
    *,
    expected_sha256: str | None = None,
    expected_count: int | None = None,
) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"required post-N0 ledger is missing: {path}")
    raw = path.read_bytes()
    if (
        expected_sha256 is not None
        and hashlib.sha256(raw).hexdigest().upper() != expected_sha256
    ):
        raise ValueError(f"post-N0 ledger hash drift: {path}")
    if raw.startswith(b"\xef\xbb\xbf") or b"\r" in raw or (raw and not raw.endswith(b"\n")):
        raise ValueError(f"post-N0 ledger must be UTF-8 LF with trailing LF and no BOM: {path}")
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line:
            raise ValueError(f"blank post-N0 ledger line: {path}:{line_number}")
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"post-N0 ledger row is not an object: {path}:{line_number}")
        rows.append(row)
    if expected_count is not None and len(rows) != expected_count:
        raise ValueError(
            f"post-N0 ledger row-count drift: {path}: "
            f"{len(rows)} != {expected_count}"
        )
    return rows


def _require_producer(row: dict[str, Any], *, label: str) -> None:
    if row.get("producer_task_id") != PRODUCER_TASK_ID or row.get("status") != "producer-reviewed":
        raise ValueError(f"{label} lacks the final producer identity/status")


def _coverage_by_batch() -> dict[str, tuple[str, ...]]:
    path = ROOT / "data" / "nomenclature" / "n0-inventory-coverage.tsv"
    result: dict[str, list[str]] = {}
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            result.setdefault(row["review_batch_id"], []).append(row["scope_id"])
    return {batch_id: tuple(scope_ids) for batch_id, scope_ids in result.items()}


def retirement_targets() -> tuple[dict[str, str], set[str], set[str]]:
    """Return only the complete, hash-locked final producer retirement census."""
    rows = _read_jsonl(
        RETIREMENTS,
        expected_sha256=RETIREMENTS_SHA256,
        expected_count=RETIREMENTS_COUNT,
    )
    merges: dict[str, str] = {}
    direct: set[str] = set()
    no_independent_surface_merges: set[str] = set()
    for line_number, row in enumerate(rows, 1):
        if set(row) != RETIREMENT_ROW_KEYS:
            raise ValueError(
                f"final retirement ledger schema drift at line {line_number}"
            )
        _require_producer(row, label="final retirement")
        if row["source_helper_task_id"] != "/root/m2_novel_sense_helper":
            raise ValueError(
                f"final retirement helper provenance drift: {row['item_id']}"
            )
        if (
            not isinstance(row["zh_form"], str)
            or not row["zh_form"]
            or not isinstance(row["governing_batch_id"], str)
            or not row["governing_batch_id"]
            or not isinstance(row["source_anchors"], list)
            or not row["source_anchors"]
            or any(
                not isinstance(anchor, str) or not anchor
                for anchor in row["source_anchors"]
            )
            or any(
                not isinstance(row[field], str) or not row[field]
                for field in ("evidence", "boundary", "historical_id_preservation")
            )
        ):
            raise ValueError(
                f"incomplete final retirement provenance: {row.get('item_id')}"
            )
        item_id = row.get("item_id")
        disposition = row.get("disposition")
        target_id = row.get("target_item_id")
        if not isinstance(item_id, str) or item_id in merges or item_id in direct:
            raise ValueError(f"invalid or duplicate final retirement item: {item_id}")
        if (
            disposition in {"merge", "merge-no-independent-surface"}
            and isinstance(target_id, str)
            and target_id
            and target_id != item_id
            and isinstance(row["target_zh_form"], str)
            and row["target_zh_form"]
        ):
            merges[item_id] = target_id
            if disposition == "merge-no-independent-surface":
                no_independent_surface_merges.add(item_id)
        elif (
            disposition == "retire-no-independent-surface"
            and target_id == ""
            and row["target_zh_form"] == ""
        ):
            direct.add(item_id)
        else:
            raise ValueError(f"invalid final retirement disposition: {item_id}")
    return merges, direct, no_independent_surface_merges


def build(
    _owner: Callable[..., dict[str, Any]],
    _name: Callable[..., dict[str, str]],
) -> dict[str, Any]:
    """Return the ordinary recall extension payload plus optional sources."""
    core_paths = (DISPOSITIONS, ADDITIONS, FORMS, CORRECTIONS, FORM_RETIREMENTS)
    missing = [
        path.name
        for path in (*core_paths, SOURCES)
        if not path.is_file()
    ]
    if missing:
        raise ValueError(f"incomplete post-N0 literary ledger set: {missing}")

    dispositions = _read_jsonl(
        DISPOSITIONS,
        expected_sha256=DISPOSITIONS_SHA256,
        expected_count=DISPOSITIONS_COUNT,
    )
    additions = _read_jsonl(
        ADDITIONS,
        expected_sha256=ADDITIONS_SHA256,
        expected_count=ADDITIONS_COUNT,
    )
    forms = _read_jsonl(
        FORMS,
        expected_sha256=FORMS_SHA256,
        expected_count=FORMS_COUNT,
    )
    corrections = _read_jsonl(
        CORRECTIONS,
        expected_sha256=CORRECTIONS_SHA256,
        expected_count=CORRECTIONS_COUNT,
    )
    sources = _read_jsonl(
        SOURCES,
        expected_sha256=SOURCES_SHA256,
        expected_count=SOURCES_COUNT,
    )
    form_retirements = _read_jsonl(
        FORM_RETIREMENTS,
        expected_sha256=FORM_RETIREMENTS_SHA256,
        expected_count=FORM_RETIREMENTS_COUNT,
    )
    for label, rows in (
        ("candidate disposition", dispositions),
        ("accepted addition", additions),
        ("accepted form", forms),
        ("existing-item correction", corrections),
        ("source addition", sources),
        ("form retirement", form_retirements),
    ):
        for row in rows:
            _require_producer(row, label=label)

    coverage = _coverage_by_batch()
    reopen_ids = {
        row.get("first_scope_review_batch_id")
        for row in dispositions
        if row.get("requires_batch_reopen") is True
    }
    reopen_ids.update(
        row.get("batch_id")
        for row in additions
        if row.get("formalization_disposition") != "exclude"
    )
    if None in reopen_ids or "" in reopen_ids:
        raise ValueError("a post-N0 reopen disposition lacks first_scope_review_batch_id")
    unknown = sorted(set(reopen_ids) - set(coverage))
    if unknown:
        raise ValueError(f"post-N0 reopen batches are absent from formal N0 coverage: {unknown}")
    batch_scopes = {batch_id: coverage[batch_id] for batch_id in sorted(reopen_ids)}

    new_items: list[dict[str, Any]] = []
    name_analyses: dict[str, dict[str, str]] = {}
    relations: list[dict[str, str]] = []
    for row in additions:
        if row.get("formalization_disposition") == "exclude":
            continue
        missing_fields = sorted((ITEM_FIELDS | LITERARY_ITEM_FIELDS) - set(row))
        if missing_fields:
            raise ValueError(f"accepted addition {row.get('item_id')} lacks {missing_fields}")
        if any(
            not isinstance(row[field], str) or not row[field].strip()
            for field in LITERARY_ITEM_FIELDS - {"candidate_keys"}
        ) or not isinstance(row["candidate_keys"], list) or not row["candidate_keys"]:
            raise ValueError(f"accepted addition lacks readable literary evidence: {row.get('item_id')}")
        spec = {field: row[field] for field in ITEM_FIELDS}
        new_items.append(spec)
        analysis = row.get("name_analysis")
        if analysis is not None:
            if not isinstance(analysis, dict) or spec["item_id"] in name_analyses:
                raise ValueError(f"invalid or duplicate name analysis: {spec['item_id']}")
            name_analyses[spec["item_id"]] = analysis
        item_relations = row.get("relations", [])
        if not isinstance(item_relations, list) or any(not isinstance(value, dict) for value in item_relations):
            raise ValueError(f"invalid relation list: {spec['item_id']}")
        relations.extend(item_relations)

    accepted_forms: list[dict[str, str]] = []
    for row in forms:
        missing_fields = sorted(FORM_FIELDS - set(row))
        if missing_fields:
            raise ValueError(f"accepted form lacks {missing_fields}")
        accepted_forms.append({field: row[field] for field in FORM_FIELDS})

    retired_forms: list[dict[str, str]] = []
    seen_retirement_ids: set[str] = set()
    for row in form_retirements:
        missing_fields = sorted(FORM_RETIREMENT_FIELDS - set(row))
        if missing_fields:
            raise ValueError(f"form retirement lacks {missing_fields}")
        form_id = row["form_id"]
        if not all(isinstance(row[field], str) and row[field].strip() for field in FORM_RETIREMENT_FIELDS):
            raise ValueError(f"form retirement has an empty field: {form_id}")
        if form_id in seen_retirement_ids:
            raise ValueError(f"duplicate form retirement: {form_id}")
        seen_retirement_ids.add(form_id)
        retired_forms.append({field: row[field] for field in FORM_RETIREMENT_FIELDS})

    existing_item_corrections: dict[str, dict[str, Any]] = {}
    existing_name_corrections: dict[str, dict[str, str]] = {}
    for row in corrections:
        if frozenset(row) not in CORRECTION_ROW_KEYS:
            raise ValueError(
                f"existing-item correction row schema drift: {row.get('item_id')}"
            )
        item_id = row.get("item_id")
        correction = row.get("correction")
        if not isinstance(item_id, str) or not isinstance(correction, dict) or item_id in existing_item_corrections:
            raise ValueError(f"invalid or duplicate existing-item correction: {item_id}")
        if set(correction) - CORRECTION_FIELDS:
            raise ValueError(f"existing-item correction field drift: {item_id}")
        for field, value in correction.items():
            if field == "upstream_decision":
                if (
                    not isinstance(value, dict)
                    or set(value) != UPSTREAM_DECISION_FIELDS
                    or not isinstance(value["decision"], str)
                    or not value["decision"].strip()
                    or not isinstance(value["source_ids"], list)
                    or any(not isinstance(source_id, str) or not source_id for source_id in value["source_ids"])
                    or not isinstance(value["claim"], str)
                    or not value["claim"].strip()
                    or not isinstance(value["locator"], str)
                ):
                    raise ValueError(f"invalid nested upstream decision: {item_id}")
            elif field == "upstream_or_no_source":
                if (
                    not isinstance(value, dict)
                    or set(value) != UPSTREAM_OR_NO_SOURCE_FIELDS
                    or any(not isinstance(value[key], str) or not value[key].strip() for key in value)
                ):
                    raise ValueError(f"invalid nested upstream rationale: {item_id}")
            elif not isinstance(value, str) or not value.strip():
                raise ValueError(f"blank existing-item correction field: {item_id}.{field}")
        source_records = row.get("source_records")
        if (
            not isinstance(source_records, list)
            or not source_records
            or any(not isinstance(value, str) or not value for value in source_records)
        ):
            raise ValueError(f"invalid existing-item correction provenance: {item_id}")
        existing_item_corrections[item_id] = correction
        name_correction = row.get("name_correction")
        if name_correction is not None:
            if (
                not isinstance(name_correction, dict)
                or set(name_correction) != NAME_CORRECTION_FIELDS
                or item_id in existing_name_corrections
                or any(not isinstance(value, str) for value in name_correction.values())
                or not name_correction["structure_type"].strip()
                or not name_correction["literal_elements"].strip()
                or not name_correction["allusion_or_resonance"].strip()
                or not name_correction["relationship_scope"].strip()
                or not name_correction["disclosure_constraint"].strip()
                or not name_correction["notes"].strip()
                or not isinstance(row.get("name_correction_reason"), str)
                or not row["name_correction_reason"].strip()
                or not isinstance(row.get("name_helper_task_id"), str)
                or not row["name_helper_task_id"].strip()
            ):
                raise ValueError(f"invalid or duplicate existing-name correction: {item_id}")
            existing_name_corrections[item_id] = name_correction

    source_additions: list[dict[str, str]] = []
    for row in sources:
        missing_fields = sorted(SOURCE_FIELDS - set(row))
        if missing_fields:
            raise ValueError(f"source addition {row.get('source_id')} lacks {missing_fields}")
        source_additions.append({field: row[field] for field in SOURCE_FIELDS})

    return {
        "batch_scopes": batch_scopes,
        "new_items": new_items,
        "forms": accepted_forms,
        "form_retirements": retired_forms,
        "relations": relations,
        "rejections": [],
        "name_analyses": name_analyses,
        "existing_item_corrections": existing_item_corrections,
        "existing_name_corrections": existing_name_corrections,
        "n0_changes": {},
        "source_additions": source_additions,
    }
