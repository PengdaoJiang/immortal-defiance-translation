from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

BASE = Path(r".\build\cli-construction\m3-effective-consumer-successor-20261011-ex\job-01\build\candidate-combination")
OUT = Path(__file__).resolve().parent
EXPECTED_LOCK_SHA256 = "201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182"
EXPECTED_TSV_SHA256 = "CDFF0A8C181B4FE5B025963B6E240D185EA7236ABA5012BDFC8D87C290011068"
EXPECTED_PAYLOAD_SHA256 = "574F2DAA804451DFCAF4232BEE439CC0A3CB781033D67B0C46ABD391AEF43E23"

CLEAR_MISMATCHES = {
    "NOM-003078": "P明确分别标风妖郡与木妖郡；候选把Wind表项用于木妖郡。",
    "NOM-001674": "P明确分别标罗天北域与罗天南域；候选把Northern Region用于南域。",
    "NOM-002566": "P明确分别标金关Metal Trial与土关Earth Trial；候选把Metal Trial用于土关。",
    "NOM-003081": "P明确分别标第五座与第四座仙府；候选把fifth用于第四座。",
    "NOM-003084": "P明确分别标云妖郡Commandery与云妖塔Tower；候选把Commandery用于塔。",
    "NOM-003289": "P明确分别标苏山Mount Su与苏山寺Mount Su Temple；C实际用法也区分寺钟与山墓。",
}
LITERARY_FOLLOWUPS = {
    "NOM-000690": "P列长短式与帝国类名，C记录Dishan/the Dishan Empire实际用法；本筛查不裁短式能否作该项主选。",
    "NOM-000716": "P与C均称Cloudspan Peak/Mount Cloudspan为同一座山，两个NOM仍须按既裁的对象与名称范围处理；本筛查不裁别名优先级。",
    "NOM-002792": "候选采用Rear Mountain短式；C记录该对象在部分实际用法中的短式及全式。本筛查不裁短式是否可作此项主选。",
}
HELD_RAW_MISMATCH = {
    "NOM-003297": "held-single-field-P-confirmation：english_main为空；raw_selected_expression沿用了首项Wu / the state of Wu，而P第二项为Sun / the state of Sun。只报告原始载荷错接，不拆分或批准canonical。",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_file(relative: str, lock_entries: dict, expected: str | None = None) -> dict:
    record = lock_entries.get(relative)
    if record is None:
        raise RuntimeError(f"Required file is absent from output lock: {relative}")
    path = BASE / relative
    actual = sha256(path)
    if actual != record["sha256"].upper():
        raise RuntimeError(f"Locked file hash mismatch: {relative}: {actual} != {record['sha256']}")
    if expected and actual != expected.upper():
        raise RuntimeError(f"Expected input hash mismatch: {relative}: {actual} != {expected}")
    return {"path": relative, "sha256": actual, "bytes": path.stat().st_size}


def locked_copy_for_hash(lock_files: list[dict], digest: str, preferred_prefix: str, preferred_fragment: str | None = None) -> dict:
    candidates = [x for x in lock_files if x["sha256"].upper() == digest.upper()]
    if preferred_fragment:
        narrowed = [x for x in candidates if preferred_fragment.lower() in x["path"].lower()]
        if narrowed:
            candidates = narrowed
    preferred = [x for x in candidates if x["path"].startswith(preferred_prefix)]
    if preferred:
        return preferred[0]
    if candidates:
        return candidates[0]
    raise RuntimeError(f"No locked copy found for sha256 {digest}")


def extract_positioned_forms(verbatim: str) -> tuple[list[str], list[str]]:
    cells = [part.strip() for part in verbatim.strip().split("|")]
    if len(cells) < 3:
        raise RuntimeError(f"Cannot split producer row into cells: {verbatim}")
    id_cell = cells[1] if cells[0] == "" else cells[0]
    english_cell = cells[2] if cells[0] == "" else cells[1]
    ids = re.findall(r"\bNOM-\d{6}\b", id_cell)
    forms = []
    for part in re.split(r"[；;]", english_cell):
        value = part.strip()
        if not value:
            continue
        if re.search(r"[\u3400-\u9fff]", value):
            break
        forms.append(value)
    return ids, forms


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    started_event = json.loads((OUT.parent / "stdout.jsonl").read_text(encoding="utf-8").splitlines()[0])
    if started_event.get("type") != "thread.started" or not started_event.get("thread_id"):
        raise RuntimeError("The host stdout.jsonl has no valid first thread.started identity")
    execution_thread_id = started_event["thread_id"]
    lock_path = BASE / "output-locks.json"
    actual_lock_sha = sha256(lock_path)
    if actual_lock_sha != EXPECTED_LOCK_SHA256:
        raise RuntimeError(f"Candidate root lock changed: {actual_lock_sha} != {EXPECTED_LOCK_SHA256}")

    locks = read_json(lock_path)
    lock_files = locks["files"]
    lock_entries = {x["path"]: x for x in lock_files}
    tsv_lock = verify_file("nomenclature/english-main-selections.tsv", lock_entries, EXPECTED_TSV_SHA256)
    payload_lock = verify_file("materialization/english-main-selections-with-source-payloads.jsonl", lock_entries, EXPECTED_PAYLOAD_SHA256)
    hold_lock = verify_file("materialization/single-field-holds-for-P.jsonl", lock_entries)

    tsv_path = BASE / "nomenclature/english-main-selections.tsv"
    with tsv_path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    selections = {row["item_id"]: row for row in rows}
    if len(rows) != 3355 or len(selections) != len(rows):
        raise RuntimeError(f"Unexpected main selection coverage: rows={len(rows)}, unique={len(selections)}")

    payload_path = BASE / "materialization/english-main-selections-with-source-payloads.jsonl"
    payload_by_id = {}
    p_records = []
    jsonl_count = 0
    for raw in payload_path.open(encoding="utf-8"):
        entry = json.loads(raw)
        jsonl_count += 1
        item_id = entry["item_id"]
        if item_id in payload_by_id:
            raise RuntimeError(f"Duplicate payload item: {item_id}")
        payload_by_id[item_id] = entry
        for source_record in entry.get("source_records", []):
            record = source_record.get("record", {})
            verbatim = record.get("producer_record_verbatim")
            source = record.get("producer_source", {})
            if (
                verbatim
                and verbatim.lstrip().startswith("|")
                and source.get("path")
                and Path(source["path"].replace("\\", "/")).name == "producer.md"
                and source.get("line")
                and source.get("sha256")
            ):
                p_records.append({
                    "item_id": item_id,
                    "record": record,
                    "verbatim": verbatim,
                    "source": source,
                })
    if jsonl_count != len(rows) or set(payload_by_id) != set(selections):
        raise RuntimeError(f"TSV/JSONL coverage mismatch: tsv={len(rows)}, jsonl={jsonl_count}, shared={len(set(payload_by_id) & set(selections))}")

    grouped = {}
    for record in p_records:
        source = record["source"]
        key = (source["path"], str(source["line"]), source["sha256"].upper())
        group = grouped.setdefault(key, {"verbatim": record["verbatim"], "records": {}})
        if group["verbatim"] != record["verbatim"]:
            raise RuntimeError(f"Conflicting verbatim rows under same source locator: {key}")
        group["records"].setdefault(record["item_id"], record)

    shared = []
    for key, group in grouped.items():
        ids, forms = extract_positioned_forms(group["verbatim"])
        if len(ids) > 1:
            shared.append((key, group, ids, forms))
    shared.sort(key=lambda x: (x[0][0], int(x[0][1]), x[0][2]))
    if len(shared) != 10:
        raise RuntimeError(f"Shared multi-object P-row count changed: {len(shared)}")
    if sum(len(x[2]) for x in shared) != 20:
        raise RuntimeError("Expected 20 object positions in the shared P rows")
    for key, group, ids, forms in shared:
        if len(forms) != len(ids):
            raise RuntimeError(f"Unpaired P IDs/forms at {key}: ids={ids}, forms={forms}")

    output_groups = []
    for number, (key, group, ids, forms) in enumerate(shared, 1):
        source_path, source_line, source_sha = key
        first_record = next(iter(group["records"].values()))
        producer_source = first_record["source"]
        p_copy_hint = producer_source.get("effective_copy", "")
        p_copy_rel = p_copy_hint
        if p_copy_rel and p_copy_rel not in lock_entries and p_copy_rel.startswith("evidence/"):
            p_copy_rel = "evidence/streams/EN04/" + p_copy_rel
        p_copy_lock = lock_entries.get(p_copy_rel)
        if p_copy_lock is None or p_copy_lock["sha256"].upper() != source_sha:
            p_copy_lock = locked_copy_for_hash(lock_files, source_sha, "evidence/streams/EN04/evidence/places/", "producer")
            p_copy_rel = p_copy_lock["path"]
        verify_file(p_copy_rel, lock_entries, source_sha)
        p_copy = BASE / p_copy_rel
        p_lines = p_copy.read_text(encoding="utf-8").splitlines()
        line_number = int(source_line)
        if line_number < 1 or line_number > len(p_lines):
            raise RuntimeError(f"P line out of range: {p_copy_rel}:{line_number}")
        if p_lines[line_number - 1].strip() != group["verbatim"].strip():
            raise RuntimeError(f"Locked P line differs from source payload: {p_copy_rel}:{line_number}")

        source_transformed = source_path.replace("/", "__").replace("\\", "__")
        c_expected = "evidence/streams/EN04/evidence/places/" + source_transformed.replace("__producer.md", "__use-review.md")
        c_lock = lock_entries.get(c_expected)
        if c_lock is None:
            c_lock = next((x for x in lock_files if x["path"].startswith("evidence/streams/EN04/evidence/places/") and x["path"].endswith("__use-review.md") and source_transformed.split("__job-")[0] in x["path"]), None)
        if c_lock:
            verify_file(c_lock["path"], lock_entries, c_lock["sha256"])
            c_info = {"path": c_lock["path"], "sha256": c_lock["sha256"].upper()}
        else:
            c_info = None

        items = []
        for position, item_id in enumerate(ids):
            selection = selections.get(item_id)
            payload = payload_by_id.get(item_id)
            source_item = group["records"].get(item_id)
            if selection is None or payload is None or source_item is None:
                items.append({
                    "position": position + 1,
                    "item_id": item_id,
                    "p_form_by_row_position": forms[position],
                    "screen_status": "row_item_not_in_selection_payload",
                })
                continue
            record = source_item["record"]
            disposition = record.get("places_A_item_disposition", {})
            selected = selection["english_main"]
            raw = selection["raw_selected_expression"]
            if item_id in CLEAR_MISMATCHES:
                status = "unambiguous_item_to_P_row_association_mismatch"
                note = CLEAR_MISMATCHES[item_id]
            elif item_id in LITERARY_FOLLOWUPS:
                status = "P_C_A_resolution_needed"
                note = LITERARY_FOLLOWUPS[item_id]
            elif item_id in HELD_RAW_MISMATCH:
                status = "held_raw_expression_association_mismatch"
                note = HELD_RAW_MISMATCH[item_id]
            else:
                status = "positionally_matches_locked_P_row"
                note = ""
            items.append({
                "position": position + 1,
                "item_id": item_id,
                "chinese_label_from_A_disposition": disposition.get("zh_and_parent"),
                "p_form_by_row_position": forms[position],
                "english_main": selected,
                "raw_selected_expression": raw,
                "selection_state": selection["selection_state"],
                "selection_route": selection["selection_route"],
                "selection_locator": selection["selection_locator"],
                "selection_source_sha256": selection["selection_source_sha256"].upper(),
                "rendering_id": selection["rendering_id"],
                "standard_owner_id": selection["standard_owner_id"],
                "conditional_constructions": selection["conditional_constructions"],
                "conditional_limit": selection["conditional_limit"],
                "producer_english_form_field": record.get("english_form"),
                "selected_value_exactly_present_in_locked_P_record": record.get("selected_value_exactly_present_in_locked_P_record"),
                "expression_handling": record.get("expression_handling"),
                "english_main_matches_P_row_position": bool(selected) and selected == forms[position],
                "raw_expression_matches_P_row_position": raw == forms[position],
                "C_line_as_recorded_in_A": disposition.get("C_line"),
                "A_C_opinion_locked": disposition.get("C_opinion_locked"),
                "A_P_location_locked": disposition.get("P_location_locked"),
                "A_disposition": disposition.get("A_disposition"),
                "A_reason_section": disposition.get("A_reason_section"),
                "A_task_id_from_locked_record": disposition.get("A_task_id"),
                "effective_A_path": selection["effective_A_path"],
                "effective_A_sha256": selection["effective_A_sha256"].upper(),
                "screen_status": status,
                "screen_note": note,
            })

        a_path = selections[ids[0]]["effective_A_path"]
        a_sha = selections[ids[0]]["effective_A_sha256"].upper()
        a_copy = locked_copy_for_hash(lock_files, a_sha, "evidence/streams/EN04/evidence/places/", "adjudication.md")
        verify_file(a_copy["path"], lock_entries, a_sha)
        a_info = {
            "effective_path": a_path,
            "sha256": a_sha,
            "locked_copy_path": a_copy["path"],
        }
        group_status = "contains_item_mapping_conflict"
        if any(x.get("screen_status") == "P_C_A_resolution_needed" for x in items):
            group_status = "mapping_conflict_requires_existing_P_C_A_resolution"
        if any(x.get("screen_status") == "held_raw_expression_association_mismatch" for x in items):
            group_status = "held_raw_expression_mismatch_main_blank"
        output_groups.append({
            "group_number": number,
            "P_source_path": source_path,
            "P_source_line": int(source_line),
            "P_source_sha256": source_sha,
            "P_locked_copy_path": p_copy_rel,
            "P_locked_line_verified_exactly": True,
            "P_row_verbatim": group["verbatim"],
            "P_object_ids_in_row_order": ids,
            "P_english_forms_in_row_order": forms,
            "C_related_use_review": c_info,
            "effective_A": a_info,
            "group_screen_status": group_status,
            "items": items,
        })

    all_items = [item for group in output_groups for item in group["items"]]
    nonblank_main_mismatches = [x for x in all_items if x.get("english_main") and not x.get("english_main_matches_P_row_position")]
    clear = [x for x in all_items if x.get("screen_status") == "unambiguous_item_to_P_row_association_mismatch"]
    followups = [x for x in all_items if x.get("screen_status") == "P_C_A_resolution_needed"]
    held = [x for x in all_items if x.get("screen_status") == "held_raw_expression_association_mismatch"]
    metrics = {
        "status": "mechanical scope screen; not literary acceptance",
        "execution_thread_id_from_thread_started": execution_thread_id,
        "candidate_root": str(BASE),
        "output_lock_sha256": actual_lock_sha,
        "input_locks": {
            "english_main_selections_tsv": tsv_lock,
            "english_main_selections_with_source_payloads_jsonl": payload_lock,
            "single_field_holds_for_P_jsonl": hold_lock,
        },
        "scope": {
            "main_selection_rows": len(rows),
            "jsonl_payload_rows": jsonl_count,
            "unique_item_ids": len(selections),
            "items_with_standard_owner_id": sum(bool(x["standard_owner_id"]) for x in rows),
            "items_without_standard_owner_id": sum(not x["standard_owner_id"] for x in rows),
            "P_payload_records_with_verbatim_rows": len(p_records),
            "unique_P_rows_with_verbatim_records": len(grouped),
            "shared_multi_object_P_rows": len(output_groups),
            "object_positions_in_shared_rows": sum(len(x["items"]) for x in output_groups),
            "shared_row_object_positions_with_owner": sum(bool(x.get("standard_owner_id")) for x in all_items),
            "shared_row_object_positions_without_owner": sum(not x.get("standard_owner_id") for x in all_items),
        },
        "findings": {
            "nonblank_english_main_position_mismatches": len(nonblank_main_mismatches),
            "unambiguous_item_to_P_row_association_mismatches": len(clear),
            "items_retained_for_existing_P_C_A_resolution": len(followups),
            "held_raw_expression_association_mismatches_with_main_blank": len(held),
            "P_locked_lines_verified_exactly": sum(bool(x["P_locked_line_verified_exactly"]) for x in output_groups),
        },
        "scope_limits": [
            "筛查仅覆盖主选材料中实际命中的共享多对象P表格行。",
            "不重放单对象P行，不做其他类全库负审。",
            "不决定新英文词形、同指、canonical优先级或条件短式的许可范围。",
            "输出不构成文学P/C/A、验收或M3接受。",
        ],
    }

    jsonl_out = OUT / "shared-producer-row-groups.jsonl"
    with jsonl_out.open("w", encoding="utf-8", newline="\n") as out:
        for group in output_groups:
            out.write(json.dumps(group, ensure_ascii=False, separators=(",", ":")) + "\n")
    (OUT / "screen-metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
