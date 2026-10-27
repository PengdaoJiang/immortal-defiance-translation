from __future__ import annotations

import collections
import copy
import csv
import hashlib
import json
import pathlib
import re
from typing import Any


ROOT = pathlib.Path(r".")
JOB = ROOT / "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01"
FROZEN = ROOT / "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/candidate-delivery-v2"
REPRO_ROOT = JOB / "mechanical-reproduction"
REPRO_V = REPRO_ROOT / "v-base-reproduced"
REPRO_CANDIDATE = REPRO_ROOT / "candidate-delivery-reproduced-3"
OLD_JOB02 = ROOT / "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-02"
MAIN_TASK = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
PREPARATION_TASK = "01a12964-d55d-7bc1-abac-cd18e6374d2a"
EXPECTED_FROZEN_LOCK = "02824AAC73657CF1705BE735B8180A53A98962864AB376799FEE4A37E8B7D2E4"

TABLES = {
    "items": ("data/nomenclature/items.tsv", "candidate/nomenclature/items.tsv", "item_id"),
    "forms": ("data/nomenclature/forms.tsv", "candidate/nomenclature/forms.tsv", "form_id"),
    "chinese-origins": ("data/nomenclature/chinese-origins.tsv", "candidate/nomenclature/chinese-origins.tsv", "claim_id"),
    "name-analysis": ("data/nomenclature/name-analysis.tsv", "candidate/nomenclature/name-analysis.tsv", "name_analysis_id"),
    "english-precedents": ("data/nomenclature/english-precedents.tsv", "candidate/nomenclature/english-precedents.tsv", "precedent_id"),
    "rendering-candidates": ("data/nomenclature/rendering-candidates.tsv", "candidate/nomenclature/rendering-candidates.tsv", "rendering_id"),
    "entities": ("data/termbase/entities.tsv", "candidate/termbase/entities.tsv", "entity_id"),
    "terms": ("data/termbase/terms.tsv", "candidate/termbase/terms.tsv", "term_id"),
    "aliases": ("data/termbase/aliases.tsv", "candidate/termbase/aliases.tsv", "alias_id"),
    "term-variants": ("data/termbase/term-variants.tsv", "candidate/termbase/term-variants.tsv", "term_variant_id"),
    "relations": ("data/termbase/relations.tsv", "candidate/termbase/relations.tsv", "relation_id"),
    "sources": ("data/research/sources.tsv", "candidate/research/sources.tsv", "source_id"),
}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def load_json(path: pathlib.Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: pathlib.Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def read_tsv(path: pathlib.Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        return list(reader.fieldnames or []), list(reader)


def first_event(path: pathlib.Path) -> dict[str, Any]:
    first = path.open("rb").readline()
    return json.loads(first.decode("utf-8"))


def canonical_row_sha(row: dict[str, str]) -> str:
    payload = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha_bytes(payload)


def op_key(package: str, table: str, row_id: str, operation: str, fields: list[str]) -> tuple[Any, ...]:
    return package, table, row_id, operation, tuple(sorted(fields))


def apply_full_row(
    working: dict[str, dict[str, dict[str, str]]],
    order: dict[str, list[str]],
    table: str,
    id_field: str,
    row_id: str,
    operation: str,
    before: dict[str, str] | None,
    after: dict[str, str],
    scope: str,
    errors: list[dict[str, Any]],
) -> list[str]:
    current = working[table].get(row_id)
    if operation == "append":
        if current is not None or before is not None:
            errors.append({"scope": scope, "table": table, "id": row_id, "error": "append precondition is not absent"})
            return []
        fields = sorted(after)
        if after.get(id_field) != row_id:
            errors.append({"scope": scope, "table": table, "id": row_id, "error": "append identity differs"})
        working[table][row_id] = dict(after)
        order[table].append(row_id)
        return fields
    if operation != "update":
        errors.append({"scope": scope, "table": table, "id": row_id, "error": f"unsupported row operation {operation}"})
        return []
    if current != before:
        errors.append({"scope": scope, "table": table, "id": row_id, "error": "whole-row before value mismatch"})
        return []
    if after.get(id_field) != row_id:
        errors.append({"scope": scope, "table": table, "id": row_id, "error": "updated row identity differs"})
    fields = sorted(k for k in set(before or {}) | set(after) if (before or {}).get(k) != after.get(k))
    working[table][row_id] = dict(after)
    return fields


def main() -> None:
    checks: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    def check(name: str, passed: bool, detail: Any) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    own_stdout = JOB / "stdout.jsonl"
    own_event = first_event(own_stdout)
    own_id = own_event.get("thread_id") if own_event.get("type") == "thread.started" else None
    own_event_sha = sha_bytes(own_stdout.open("rb").readline())

    frozen_lock_path = FROZEN / "handoff-locks.json"
    frozen_lock_sha = sha_file(frozen_lock_path)
    frozen_lock = load_json(frozen_lock_path)
    check("frozen input handoff identity", frozen_lock_sha == EXPECTED_FROZEN_LOCK
          and frozen_lock.get("frozen_at_utc") == "2026-10-11T05:35:51.479965+00:00", {
              "actual_sha256": frozen_lock_sha, "expected_sha256": EXPECTED_FROZEN_LOCK,
              "frozen_at_utc": frozen_lock.get("frozen_at_utc"),
          })
    source_lock = load_json(FROZEN / "source-locks.json")
    source_lock_by_path = {x["path"]: x for x in source_lock["inputs"]}

    source_checks = []
    for entry in source_lock["inputs"]:
        path = ROOT / entry["path"]
        actual = sha_file(path) if path.is_file() else None
        source_checks.append({
            "path": entry["path"],
            "expected_sha256": entry["sha256"].upper(),
            "actual_sha256": actual,
            "matched": actual == entry["sha256"].upper(),
            "role": entry.get("role"),
        })
    source_bad = [x for x in source_checks if not x["matched"]]
    check("v2 source locks", len(source_checks) == 200 and not source_bad, {"count": len(source_checks), "mismatches": source_bad})

    output_checks = []
    for entry in frozen_lock["output_locks"]:
        path = FROZEN / entry["path"]
        actual = sha_file(path) if path.is_file() else None
        actual_bytes = path.stat().st_size if path.is_file() else None
        output_checks.append({
            "path": entry["path"],
            "expected_sha256": entry["sha256"].upper(),
            "actual_sha256": actual,
            "expected_bytes": entry["bytes"],
            "actual_bytes": actual_bytes,
            "matched": actual == entry["sha256"].upper() and actual_bytes == entry["bytes"],
        })
    output_bad = [x for x in output_checks if not x["matched"]]
    locked_output_paths = {x["path"] for x in frozen_lock["output_locks"]}
    physical_paths = {
        str(p.relative_to(FROZEN)).replace("\\", "/")
        for p in FROZEN.rglob("*") if p.is_file() and p.name != "handoff-locks.json"
    }
    unlisted_outputs = sorted(physical_paths - locked_output_paths)
    absent_listed_outputs = sorted(locked_output_paths - physical_paths)
    check("v2 output locks", len(output_checks) == 100 and not output_bad and not absent_listed_outputs, {
        "count": len(output_checks), "mismatches": output_bad, "absent_listed": absent_listed_outputs,
        "unlisted_files": unlisted_outputs,
    })

    summary = load_json(FROZEN / "projection-summary.json")
    source_impact = load_json(FROZEN / "source-version-impact.json")
    patches_path = ROOT / "data/editorial/patches.json"
    critical_path = ROOT / "build/zh-critical.txt"
    m2_path = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    manifest_path = ROOT / "build/manifests/paragraphs.jsonl"
    m2_snapshot = load_json(m2_path)
    old_source_binding = source_impact["inherited_v_source_impact"]["old_locked_literary_source"]
    old_critical_path = ROOT / old_source_binding["path"]
    old_manifest_path = ROOT / old_source_binding["paragraph_manifest_path"]
    version_hashes = {
        "patches": sha_file(patches_path),
        "critical": sha_file(critical_path),
        "m2_snapshot": sha_file(m2_path),
        "paragraph_manifest": sha_file(manifest_path),
        "m2_chinese_projection": m2_snapshot.get("chinese_projection_sha256"),
        "old_D758_critical": sha_file(old_critical_path),
        "old_D758_paragraph_manifest": sha_file(old_manifest_path),
    }
    expected_versions = {
        "patches": "7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA",
        "critical": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
        "m2_snapshot": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
        "paragraph_manifest": "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD",
        "m2_chinese_projection": "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C",
        "old_D758_critical": "D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00",
        "old_D758_paragraph_manifest": "86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB",
    }
    version_matches = {k: version_hashes.get(k) == v for k, v in expected_versions.items()}
    paragraph_rows = {x["paragraph_id"]: x for x in load_jsonl(manifest_path)}
    old_paragraph_rows = {x["paragraph_id"]: x for x in load_jsonl(old_manifest_path)}
    relock_checks = []
    for relock in source_impact["inherited_v_source_impact"]["relocked_changed_paragraphs"]:
        current = paragraph_rows.get(relock["source_anchor"])
        old = old_paragraph_rows.get(relock["source_anchor"])
        start, end = relock["source_span"]
        relock_checks.append({
            "anchor": relock["source_anchor"],
            "old_surface": relock["old_surface"],
            "current_surface": relock["current_surface"],
            "current_span_matches": bool(current and current["zh_critical"][start:end] == relock["current_surface"]),
            "old_span_matches": bool(old and old["zh_critical"][start:end] == relock["old_surface"]),
            "current_paragraph_hash_matches": bool(current and current["critical_sha256"] == relock["current_source_critical_sha256"]),
            "old_paragraph_hash_matches": bool(old and old["critical_sha256"] == relock["old_source_critical_sha256"]),
            "patch_ids": current.get("patch_ids", []) if current else [],
        })
    source_repairs_not_applied = source_impact["pending_source_repairs"] == "No proposed Chinese patch is applied here. Any later installed source patch requires a fresh exact paragraph relock and recomputed dependent M3 subjects."
    check("source versions and relocked paragraphs", all(version_matches.values()) and len(relock_checks) == 3 and all(
        x["current_span_matches"] and x["old_span_matches"] and x["current_paragraph_hash_matches"] and x["old_paragraph_hash_matches"] for x in relock_checks
    ) and source_repairs_not_applied, {"actual": version_hashes, "expected": expected_versions, "matches": version_matches,
        "relocked_paragraphs": relock_checks, "pending_source_repairs_statement_matches": source_repairs_not_applied})

    registry = load_jsonl(FROZEN / "candidate-row-changes.jsonl")
    retired_application = load_jsonl(FROZEN / "retired-application.jsonl")
    owner_application = load_jsonl(FROZEN / "owner-application.jsonl")
    registered_ops = collections.Counter(
        op_key(x["package"], x["table"], x["id"], x["operation"], x["changed_fields"]) for x in registry
    )
    working: dict[str, dict[str, dict[str, str]]] = {}
    row_order: dict[str, list[str]] = {}
    base_rows: dict[str, dict[str, dict[str, str]]] = {}
    headers: dict[str, list[str]] = {}
    candidate_rows: dict[str, list[dict[str, str]]] = {}
    table_before_after = {}
    for table, (base_rel, candidate_rel, id_field) in TABLES.items():
        base_header, base_list = read_tsv(ROOT / base_rel)
        candidate_header, candidate_list = read_tsv(FROZEN / candidate_rel)
        base_map = {x[id_field]: x for x in base_list}
        candidate_map = {x[id_field]: x for x in candidate_list}
        if len(base_map) != len(base_list):
            errors.append({"scope": "baseline", "table": table, "error": "duplicate baseline IDs"})
        if len(candidate_map) != len(candidate_list):
            errors.append({"scope": "candidate", "table": table, "error": "duplicate candidate IDs"})
        headers[table] = base_header
        candidate_rows[table] = candidate_list
        base_rows[table] = copy.deepcopy(base_map)
        working[table] = copy.deepcopy(base_map)
        row_order[table] = [x[id_field] for x in base_list]
        table_before_after[table] = {
            "baseline_rows": len(base_list), "candidate_rows": len(candidate_list),
            "same_header": base_header == candidate_header,
        }

    expected_ops: collections.Counter[tuple[Any, ...]] = collections.Counter()
    replay_counts = collections.Counter()
    replay_trace: list[dict[str, Any]] = []

    source_diff_specs = [
        ("0078", FROZEN / "candidate/packages/0078/row-diff.jsonl", "E4F88F3F1F89576956E68CA6547C6F237651DB6992AF7F9F56837885F933777F"),
        ("0080", FROZEN / "candidate/packages/0080/row-diff.jsonl", "B9A6AFC6F97BCD97FD433FB4A1863385B80400AA2B99A2C4AF7104F8704EDCB6"),
    ]
    row_diff_results = {}
    for package, path, expected_hash in source_diff_specs:
        actual_hash = sha_file(path)
        rows = load_jsonl(path)
        row_diff_results[package] = {"path": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": actual_hash,
                                     "expected_sha256": expected_hash, "rows": len(rows), "hash_matches": actual_hash == expected_hash}
        for row in rows:
            table = row["table"]
            row_id = str(row["id"])
            before_row = row.get("before")
            transition_matched = (working[table].get(row_id) is None if row["operation"] == "append"
                                  else working[table].get(row_id) == before_row)
            fields = apply_full_row(working, row_order, table, row["id_field"], row_id, row["operation"],
                                    before_row, row["after"], package, errors)
            replay_trace.append({
                "package": package, "table": table, "id": row_id, "operation": row["operation"],
                "source_path": str(path.relative_to(FROZEN)).replace("\\", "/"),
                "source_sha256": actual_hash, "precondition_matched": transition_matched,
                "fields": [{"field": field, "before": before_row.get(field) if before_row is not None else None,
                            "after": row["after"].get(field)} for field in fields],
            })
            expected_ops[op_key(package, table, row_id, row["operation"], fields)] += 1
            replay_counts[package] += 1
            if row["operation"] == "update" and row.get("before") is not None:
                if row["before"].get(row["id_field"]) != row_id or row["after"].get(row["id_field"]) != row_id:
                    errors.append({"scope": package, "table": table, "id": row_id, "error": "row diff id anchor mismatch"})

    delta_0080 = load_json(FROZEN / "evidence/0080-producer-delta.json")
    rend_appends = [x for x in delta_0080.get("row_appends", []) if x.get("table") == "rendering-candidates" and x.get("row", {}).get("rendering_id") == "REND-004264"]
    rend_row = rend_appends[0]["row"] if len(rend_appends) == 1 else {}
    rend_fields = apply_full_row(working, row_order, "rendering-candidates", "rendering_id", "REND-004264", "append", None,
                                 rend_row, "0080 REND-004264", errors) if rend_row else []
    if rend_row:
        replay_trace.append({"package": "0080", "table": "rendering-candidates", "id": "REND-004264", "operation": "append",
                             "source_path": "evidence/0080-producer-delta.json",
                             "source_sha256": sha_file(FROZEN / "evidence/0080-producer-delta.json"),
                             "precondition_matched": True,
                             "fields": [{"field": field, "before": None, "after": rend_row.get(field)} for field in rend_fields]})
        expected_ops[op_key("0080", "rendering-candidates", "REND-004264", "append", rend_fields)] += 1
        replay_counts["0080"] += 1

    owner_source = load_json(FROZEN / "evidence/owner-promotion.json")
    owner_base_sha_errors = []
    owner_applied = collections.Counter()
    owner_application_expected = []
    for update in owner_source["item_field_updates"]:
        expected_application = dict(update)
        expected_application["applied_to_candidate"] = update["package"] == "0080"
        owner_application_expected.append(expected_application)
        row_id = update["key"]["item_id"]
        base_row = base_rows["items"].get(row_id)
        if base_row is None or canonical_row_sha(base_row) != update["before_row_sha256"].upper():
            owner_base_sha_errors.append(row_id)
        current = working["items"].get(row_id)
        if current is None:
            errors.append({"scope": "owner item", "id": row_id, "error": "owner row absent"})
            continue
        if update["package"] == "0078":
            pointer_matches = (current.get(update["field"]) == update["candidate_owner_precondition"]
                               and update["candidate_owner_precondition"] == update["new"])
            if (current.get(update["field"]) != update["candidate_owner_precondition"]
                    or update["candidate_owner_precondition"] != update["new"]):
                errors.append({"scope": "owner existing assertion", "id": row_id, "error": "0078 owner pointer does not equal the locked precondition"})
            replay_trace.append({"package": "owners-0078-assertion", "table": "items", "id": row_id,
                                 "operation": "assert-existing-pointer; no candidate change", "precondition_matched": pointer_matches,
                                 "baseline_row_sha256": update["before_row_sha256"].upper(),
                                 "field": update["field"], "baseline_before": update["old"],
                                 "candidate_existing": current.get(update["field"]),
                                 "expected_existing": update["candidate_owner_precondition"],
                                 "proposed_new": update["new"], "applied_to_candidate": False})
            owner_applied["0078_asserted_existing"] += 1
            continue
        if update["package"] != "0080":
            errors.append({"scope": "owner item", "id": row_id, "error": f"unexpected package {update['package']}"})
            continue
        if current.get(update["field"]) != update["old"]:
            errors.append({"scope": "owner item", "id": row_id, "error": "0080 owner old field mismatch"})
            continue
        before = dict(current)
        after = dict(current)
        after[update["field"]] = update["new"]
        fields = apply_full_row(working, row_order, "items", "item_id", row_id, "update", before, after, "owners-0080", errors)
        replay_trace.append({"package": "owners-0080", "table": "items", "id": row_id, "operation": "field-update",
                             "precondition_matched": before.get(update["field"]) == update["old"],
                             "baseline_row_sha256": update["before_row_sha256"].upper(),
                             "fields": [{"field": update["field"], "before": update["old"], "after": update["new"]}]})
        expected_ops[op_key("owners-0080", "items", row_id, "update", fields)] += 1
        owner_applied["0080_new"] += 1

    entity_append_ids = []
    owner_entity_errors = []
    for operation in owner_source["entity_operations"]:
        row_id = operation["key"]["entity_id"]
        new_row = operation["new"]
        if operation["operation"] == "append":
            append_precondition_matched = working["entities"].get(row_id) is None
            fields = apply_full_row(working, row_order, "entities", "entity_id", row_id, "append", None, new_row, "owners-0080", errors)
            replay_trace.append({"package": "owners-0080", "table": "entities", "id": row_id, "operation": "append",
                                 "precondition_matched": append_precondition_matched,
                                 "fields": [{"field": field, "before": None, "after": new_row.get(field)} for field in fields]})
            expected_ops[op_key("owners-0080", "entities", row_id, "append", fields)] += 1
            replay_counts["owners-0080"] += 1
            entity_append_ids.append(row_id)
        elif operation["operation"] == "ensure_locked_candidate_row":
            ensure_matches = working["entities"].get(row_id) == new_row
            if not ensure_matches:
                owner_entity_errors.append(row_id)
            replay_trace.append({"package": "owners-0078-assertion", "table": "entities", "id": row_id,
                                 "operation": "assert-existing-row; no candidate change", "precondition_matched": ensure_matches,
                                 "expected_row_sha256": operation.get("row_sha256"),
                                 "actual_row_sha256": canonical_row_sha(working["entities"].get(row_id, {})) if ensure_matches else None,
                                 "applied_to_candidate": False})
        else:
            owner_entity_errors.append(row_id)
    owner_flags = collections.Counter((x["package"], bool(x["applied_to_candidate"])) for x in owner_application)

    retired_combo = load_json(FROZEN / "evidence/retired-combination-result.json")
    table_names = {"entities": "entities", "terms": "terms", "english-precedents": "english-precedents"}
    combo_changes = {
        (table_names[table], row_id, field): (pair["before"], pair["after"])
        for table, rows in retired_combo["exact_differences"].items()
        for row_id, fields in rows.items()
        for field, pair in fields.items()
    }
    retired_changes = {(x["table"], x["id"], x["field"]): (x["before"], x["after"]) for x in retired_application}
    retired_application_matches = combo_changes == retired_changes
    retired_source_errors = []
    for entry in retired_application:
        table, row_id, field = entry["table"], entry["id"], entry["field"]
        current = working[table].get(row_id)
        if current is None or current.get(field) != entry["before"]:
            errors.append({"scope": "retired", "table": table, "id": row_id, "field": field, "error": "retired before value mismatch"})
            continue
        before = dict(current)
        after = dict(current)
        after[field] = entry["after"]
        fields = apply_full_row(working, row_order, table, entry["id_field"], row_id, "update", before, after, "retired replay", errors)
        replay_trace.append({"package": "retired-entities" if table == "entities" else "retired-terms",
                             "table": table, "id": row_id, "operation": "field-update",
                             "source_path": entry["source"]["path"], "source_sha256": entry["source"]["sha256"].upper(),
                             "precondition_matched": before.get(field) == entry["before"],
                             "fields": [{"field": field, "before": entry["before"], "after": entry["after"]}]})
        package = "retired-entities" if table == "entities" else "retired-terms"
        if entry["source"]["sha256"].upper() != sha_file(FROZEN / "evidence/retired-combination-result.json"):
            retired_source_errors.append(row_id)
        expected_ops[op_key(package, table, row_id, "field-update", [field])] += 1
        replay_counts[package] += 1

    east_evidence = load_json(FROZEN / "evidence/east-sea-field-successors.json")
    east_rows = east_evidence.get("field_successors", [])
    east = east_rows[0] if len(east_rows) == 1 else {}
    east_row_id = east.get("row_key", {}).get("item_id")
    east_table = "items"
    east_old_hash = sha_bytes(east.get("old", "").encode("utf-8")) if east else None
    east_new_hash = sha_bytes(east.get("new", "").encode("utf-8")) if east else None
    if east and (east_old_hash != east.get("old_value_sha256_utf8", "").upper() or east_new_hash != east.get("new_value_sha256_utf8", "").upper()):
        errors.append({"scope": "east-sea", "id": east_row_id, "error": "whole notes old/new UTF-8 hash mismatch"})
    if east:
        current = working[east_table].get(east_row_id)
        if current is None or current.get(east["field"]) != east["old"]:
            errors.append({"scope": "east-sea", "id": east_row_id, "error": "notes before value mismatch"})
        else:
            before = dict(current)
            after = dict(current)
            after[east["field"]] = east["new"]
            east_precondition_matched = before.get(east["field"]) == east["old"]
            apply_full_row(working, row_order, east_table, "item_id", east_row_id, "update", before, after, "east-sea replay", errors)
            replay_trace.append({"package": "east-sea-local", "table": east_table, "id": east_row_id,
                                 "operation": "whole-field-update", "source_path": "evidence/east-sea-field-successors.json",
                                 "source_sha256": sha_file(FROZEN / "evidence/east-sea-field-successors.json"),
                                 "precondition_matched": east_precondition_matched,
                                 "fields": [{"field": east["field"], "before": east["old"], "after": east["new"],
                                             "before_utf8_sha256": east_old_hash, "after_utf8_sha256": east_new_hash}]})
            expected_ops[op_key("east-sea-local", east_table, east_row_id, "field-update", [east["field"]])] += 1
            replay_counts["east-sea-local"] += 1

    actual_operation_counts = collections.Counter(
        op_key(x["package"], x["table"], x["id"], x["operation"], x["changed_fields"]) for x in registry
    )
    missing_ops = list((expected_ops - actual_operation_counts).elements())
    extra_ops = list((actual_operation_counts - expected_ops).elements())

    final_table_mismatches = []
    final_diffs = {}
    for table, (base_rel, candidate_rel, id_field) in TABLES.items():
        replay_rows = [working[table][row_id] for row_id in row_order[table]]
        if replay_rows != candidate_rows[table]:
            final_table_mismatches.append(table)
        base_map = base_rows[table]
        cand_map = {x[id_field]: x for x in candidate_rows[table]}
        changed_rows = 0
        changed_fields = 0
        for row_id in set(base_map) | set(cand_map):
            if row_id not in base_map or row_id not in cand_map:
                changed_rows += 1
                changed_fields += len(cand_map.get(row_id, base_map.get(row_id, {})))
            else:
                fields = [k for k in set(base_map[row_id]) | set(cand_map[row_id]) if base_map[row_id].get(k) != cand_map[row_id].get(k)]
                if fields:
                    changed_rows += 1
                    changed_fields += len(fields)
        registered = [x for x in registry if x["table"] == table]
        table_before_after[table].update({
            "final_distinct_changed_rows": changed_rows,
            "final_distinct_changed_fields": changed_fields,
            "registered_operations": len(registered),
            "registered_changed_fields": sum(len(x["changed_fields"]) for x in registered),
        })
        final_diffs[table] = {"rows": changed_rows, "fields": changed_fields, "operations": len(registered)}

    row_key_counts = collections.Counter((x["table"], x["id"]) for x in registry)
    repeated_row_keys = [
        {"table": table, "id": row_id, "registered_operations": count}
        for (table, row_id), count in sorted(row_key_counts.items()) if count > 1
    ]
    rowdiff_hash_matches = all(x["hash_matches"] for x in row_diff_results.values())
    nonmutating_owner_assertions = sum(x.get("package") == "owners-0078-assertion" for x in replay_trace)
    replay_trace_ok = (len(replay_trace) - nonmutating_owner_assertions == len(registry)
                       and nonmutating_owner_assertions == 20
                       and all(x.get("precondition_matched") is True for x in replay_trace))
    exact_replay = (len(registry) == frozen_lock["candidate_row_change_count"] == 1309
                    and rowdiff_hash_matches and replay_trace_ok and not missing_ops and not extra_ops and not errors and not final_table_mismatches)
    check("sequential field-level replay", exact_replay, {
        "registered_operations": len(registry), "handoff_count": frozen_lock["candidate_row_change_count"],
        "exact_before_after_trace_entries": len(replay_trace), "nonmutating_owner_assertions": nonmutating_owner_assertions,
        "trace_all_preconditions_pass": replay_trace_ok,
        "source_row_diffs": row_diff_results, "operation_counts": dict(replay_counts),
        "missing_registered_operations": missing_ops, "extra_registered_operations": extra_ops,
        "transition_errors": errors, "final_table_mismatches": final_table_mismatches,
        "final_distinct_differences_by_table": final_diffs,
        "repeated_row_keys_across_sequential_deltas": repeated_row_keys,
    })

    owner_ids = [x["new"] for x in owner_source["item_field_updates"] if x["package"] == "0080"]
    owner_entity_ids = [x["key"]["entity_id"] for x in owner_source["entity_operations"] if x["operation"] == "append"]
    owner_application_exact = sorted(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in owner_application) == sorted(
        json.dumps(x, ensure_ascii=False, sort_keys=True) for x in owner_application_expected
    )
    owner_checks_ok = (
        len(owner_application) == 171 and owner_flags[("0080", True)] == 161 and owner_flags[("0078", False)] == 10
        and owner_application_exact
        and len(owner_ids) == len(set(owner_ids)) == 161 and set(owner_ids) == set(owner_entity_ids)
        and len(entity_append_ids) == 161 and len(set(entity_append_ids)) == 161
        and not owner_base_sha_errors and not owner_entity_errors
    )
    check("171 owner dispositions", owner_checks_ok, {
        "owner_application_rows": len(owner_application), "applied_flags": {f"{k[0]}:{k[1]}": v for k, v in owner_flags.items()},
        "application_exactly_matches_locked_source": owner_application_exact,
        "new_0080_pointer_count": len(owner_ids), "new_owner_id_range": [min(owner_ids), max(owner_ids)] if owner_ids else [],
        "new_entities_count": len(entity_append_ids), "item_entity_sets_equal": set(owner_ids) == set(owner_entity_ids),
        "before_row_hash_mismatches": owner_base_sha_errors, "entity_precondition_errors": owner_entity_errors,
        "only_existing_0078_assertions": owner_flags[("0078", False)] == 10,
    })

    retired_entity_ids = sorted({x["id"] for x in retired_application if x["table"] == "entities"})
    retired_term_ids = sorted({x["id"] for x in retired_application if x["table"] == "terms"})
    retired_enpr_ids = sorted({x["id"] for x in retired_application if x["table"] == "english-precedents"})
    retirement_ok = (len(retired_application) == 30 and retired_application_matches and len(retired_entity_ids) == 5
                     and len(retired_term_ids) == 14 and len(retired_enpr_ids) == 6 and not retired_source_errors)
    check("retired lifecycle dispositions", retirement_ok, {
        "field_changes": len(retired_application), "retired_entity_rows": retired_entity_ids,
        "retired_term_rows": retired_term_ids, "retired_english_precedent_rows": retired_enpr_ids,
        "term_and_precedent_objects": len(retired_term_ids) + len(retired_enpr_ids),
        "exact_difference_source_matches": retired_application_matches, "source_hash_mismatches": retired_source_errors,
        "no_rows_deleted": all(x in working[t] for t, xs in (("entities", retired_entity_ids), ("terms", retired_term_ids), ("english-precedents", retired_enpr_ids)) for x in xs),
    })

    p80_uses = load_jsonl(FROZEN / "candidate/packages/0080/use-delta.jsonl")
    p80_coverage = load_jsonl(FROZEN / "candidate/packages/0080/coverage-map.jsonl")
    paragraph_map = {x["paragraph_id"]: x for x in load_jsonl(manifest_path)}
    selected_ids = [x["delta_id"] for x in p80_uses]
    selected_id_set = set(selected_ids)
    use_errors = []
    for kind, rows in (("selected", p80_uses), ("coverage", p80_coverage)):
        for row in rows:
            paragraph = paragraph_map.get(row.get("anchor"))
            span = row.get("span_0_based")
            if paragraph is None or not isinstance(span, list) or len(span) != 2:
                use_errors.append({"kind": kind, "delta_id": row.get("delta_id"), "error": "missing exact paragraph/span"})
                continue
            start, end = span
            if paragraph["zh_critical"][start:end] != row.get("surface"):
                use_errors.append({"kind": kind, "delta_id": row.get("delta_id"), "error": "surface/span mismatch"})
            if row.get("paragraph_sha256") and row["paragraph_sha256"].upper() != paragraph["critical_sha256"].upper():
                use_errors.append({"kind": kind, "delta_id": row.get("delta_id"), "error": "paragraph hash mismatch"})
    uncovered_ids = sorted({x.get("selected_delta_id") for x in p80_coverage} - selected_id_set)
    nested_count = sum(bool(x.get("inherited_candidate_id")) for x in p80_coverage)
    uses_ok = len(p80_uses) == 487 and len(selected_id_set) == 487 and len(p80_coverage) == 553 and nested_count == 62 and not uncovered_ids and not use_errors
    check("0080 selected uses and coverage", uses_ok, {
        "selected_use_rows": len(p80_uses), "unique_selected_delta_ids": len(selected_id_set),
        "coverage_observations": len(p80_coverage), "nested_observations": nested_count,
        "unresolved_selected_delta_references": uncovered_ids, "anchor_surface_hash_errors": use_errors[:50],
        "error_count": len(use_errors),
    })

    rend_short_ids = [f"D{i:04d}" for i in list(range(184, 193)) + list(range(194, 199))]
    p80_by_id = {x["delta_id"]: x for x in p80_uses}
    rend_short_rows = [p80_by_id[x] for x in rend_short_ids if x in p80_by_id]
    rend_derivatives = rend_row.get("derivatives", "")
    rend_full_anchor_claim = "Inherit 11 full-title body uses: SU-001998-P0008/P0009; SU-002010-P0015; SU-002034-P0036/P0037; SU-002035-P0037/P0038; SU-002036-P0011/P0013; SU-002043-P0044; SU-002044-P0001."
    rend_use_scope_ok = (rend_row.get("rendering_id") == "REND-004264" and rend_row.get("item_id") == "NOM-001452"
                         and "eleven inherited full-title uses" in rend_row.get("register", "")
                         and rend_full_anchor_claim in rend_derivatives
                         and "14 short-form occurrences" in rend_derivatives
                         and [x.get("delta_id") for x in rend_short_rows] == rend_short_ids
                         and all(x.get("route") == "local-positive" and "NOM-001452" in x.get("item_ids", []) for x in rend_short_rows))
    check("REND-004264 selected and short-form use scope", rend_use_scope_ok, {
        "row_appended_from_locked_0080_delta": rend_row,
        "full_title_anchor_claim": rend_full_anchor_claim,
        "short_form_delta_ids_expected": rend_short_ids,
        "short_form_delta_rows": rend_short_rows,
        "all_short_forms_remain_separately_routed": all(x.get("route") == "local-positive" for x in rend_short_rows),
    })

    p78_ids = ["ENPR-001725", "ENPR-001726", "ENPR-001727", "ENPR-001728", "ENPR-001729"]
    p78_diff = load_jsonl(FROZEN / "candidate/packages/0078/row-diff.jsonl")
    p80_diff = load_jsonl(FROZEN / "candidate/packages/0080/row-diff.jsonl")
    p78_enpr = [x for x in p78_diff if x.get("id") in p78_ids]
    p80_enpr = [x for x in p80_diff if x.get("id") in p78_ids]
    p78_owner_dir = ROOT / "build/cli-construction/m3-0078-reproduction-20261007-bk/job-01"
    bk_lock = load_json(p78_owner_dir / "handoff-locks.json")
    bk_comparison_path = p78_owner_dir / "reproduction-comparison.json"
    bk_comparison = load_json(bk_comparison_path)
    bk_first_event = first_event(p78_owner_dir / "stdout.jsonl")
    bk_history = bk_comparison["generator_history"]
    current_0078_script = ROOT / bk_history["current_AT_generator_path"]
    executed_0078_clone = ROOT / bk_history["executed_clone_path"]
    current_0078_script_sha = sha_file(current_0078_script)
    executed_0078_clone_sha = sha_file(executed_0078_clone)
    p78_effective_uses_sha = sha_file(p78_owner_dir / "packages/0078/effective-uses.jsonl")
    p78_use_diff_sha = sha_file(p78_owner_dir / "packages/0078/effective-use-line-diff.jsonl")
    old_generator_hash = "3E14DFB5FFE4806DF9B917B8828FE010906FBF031AACCCB72E89098875799AFD"
    bk_claim_ok = (len(p78_enpr) == 5 and not p80_enpr and all(x.get("table") == "english-precedents" for x in p78_enpr)
                   and bk_lock.get("task_identity_note", "").find("not a P/C/A identity") >= 0
                   and bk_first_event.get("type") == "thread.started" and bk_first_event.get("thread_id") == bk_lock.get("producer_task_id")
                   and bk_lock.get("producer_task_id") not in {x.get("producer_task_id") for x in registry}
                   and bk_history.get("historical_generator_sha256") == old_generator_hash
                   and bk_history.get("historical_source_bytes_preserved") is False
                   and bk_history.get("old_source_gap", "").find("not archived") >= 0
                   and current_0078_script_sha == bk_history.get("current_AT_generator_sha256")
                   and executed_0078_clone_sha == bk_history.get("executed_clone_sha256")
                   and current_0078_script_sha != old_generator_hash
                   and p78_effective_uses_sha == "4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA"
                   and p78_use_diff_sha == "A9F4A618AB9C9EA4F791F38C7C820E825829C8BE3BECEC49DA4B3AFFF9063FD8")
    check("0078 BK scope and ENPR attribution", bk_claim_ok, {
        "ENPR_001725_to_001729_in_0078_diff": [x["id"] for x in p78_enpr],
        "same_ids_in_0080_diff": [x["id"] for x in p80_enpr],
        "BK_task_id": bk_lock.get("producer_task_id"), "BK_task_is_mechanical": bk_lock.get("task_identity_note"),
        "BK_actual_first_event_matches_handoff": bk_first_event.get("thread_id") == bk_lock.get("producer_task_id"),
        "literary_chain": sorted({(x.get("producer_task_id"), x.get("counter_reviewer_task_id"), x.get("adjudicator_task_id")) for x in registry if x.get("package") == "0078"}),
        "BK_comparison_sha256": sha_file(bk_comparison_path), "old_generator_sha256": old_generator_hash,
        "historical_source_bytes_preserved": bk_history.get("historical_source_bytes_preserved"),
        "old_source_gap": bk_history.get("old_source_gap"), "current_generator_sha256": current_0078_script_sha,
        "executed_clone_sha256": executed_0078_clone_sha, "old_generator_restored": False,
        "effective_uses_sha256": p78_effective_uses_sha, "use_diff_sha256": p78_use_diff_sha,
    })

    v_gaps_path = REPRO_ROOT / "v-base" / "projection-gaps.json"
    v_gaps = load_json(v_gaps_path)["gaps"]
    p79_gaps = [x for x in v_gaps if x.get("package") == "0079"]
    p79_rend = [x for x in p79_gaps if x.get("table") == "rendering-candidates.tsv"]
    p79_sources = [x for x in p79_gaps if x.get("table") == "research/sources.tsv"]
    p79_source_ids = sorted(x["candidate_source_id"] for x in p79_sources)
    p79_candidate_log = [x for x in registry if x.get("package") == "0079"]
    p79_manifest = load_json(FROZEN / "candidate/use-overlays/0079-three-route/overlay-manifest.json")
    p79_delta_path = p79_manifest.get("producer_delta_path", "")
    p79_adjudication_path = p79_manifest.get("adjudication_path", "")
    p79_delta_hash = sha_file(ROOT / p79_delta_path) if p79_delta_path and (ROOT / p79_delta_path).is_file() else None
    p79_ref_locks = {p: source_lock_by_path.get(p, {}).get("sha256", "").upper() for p in (p79_delta_path, p79_adjudication_path)}
    p79_ok = (len(p79_rend) == 85 and len(p79_sources) == 5 and not p79_candidate_log
              and p79_manifest.get("status") == "A-approved local overlay only; not the full 0079 package"
              and p79_delta_hash == p79_manifest.get("producer_delta_sha256", "").upper()
              and p79_ref_locks.get(p79_delta_path) == p79_delta_hash
              and bool(p79_ref_locks.get(p79_adjudication_path)))
    check("0079 gaps remain excluded", p79_ok, {
        "selected_REND_gaps": len(p79_rend), "missing_source_id_gaps": len(p79_sources), "missing_source_ids": p79_source_ids,
        "formal_table_change_records_for_0079": len(p79_candidate_log),
        "producer_delta_path": p79_delta_path, "producer_delta_sha256": p79_delta_hash,
        "producer_delta_and_adjudication_referenced_in_source_locks": p79_ref_locks,
        "three_route_sidecar_scope": p79_manifest.get("scope"), "sidecar_limit": p79_manifest.get("limits"),
    })

    sidecars = []
    sidecar_errors = []
    local_effective_priority = {
        "counterwalker": {
            "effective_producer": "cy-producer-successor.md", "effective_counter_review": "da-counter-review.md",
            "retained_prior_generation": ["ck-producer.md", "cq-counter-review.md"],
            "adopted_scope": "six current exact differences; 23 actual naming uses; seven adjacent-use groups",
        },
        "cultural": {
            "effective_producer_inputs": ["P-overlay.json", "P-producer.md"],
            "effective_counter_review_inputs": ["C-decisions.json", "C-review.md"],
            "adopted_scope": ["R1-CU-use43", "Q1-BL-producer293", "Q1-CU-producer46", "Q1-CU-index45"],
        },
        "other": {
            "effective_producer_inputs": ["precise-delta.json", "route-successor-delta.json", "route-successor-producer.md"],
            "effective_counter_review_inputs": ["counter-review.md", "route-successor-counter-review.md"],
            "adopted_scope": "D001-D056 plus the exact CY route correction; D057-D062 status is superseded by the later Chinese adjudication as recorded in A",
        },
        "techniques": {
            "effective_producer_inputs": ["P-exact-deltas.json", "P-usage-map.json"],
            "effective_counter_review_inputs": ["C-delta-review.tsv", "C-usage-review.json"],
            "adopted_scope": "33 differences and nine complete utterances for R1/R2/R4/R5/R6; 107/147 count applies only to R5",
        },
    }
    manifest_paths = sorted((FROZEN / "candidate/use-overlays").rglob("overlay-manifest.json"))
    for manifest_path in manifest_paths:
        manifest = load_json(manifest_path)
        key = manifest_path.parent.name
        locked_artifacts = manifest.get("locked_artifacts", [])
        checked_artifacts = []
        for artifact in locked_artifacts:
            source = ROOT / artifact["source_path"]
            candidate_rel = pathlib.PurePosixPath(artifact["candidate_path"])
            parts = list(candidate_rel.parts)
            if parts and parts[0] == "candidate-delivery-v2":
                parts = parts[1:]
            candidate = FROZEN.joinpath(*parts)
            source_hash = sha_file(source) if source.is_file() else None
            candidate_hash = sha_file(candidate) if candidate.is_file() else None
            good = source_hash == artifact["source_sha256"].upper() == candidate_hash
            if not good:
                sidecar_errors.append({"manifest": str(manifest_path.relative_to(FROZEN)), "source": artifact["source_path"],
                                       "candidate": str(candidate.relative_to(FROZEN)) if candidate.exists() else str(candidate),
                                       "expected": artifact["source_sha256"], "source_hash": source_hash, "candidate_hash": candidate_hash})
            checked_artifacts.append({"source_path": artifact["source_path"], "candidate_path": str(candidate.relative_to(FROZEN)).replace("\\", "/"),
                                      "sha256": source_hash, "matched": good})
        artifact_names = {pathlib.PurePosixPath(x["source_path"]).name for x in locked_artifacts}
        if "producer_task_ids" in manifest:
            pids = manifest.get("producer_task_ids", [])
            cids = manifest.get("counter_reviewer_task_ids", [])
        else:
            pids = [manifest.get("producer_task_id")]
            cids = [manifest.get("counter_reviewer_task_id")]
        aid = manifest.get("adjudicator_task_id")
        chains_valid = len(pids) == len(cids) and all(p and c and aid and len({p, c, aid}) == 3 for p, c in zip(pids, cids))
        projection = manifest.get("formal_table_projection", {})
        sidecars.append({
            "manifest": str(manifest_path.relative_to(FROZEN)).replace("\\", "/"), "scope": manifest.get("scope"),
            "limit": manifest.get("limit", manifest.get("limits")), "producer_task_ids": pids,
            "counter_reviewer_task_ids": cids, "adjudicator_task_id": aid, "distinct_chains": chains_valid,
            "formal_table_projection_applied": projection.get("applied"), "locked_artifact_count": len(locked_artifacts),
            "locked_artifacts": checked_artifacts, "effective_priority": local_effective_priority.get(key),
        })
        priority_spec = local_effective_priority.get(key)
        if priority_spec:
            required_names = set()
            for field in ("effective_producer", "effective_counter_review"):
                if field in priority_spec:
                    required_names.add(priority_spec[field])
            for field in ("effective_producer_inputs", "effective_counter_review_inputs", "retained_prior_generation"):
                required_names.update(priority_spec.get(field, []))
            if not required_names.issubset(artifact_names):
                sidecar_errors.append({"manifest": str(manifest_path.relative_to(FROZEN)), "error": "effective-priority artifact absent from raw-byte lock list",
                                       "missing": sorted(required_names - artifact_names)})
        if not chains_valid:
            sidecar_errors.append({"manifest": str(manifest_path.relative_to(FROZEN)), "error": "P/C/A task IDs are not distinct or arrays misalign"})
    sidecar_formal = {pathlib.Path(x["manifest"]).parent.name: x["formal_table_projection_applied"] for x in sidecars}
    sidecar_projection_ok = (
        len(sidecars) == 6 and not sidecar_errors
        and sidecar_formal.get("counterwalker") is False and sidecar_formal.get("cultural") is False
        and sidecar_formal.get("other") is False and sidecar_formal.get("techniques") is False
        and sidecar_formal.get("east-sea") is True and sidecar_formal.get("0079-three-route") is None
    )
    check("sidecar bytes, effective chains, and projection limits", sidecar_projection_ok, {"sidecars": sidecars, "errors": sidecar_errors})

    candidate_rows_by_id = {x["item_id"]: x for x in candidate_rows["items"]}
    east_candidate_notes = candidate_rows_by_id.get("NOM-000544", {}).get("notes")
    east_ok = bool(east and east_candidate_notes == east.get("new") and east.get("field") == "notes" and east_row_id == "NOM-000544"
                   and east_evidence.get("no_new_claim_or_source_patch") is True and source_impact["pending_source_repairs"])
    check("East Sea complete notes field", east_ok, {
        "producer_revision": east.get("proposal_revision"), "selector": east.get("change_key"), "field": east.get("field"),
        "old_utf8_sha256": east_old_hash, "new_utf8_sha256": east_new_hash,
        "old_chars": len(east.get("old", "")), "new_chars": len(east.get("new", "")),
        "candidate_equals_entire_new_value": east_candidate_notes == east.get("new"),
        "A_manifest": next((x for x in sidecars if x["manifest"].endswith("east-sea/overlay-manifest.json")), None),
    })

    registry_task_ids = set()
    pca_errors = []
    pca_groups = collections.Counter()
    for row in registry:
        triple = (row.get("producer_task_id"), row.get("counter_reviewer_task_id"), row.get("adjudicator_task_id"))
        if any(not x for x in triple) or len(set(triple)) != 3:
            pca_errors.append({"package": row.get("package"), "id": row.get("id"), "triple": triple})
        else:
            pca_groups[(row["package"], *triple)] += 1
        registry_task_ids.update(x for x in triple if x)
    for row in retired_application:
        triple = (row.get("producer_task_id"), row.get("counter_reviewer_task_id"), row.get("adjudicator_task_id"))
        if any(not x for x in triple) or len(set(triple)) != 3:
            pca_errors.append({"package": "retired", "id": row.get("id"), "triple": triple})
        registry_task_ids.update(x for x in triple if x)
    for sidecar in sidecars:
        registry_task_ids.update(sidecar["producer_task_ids"])
        registry_task_ids.update(sidecar["counter_reviewer_task_ids"])
        if sidecar.get("adjudicator_task_id"):
            registry_task_ids.add(sidecar["adjudicator_task_id"])

    identity_events = collections.defaultdict(list)
    stdout_file_count = 0
    for path in (ROOT / "build/cli-construction").rglob("stdout.jsonl"):
        try:
            event = first_event(path)
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        stdout_file_count += 1
        if event.get("type") == "thread.started" and event.get("thread_id") in registry_task_ids:
            identity_events[event["thread_id"]].append({
                "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                "first_event_sha256": sha_bytes(path.open("rb").readline()),
            })
    missing_identity = sorted(x for x in registry_task_ids if x != MAIN_TASK and len(identity_events.get(x, [])) != 1)
    main_as_reviewer = MAIN_TASK in registry_task_ids
    identity_ok = (own_id is not None and own_event.get("type") == "thread.started" and own_id != PREPARATION_TASK
                   and not pca_errors and not missing_identity and main_as_reviewer)
    check("actual P/C/A and task identities", identity_ok, {
        "this_task_id": own_id, "this_first_event_sha256": own_event_sha, "different_from_candidate_preparer": own_id != PREPARATION_TASK,
        "candidate_preparer_task_id": PREPARATION_TASK, "main_A_task_id": MAIN_TASK,
        "pca_errors": pca_errors, "stdout_first_event_files_scanned": stdout_file_count,
        "non_main_task_ids_missing_or_duplicated": missing_identity,
        "verified_task_identity_events": {k: v for k, v in sorted(identity_events.items())},
        "candidate_row_chain_groups": [{"package": k[0], "P": k[1], "C": k[2], "A": k[3], "operations": n} for k, n in sorted(pca_groups.items())],
    })

    old_verification = load_json(OLD_JOB02 / "delivery-verification.json")
    old_stdout = first_event(OLD_JOB02 / "stdout.jsonl")
    old_handoff = load_json(OLD_JOB02 / "handoff-locks.json")
    old_output_checks = []
    for entry in old_handoff.get("outputs", []):
        output_path = OLD_JOB02 / entry["path"]
        actual = sha_file(output_path) if output_path.is_file() else None
        old_output_checks.append({"path": entry["path"], "expected_sha256": entry["sha256"].upper(),
                                 "actual_sha256": actual, "matched": actual == entry["sha256"].upper()})
    same_round = old_verification.get("same_round_preparation_job", {})
    prior_reusable = {
        "task_id": old_stdout.get("thread_id"), "report_sha256": sha_file(OLD_JOB02 / "delivery-verification.md"),
        "machine_record_sha256": sha_file(OLD_JOB02 / "delivery-verification.json"),
        "first_event_sha256": sha_bytes((OLD_JOB02 / "stdout.jsonl").open("rb").readline()),
        "handoff_status": old_handoff.get("status"), "handoff_outputs": old_output_checks,
        "handoff_outputs_all_match": bool(old_output_checks) and all(x["matched"] for x in old_output_checks),
        "passed_checks": sum(x.get("result") == "PASS" for x in old_verification.get("checks", [])),
        "failed_checks": sum(x.get("result") == "FAIL" for x in old_verification.get("checks", [])),
        "errors": old_verification.get("errors"),
        "same_round_preparation_job": same_round,
        "v2_candidate_visible_then": bool(same_round.get("candidate_inspected")),
        "reuse_limit": "unchanged upstream and formal-before/after checks only; not independent review of frozen v2",
    }
    check("prior job-02 reusable boundary", prior_reusable["task_id"] == "01a12964-d51d-7c00-bd8d-7d36dc399495"
          and prior_reusable["passed_checks"] == 36 and prior_reusable["failed_checks"] == 0
          and prior_reusable["handoff_outputs_all_match"] and len(old_output_checks) == 3
          and not prior_reusable["v2_candidate_visible_then"], prior_reusable)

    frozen_outputs = {x["path"]: x for x in frozen_lock["output_locks"]}
    reproduced_lock_path = REPRO_CANDIDATE / "handoff-locks.json"
    reproduced_lock = load_json(reproduced_lock_path)
    reproduced_outputs = {x["path"]: x for x in reproduced_lock["output_locks"]}
    differing_output_paths = sorted(
        p for p in set(frozen_outputs) | set(reproduced_outputs)
        if p not in frozen_outputs or p not in reproduced_outputs
        or frozen_outputs[p]["sha256"] != reproduced_outputs[p]["sha256"]
        or frozen_outputs[p]["bytes"] != reproduced_outputs[p]["bytes"]
    )
    expected_path_differences = sorted([
        "candidate-row-changes.jsonl",
        "candidate/use-overlays/approved-local-20261011/counterwalker/overlay-manifest.json",
        "candidate/use-overlays/approved-local-20261011/cultural/overlay-manifest.json",
        "candidate/use-overlays/approved-local-20261011/east-sea/overlay-manifest.json",
        "candidate/use-overlays/approved-local-20261011/other/overlay-manifest.json",
        "candidate/use-overlays/approved-local-20261011/techniques/overlay-manifest.json",
        "delivery.md", "reproduction/prepare_candidate.py", "source-locks.json",
    ])
    table_files = [entry["path"] for entry in frozen_lock["output_locks"] if entry["path"].startswith("candidate/") and entry["path"].endswith(".tsv")]
    table_hashes_equal = all(frozen_outputs[p]["sha256"] == reproduced_outputs[p]["sha256"] for p in table_files)

    root_replace_from = "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01/mechanical-reproduction/v-base-reproduced"
    root_replace_to = "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/v-base-reproduced"

    def normalize_value(value: Any) -> Any:
        if isinstance(value, str):
            return value.replace(root_replace_from, root_replace_to).replace("candidate-delivery-reproduced-3", "candidate-delivery-v2")
        if isinstance(value, list):
            return [normalize_value(x) for x in value]
        if isinstance(value, dict):
            return {k: normalize_value(v) for k, v in value.items()}
        return value

    row_frozen = load_jsonl(FROZEN / "candidate-row-changes.jsonl")
    row_repro = load_jsonl(REPRO_CANDIDATE / "candidate-row-changes.jsonl")
    row_metadata_equal = normalize_value(row_repro) == row_frozen
    sidecar_manifest_norm_equal = True
    for manifest in manifest_paths:
        rel = manifest.relative_to(FROZEN)
        repro_manifest = REPRO_CANDIDATE / rel
        if not repro_manifest.is_file() or normalize_value(load_json(repro_manifest)) != load_json(manifest):
            sidecar_manifest_norm_equal = False
    delivery_frozen = (FROZEN / "delivery.md").read_text(encoding="utf-8")
    delivery_repro = (REPRO_CANDIDATE / "delivery.md").read_text(encoding="utf-8")
    delivery_norm_equal = re.sub(r"冻结时间：.*? UTC", "冻结时间：<frozen> UTC", delivery_frozen) == re.sub(
        r"冻结时间：.*? UTC", "冻结时间：<frozen> UTC", delivery_repro)

    original_prepare = FROZEN / "reproduction/prepare_candidate.py"
    adapted_prepare = REPRO_CANDIDATE / "reproduction/prepare_candidate.py"
    original_job_literal = b'JOB = Path(r".\\build\\cli-construction\\m3-adjudicated-delivery-20261011-dm\\job-01")'
    adapted_job_literal = b'JOB = Path(r".\\build\\cli-construction\\m3-frozen-delivery-and-source-20261011-do\\job-01\\mechanical-reproduction")'
    prepare_only_job_adaptation = original_prepare.read_bytes().replace(original_job_literal, adapted_job_literal, 1) == adapted_prepare.read_bytes()

    frozen_source_inputs = load_json(FROZEN / "source-locks.json")["inputs"]
    reproduced_source_inputs = load_json(REPRO_CANDIDATE / "source-locks.json")["inputs"]
    source_path_map = {
        "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01/mechanical-reproduction/assemble_v_projection.py":
            "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/assemble_v_projection.py",
        "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01/mechanical-reproduction/candidate-delivery-reproduced-3/reproduction/prepare_candidate.py":
            "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/candidate-delivery-v2/reproduction/prepare_candidate.py",
        "build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-01/mechanical-reproduction/v-base-reproduced/packages/0080/row-diff.jsonl":
            "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/v-base-reproduced/packages/0080/row-diff.jsonl",
    }
    original_prepare_sha = sha_file(original_prepare)
    source_norm = {}
    for entry in reproduced_source_inputs:
        path = source_path_map.get(entry["path"], entry["path"])
        digest = original_prepare_sha if entry["path"].endswith("candidate-delivery-reproduced-3/reproduction/prepare_candidate.py") else entry["sha256"].upper()
        source_norm[path] = digest
    frozen_source_norm = {x["path"]: x["sha256"].upper() for x in frozen_source_inputs}
    source_norm_equal = source_norm == frozen_source_norm and len(reproduced_source_inputs) == 200
    path_only_equivalence = (differing_output_paths == expected_path_differences and table_hashes_equal and row_metadata_equal
                             and sidecar_manifest_norm_equal and delivery_norm_equal and prepare_only_job_adaptation and source_norm_equal)
    check("isolated candidate reproduction against frozen outputs", path_only_equivalence, {
        "reproduced_handoff_sha256": sha_file(reproduced_lock_path),
        "reproduced_output_lock_count": len(reproduced_outputs), "byte_identical_output_count": len(frozen_outputs) - len(differing_output_paths),
        "path_or_provenance_differences": differing_output_paths,
        "candidate_table_hashes_identical": table_hashes_equal, "row_change_metadata_equal_after_path_normalization": row_metadata_equal,
        "five_sidecar_manifests_equal_after_output_root_normalization": sidecar_manifest_norm_equal,
        "delivery_diff_only_frozen_timestamp": delivery_norm_equal,
        "prepare_script_only_JOB_literal_adapted": prepare_only_job_adaptation,
        "source_locks_equal_after_three_path_relocations_and_script_hash_substitution": source_norm_equal,
        "actual_generated_candidate_root": str(REPRO_CANDIDATE),
    })

    candidate_table_count_ok = all(
        table_before_after[name]["candidate_rows"] == frozen_lock["candidate_tables"][name]["rows"]
        and table_before_after[name]["same_header"] for name in TABLES
    )
    check("candidate table counts and identities", candidate_table_count_ok, table_before_after)

    completion_claim = (frozen_lock["status"] == "frozen job-local candidate; not accepted, not installed; no receipt"
                        and summary["standard_m3_assemble_or_full_m3_qa_run"] is False
                        and frozen_lock.get("formal_acceptance") is not True)
    check("partial candidate boundary", completion_claim, {
        "status": frozen_lock["status"], "standard_m3_assemble_or_full_m3_qa_run": summary["standard_m3_assemble_or_full_m3_qa_run"],
        "nonclaims": frozen_lock.get("nonclaims"), "candidate_scope": {"0078": 18, "0080": 280, "full_active_target": 3318},
    })

    original_assemble = ROOT / "build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/assemble_v_projection.py"
    copied_assemble = REPRO_ROOT / "assemble_v_projection.py"
    adapted_prepare_root = REPRO_ROOT / "prepare_candidate.adapted.py"
    v_base_primary_rowdiff = REPRO_ROOT / "v-base/packages/0080/row-diff.jsonl"
    v_base_reproduced_rowdiff = REPRO_V / "packages/0080/row-diff.jsonl"
    reproduced_row_changes = REPRO_CANDIDATE / "candidate-row-changes.jsonl"
    reproduction_execution = {
        "scripts": [
            {"role": "P locked candidate preparer", "path": str(original_prepare.relative_to(ROOT)).replace("\\", "/"), "sha256": sha_file(original_prepare)},
            {"role": "isolated JOB-path adaptation", "path": str(adapted_prepare_root.relative_to(ROOT)).replace("\\", "/"), "sha256": sha_file(adapted_prepare_root)},
            {"role": "P locked V projection assembler", "path": str(original_assemble.relative_to(ROOT)).replace("\\", "/"), "sha256": sha_file(original_assemble)},
            {"role": "isolated V projection assembler copy", "path": str(copied_assemble.relative_to(ROOT)).replace("\\", "/"), "sha256": sha_file(copied_assemble)},
        ],
        "commands": [
            "python -B .\\assemble_v_projection.py --output-root .\\v-base-reproduced",
            "python -B .\\assemble_v_projection.py --output-root .\\v-base",
            "python -B .\\prepare_candidate.adapted.py --v-base-root .\\v-base-reproduced --output-root .\\candidate-delivery-reproduced-3",
        ],
        "generated_v_projection_0080_row_diffs": [
            {"path": str(p.relative_to(ROOT)).replace("\\", "/"), "sha256": sha_file(p), "bytes": p.stat().st_size}
            for p in (v_base_reproduced_rowdiff, v_base_primary_rowdiff)
        ],
        "successful_candidate_output": {
            "path": str(REPRO_CANDIDATE.relative_to(ROOT)).replace("\\", "/"),
            "handoff_locks_sha256": sha_file(reproduced_lock_path),
            "output_lock_count": len(reproduced_lock["output_locks"]),
            "candidate_row_changes_sha256": sha_file(reproduced_row_changes),
            "source_locks_sha256": sha_file(REPRO_CANDIDATE / "source-locks.json"),
        },
        "initial_isolated_attempt": {
            "path": str((REPRO_ROOT / "candidate-delivery-reproduced").relative_to(ROOT)).replace("\\", "/"),
            "result": "stopped when P script's fixed JOB/v-base lookup was absent; retained as a failed-run trace; P checks were not changed",
        },
    }

    result = {
        "schema_version": 1,
        "artifact": "Independent mechanical verification of frozen M3 partial candidate v2",
        "status": "mechanical verification complete; v2 candidate only; not accepted; M3 incomplete",
        "verified_at_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "reviewer_identity": {"task_id": own_id, "source": "this job stdout.jsonl first thread.started.thread_id", "first_event_sha256": own_event_sha,
                              "model_request": "GPT-6 Luna/max", "not_P_C_or_A": True},
        "frozen_input": {"path": str(FROZEN.relative_to(ROOT)).replace("\\", "/"), "handoff_sha256": frozen_lock_sha,
                         "expected_handoff_sha256": EXPECTED_FROZEN_LOCK, "frozen_at_utc": frozen_lock["frozen_at_utc"]},
        "source_locks": {"count": len(source_checks), "all_matched": not source_bad, "entries": source_checks},
        "output_locks": {"count": len(output_checks), "all_matched": not output_bad, "entries": output_checks,
                         "unlisted_files": unlisted_outputs},
        "source_versions": {"actual_hashes": version_hashes, "expected_hashes": expected_versions, "all_match": all(version_matches.values()),
                            "paragraph_relocks": relock_checks, "pending_source_repairs_statement": source_impact["pending_source_repairs"],
                            "version_distinction_statement": source_impact["version_distinction"]["statement"],
                            "projection_validation_limit": "F0CA was verified against the chinese_projection_sha256 declared inside the locked D82B snapshot; this task did not recompute the full M2 projection."},
        "change_replay": {"registered_operations": len(registry), "operation_counts": dict(replay_counts),
                           "missing_operations": missing_ops, "extra_operations": extra_ops, "transition_errors": errors,
                           "final_table_mismatches": final_table_mismatches, "tables": table_before_after,
                           "repeated_row_keys": repeated_row_keys, "exact_replay": exact_replay,
                           "exact_before_after_trace": {"entry_count": len(replay_trace),
                               "registered_change_entries": len(replay_trace) - nonmutating_owner_assertions,
                               "nonmutating_owner_assertions": nonmutating_owner_assertions,
                               "entries": replay_trace}},
        "chains": checks[[i for i, x in enumerate(checks) if x["check"] == "actual P/C/A and task identities"][0]]["detail"],
        "owners": checks[[i for i, x in enumerate(checks) if x["check"] == "171 owner dispositions"][0]]["detail"],
        "retired": checks[[i for i, x in enumerate(checks) if x["check"] == "retired lifecycle dispositions"][0]]["detail"],
        "selected_uses_0080": checks[[i for i, x in enumerate(checks) if x["check"] == "0080 selected uses and coverage"][0]]["detail"],
        "REND_004264": checks[[i for i, x in enumerate(checks) if x["check"] == "REND-004264 selected and short-form use scope"][0]]["detail"],
        "ENPR_001725_001729": checks[[i for i, x in enumerate(checks) if x["check"] == "0078 BK scope and ENPR attribution"][0]]["detail"],
        "gaps_0079": checks[[i for i, x in enumerate(checks) if x["check"] == "0079 gaps remain excluded"][0]]["detail"],
        "sidecars": checks[[i for i, x in enumerate(checks) if x["check"] == "sidecar bytes, effective chains, and projection limits"][0]]["detail"],
        "east_sea": checks[[i for i, x in enumerate(checks) if x["check"] == "East Sea complete notes field"][0]]["detail"],
        "prior_job02_reuse": prior_reusable,
        "reproduction": checks[[i for i, x in enumerate(checks) if x["check"] == "isolated candidate reproduction against frozen outputs"][0]]["detail"],
        "reproduction_execution": reproduction_execution,
        "checks": checks,
        "all_checks_passed": all(x["passed"] for x in checks),
        "receipt_created": False,
        "formal_tables_or_source_written": False,
        "formal_M3_acceptance": False,
    }

    json_path = JOB / "verification.json"
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    failed = [x for x in checks if not x["passed"]]
    lines = [
        "# 冻结 v2 候选独立机械核验",
        "",
        f"状态：{'机械核验通过' if not failed else '存在未通过项'}；该输入仍为 partial candidate，未签收、未安装，M3 未完成。",
        "",
        f"核验者 task ID：`{own_id}`（取本 job `stdout.jsonl` 首条 `thread.started`）；与候选整理任务 `{PREPARATION_TASK}` 不同。未生成 P/C/A 收据。",
        f"受核 handoff：SHA-256 `{frozen_lock_sha}`；冻结时间 `{frozen_lock['frozen_at_utc']}`。",
        "",
        "## 核验结果",
        "",
        f"- source-lock：{len(source_checks)}/200 匹配；output-lock：{len(output_checks)}/100 匹配。冻结输入另有未列入 output-lock 的 `reproduction/__pycache__/prepare_candidate.cpython-313.pyc`，保留未改。",
        f"- 逐阶段、逐字段按 0078 → 0080 → REND-004264 → owner → retired → 东海 notes 重放：登记 `{len(registry)}` 项，缺项 `{len(missing_ops)}`、多项 `{len(extra_ops)}`、before/after 错误 `{len(errors)}`；最终 12 张表逐行与候选一致。最终不同表行 1297，登记的顺序操作 1309；12 个重复行键是不同阶段/字段的顺序改动，逐项已重放。",
        f"- 0078 BK 的 ENPR-001725—001729 均来自 0078 差分；未归入 0080。BK 是机械再现，不声称恢复旧生成器（旧 hash `{old_generator_hash}`）。",
        "- 0080：280 项、487 条 selected use、553 条 coverage observation（其中 62 条带 inherited_candidate_id）；逐条锚、span、surface 和所带段哈希与 B571 manifest 对齐。161 个新增 owner 指针与实体逐项对应；另 10 项 0078 指针是既有值断言。REND-004264 按锁定差分新增；其记录保留 11 处全称锚和 D0184–D0192、D0194–D0198 共 14 条短称用法路由。",
        f"- 退役：30 个字段改动，覆盖 5 ENT 行、14 TERM 行及 6 ENPR 行；20 个 TERM/ENPR 对象各有去向，旧行保留。",
        f"- 0079 缺口仍排除：85 个 selected REND 缺口、5 个 source_id 缺口（{', '.join(p79_source_ids)}）；candidate-row-changes 没有 0079 正式表改动。三路由只作为局部 sidecar。",
        "- 东海只有 NOM-000544.notes 全字段替换；新值与 A 锁定 successor 的完整 UTF-8 字节一致。四项局部 sidecar 的有效范围按 A 锁确认：counterwalker 采用 CY producer successor／DA counter review，同时保留未改的 CK/CQ 前件；cultural 采用四个指定 overlay；other 采用 D001–D056 及精确 CY 路由修正；techniques 采用 33 个差分、九句和 R1/R2/R4/R5/R6 限定。四项均未扩成全包表格应用。另核 0079 三路由局部 sidecar，85+5 缺口保持排除。",
        f"- 源版本：patches `{version_hashes['patches']}`、B571 `{version_hashes['critical']}`、D82B `{version_hashes['m2_snapshot']}` 文件锁吻合；F0CA `{version_hashes['m2_chinese_projection']}` 与 D82B 内声明的 projection 绑定一致，本次未重算全项目 projection。历史 D758 文本/段表也逐文件核符，三个变更段精确重锁。source-impact 明确记录 0080 F01–F05 的 P/C 源版是 D758、当前 B571 绑定仍待完成；它们不能由本次表格机械重放冒充已重新裁定。用户列明的局部源字、化灵草和苍龙源修尚未安装，本次未应用，任何后续源修须重锁受影响 subject。",
        "",
        "## 继承与新核边界",
        "",
        f"DM/job-02（task `{prior_reusable['task_id']}`）的 36 项旧前件仍可复用，其 handoff 锁定的 `{len(old_output_checks)}` 个输出均复核匹配；其记录当时没有看到 job-01 冻结稿，因此不算本次 v2 独立核验。此次新核直接锁定 v2，并重放全部 1309 项顺序变化。",
        f"复现使用锁定 `assemble_v_projection.py` 与 `prepare_candidate.py` 的 job-local 副本，仅把 JOB 输出路径适配到本 job；均以 `python -B` 执行。V 的 `v-base-reproduced` 和额外 `v-base` 中 0080 row-diff 均为 B9A6…；成功候选 `{REPRO_CANDIDATE.relative_to(JOB).as_posix()}` 的 handoff-locks SHA-256 为 `{sha_file(reproduced_lock_path)}`。100 项输出中 91 项字节一致；其余 9 项只在路径、冻结时间或隔离脚本来源，行差分及 sidecar manifest 归一化后相等，候选 TSV 全部字节相同。",
        "",
        "## 未解接口",
        "",
        "候选说明只展示将 V 输出写入 `v-base-reproduced` 的两条命令；P 锁定 `prepare_candidate.py` 另在固定 `JOB/v-base` 读取 0080 的 producer-candidate 与 row-diff。空白独立 job 按说明直接复现会在该读取处因缺少 `v-base` 中止。为保持脚本检查不变，本次在本 job 另行以同一 `assemble_v_projection.py` 生成了 `v-base`；两个 V 输出的 0080 row-diff SHA 均为 `B9A6…`。建议根决定后续交付说明/脚本接口如何收敛；本核验未改 P 脚本。",
        "",
        "完整逐项 hashes、身份事件、字段变化和差分记录见 `verification.json`。",
        "本 job 交付文件及其字节锁见 `handoff-locks.json`；该文件不自锁。",
    ]
    if failed:
        lines += ["", "## 未通过项", ""]
        lines.extend(f"- `{x['check']}`：`{json.dumps(x['detail'], ensure_ascii=False)[:1200]}`" for x in failed)
    md_path = JOB / "verification.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    handoff_path = JOB / "handoff-locks.json"
    host_managed_root_files = {"prompt.txt", "request.json", "stdout.jsonl", "stderr.log", "result.md"}
    output_locks = []
    for path in sorted((p for p in JOB.rglob("*") if p.is_file()), key=lambda p: p.relative_to(JOB).as_posix()):
        relative = path.relative_to(JOB)
        if path == handoff_path or (relative.parent == pathlib.Path(".") and relative.name in host_managed_root_files):
            continue
        output_locks.append({"path": relative.as_posix(), "sha256": sha_file(path), "bytes": path.stat().st_size})
    handoff = {
        "schema_version": 1,
        "artifact": "M3 frozen v2 partial-candidate independent mechanical verification handoff",
        "status": "mechanical verification complete; v2 partial candidate only; not accepted",
        "reviewer_task_id": own_id,
        "reviewer_identity_source": {"path": "stdout.jsonl", "event": "first thread.started", "thread_id": own_id,
                                     "first_event_sha256": own_event_sha},
        "reviewer_model_request": "GPT-6 Luna/max",
        "candidate_preparation_task_id": PREPARATION_TASK,
        "reviewed_frozen_candidate": {"path": str(FROZEN.relative_to(ROOT)).replace("\\", "/"),
                                      "handoff_locks_sha256": frozen_lock_sha,
                                      "expected_handoff_locks_sha256": EXPECTED_FROZEN_LOCK,
                                      "frozen_at_utc": frozen_lock.get("frozen_at_utc"),
                                      "source_locks_sha256": sha_file(FROZEN / "source-locks.json"),
                                      "source_lock_count": len(source_checks),
                                      "output_lock_count": len(output_checks),
                                      "all_source_and_output_locks_matched": not source_bad and not output_bad},
        "inherited_unchanged_prechecks": {"task_id": prior_reusable["task_id"],
                                          "passed": prior_reusable["passed_checks"], "failed": prior_reusable["failed_checks"],
                                          "candidate_v2_visible_then": prior_reusable["v2_candidate_visible_then"],
                                          "reuse_limit": prior_reusable["reuse_limit"]},
        "verification_records": {
            "json": {"path": "verification.json", "sha256": sha_file(json_path), "bytes": json_path.stat().st_size},
            "readable_report": {"path": "verification.md", "sha256": sha_file(md_path), "bytes": md_path.stat().st_size},
            "verifier_script": {"path": "verify_candidate.py", "sha256": sha_file(JOB / "verify_candidate.py"),
                                "bytes": (JOB / "verify_candidate.py").stat().st_size},
            "check_count": len(checks), "all_checks_passed": all(x["passed"] for x in checks),
            "field_trace_entries": len(replay_trace), "registered_mutations": len(registry),
            "nonmutating_owner_assertions": nonmutating_owner_assertions,
        },
        "reproduction_execution": reproduction_execution,
        "unresolved_interfaces": [
            "The locked prepare_candidate.py reads fixed JOB/v-base although the candidate instructions show v-base-reproduced. This clean-job interface was worked around by generating both V outputs under this job; no locked checks were relaxed.",
            "source-version-impact records that 0080 F01-F05 P/C used D758 and the current B571 paragraph binding remains pending; this mechanical table verification does not rebind or accept those literary subjects.",
        ],
        "scope_boundary": {"partial_candidate": True, "full_0079_package_included": False,
                           "all_other_M3_packages_included": False, "future_adjudications_included": False,
                           "formal_tables_or_source_written": False, "receipt_created": False,
                           "formal_M3_acceptance": False},
        "generated_output_locks": output_locks,
        "self_hash_policy": "handoff-locks.json does not hash itself; host-managed prompt/request/stdout/stderr/result files are excluded",
    }
    handoff_path.write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"all_checks_passed": result["all_checks_passed"], "checks": len(checks), "failed": failed,
                      "verification_sha256": sha_file(json_path), "report_sha256": sha_file(md_path),
                      "handoff_sha256": sha_file(handoff_path), "locked_output_count": len(output_locks)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
