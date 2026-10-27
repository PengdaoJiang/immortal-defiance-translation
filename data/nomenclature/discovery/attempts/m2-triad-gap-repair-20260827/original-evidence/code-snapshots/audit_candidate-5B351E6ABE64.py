#!/usr/bin/env python3
"""Read-only structural audit of the M2 repair producer candidate.

The only writes are the audit report and refreshed lock manifest inside the
repair staging root.  Formal producer artifacts are read and hash-checked;
formal tables, receipts, snapshot, and gate are never modified.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[4]
STAGING_ROOT = Path(__file__).resolve().parent
CANDIDATE_ROOT = STAGING_ROOT / "candidate"
CANDIDATE_NOMENCLATURE = CANDIDATE_ROOT / "nomenclature"
REWORK_HISTORY_ROOT = STAGING_ROOT / "rework-history"
SPEC_PATH = STAGING_ROOT / "repair-spec.json"
RECEIPT_MAP_PATH = STAGING_ROOT / "receipt-map.tsv"
FORMAL_BATCH_ROOT = ROOT / "data" / "nomenclature" / "batches"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import novel_pipeline as np  # noqa: E402


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def by_id(rows: list[dict[str, str]], key: str) -> dict[str, dict[str, str]]:
    result = {row[key]: row for row in rows}
    if len(result) != len(rows):
        raise AssertionError(f"duplicate {key}")
    return result


def producer_path(batch_id: str) -> Path:
    return FORMAL_BATCH_ROOT / f"{batch_id}.m2-repair-20260826.producer.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main() -> None:
    spec = load_json(SPEC_PATH)
    receipt_rows = load_tsv(RECEIPT_MAP_PATH)
    receipt_map = by_id(receipt_rows, "scope_id")
    errors: list[str] = []
    checks: dict[str, Any] = {}

    official: dict[str, list[dict[str, str]]] = {}
    candidate: dict[str, list[dict[str, str]]] = {}
    for table_name in np.NOMENCLATURE_TABLE_SCHEMAS:
        official[table_name] = load_tsv(
            ROOT / "data" / "nomenclature" / f"{table_name}.tsv"
        )
        candidate[table_name] = load_tsv(
            CANDIDATE_NOMENCLATURE / f"{table_name}.tsv"
        )

    new_ids = [row["item_id"] for row in spec["new_items"]]
    expected_new_ids = [f"NOM-{number:06d}" for number in range(1500, 1528)]
    checks["exact_new_owner_set"] = new_ids == expected_new_ids
    if not checks["exact_new_owner_set"]:
        errors.append("new owner set is not NOM-001500..NOM-001527")
    promoted_new_items = [
        item_id
        for item_id in new_ids
        if candidate["items"] and by_id(candidate["items"], "item_id")[item_id]["canonical_owner_id"]
    ]
    checks["new_item_canonical_owner_ids_blank"] = not promoted_new_items
    checks["new_item_promoted_owner_ids"] = promoted_new_items
    if promoted_new_items:
        errors.append(
            "M2 repair promoted canonical owners for new items: "
            + ", ".join(promoted_new_items)
        )

    # Stable-ID and append-only history checks.
    stable_reports: dict[str, Any] = {}
    official_items = by_id(official["items"], "item_id")
    candidate_items = by_id(candidate["items"], "item_id")
    if list(candidate_items)[: len(official_items)] != list(official_items):
        errors.append("candidate item prefix IDs/order drifted")
    item_owner_changes = [
        item_id
        for item_id, row in official_items.items()
        if candidate_items[item_id]["canonical_owner_id"]
        != row["canonical_owner_id"]
    ]
    if item_owner_changes:
        errors.append("existing canonical_owner_id changed: " + ", ".join(item_owner_changes))
    stable_reports["items"] = {
        "official_count": len(official_items),
        "candidate_count": len(candidate_items),
        "existing_ids_preserved": set(official_items) <= set(candidate_items),
        "canonical_owner_changes": item_owner_changes,
    }

    exact_append_tables = (
        ("forms", "form_id"),
        ("english-precedents", "precedent_id"),
        ("rendering-candidates", "rendering_id"),
    )
    for table_name, key in exact_append_tables:
        old = by_id(official[table_name], key)
        new = by_id(candidate[table_name], key)
        changed = [row_id for row_id, row in old.items() if new.get(row_id) != row]
        if changed:
            errors.append(f"historical {table_name} rows changed: {changed[:8]}")
        stable_reports[table_name] = {
            "official_count": len(old),
            "candidate_count": len(new),
            "historical_row_changes": changed,
        }

    lifecycle_tables = (
        ("chinese-origins", "claim_id"),
        ("name-analysis", "name_analysis_id"),
        ("dossiers", "dossier_id"),
    )
    for table_name, key in lifecycle_tables:
        old = by_id(official[table_name], key)
        new = by_id(candidate[table_name], key)
        illegal: list[str] = []
        transitions = 0
        for row_id, row in old.items():
            current = new.get(row_id)
            if current is None:
                illegal.append(f"{row_id}:deleted")
                continue
            changed_fields = {
                field for field in row if current[field] != row[field]
            }
            if changed_fields:
                if not changed_fields <= {"status", "notes"}:
                    illegal.append(f"{row_id}:{sorted(changed_fields)}")
                elif current["status"] != "superseded" or current["notes"] == row["notes"]:
                    illegal.append(f"{row_id}:invalid-lifecycle-transition")
                else:
                    transitions += 1
        if illegal:
            errors.append(f"historical {table_name} stability failed: {illegal[:8]}")
        stable_reports[table_name] = {
            "official_count": len(old),
            "candidate_count": len(new),
            "documented_superseded_transitions": transitions,
            "illegal_changes": illegal,
        }

    official_sources = ROOT / "data" / "research" / "sources.tsv"
    candidate_sources = CANDIDATE_ROOT / "research" / "sources.tsv"
    checks["sources_byte_identical"] = (
        candidate_sources.read_bytes() == official_sources.read_bytes()
    )
    if not checks["sources_byte_identical"]:
        errors.append("candidate research/sources.tsv differs from formal source ledger")

    # Derive exact batch membership from the candidate Chinese projection.
    item_rows_for_hash = [dict(row, _line_number=str(index)) for index, row in enumerate(candidate["items"], 2)]
    table_rows_for_hash = {
        table_name: [dict(row, _line_number=str(index)) for index, row in enumerate(rows, 2)]
        for table_name, rows in candidate.items()
    }
    item_owners = {row["item_id"]: row for row in item_rows_for_hash}
    n1_batches = np.m2_n1_research_batches(item_owners)
    n1_by_id = {batch["batch_id"]: batch for batch in n1_batches}
    _, _, _, _, corpus, critical_sha256 = np._current_corpus_for_assembly()
    n0_by_id = {
        batch["batch_id"]: batch for batch in np.m2_n0_inventory_batches(corpus)
    }
    coverage = load_tsv(CANDIDATE_NOMENCLATURE / "n0-inventory-coverage.tsv")
    coverage_by_scope = {row["scope_id"]: row for row in coverage}
    no_new_items_with_item_ids = [
        row["scope_id"]
        for row in coverage
        if row["inventory_status"] == "no-new-items" and row["item_ids"]
    ]
    checks["no_new_items_with_item_ids"] = no_new_items_with_item_ids
    if no_new_items_with_item_ids:
        errors.append(
            "coverage has no-new-items scopes with owners: "
            + ", ".join(no_new_items_with_item_ids)
        )

    artifact_reports: list[dict[str, Any]] = []
    for row in receipt_rows:
        batch_id = row["scope_id"]
        if batch_id == "PROJECT":
            continue
        path = producer_path(batch_id)
        if not path.exists():
            errors.append(f"missing producer artifact {path.relative_to(ROOT)}")
            continue
        document = load_json(path)
        artifact_errors: list[str] = []
        if document.get("batch_id") != batch_id or document.get("stage") != "M2":
            artifact_errors.append("identity/stage mismatch")
        if batch_id.startswith("M2-N0-"):
            batch = n0_by_id[batch_id]
            expected_input = np.m2_n0_batch_input_manifest_sha256(corpus, batch)
            expected_subject = np.m2_n0_batch_subject_sha256(
                batch["scope_ids"],
                {scope_id: coverage_by_scope[scope_id] for scope_id in batch["scope_ids"]},
            )
            records = document.get("scope_records", [])
            if [record.get("scope_id") for record in records] != batch["scope_ids"]:
                artifact_errors.append("scope record exact set/order mismatch")
            for record in records:
                scope_id = record.get("scope_id", "")
                if scope_id in coverage_by_scope and record.get("scope_subject_sha256") != np.governed_subject_sha256(
                    coverage_by_scope[scope_id], exclude_status=False
                ):
                    artifact_errors.append(f"{scope_id} subject mismatch")
        else:
            batch = n1_by_id[batch_id]
            expected_input = np.m2_n1_batch_input_manifest_sha256(
                batch_id,
                batch["item_ids"],
                item_owners=item_owners,
                tables=table_rows_for_hash,
            )
            expected_subject = np.m2_n1_batch_subject_sha256(
                batch["item_ids"],
                item_owners=item_owners,
                tables=table_rows_for_hash,
            )
            records = document.get("item_records", [])
            if [record.get("item_id") for record in records] != batch["item_ids"]:
                artifact_errors.append("item record exact set/order mismatch")
            for record in records:
                item_id = record.get("item_id", "")
                expected_item = np.nomenclature_item_subject_sha256(
                    item_id,
                    "M2",
                    item_owners=item_owners,
                    tables=table_rows_for_hash,
                )
                if record.get("item_subject_sha256") != expected_item:
                    artifact_errors.append(f"{item_id} subject mismatch")
        if document.get("input_manifest_sha256") != expected_input:
            artifact_errors.append("input manifest mismatch")
        if document.get("subject_sha256") != expected_subject:
            artifact_errors.append("batch subject mismatch")
        if artifact_errors:
            errors.append(f"{batch_id}: " + "; ".join(artifact_errors[:8]))
        artifact_reports.append(
            {
                "batch_id": batch_id,
                "path": path.relative_to(ROOT).as_posix(),
                "sha256": sha256(path),
                "input_manifest_sha256": document.get("input_manifest_sha256"),
                "subject_sha256": document.get("subject_sha256"),
                "errors": artifact_errors,
            }
        )

    # Candidate pointers must be prewired from the locked receipt map but no
    # receipt rows or counter/adjudication artifacts may exist yet.
    pointer_errors: list[str] = []
    for coverage_row in coverage:
        batch_id = coverage_row["review_batch_id"]
        if batch_id not in receipt_map:
            continue
        mapped = receipt_map[batch_id]
        expected_path = producer_path(batch_id).relative_to(ROOT).as_posix()
        expected = (
            mapped["producer_receipt_id"],
            mapped["counter_receipt_id"],
            mapped["adjudication_receipt_id"],
            expected_path,
        )
        actual = (
            coverage_row["producer_receipt_id"],
            coverage_row["review_receipt_id"],
            coverage_row["adjudication_receipt_id"],
            coverage_row["dossier_path"],
        )
        if actual != expected:
            pointer_errors.append(coverage_row["scope_id"])
    active_dossiers = [
        row
        for row in candidate["dossiers"]
        if row["stage"] == "M2" and row["status"] != "superseded"
    ]
    dossier_counts = Counter(row["item_id"] for row in active_dossiers)
    if set(dossier_counts.values()) != {1} or set(dossier_counts) != {
        item_id for item_id, row in item_owners.items() if row["research_status"] != "deprecated"
    }:
        errors.append("candidate does not have exactly one active M2 dossier per active item")
    for dossier in active_dossiers:
        batch_id = dossier["research_batch_id"]
        if batch_id not in receipt_map:
            continue
        mapped = receipt_map[batch_id]
        expected = (
            mapped["producer_receipt_id"],
            mapped["counter_receipt_id"],
            mapped["adjudication_receipt_id"],
            producer_path(batch_id).relative_to(ROOT).as_posix(),
        )
        actual = (
            dossier["producer_receipt_id"],
            dossier["review_receipt_id"],
            dossier["adjudication_receipt_id"],
            dossier["dossier_path"],
        )
        if actual != expected:
            pointer_errors.append(dossier["dossier_id"])
    if pointer_errors:
        errors.append("governance pointer mismatches: " + ", ".join(pointer_errors[:8]))

    active_origins = [row for row in candidate["chinese-origins"] if row["status"] == "supported"]
    origin_items = Counter(row["item_id"] for row in active_origins)
    missing_origins = [
        item_id
        for item_id, item in item_owners.items()
        if item["research_status"] != "deprecated" and origin_items[item_id] == 0
    ]
    if missing_origins:
        errors.append("active items without supported origin: " + ", ".join(missing_origins[:8]))

    active_names = [row for row in candidate["name-analysis"] if row["status"] != "superseded"]
    name_counts = Counter(row["item_id"] for row in active_names)
    name_kind_errors = [
        item_id
        for item_id, item in item_owners.items()
        if item["research_status"] != "deprecated"
        and (
            (item["kind"] in np.NOMENCLATURE_NAME_KINDS and name_counts[item_id] != 1)
            or (item["kind"] not in np.NOMENCLATURE_NAME_KINDS and name_counts[item_id] != 0)
        )
    ]
    if name_kind_errors:
        errors.append("active name-analysis cardinality mismatch: " + ", ".join(name_kind_errors[:8]))

    checks.update(
        {
            "candidate_active_item_count": sum(
                row["research_status"] != "deprecated" for row in candidate["items"]
            ),
            "candidate_is_chinese_only": not candidate["english-precedents"]
            and not candidate["rendering-candidates"]
            and all(
                not row["pinyin_form"] and not row["recommended_strategy"]
                for row in candidate["name-analysis"]
            ),
            "receipt_candidate_absent": not (CANDIDATE_ROOT / "task-receipts.tsv").exists(),
            # Counter/adjudication artifacts may already exist from a prior
            # producer lock.  This rework producer must neither create nor
            # lock them; candidate-local absence is the producer boundary.
            "candidate_counter_artifacts_absent": not any(
                CANDIDATE_ROOT.rglob("*.counter-review.*")
            ),
            "candidate_adjudication_artifacts_absent": not any(
                CANDIDATE_ROOT.rglob("*.adjudication.*")
            ),
            "external_counter_artifact_count": len(
                list(FORMAL_BATCH_ROOT.glob("*.m2-repair-20260826.counter-review.*"))
            ),
            "external_adjudication_artifact_count": len(
                list(FORMAL_BATCH_ROOT.glob("*.m2-repair-20260826.adjudication.*"))
            ),
            "artifact_count": len(artifact_reports),
            "governance_pointer_errors": pointer_errors,
            "supported_origin_missing_items": missing_origins,
            "active_name_cardinality_errors": name_kind_errors,
        }
    )
    if checks["candidate_active_item_count"] != 1526:
        errors.append("candidate active item count is not 1526")
    for flag in (
        "candidate_is_chinese_only",
        "receipt_candidate_absent",
        "candidate_counter_artifacts_absent",
        "candidate_adjudication_artifacts_absent",
    ):
        if not checks[flag]:
            errors.append(f"self-check failed: {flag}")
    if checks["artifact_count"] != 31:
        errors.append("producer artifact count is not 31")

    report = {
        "schema_version": 1,
        "status": "passed" if not errors else "failed",
        "producer_task_id": spec["producer_task_id"],
        "source_critical_sha256": critical_sha256,
        "errors": errors,
        "checks": checks,
        "stable_history": stable_reports,
        "table_counts": {
            table_name: len(rows) for table_name, rows in candidate.items()
        },
        "coverage_scope_count": len(coverage),
        "producer_artifacts": artifact_reports,
        "official_registry_sha256": sha256(ROOT / "data" / "governance" / "task-receipts.tsv"),
        "formal_sources_sha256": sha256(official_sources),
        "candidate_sources_sha256": sha256(candidate_sources),
    }
    report_path = CANDIDATE_ROOT / "self-audit.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="",
    )

    lock_paths = sorted(
        {
            *(path for path in CANDIDATE_ROOT.rglob("*") if path.is_file() and path.name != "hashes.sha256"),
            *(producer_path(row["scope_id"]) for row in receipt_rows if row["scope_id"] != "PROJECT"),
            SPEC_PATH,
            RECEIPT_MAP_PATH,
            STAGING_ROOT / "build_candidate.py",
            Path(__file__).resolve(),
            *(
                path
                for path in REWORK_HISTORY_ROOT.rglob("*")
                if path.is_file()
            ),
        }
    )
    (CANDIDATE_ROOT / "hashes.sha256").write_text(
        "".join(
            f"{sha256(path)}  {path.relative_to(ROOT).as_posix()}\n"
            for path in lock_paths
        ),
        encoding="ascii",
        newline="",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
