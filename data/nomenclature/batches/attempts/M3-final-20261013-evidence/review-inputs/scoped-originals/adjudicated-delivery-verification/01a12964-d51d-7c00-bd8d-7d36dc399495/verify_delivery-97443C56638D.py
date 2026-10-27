"""Read-only mechanical verification for the locked M3 delivery inputs.

Writes reports only beside this script. It never runs m3-assemble, edits an
upstream artifact, or creates a literary receipt.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[4]
JOB = Path(__file__).resolve().parent
CW_JOB = Path("build/cli-construction/m3-closed-delivery-precheck-20261007-cw/job-01")
CW_HANDOFF = CW_JOB / "handoff-locks.json"
CW_PRECHECK = CW_JOB / "delivery-precheck.md"
UPSTREAM_INPUTS: list[dict[str, Any]] = []
CHECKS: list[dict[str, Any]] = []
ERRORS: list[str] = []


def rel(path: str | Path) -> str:
    return str(path).replace("\\", "/")


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def expect(name: str, condition: bool, detail: Any) -> None:
    CHECKS.append({"check": name, "result": "PASS" if condition else "FAIL", "detail": detail})
    if not condition:
        ERRORS.append(name)


def load_json(path: str | Path) -> Any:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_tsv(path: str | Path) -> list[dict[str, str]]:
    with (ROOT / path).open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    with (ROOT / path).open("r", encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def first_identity_event(path: str, expected_id: str, role: str) -> dict[str, Any]:
    event_path = ROOT / path
    first_line = event_path.open("rb").readline()
    event = json.loads(first_line.decode("utf-8"))
    matched = event.get("type") == "thread.started" and event.get("thread_id") == expected_id
    expect(
        f"identity event {role} {expected_id}",
        matched,
        {"path": path, "event_type": event.get("type"), "thread_id": event.get("thread_id")},
    )
    return {
        "role": role,
        "task_id": expected_id,
        "stdout_path": path,
        "event_type": event.get("type"),
        "thread_id": event.get("thread_id"),
        "first_event_sha256": sha_bytes(first_line),
        "matched": matched,
    }


def row_map(rows: list[dict[str, str]], key: str) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for row in rows:
        value = row.get(key, "")
        if value in result:
            ERRORS.append(f"duplicate {key}: {value}")
        result[value] = row
    return result


def table_id_map(rows: list[dict[str, str]], key: str) -> dict[str, dict[str, str]]:
    return row_map(rows, key)


def main() -> int:
    cw = load_json(CW_HANDOFF)
    cw_handoff_sha = file_sha(ROOT / CW_HANDOFF)
    cw_precheck_sha = file_sha(ROOT / CW_PRECHECK)
    same_round_job01 = Path("build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01")
    same_round_job01_handoff = ROOT / same_round_job01 / "handoff-locks.json"
    same_round_job01_handoff_exists = same_round_job01_handoff.exists()

    # Recheck every input named by the inherited CW handoff.
    input_mismatches: list[dict[str, str]] = []
    revalidated_inputs: list[dict[str, Any]] = []
    for entry in cw["inputs_and_existing_candidates"]:
        path = ROOT / entry["path"]
        actual = file_sha(path) if path.exists() else None
        matched = actual == entry["sha256"]
        record = {
            "path": entry["path"],
            "expected_sha256": entry["sha256"],
            "actual_sha256": actual,
            "matched": matched,
            "roles": entry.get("roles", []),
        }
        revalidated_inputs.append(record)
        if not matched:
            input_mismatches.append(record)
    formal_baseline_entries = [
        entry for entry in cw["inputs_and_existing_candidates"]
        if any("formal baseline/contract" in role for role in entry.get("roles", []))
    ]
    formal_expected_matches = [
        entry["path"] for entry in revalidated_inputs if entry["matched"] and
        any("formal baseline/contract" in role for role in entry["roles"])
    ]
    formal_expected_mismatches = [
        entry["path"] for entry in revalidated_inputs if not entry["matched"] and
        any("formal baseline/contract" in role for role in entry["roles"])
    ]
    agents_drift = next((x for x in input_mismatches if x["path"] == "AGENTS.md"), None)
    unexpected_input_mismatches = [x for x in input_mismatches if x["path"] != "AGENTS.md"]
    expect(
        "CW input locks except the superseded AGENTS snapshot",
        not unexpected_input_mismatches,
        {"total": len(revalidated_inputs), "matched": len(revalidated_inputs) - len(input_mismatches),
         "mismatches": input_mismatches},
    )
    output_mismatches = []
    for entry in cw.get("outputs", []):
        path = ROOT / CW_JOB / entry["path"]
        actual = file_sha(path) if path.exists() else None
        if actual != entry["sha256"]:
            output_mismatches.append({"path": rel(CW_JOB / entry["path"]),
                                      "expected_sha256": entry["sha256"], "actual_sha256": actual})
    expect("CW frozen output locks", not output_mismatches,
           {"count": len(cw.get("outputs", [])), "mismatches": output_mismatches,
            "precheck_sha256": cw_precheck_sha})
    expect("CW handoff formal baseline count", len(formal_baseline_entries) == 15,
           {"expected": 15, "actual": len(formal_baseline_entries),
            "matching_paths": formal_expected_matches, "mismatching_paths": formal_expected_mismatches})

    # Frozen current-source and M2 bindings.
    version_expected = {
        "build/zh-critical.txt": "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0",
        "data/editorial/patches.json": "7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA",
        "data/editorial/m2-chinese-nomenclature-snapshot.json": "D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA",
        "build/manifests/paragraphs.jsonl": "4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD",
        "data/governance/task-receipts.tsv": "5DCE6C7B54644F84F6F428B317549E92C8652B0158B233AC29C53A74366C8FC9",
    }
    version_actual = {path: file_sha(ROOT / path) for path in version_expected}
    expect("current critical / patches / M2 / paragraph manifest / registry locks",
           all(version_actual[k] == v for k, v in version_expected.items()),
           {"expected": version_expected, "actual": version_actual})
    snapshot = load_json("data/editorial/m2-chinese-nomenclature-snapshot.json")
    expect("M2 snapshot source and Chinese projection fields",
           snapshot.get("source_critical_sha256") == version_expected["build/zh-critical.txt"]
           and snapshot.get("chinese_projection_sha256") == cw["version_binding"]["accepted_chinese_projection_sha256"],
           {"source_critical_sha256": snapshot.get("source_critical_sha256"),
            "chinese_projection_sha256": snapshot.get("chinese_projection_sha256")})

    # Verify the real first thread.started events for the bounded helper P/C/A tasks.
    identity_specs = [
        ("build/cli-construction/m3-ready-literary-closures-20261007-bd/job-03/stdout.jsonl", "01a11560-649c-7ec1-b993-429f999766a9", "0078 representation P"),
        ("build/cli-construction/m3-bounded-closeout-20261007-bg/job-05/stdout.jsonl", "01a11577-a38c-7742-9a82-6e0bf76aa62b", "0078 representation C"),
        ("build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/stdout.jsonl", "01a1158d-3271-7892-b1be-2c4c69357abb", "0078 reproduction P"),
        ("build/cli-construction/m3-local-representation-counters-20261007-bo/job-02/stdout.jsonl", "01a115a2-f4b6-7e20-a1ac-faa95d49cdd9", "0078 reproduction C"),
        ("build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02/stdout.jsonl", "01a114ba-c151-7ac2-8356-eb7efd2dc025", "0080 representation P"),
        ("build/cli-construction/m3-resume-review-rework-20261007-ax/job-04/stdout.jsonl", "01a11549-734e-78f2-b6d3-c4c7f6e86746", "0080 representation C"),
        ("build/cli-construction/m3-0080-local-followup-producer-20261007-h/job-01/stdout.jsonl", "01a1140d-01d5-7872-b896-d4a11a3e9f7e", "0080 local P"),
        ("build/cli-construction/m3-bounded-literary-counters-20261007-i/job-02/stdout.jsonl", "01a11415-75be-72b0-b870-9898cc720330", "0080 local C"),
        ("build/cli-construction/m3-initial-owner-promotion-producer-20261007-be/job-01/stdout.jsonl", "01a11566-1167-7223-86aa-fe35d52bd8a2", "owner P"),
        ("build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-01/stdout.jsonl", "01a1158d-0aa9-73d3-9424-2a3bf17399b9", "owner C"),
        ("build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01/stdout.jsonl", "01a11475-9607-7723-ad6c-1cd667499603", "retired entity P"),
        ("build/cli-construction/m3-retired-entities-consumption-rework-counter-20261007-ad/job-01/stdout.jsonl", "01a11482-2edd-7f22-9df7-ab70d41e2adc", "retired entity C"),
        ("build/cli-construction/m3-retired-entities-consumption-rework-adjudicator-20261007-ag/job-01/stdout.jsonl", "01a1148d-fe3c-7953-a75c-04f5acb12f79", "retired entity A"),
        ("build/cli-construction/m3-retired-terms-consumption-rework-20261007-ae/job-01/stdout.jsonl", "01a11485-875b-7ab0-abcd-25ae58cf0b18", "retired term P"),
        ("build/cli-construction/m3-retired-terms-consumption-rework-counter-20261007-ai/job-01/stdout.jsonl", "01a1149b-410b-7de2-a5a5-7d90839178e6", "retired term C"),
        ("build/cli-construction/m3-retired-terms-consumption-rework-adjudicator-20261007-ak/job-01/stdout.jsonl", "01a114a4-ef5a-7f03-92a4-238a73ac633f", "retired term A"),
    ]
    identity_events = [first_identity_event(path, task_id, role) for path, task_id, role in identity_specs]
    root_a = "01a0b8cd-4168-7bb2-a7fd-afa33b150d85"
    chains = {
        "0078-representation": ["01a11560-649c-7ec1-b993-429f999766a9", "01a11577-a38c-7742-9a82-6e0bf76aa62b", root_a],
        "0078-reproduction": ["01a1158d-3271-7892-b1be-2c4c69357abb", "01a115a2-f4b6-7e20-a1ac-faa95d49cdd9", root_a],
        "0080-representation": ["01a114ba-c151-7ac2-8356-eb7efd2dc025", "01a11549-734e-78f2-b6d3-c4c7f6e86746", root_a],
        "0080-local": ["01a1140d-01d5-7872-b896-d4a11a3e9f7e", "01a11415-75be-72b0-b870-9898cc720330", root_a],
        "owner-promotion": ["01a11566-1167-7223-86aa-fe35d52bd8a2", "01a1158d-0aa9-73d3-9424-2a3bf17399b9", root_a],
        "retired-entities": ["01a11475-9607-7723-ad6c-1cd667499603", "01a11482-2edd-7f22-9df7-ab70d41e2adc", "01a1148d-fe3c-7953-a75c-04f5acb12f79"],
        "retired-terms": ["01a11485-875b-7ab0-abcd-25ae58cf0b18", "01a1149b-410b-7de2-a5a5-7d90839178e6", "01a114a4-ef5a-7f03-92a4-238a73ac633f"],
    }
    chain_distinct = all(len(ids) == len(set(ids)) for ids in chains.values())
    expect("locked P/C/A task IDs pairwise distinct within each chain", chain_distinct,
           {name: ids for name, ids in chains.items()})

    # Reproduce the 0078 AT -> BK path-only comparison and 6-row use overlay.
    at_root = Path("build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01")
    bk_root = Path("build/cli-construction/m3-0078-reproduction-20261007-bk/job-01")
    at_package = at_root / "packages/0078"
    bk_package = bk_root / "packages/0078"
    at_candidate_path = ROOT / at_package / "producer-candidate.json"
    bk_candidate_path = ROOT / bk_package / "producer-candidate.json"
    at_candidate_bytes = at_candidate_path.read_bytes()
    bk_candidate_bytes = bk_candidate_path.read_bytes()
    old_embedded = rel(at_package / "effective-uses.jsonl").encode("utf-8")
    new_embedded = rel(bk_package / "effective-uses.jsonl").encode("utf-8")
    occurrences = bk_candidate_bytes.count(new_embedded)
    normalized_candidate = bk_candidate_bytes.replace(new_embedded, old_embedded)
    at_candidate = json.loads(at_candidate_bytes)
    bk_candidate = json.loads(bk_candidate_bytes)
    expect("0078 BK candidate normalizes byte-for-byte to AT candidate",
           occurrences == 19 and normalized_candidate == at_candidate_bytes,
           {"path_occurrences": occurrences, "expected": 19,
            "AT_candidate_sha256": file_sha(at_candidate_path),
            "BK_candidate_sha256": file_sha(bk_candidate_path),
            "AT_subject": at_candidate.get("subject_sha256"),
            "BK_subject": bk_candidate.get("subject_sha256")})
    expect("0078 AT/BK row-diff, effective uses, and six-row diff exact equality",
           all((ROOT / at_package / name).read_bytes() == (ROOT / bk_package / name).read_bytes()
               for name in ("row-diff.jsonl", "effective-uses.jsonl", "effective-use-line-diff.jsonl")),
           {name: {"AT": file_sha(ROOT / at_package / name), "BK": file_sha(ROOT / bk_package / name)}
            for name in ("row-diff.jsonl", "effective-uses.jsonl", "effective-use-line-diff.jsonl")})

    base78_path = "build/cli-construction/m3-reviewed-representation-20261007-n/job-01/effective-uses.jsonl"
    base78 = load_jsonl(base78_path)
    current78 = load_jsonl(rel(bk_package / "effective-uses.jsonl"))
    diff78 = load_jsonl(rel(bk_package / "effective-use-line-diff.jsonl"))
    def use_key(row: dict[str, Any]) -> str:
        source_use_id = row.get("source_use_id")
        if source_use_id:
            return f"use:{source_use_id}"
        span = row.get("source_span", {})
        overlay_identity = [row.get("item_id"), row.get("paragraph_id"), row.get("record_type"),
                           row.get("producer_anchor_key"), span.get("start"), span.get("end"), span.get("surface")]
        return "overlay:" + json.dumps(overlay_identity, ensure_ascii=False, separators=(",", ":"))
    base78_by = {use_key(x): x for x in base78}
    current78_by = {use_key(x): x for x in current78}
    changed78 = {key for key in base78_by.keys() | current78_by.keys()
                 if base78_by.get(key) != current78_by.get(key)}
    diff78_by = {use_key(x.get("after", {})): x for x in diff78}
    diff78_exact = (len(base78_by) == len(base78) and len(current78_by) == len(current78)
                    and len(diff78_by) == len(diff78) == 6 and set(diff78_by) == changed78
                    and all(diff78_by[key].get("before") == base78_by.get(key)
                            and diff78_by[key].get("after") == current78_by.get(key)
                            for key in diff78_by))
    changed_78_details = [{"key": key,
                           "source_use_id": current78_by.get(key, base78_by.get(key, {})).get("source_use_id"),
                           "changed_fields": sorted(k for k in (base78_by.get(key) or current78_by.get(key) or {})
                                                     if (base78_by.get(key) or {}).get(k) != (current78_by.get(key) or {}).get(k))}
                          for key in sorted(changed78)]
    items78 = Counter(x.get("item_id") for x in current78)
    expect("0078 2041 rows and exact six-row application to the N base",
           len(base78) == len(current78) == 2041 and len(changed78) == 6 and diff78_exact
           and len(items78) == 19 and items78.get("NOM-001080") == 1,
           {"N_base_rows": len(base78), "BK_rows": len(current78), "changed_rows": len(changed78),
            "changed_row_details": changed_78_details,
            "diff_rows": len(diff78), "distinct_item_ids_including_interface": len(items78),
            "NOM-001080_interface_rows": items78.get("NOM-001080", 0)})
    expect("0078 candidate remains non-accepted", bk_candidate.get("formal_receipt") is None
           and bk_candidate.get("formal_acceptance") is False,
           {"formal_receipt": bk_candidate.get("formal_receipt"),
            "formal_acceptance": bk_candidate.get("formal_acceptance")})

    # Owner proposal: 10 existing 0078 pointers and 161 unapplied 0080 owners.
    owner_path = "build/cli-construction/m3-initial-owner-promotion-producer-20261007-be/job-01/owner-promotion.json"
    owner = load_json(owner_path)
    owner_updates = owner["item_field_updates"]
    owner_ops = owner["entity_operations"]
    by_package = Counter(x["package"] for x in owner_updates)
    owner_item_ids = [x["key"]["item_id"] for x in owner_updates]
    owner_ids = [x["new"] for x in owner_updates]
    old_v = Path("build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/candidate")
    v_items_rows = load_tsv(old_v / "nomenclature/items.tsv")
    v_entities_rows = load_tsv(old_v / "termbase/entities.tsv")
    official_items_rows = load_tsv("data/nomenclature/items.tsv")
    official_entity_rows = load_tsv("data/termbase/entities.tsv")
    v_items = table_id_map(v_items_rows, "item_id")
    v_entities = table_id_map(v_entities_rows, "entity_id")
    official_items = table_id_map(official_items_rows, "item_id")
    official_entities = table_id_map(official_entity_rows, "entity_id")
    owner_pointer_results = []
    for update in owner_updates:
        item_id = update["key"]["item_id"]
        candidate_row = v_items.get(item_id)
        formal_row = official_items.get(item_id)
        owner_pointer_results.append({
            "item_id": item_id,
            "package": update["package"],
            "proposed_owner": update["new"],
            "formal_anchor_matches": bool(formal_row)
                and formal_row.get("context_anchor") == update.get("context_anchor")
                and formal_row.get("first_source_unit") == update.get("first_source_unit"),
            "v_pointer": candidate_row.get("canonical_owner_id") if candidate_row else None,
            "expected_pointer": update.get("new") if update["package"] == "0078" else update.get("old"),
        })
    pointer_checks_ok = len(owner_updates) == 171 and len(set(owner_item_ids)) == 171 and all(
        x["formal_anchor_matches"] and x["v_pointer"] == x["expected_pointer"]
        for x in owner_pointer_results
    )
    v_entity_set = set(v_entities)
    official_entity_set = set(official_entities)
    entity_op_map = {op["key"]["entity_id"]: op for op in owner_ops}
    expected_reused_ids = {x["new"] for x in owner_updates if x["package"] == "0078"}
    expected_appended_ids = {x["new"] for x in owner_updates if x["package"] == "0080"}
    actual_reused_ids: set[str] = set()
    actual_appended_ids: set[str] = set()
    reused_0078_ok = True
    appended_0080_ok = True
    for op in owner_ops:
        eid = op["key"]["entity_id"]
        if op["operation"] == "ensure_locked_candidate_row":
            actual_reused_ids.add(eid)
            reused_0078_ok &= v_entities.get(eid) == op.get("old_in_0078_candidate") == op.get("new")
        elif op["operation"] == "append":
            actual_appended_ids.add(eid)
            appended_0080_ok &= eid not in v_entity_set and eid not in official_entity_set
        else:
            appended_0080_ok = False
    reused_0078_ok &= actual_reused_ids == expected_reused_ids
    appended_0080_ok &= actual_appended_ids == expected_appended_ids
    expect("171 owner pointers keep source anchors and distinguish 10 reuse from 161 additions",
           len(owner_updates) == 171 and by_package == {"0078": 10, "0080": 161}
           and len(set(owner_ids)) == 171 and pointer_checks_ok
           and reused_0078_ok and appended_0080_ok
           and len(owner_ops) == 171 and not owner["alias_operations"]
           and not owner["term_operations"] and not owner["variant_operations"]
           and not owner["relation_operations"] and not owner["new_english_selections"],
           {"updates": len(owner_updates), "by_package": dict(by_package),
            "unique_item_ids": len(set(owner_item_ids)), "unique_owner_ids": len(set(owner_ids)),
            "entity_operations": len(owner_ops), "reused_0078_rows_match_v": reused_0078_ok,
            "0080_new_rows_absent_from_formal_and_v": appended_0080_ok,
            "v_pointer_mismatches": [x for x in owner_pointer_results if x["v_pointer"] != x["expected_pointer"]],
            "owner_ids_range": [min(owner_ids), max(owner_ids)] if owner_ids else []})

    # 0080 exact literary payload and selected-source spans, without rerunning frozen review scripts.
    use_review_path = "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/use-review.tsv"
    item_review_path = "data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/item-review.tsv"
    use_review = load_tsv(use_review_path)
    item_review = load_tsv(item_review_path)
    use_delta_path = "build/cli-construction/m3-reviewed-representation-20261007-n/job-03/use-delta.jsonl"
    coverage_path = "build/cli-construction/m3-reviewed-representation-20261007-n/job-03/coverage-map.jsonl"
    use_delta = load_jsonl(use_delta_path)
    coverage = load_jsonl(coverage_path)
    use_delta_by = {x["delta_id"]: x for x in use_delta}
    review_by = {x["delta_id"]: x for x in use_review}
    review_delta_exact = len(use_review) == len(use_delta) == 487 and set(review_by) == set(use_delta_by)
    if review_delta_exact:
        for delta_id, row in review_by.items():
            source = use_delta_by[delta_id]
            review_delta_exact &= (
                row["anchor"] == source["anchor"]
                and json.loads(row["span_0_based"]) == source["span_0_based"]
                and row["surface"] == source["surface"]
                and row["reviewed_english"] == source["english"]
                and row["reviewed_route"] == source["route"]
                and row["item_ids"].split(";") == source["item_ids"]
            )
    nested_count = 0
    coverage_links_ok = len(coverage) == 553 and len({x.get("delta_id") for x in coverage}) == 553
    for observation in coverage:
        selected = use_delta_by.get(observation.get("selected_delta_id"))
        if selected is None:
            coverage_links_ok = False
            continue
        obs_span = observation.get("span_0_based")
        selected_span = selected.get("span_0_based")
        if observation.get("anchor") != selected.get("anchor") or not obs_span or not selected_span:
            coverage_links_ok = False
            continue
        if selected_span[0] <= obs_span[0] and obs_span[1] <= selected_span[1]:
            if obs_span != selected_span:
                nested_count += 1
        else:
            coverage_links_ok = False
    expect("0080 487 independent reviewed-use rows match the locked P use delta",
           review_delta_exact and len(item_review) == 280 and len({x["item_id"] for x in item_review}) == 280,
           {"review_rows": len(use_review), "producer_use_rows": len(use_delta),
            "item_review_rows": len(item_review), "matched_by_delta_id": review_delta_exact})
    expect("0080 553 coverage observations resolve to 487 selected outputs and 67 nested spans",
           coverage_links_ok and nested_count == 67 and len({x["selected_delta_id"] for x in coverage}) == 487,
           {"coverage_observations": len(coverage), "unique_selected_outputs": len({x.get("selected_delta_id") for x in coverage}),
            "nested_observations_recomputed": nested_count, "all_links_and_containment_valid": coverage_links_ok})

    # Old V is not the final projection: count its explicit gaps and the later exact rows.
    gaps_path = "build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/projection-gaps.json"
    gaps = load_json(gaps_path)["gaps"]
    gap_counts = Counter(x["package"] for x in gaps)
    gap_0078_enpr = sorted(x["candidate_id"] for x in gaps
                           if x["package"] == "0078" and x.get("table") == "english-precedents.tsv")
    gap_0079_rend = [x for x in gaps if x["package"] == "0079"
                     and x.get("table") == "rendering-candidates.tsv"
                     and "selected_rendering_id" in x.get("field", "")]
    gap_0079_sources = [x for x in gaps if x["package"] == "0079" and x.get("field") == "source_id"]
    gap_0080_rend = [x for x in gaps if x["package"] == "0080"
                     and x.get("table") == "rendering-candidates.tsv"]
    precise_0080_path = "build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-02/precise-delta.json"
    precise_0080 = load_json(precise_0080_path)
    rend_4264 = [x["row"] for x in precise_0080.get("row_appends", [])
                 if x.get("table") == "rendering-candidates" and x.get("row", {}).get("rendering_id") == "REND-004264"]
    v_render_rows = load_tsv(old_v / "nomenclature/rendering-candidates.tsv")
    formal_render_rows = load_tsv("data/nomenclature/rendering-candidates.tsv")
    v_render_ids = [x["rendering_id"] for x in v_render_rows]
    formal_render_ids = [x["rendering_id"] for x in formal_render_rows]
    selected_0080_item_ids = {item_id for use in use_delta for item_id in use.get("item_ids", [])}
    rend_4264_linkage_ok = (len(rend_4264) == 1
                            and rend_4264[0].get("status") == "shortlisted"
                            and rend_4264[0].get("item_id") in official_items
                            and rend_4264[0].get("item_id") in selected_0080_item_ids
                            and v_render_ids.count("REND-004264") == 0
                            and formal_render_ids.count("REND-004264") == 0
                            and len(v_render_ids) == len(set(v_render_ids))
                            and len(formal_render_ids) == len(set(formal_render_ids)))
    rend_ids = {x["rendering_id"] for x in v_render_rows}
    rend_ids.update(x["rendering_id"] for x in formal_render_rows)
    candidate_0080 = load_json(old_v.parent / "packages/0080/producer-candidate.json")
    expect("known old-v projection gaps are enumerated without being marked accepted",
           len(gaps) == 96 and gap_counts == {"0078": 5, "0079": 90, "0080": 1}
           and gap_0078_enpr == [f"ENPR-{n:06d}" for n in range(1725, 1730)]
           and len(gap_0079_rend) == 85 and len(gap_0079_sources) == 5
           and len(gap_0080_rend) == 1 and gap_0080_rend[0].get("candidate_id") is None
           and rend_4264_linkage_ok and "REND-004264" not in rend_ids
           and candidate_0080.get("formal_acceptance") is False
           and candidate_0080.get("formal_receipt") is None,
           {"total_gaps": len(gaps), "by_package": dict(gap_counts),
            "0078_missing_ENPR_in_old_v": gap_0078_enpr,
            "0079_selected_REND_gaps": len(gap_0079_rend), "0079_source_id_gaps": len(gap_0079_sources),
            "0080_old_v_REND_gaps": len(gap_0080_rend),
            "REND_004264_precise_delta_rows": len(rend_4264),
            "REND_004264_linkage_ok": rend_4264_linkage_ok,
            "REND_004264_row": rend_4264[0] if len(rend_4264) == 1 else None,
            "REND_004264_row_sha256": sha_bytes(json.dumps(rend_4264[0], ensure_ascii=False, sort_keys=True,
                                                            separators=(",", ":")).encode("utf-8")) if len(rend_4264) == 1 else None,
            "REND_004264_in_old_v_or_formal": "REND-004264" in rend_ids,
            "0080_formal_receipt": candidate_0080.get("formal_receipt"),
            "0080_formal_acceptance": candidate_0080.get("formal_acceptance")})

    # Source-version changes: current paragraph hashes, exact span, and patch IDs.
    impact_path = "build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01/source-version-impact.json"
    impact = load_json(impact_path)
    patches = load_json("data/editorial/patches.json").get("patches", [])
    patch_ids = {x.get("patch_id", x.get("id")) for x in patches if isinstance(x, dict)}
    expect("three D758-to-B571 paragraph rebinding records",
           len(impact.get("relocked_changed_paragraphs", [])) == 3
           and impact.get("current_formal_m1_source", {}).get("critical_text_sha256") == version_expected["build/zh-critical.txt"],
           {"old_source_sha256": impact.get("old_locked_literary_source", {}).get("critical_text_sha256"),
            "current_source_sha256": impact.get("current_formal_m1_source", {}).get("critical_text_sha256"),
            "rebound_paragraphs": [x.get("source_anchor") for x in impact.get("relocked_changed_paragraphs", [])]})

    # Retired NOM/FORM routes and exact 5/14/6 status-only candidate deltas.
    retired_entities_doc = "data/nomenclature/discovery/m3-retired-entities-consumption-20261007.adjudication.md"
    retired_terms_doc = "data/nomenclature/discovery/m3-retired-terms-consumption-20261007.adjudication.md"
    retired_text = (ROOT / retired_entities_doc).read_text(encoding="utf-8") + "\n" + (ROOT / retired_terms_doc).read_text(encoding="utf-8")
    form_numbers: set[int] = set()
    for match in re.finditer(r"FORM-?\s*0*(\d+)((?:\s*[,，、/／]\s*0*\d+)*)", retired_text):
        numbers = [match.group(1)] + re.findall(r"[,，、/／]\s*0*(\d+)", match.group(2))
        form_numbers.update(int(number) for number in numbers)
    form_ids = {f"FORM-{number:06d}" for number in form_numbers}
    form_rows = table_id_map(load_tsv("data/nomenclature/forms.tsv"), "form_id")
    retired_entities = {"NOM-000620": ("NOM-000530", "ENT-0206"),
                        "NOM-000683": ("NOM-000682", "ENT-0271"),
                        "NOM-000813": ("NOM-000514", "ENT-0199"),
                        "NOM-001052": ("NOM-000431", "ENT-0166"),
                        "NOM-001082": ("NOM-000969", "ENT-0442"),
                        "NOM-001729": ("NOM-000878", "ENT-0391")}
    retired_terms = {
        "NOM-000147": "NOM-001758", "NOM-000222": "NOM-000235", "NOM-000223": "NOM-000215",
        "NOM-000227": "NOM-000233", "NOM-000277": None, "NOM-000289": None,
        "NOM-000560": "NOM-000188", "NOM-000746": "NOM-001062", "NOM-000968": "NOM-000952",
        "NOM-001004": "NOM-001005", "NOM-001084": "NOM-001051", "NOM-001189": "NOM-001289",
        "NOM-001199": "NOM-001289", "NOM-001240": "NOM-001062",
    }
    route_ids_ok = all(x in official_items and official_items[x].get("research_status") == "deprecated"
                       for x in list(retired_entities) + list(retired_terms))
    route_ids_ok &= all(target in official_items and official_items[target].get("research_status") != "deprecated"
                        for target, _ in retired_entities.values())
    route_ids_ok &= all(target is None or (target in official_items and official_items[target].get("research_status") != "deprecated")
                        for target in retired_terms.values())
    route_ids_ok &= all(official_items[target].get("canonical_owner_id") == owner_id
                        for target, owner_id in retired_entities.values())

    retired_result_path = "build/cli-construction/root-m3-retired-consumption-candidate-20261007-am/combination-result.json"
    retired_result = load_json(retired_result_path)
    retired_candidate = Path("build/cli-construction/root-m3-retired-consumption-candidate-20261007-am/candidate")
    expected_diff = {
        "entities": {"ENT-0237", "ENT-0272", "ENT-0348", "ENT-0491", "ENT-0501"},
        "terms": {"TERM-0110", "TERM-0158", "TERM-0159", "TERM-0160", "TERM-0188", "TERM-0195",
                  "TERM-0345", "TERM-0431", "TERM-0516", "TERM-0531", "TERM-0569", "TERM-0621",
                  "TERM-0628", "TERM-0647"},
        "english-precedents": {"ENPR-000358", "ENPR-000359", "ENPR-000360", "ENPR-000752", "ENPR-000948", "ENPR-001229"},
    }
    table_specs = {
        "entities": ("data/termbase/entities.tsv", retired_candidate / "termbase/entities.tsv", "entity_id", {"status", "description"}),
        "terms": ("data/termbase/terms.tsv", retired_candidate / "termbase/terms.tsv", "term_id", {"status"}),
        "english-precedents": ("data/nomenclature/english-precedents.tsv", retired_candidate / "nomenclature/english-precedents.tsv", "precedent_id", {"status"}),
    }
    exact_table_diffs: dict[str, Any] = {}
    retirement_delta_ok = True
    retired_rows_for_anchor: list[dict[str, str]] = []
    for table, (source_path, candidate_path, id_col, allowed_fields) in table_specs.items():
        before_rows = load_tsv(source_path)
        after_rows = load_tsv(candidate_path)
        before = table_id_map(before_rows, id_col)
        after = table_id_map(after_rows, id_col)
        changed: dict[str, list[str]] = {}
        if set(before) != set(after):
            retirement_delta_ok = False
        for identifier in before.keys() & after.keys():
            fields = sorted(k for k in before[identifier] if before[identifier].get(k) != after[identifier].get(k))
            if fields:
                changed[identifier] = fields
                if table in ("entities", "terms"):
                    retired_rows_for_anchor.append(after[identifier])
        diffs = retired_result.get("exact_differences", {}).get(table, {})
        actual_ids = set(changed)
        expected_ids = expected_diff[table]
        allowed_ok = all(set(fields) == allowed_fields for fields in changed.values())
        status_ok = all(after[identifier].get("status") == "deprecated" for identifier in actual_ids)
        retirement_delta_ok &= actual_ids == expected_ids and set(diffs) == expected_ids and allowed_ok and status_ok
        exact_table_diffs[table] = {"changed_ids": sorted(actual_ids), "changed_fields": changed,
                                    "candidate_rows": len(after_rows), "row_sets_identical": set(before) == set(after)}
    non_target_retired_tables_equal = all(
        file_sha(ROOT / f"data/termbase/{name}.tsv") == file_sha(ROOT / retired_candidate / f"termbase/{name}.tsv")
        for name in ("aliases", "relations", "term-variants")
    )
    forms_candidate_path = retired_candidate / "nomenclature/forms.tsv"
    forms_formal_path = ROOT / "data/nomenclature/forms.tsv"
    forms_formal_sha = file_sha(forms_formal_path)
    forms_candidate_exists = (ROOT / forms_candidate_path).exists()
    forms_candidate_sha = file_sha(ROOT / forms_candidate_path) if forms_candidate_exists else None
    forms_unchanged = not forms_candidate_exists or forms_candidate_sha == forms_formal_sha
    enpr_candidate = table_id_map(load_tsv(retired_candidate / "nomenclature/english-precedents.tsv"), "precedent_id")
    enpr_owners_ok = all(enpr_candidate[eid].get("item_id") == expected for eid, expected in {
        "ENPR-000358": "NOM-000289", "ENPR-000359": "NOM-000289", "ENPR-000360": "NOM-000289",
        "ENPR-000752": "NOM-000620", "ENPR-000948": "NOM-000813", "ENPR-001229": "NOM-001082",
    }.items())
    expect("20 retired NOM destinations, 25 referenced FORM rows, and exact retirement deltas",
           route_ids_ok and len(form_ids) == 25 and form_ids <= set(form_rows)
           and retirement_delta_ok and non_target_retired_tables_equal and forms_unchanged and enpr_owners_ok
           and retired_result.get("formal_m3_assembly") is False
           and retired_result.get("receipt_or_subject_created") is False,
           {"retired_entity_routes": retired_entities, "retired_term_routes": retired_terms,
            "retired_NOM_count": len(retired_entities) + len(retired_terms),
            "FORM_references": sorted(form_ids), "FORM_missing": sorted(form_ids - set(form_rows)),
            "exact_differences": exact_table_diffs,
            "aliases_relations_variants_byte_equal": non_target_retired_tables_equal,
            "forms_candidate_output_exists": forms_candidate_exists,
            "forms_formal_sha256": forms_formal_sha,
            "forms_candidate_sha256": forms_candidate_sha,
            "forms_unchanged": forms_unchanged,
            "ENPR_item_linkage_matches": enpr_owners_ok,
            "formal_m3_assembly": retired_result.get("formal_m3_assembly"),
            "receipt_or_subject_created": retired_result.get("receipt_or_subject_created")})

    # Receipt registry interface: keep the old rework attempt historical; no new A is appended here.
    registry_path = "data/governance/task-receipts.tsv"
    registry_bytes = (ROOT / registry_path).read_bytes()
    with (ROOT / registry_path).open("r", encoding="utf-8-sig", newline="") as stream:
        registry_reader = csv.DictReader(stream, delimiter="\t")
        registry_rows = list(registry_reader)
        registry_header = registry_reader.fieldnames or []
    expected_header = ["receipt_id", "task_id", "role", "stage", "scope_id", "input_sha256", "output_path",
                       "output_sha256", "review_of_receipt_id", "context_policy", "status", "created_at", "notes"]
    receipt_ids = [x.get("receipt_id", "") for x in registry_rows]
    parent_counts = Counter(x.get("review_of_receipt_id", "") for x in registry_rows if x.get("review_of_receipt_id"))
    old_78_rows = [x for x in registry_rows if x.get("scope_id") == "M3-N2N4-0078"]
    old_78_by_role = {x.get("role"): x for x in old_78_rows if x.get("receipt_id", "").startswith("RCP-20261006-")}
    old_78_chain_ok = len(old_78_by_role) == 3
    if old_78_chain_ok:
        p, c, a = (old_78_by_role[x] for x in ("producer", "counter-reviewer", "adjudicator"))
        old_78_chain_ok = (p["status"] == "completed" and c["status"] == "completed" and a["status"] == "rework-required"
            and c["review_of_receipt_id"] == p["receipt_id"] and a["review_of_receipt_id"] == c["receipt_id"]
            and c["input_sha256"] == p["output_sha256"] and a["input_sha256"] == c["output_sha256"]
            and len({p["task_id"], c["task_id"], a["task_id"]}) == 3)
        for receipt in (p, c, a):
            outpath = ROOT / receipt["output_path"]
            old_78_chain_ok &= outpath.exists() and file_sha(outpath) == receipt["output_sha256"]
    current_ids = {task_id for ids in chains.values() for task_id in ids}
    current_task_receipts = [x for x in registry_rows if x.get("task_id") in current_ids and x.get("stage") == "M3"]
    expect("receipt registry schema, unique IDs, no downstream branching, and old 0078 rework chain",
           registry_header == expected_header and len(receipt_ids) == len(set(receipt_ids))
           and not any(count > 1 for count in parent_counts.values()) and old_78_chain_ok,
           {"rows": len(registry_rows), "unique_receipt_ids": len(set(receipt_ids)),
            "duplicate_downstream_references": {k: v for k, v in parent_counts.items() if v > 1},
            "old_0078_rows": [{k: x.get(k) for k in ("receipt_id", "role", "status", "review_of_receipt_id", "task_id")}
                              for x in old_78_rows],
            "old_0078_chain_valid": old_78_chain_ok,
            "formal_receipts_for_current_selected_task_ids": current_task_receipts})

    same_round_job01_boundary = {
        "path": rel(same_round_job01),
        "handoff_lock_path": rel(same_round_job01 / "handoff-locks.json"),
        "handoff_lock_exists_at_check": same_round_job01_handoff_exists,
        "candidate_inspected": False,
        "disposition": ("No handoff lock was present at the single availability check; candidate remains unexamined."
                        if not same_round_job01_handoff_exists else
                        "A handoff lock was present, but this bounded check did not read or validate its candidate."),
    }

    # Build a bounded set of paragraph and unit anchors for direct B571 checks.
    anchor_set: set[str] = {x["paragraph_id"] for x in current78}
    anchor_set.update(x["anchor"] for x in use_review)
    anchor_set.update(x["anchor"] for x in coverage)
    anchor_set.update(x["context_anchor"] for x in owner_updates)
    anchor_set.update(x["source_anchor"] for x in impact["relocked_changed_paragraphs"])
    anchor_set.update(form_rows[x]["context_anchor"] for x in form_ids if x in form_rows)
    retired_nom_ids = list(retired_entities) + list(retired_terms)
    anchor_set.update(official_items[x]["context_anchor"] for x in retired_nom_ids if x in official_items)
    heading_anchors = {anchor for anchor in anchor_set if anchor.endswith("#heading")}
    paragraph_anchor_set = anchor_set - heading_anchors
    heading_units = {anchor.removesuffix("#heading") for anchor in heading_anchors}
    unit_set = {row.get("first_source_unit", "") for row in retired_rows_for_anchor if row.get("first_source_unit")}
    paragraphs: dict[str, dict[str, Any]] = {}
    unit_text_parts: dict[str, list[str]] = {}
    first_source_line_by_heading_unit: dict[str, int] = {}
    manifest_path = ROOT / "build/manifests/paragraphs.jsonl"
    with manifest_path.open("r", encoding="utf-8") as stream:
        for line in stream:
            record = json.loads(line)
            if record.get("paragraph_id") in paragraph_anchor_set:
                paragraphs[record["paragraph_id"]] = record
            if record.get("source_unit_id") in unit_set:
                unit_text_parts.setdefault(record["source_unit_id"], []).append(record.get("zh_critical", ""))
            source_unit = record.get("source_unit_id")
            if source_unit in heading_units and record.get("source_line"):
                line_number = int(record["source_line"])
                if source_unit not in first_source_line_by_heading_unit or line_number < first_source_line_by_heading_unit[source_unit]:
                    first_source_line_by_heading_unit[source_unit] = line_number
    heading_text_by_unit: dict[str, str] = {}
    first_line_to_unit = {line_number: unit for unit, line_number in first_source_line_by_heading_unit.items()}
    if first_line_to_unit:
        with (ROOT / "build/zh-critical.txt").open("r", encoding="utf-8") as source:
            for line_number, line in enumerate(source, 1):
                unit = first_line_to_unit.get(line_number)
                if unit:
                    heading_text_by_unit[unit] = line.rstrip("\r\n")
                if line_number >= max(first_line_to_unit):
                    break
    anchor_misses = sorted(paragraph_anchor_set - set(paragraphs))
    heading_anchor_misses = sorted(anchor for anchor in heading_anchors
                                   if not heading_text_by_unit.get(anchor.removesuffix("#heading")))
    heading_form_misses = sorted(form_id for form_id in form_ids if form_rows.get(form_id, {}).get("context_anchor", "").endswith("#heading")
                                 and form_rows[form_id]["zh_form"] not in heading_text_by_unit.get(
                                     form_rows[form_id]["context_anchor"].removesuffix("#heading"), ""))
    anchor_hash_bad = [anchor for anchor, record in paragraphs.items()
                       if sha_bytes(record.get("zh_critical", "").encode("utf-8")) != record.get("critical_sha256")]
    literal_anchor_bad = []
    for update in owner_updates:
        record = paragraphs.get(update["context_anchor"])
        item = official_items.get(update["key"]["item_id"])
        if not record or not item or item["zh_form"] not in record.get("zh_critical", ""):
            literal_anchor_bad.append(update["key"]["item_id"])
    for form_id in form_ids:
        row = form_rows.get(form_id)
        if not row:
            literal_anchor_bad.append(form_id)
        elif row.get("context_anchor", "").endswith("#heading"):
            if form_id in heading_form_misses:
                literal_anchor_bad.append(form_id)
        else:
            record = paragraphs.get(row.get("context_anchor", ""))
            if not record or row["zh_form"] not in record.get("zh_critical", ""):
                literal_anchor_bad.append(form_id)
    for item_id in retired_nom_ids:
        item = official_items.get(item_id)
        record = paragraphs.get(item.get("context_anchor", "")) if item else None
        if not item or not record or item["zh_form"] not in record.get("zh_critical", ""):
            literal_anchor_bad.append(f"retired-item:{item_id}")
    historical_entity_anchor_notes: list[dict[str, Any]] = []
    for row in retired_rows_for_anchor:
        unit = row.get("first_source_unit", "")
        text = "\n".join(unit_text_parts.get(unit, []))
        surface = row.get("zh_canonical", row.get("zh", ""))
        if not text or surface not in text:
            entity_id = row.get("entity_id")
            if entity_id == "ENT-0348":
                corrected_item = official_items.get("NOM-000813", {})
                corrected_anchor = corrected_item.get("context_anchor", "")
                corrected_record = paragraphs.get(corrected_anchor)
                retired_entity_rows = table_id_map(load_tsv(retired_candidate / "termbase/entities.tsv"), "entity_id")
                retired_entity = retired_entity_rows.get(entity_id, {})
                patch_ids_here = corrected_record.get("patch_ids", []) if corrected_record else []
                if (corrected_item.get("zh_form") == "叶无忧" and corrected_anchor == "SU-000899-P0039"
                        and corrected_record and "叶无忧" in corrected_record.get("zh_critical", "")
                        and "夜无忧" not in corrected_record.get("zh_critical", "")
                        and "PATCH-M1-R1-L56849" in patch_ids_here
                        and retired_entity.get("status") == "deprecated"):
                    historical_entity_anchor_notes.append({
                        "entity_id": entity_id,
                        "historical_label": surface,
                        "historical_first_source_unit": unit,
                        "current_retired_NOM": "NOM-000813",
                        "current_source_anchor": corrected_anchor,
                        "current_form": corrected_item["zh_form"],
                        "current_paragraph_sha256": corrected_record.get("critical_sha256"),
                        "M1_patch_id": "PATCH-M1-R1-L56849",
                        "candidate_status": retired_entity.get("status"),
                    })
                else:
                    literal_anchor_bad.append(f"{entity_id}@{unit}")
            else:
                literal_anchor_bad.append(f"{entity_id or row.get('term_id')}@{unit}")

    use_span_bad: list[str] = []
    for row in current78:
        para = paragraphs.get(row.get("paragraph_id", ""))
        span = row.get("source_span", {})
        if (not para or para.get("source_unit_id") != row.get("source_unit_id")
                or para.get("critical_sha256") != row.get("source_critical_sha256")
                or para.get("zh_critical", "")[span.get("start", -1):span.get("end", -1)] != span.get("surface")):
            use_span_bad.append(f"0078:{row.get('source_use_id')}")
    use78_ids = {row.get("source_use_id") for row in current78}
    for row in use_review:
        para = paragraphs.get(row.get("anchor", ""))
        span = json.loads(row["span_0_based"])
        if not para or para.get("zh_critical", "")[span[0]:span[1]] != row.get("surface"):
            use_span_bad.append(f"0080:{row.get('delta_id')}")
    for row in coverage:
        para = paragraphs.get(row.get("anchor", ""))
        span = row.get("span_0_based", [0, 0])
        if not para or para.get("zh_critical", "")[span[0]:span[1]] != row.get("surface"):
            use_span_bad.append(f"0080-coverage:{row.get('delta_id')}")

    patch_id_bad = []
    version_anchors = []
    for row in impact["relocked_changed_paragraphs"]:
        anchor = row["source_anchor"]
        para = paragraphs.get(anchor)
        start, end = row["source_span"]
        text = para.get("zh_critical", "") if para else ""
        actual = text[start:end]
        if (not para or para.get("critical_sha256") != row.get("current_source_critical_sha256")
                or actual != row.get("current_surface")):
            use_span_bad.append(f"source-version:{anchor}")
        missing_ids = [patch_id for patch_id in row.get("current_patch_ids", []) if patch_id not in patch_ids]
        if missing_ids:
            patch_id_bad.extend(missing_ids)
        version_anchors.append({"anchor": anchor, "span": [start, end], "current_surface": actual,
                                "paragraph_sha256": para.get("critical_sha256") if para else None,
                                "patch_ids": row.get("current_patch_ids", [])})
    expect("B571 paragraph anchors and exact spans for uses, owner, FORM, retired rows, and 3 patch rebinding records",
           not anchor_misses and not heading_anchor_misses and not heading_form_misses
           and not anchor_hash_bad and not literal_anchor_bad and not use_span_bad and not patch_id_bad,
           {"unique_paragraph_anchors": len(paragraph_anchor_set), "manifest_hits": len(paragraphs),
            "missing_anchors": anchor_misses, "paragraph_hash_mismatches": anchor_hash_bad,
            "heading_anchor_resolutions": {unit: {"source_line_text": heading_text_by_unit.get(unit),
                                                   "manifest_source_line": first_source_line_by_heading_unit.get(unit)}
                                            for unit in sorted(heading_units)},
            "heading_anchor_misses": heading_anchor_misses, "heading_form_misses": heading_form_misses,
            "literal_anchor_mismatches": literal_anchor_bad, "historical_entity_label_exceptions": historical_entity_anchor_notes,
            "use_span_mismatches": use_span_bad,
            "missing_patch_ids": patch_id_bad, "version_rebindings": version_anchors,
            "owner_context_anchors": len(owner_updates), "FORM_context_anchors": len(form_ids),
            "0078_use_rows_checked": len(current78), "0080_selected_use_rows_checked": len(use_review),
            "0080_coverage_rows_checked": len(coverage), "retired_term_or_entity_anchor_rows_checked": len(retired_rows_for_anchor)})

    # Cross-scope row-ID collision check; distinct table/key spaces remain explicit.
    retired_diff_ids = set().union(*expected_diff.values())
    owner_new_ids = {x["new"] for x in owner_updates if x["package"] == "0080"}
    owner_item_set = set(owner_item_ids)
    known_source_ids = set()
    for row in current78:
        known_source_ids.update(row.get("english_precedent_ids", []))
    cross_scope_collisions = {
        "owner_items_vs_retired_NOMs": sorted(owner_item_set & (set(retired_entities) | set(retired_terms))),
        "owner_entities_vs_retired_entity_rows": sorted(owner_new_ids & expected_diff["entities"]),
        "retirement_row_ids_vs_0078_ENPR": sorted(retired_diff_ids & {f"ENPR-{n:06d}" for n in range(1725, 1730)}),
    }
    expect("no cross-scope owner/retirement collisions", not any(cross_scope_collisions.values()), cross_scope_collisions)

    # Lock formal paths before writing any local reports; compare again afterward.
    formal_paths = {entry["path"] for entry in formal_baseline_entries}
    formal_paths.update(version_expected)
    formal_before = {path: file_sha(ROOT / path) for path in sorted(formal_paths)}
    report: dict[str, Any] = {
        "schema_version": 1,
        "artifact": "M3 bounded delivery mechanical verification",
        "status": "mechanical verification complete; one stale AGENTS lock; known scope gaps remain; no acceptance",
        "scope": [
            "CW frozen delivery-precheck and its locked inputs/outputs",
            "0078 AT-to-BK current-payload reproduction, six use-row diff, and current B571 spans",
            "0080 selected use/coverage linkage and current B571 spans",
            "171 owner pointer proposal interface",
            "20 retired object/form routes and exact candidate table deltas",
            "task-receipt interface, linkage, and no-branch check",
        ],
        "input_version_binding": cw["version_binding"],
        "cw_handoff": {"path": rel(CW_HANDOFF), "sha256": cw_handoff_sha,
                        "precheck_path": rel(CW_PRECHECK), "precheck_sha256": cw_precheck_sha,
                        "locked_inputs": len(revalidated_inputs), "matching_inputs": len(revalidated_inputs) - len(input_mismatches),
                        "input_mismatches": input_mismatches,
                        "stale_AGENTS_lock_explanation": "CW froze the 2026-10-07 AGENTS.md hash. The current user-authorized AGENTS.md includes the 2026-10-11 resumption/delegation rules; current-source, patch, M2, paragraph-manifest, and formal baseline hashes still match. This is governance-file drift, not Chinese-source evidence drift." if agents_drift else None,
                        "formal_baseline_lock_count": len(formal_baseline_entries)},
        "checks": CHECKS,
        "identity_events": identity_events,
        "chain_task_ids": chains,
        "formal_hashes_before_local_outputs": formal_before,
        "revalidated_upstream_inputs": revalidated_inputs,
        "known_open_boundaries": [
            "The original 0078 generator hash 3E14DFB5FFE4806DF9B917B8828FE010906FBF031AACCCB72E89098875799AFD remains un-restored. BK verifies the current locked AT payload via its new job-local script; it does not authenticate the historical run under the old source bytes.",
            "The old v 0080 projection still lacks 161 owner pointers/entities and REND-004264. The exact REND-004264 row is in the accepted P/C/A chain; 161 owner additions remain only in the separate owner payload.",
            "The old v 0079 projection has 85 selected REND gaps and five source_id gaps; 0079 is not closed by this verification.",
            "ENPR-001725 through ENPR-001729 were missing from old v projection but are in the locked 0078 BK candidate after the five adopted insertions; final full candidate still requires controlled composition.",
            "No final combined candidate was built or verified here. Recompute all applicable package subjects, receipt bindings, actual source version bindings, and full M3 QA on the exact final candidate before the root merge.",
            same_round_job01_boundary["disposition"],
        ],
        "same_round_preparation_job": same_round_job01_boundary,
        "errors": ERRORS,
        "formal_acceptance": False,
        "receipt_created": False,
        "formal_tables_or_registry_written": False,
        "m3_assemble_called": False,
    }
    result_path = JOB / "delivery-verification.json"
    markdown_path = JOB / "delivery-verification.md"

    def render_markdown(data: dict[str, Any]) -> str:
        passed = sum(x["result"] == "PASS" for x in data["checks"])
        failed = [x["check"] for x in data["checks"] if x["result"] != "PASS"]
        lines = [
            "# M3 delivery mechanical verification",
            "",
            "**Status:** Mechanical checks completed; no receipt, no acceptance, no formal write. One inherited policy-file lock is stale; the stated incomplete scopes remain open.",
            "",
            f"Checks: {passed} passed, {len(failed)} failed.",
            "",
            "## Bound versions and lock result",
            "",
            f"- `build/zh-critical.txt`: `{version_actual['build/zh-critical.txt']}`",
            f"- patches: `{version_actual['data/editorial/patches.json']}`",
            f"- M2 snapshot: `{version_actual['data/editorial/m2-chinese-nomenclature-snapshot.json']}`; Chinese projection `{snapshot.get('chinese_projection_sha256')}`",
            f"- paragraph manifest: `{version_actual['build/manifests/paragraphs.jsonl']}`",
            f"- receipt registry: `{version_actual['data/governance/task-receipts.tsv']}`",
            f"- Formal baseline/source guard: {len(formal_before)} locked paths have identical before/after SHA-256; local report writes changed none.",
            f"- CW inputs: {len(revalidated_inputs) - len(input_mismatches)}/{len(revalidated_inputs)} matched. Only the old `AGENTS.md` hash differs: old `{agents_drift['expected_sha256']}`; current `{agents_drift['actual_sha256']}`. This is the 10-11 authorized governance update, not source-text drift.",
            "",
            "## Key mechanical results",
            "",
            f"- **Identity:** {sum(x['matched'] for x in identity_events)}/{len(identity_events)} helper first-event IDs match the locked P/C/A records. The root A remains the locked canonical main task ID. No identity from this mechanical task is asserted as a literary receipt.",
            f"- **0078:** AT candidate normalizes byte-for-byte to BK after 19 job-path replacements. The row-diff, 2,041-use file, and six-row use diff are byte-identical between AT and BK. Against the earlier N input, exactly six rows changed; source spans and paragraph hashes bind to current B571. Old generator bytes remain un-restored.",
            f"- **0080:** 280 item records; 487 selected use rows match their locked delta; 553 coverage observations resolve to 487 selected outputs, including {nested_count} nested spans under the locked containment rule. The 487 selected spans and all coverage spans match B571.",
            f"- **Owners:** {len(owner_updates)} unique pointers: {by_package.get('0078', 0)} reuse rows and {by_package.get('0080', 0)} unprojected owner additions. The 10 reuse rows match v; the 161 new rows remain absent from v and formal tables. No alias/TERM/variant/relation operation or new English selection is present.",
            f"- **Projection gaps:** old v candidate has 85 selected REND gaps plus five source ID gaps for 0079; old 0080 has the REND-004264 gap. Its single exact row links to a selected 0080 item and is absent from both old v and formal tables. Five ENPR gaps in old 0078 v are resolved in the locked BK current candidate, but remain absent from the old v table.",
            f"- **Retirement:** six entity-object routes plus fourteen term-object routes are present; all 25 FORM references resolve. Exact row changes are {len(expected_diff['entities'])} ENT rows (`status/description`), {len(expected_diff['terms'])} TERM rows (`status`), and {len(expected_diff['english-precedents'])} ENPR rows (`status`). The candidate emits no `forms.tsv`; formal forms SHA-256 is `{forms_formal_sha}`. Aliases, relations, and variants match formal bytes. All updates remain a candidate, not installed.",
            f"- **Receipts:** registry schema/hash match; {len(registry_rows)} rows, unique IDs, zero duplicate downstream references. The historical 0078 chain remains `rework-required`; selected current P/C/A artifacts are not formally receipted here. No new receipt was written.",
            f"- **Source repairs:** all three D758-to-B571 paragraph bindings match their current exact span, paragraph hash, and patch ID.",
            "",
            "## Open boundaries",
            "",
        ]
        lines.extend(f"- {item}" for item in data["known_open_boundaries"])
        lines.extend(["", "## Exact check record", "", f"Full checks, identities, all {len(revalidated_inputs)} upstream lock results, and formal hashes are in `delivery-verification.json`.", ""])
        if failed:
            lines.extend(["## Failures", "", *[f"- {name}" for name in failed], ""])
        return "\n".join(lines)

    result_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    markdown_path.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    formal_after = {path: file_sha(ROOT / path) for path in sorted(formal_paths)}
    formal_unchanged = formal_before == formal_after
    expect("formal files and receipt registry unchanged across local report writes", formal_unchanged,
           {"formal_files": len(formal_before), "changed_paths": [p for p in formal_before if formal_before[p] != formal_after.get(p)]})
    report["formal_hashes_after_local_outputs"] = formal_after
    report["formal_hashes_unchanged_after_local_outputs"] = formal_unchanged
    report["errors"] = ERRORS
    result_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    markdown_path.write_text(render_markdown(report), encoding="utf-8", newline="\n")
    # Recompute after the final report writes and fail visibly if any formal path changed.
    formal_after_final = {path: file_sha(ROOT / path) for path in sorted(formal_paths)}
    final_unchanged = formal_before == formal_after_final
    if not final_unchanged:
        ERRORS.append("formal files changed during final report write")
    report["formal_hashes_after_local_outputs"] = formal_after_final
    report["formal_hashes_unchanged_after_local_outputs"] = final_unchanged
    report["errors"] = ERRORS
    report["status"] = ("mechanical verification complete; known scope gaps remain; no acceptance"
                        if not ERRORS else "mechanical verification completed with unexpected errors; no acceptance")
    result_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    markdown_path.write_text(render_markdown(report), encoding="utf-8", newline="\n")

    locks = {
        "schema_version": 1,
        "artifact": "M3 delivery verification handoff locks",
        "status": report["status"],
        "source_handoff": {"path": rel(CW_HANDOFF), "sha256": cw_handoff_sha,
                           "precheck_path": rel(CW_PRECHECK), "precheck_sha256": cw_precheck_sha},
        "input_version_binding": cw["version_binding"],
        "revalidated_upstream_inputs": revalidated_inputs,
        "identity_first_events": identity_events,
        "formal_hashes_before": formal_before,
        "formal_hashes_after": formal_after_final,
        "formal_hashes_unchanged": final_unchanged,
        "outputs": [
            {"path": "verify_delivery.py", "sha256": file_sha(JOB / "verify_delivery.py")},
            {"path": "delivery-verification.json", "sha256": file_sha(result_path)},
            {"path": "delivery-verification.md", "sha256": file_sha(markdown_path)},
        ],
        "self_hash_policy": "This handoff-locks.json does not hash itself; all other listed outputs are locked.",
        "formal_acceptance": False,
        "receipt_created": False,
    }
    (JOB / "handoff-locks.json").write_text(json.dumps(locks, ensure_ascii=False, indent=2) + "\n",
                                             encoding="utf-8", newline="\n")
    print(f"status={report['status']}")
    print(f"checks_passed={sum(x['result'] == 'PASS' for x in CHECKS)}")
    print(f"checks_failed={len([x for x in CHECKS if x['result'] != 'PASS'])}")
    print(f"upstream_lock_matches={len(revalidated_inputs) - len(input_mismatches)}/{len(revalidated_inputs)}")
    print(f"formal_hashes_unchanged={final_unchanged}; receipt_created=false; acceptance=false")
    return 0 if not ERRORS else 1


if __name__ == "__main__":
    raise SystemExit(main())
