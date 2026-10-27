"""Independent, read-only checks for the isolated EN02 materialization replay."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any


JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
REPLAY = JOB / "build" / "candidate-delivery"
SOURCE_JOB = REPO / "build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-02"
SOURCE_OUT = SOURCE_JOB / "build/candidate-delivery"
ED = REPO / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-03/build/candidate-delivery"


def need(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def relpath(root: Path, value: str) -> Path:
    path = (root / Path(*PurePosixPath(value).parts)).resolve()
    path.relative_to(root.resolve())
    return path


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def read_jsonl_raw(path: Path) -> tuple[list[dict[str, Any]], list[bytes]]:
    raw_lines = path.read_bytes().splitlines()
    return [json.loads(line.decode("utf-8-sig")) for line in raw_lines if line.strip()], raw_lines


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def pointer_parts(pointer: str) -> list[str]:
    return [part.replace("~1", "/").replace("~0", "~") for part in pointer.split("/")[1:]]


def get_pointer(document: Any, pointer: str) -> Any:
    value = document
    for part in pointer_parts(pointer):
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def set_pointer(document: Any, pointer: str, value: Any) -> None:
    parts = pointer_parts(pointer)
    target = document
    for part in parts[:-1]:
        target = target[int(part)] if isinstance(target, list) else target[part]
    if isinstance(target, list):
        target[int(parts[-1])] = value
    else:
        target[parts[-1]] = value


def compare_locks() -> dict[str, Any]:
    source_lock_path = SOURCE_OUT / "handoff-locks.json"
    source_lock = read_json(source_lock_path)
    need(file_sha(source_lock_path) == "0DED6DD9E9A74DFC524C43EC840BF9BB79419869B57E93313660D9803EDBB5BD",
         "source handoff lock hash differs from assigned lock")
    input_lock_path = SOURCE_OUT / "input-locks.json"
    input_lock = read_json(input_lock_path)
    need(file_sha(input_lock_path) == source_lock["input_locks_sha256"], "source input-lock hash mismatch")
    input_errors = []
    for entry in input_lock["inputs"]:
        path = relpath(REPO, entry["path"])
        if not path.is_file():
            input_errors.append(f"missing input: {entry['path']}")
            continue
        if path.stat().st_size != entry["bytes"] or file_sha(path) != entry["sha256"]:
            input_errors.append(f"input differs from lock: {entry['path']}")
    need(not input_errors, "; ".join(input_errors))
    need(len(input_lock["inputs"]) == 72, f"expected 72 locked inputs, got {len(input_lock['inputs'])}")

    source_entries = {row["path"]: row for row in source_lock["output_files"]}
    replay_lock = read_json(REPLAY / "handoff-locks.json")
    replay_entries = {row["path"]: row for row in replay_lock["output_files"]}
    need(len(source_entries) == 74 and len(replay_entries) == 74, "output lock count is not 74")
    need(source_entries == replay_entries, "isolated replay output lock entries differ from assigned output lock")
    source_errors, replay_errors = [], []
    for rel, entry in source_entries.items():
        source_path = relpath(SOURCE_OUT, rel)
        replay_path = relpath(REPLAY, rel)
        if not source_path.is_file():
            source_errors.append(f"source output missing: {rel}")
            continue
        if source_path.stat().st_size != entry["bytes"] or file_sha(source_path) != entry["sha256"]:
            source_errors.append(f"source output differs from lock: {rel}")
        if not replay_path.is_file():
            replay_errors.append(f"replay output missing: {rel}")
            continue
        if replay_path.stat().st_size != entry["bytes"] or file_sha(replay_path) != entry["sha256"]:
            replay_errors.append(f"isolated replay differs from lock: {rel}")
    need(not source_errors, "; ".join(source_errors))
    need(not replay_errors, "; ".join(replay_errors))

    expected_source_files = set(source_entries) | {"handoff-locks.json"}
    source_files = {
        path.relative_to(SOURCE_OUT).as_posix()
        for path in SOURCE_OUT.rglob("*")
        if path.is_file()
    }
    replay_files = {
        path.relative_to(REPLAY).as_posix()
        for path in REPLAY.rglob("*")
        if path.is_file()
    }
    need(source_files == expected_source_files, "source delivery has unlisted or missing files")
    need(replay_files == expected_source_files, "replay delivery has unlisted or missing files")

    source_script = SOURCE_JOB / "build/materialize_stream.py"
    replay_script = JOB / "build/materialize_stream.py"
    need(file_sha(source_script) == source_lock["reproducer"]["sha256"], "source reproducer differs from lock")
    need(source_script.stat().st_size == source_lock["reproducer"]["bytes"], "source reproducer byte count differs")
    need(file_sha(replay_script) == file_sha(source_script), "isolated reproducer is not byte-identical")
    need(replay_lock["input_locks_sha256"] == source_lock["input_locks_sha256"], "replay input-lock hash differs")
    need(replay_lock["reproducer"]["sha256"] == source_lock["reproducer"]["sha256"], "replay reproducer content hash differs")
    need(replay_lock["reproducer"]["path"] != source_lock["reproducer"]["path"],
         "isolated lock unexpectedly names the original writer location")
    normalized_replay_lock = json.loads(json.dumps(replay_lock))
    normalized_replay_lock["reproducer"]["path"] = source_lock["reproducer"]["path"]
    need(normalized_replay_lock == source_lock,
         "isolated handoff lock differs beyond the expected local reproducer path")
    return {
        "input_count": len(input_lock["inputs"]),
        "locked_output_count": len(source_entries),
        "source_delivery_file_count": len(source_files),
        "replay_delivery_file_count": len(replay_files),
        "source_handoff_lock_sha256": file_sha(source_lock_path),
        "input_locks_sha256": file_sha(input_lock_path),
        "reproducer_sha256": file_sha(source_script),
        "isolated_replay_lock_sha256": file_sha(REPLAY / "handoff-locks.json"),
        "source_reproducer_path": source_lock["reproducer"]["path"],
        "isolated_reproducer_path": replay_lock["reproducer"]["path"],
    }


def check_main_values_and_gaps() -> dict[str, Any]:
    selected = read_tsv(REPLAY / "candidate/nomenclature/selected-main-values.tsv")
    ed_selected = read_tsv(ED / "candidate/nomenclature/english-selection-projection.tsv")
    selected_by_id = {row["item_id"]: row for row in selected}
    ed_by_id = {row["item_id"]: row for row in ed_selected}
    need(len(selected) == len(selected_by_id) == 687, "selected main-value scope/count mismatch")
    need(Counter(row["package"] for row in selected) == Counter({"species": 106, "abilities": 171, "artifacts": 316, "0079": 94}),
         "selected package counts differ")
    need(set(selected_by_id) == set(ed_by_id) & set(selected_by_id), "selected ids not present in ED projection")

    checked_source_hashes: dict[str, str] = {}
    changed = []
    for row in selected:
        item_id = row["item_id"]
        ed_row = ed_by_id[item_id]
        need(row["english_main_before_ED_local_overlay"] == ed_row["english_main"],
             f"pre-overlay value mismatch against ED for {item_id}")
        for path_key, hash_key in (
            ("selection_source_path", "selection_source_sha256"),
            ("effective_value_source_path", "effective_value_source_sha256"),
            ("effective_A_path", "effective_A_sha256"),
            ("package_chain_A_path", "package_chain_A_sha256"),
        ):
            path_text, expected = row.get(path_key, ""), row.get(hash_key, "")
            if not path_text or not expected:
                continue
            if path_text not in checked_source_hashes:
                path = relpath(REPO, path_text)
                need(path.is_file(), f"selected-value source missing for {item_id}: {path_text}")
                checked_source_hashes[path_text] = file_sha(path)
            need(checked_source_hashes[path_text] == expected.upper(),
                 f"selected-value provenance hash mismatch for {item_id}: {path_text}")
        if row["english_main_after_locked_A"] != ed_row["english_main"]:
            changed.append((item_id, ed_row["english_main"], row["english_main_after_locked_A"]))
    need(changed == [("NOM-001107", "Thunder-Slaying Mirror", "Mirror of Deadly Thunder")],
         f"unexpected post-ED main-value changes: {changed}")
    delta = read_json(relpath(REPO, "build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-01/local-delta.json"))
    final_row = next(op for op in delta["operations"] if op.get("operation_id") == "R1-final-row")
    need(final_row["item_id"] == "NOM-001107" and "**Mirror of Deadly Thunder**" in final_row["new"],
         "NOM-001107 after-value is not supported by its exact locked local-A row")

    linkage = read_tsv(REPLAY / "candidate/nomenclature/rendering-linkage.tsv")
    gaps = [row for row in linkage if row["linkage_gap_in_ED"].lower() == "true"]
    additions = read_jsonl(REPLAY / "candidate/nomenclature/rendering-additions.jsonl")
    gap_ids = {row["item_id"] for row in gaps}
    addition_ids = {row["item_id"] for row in additions}
    need(len(linkage) == 687 and len(gaps) == 548 and len(additions) == 548, "rendering-gap scope/count mismatch")
    need(len(addition_ids) == 548 and addition_ids == gap_ids, "local rendering additions differ from exact gap set")
    need(Counter(row["package"] for row in gaps) == Counter({"species": 99, "abilities": 167, "artifacts": 282}),
         "rendering-gap package counts differ")
    rejected = [row for row in gaps if row["existing_exact_rendering_ids"]]
    need(len(rejected) == 4 and all(row["existing_exact_rendering_statuses"] == "rejected" for row in rejected),
         "the four exact-form rejected rows are not included exactly once within the 548 gaps")
    need(len({row["local_rendering_ref"] for row in additions}) == 548, "local rendering references are not unique")
    need(all(row["local_rendering_ref"].startswith("LOCAL-EN-JOB02-") for row in additions),
         "a local rendering reference has an unexpected namespace")
    need(all(row["english_form_after"] == selected_by_id[row["item_id"]]["english_main_after_locked_A"] for row in additions),
         "a local rendering addition does not use the exact selected main value")
    return {
        "selected_main_values": len(selected),
        "selected_package_counts": dict(Counter(row["package"] for row in selected)),
        "selected_provenance_files_hashed": len(checked_source_hashes),
        "only_post_ED_value_change": changed[0],
        "linkage_rows": len(linkage),
        "rendering_gaps_and_local_refs": len(gaps),
        "gap_package_counts": dict(Counter(row["package"] for row in gaps)),
        "rejected_exact_form_rows_included_within_gaps": len(rejected),
    }


def check_forms_precedents_owners_and_0079() -> dict[str, Any]:
    forms = read_tsv(REPLAY / "candidate/nomenclature/form-source-projection.tsv")
    form_after = read_jsonl(REPLAY / "candidate/nomenclature/form-after-values.jsonl")
    expected_form_ids = {
        "FORM-000021", "FORM-000388", "FORM-000402", "FORM-000407", "FORM-000502",
        "FORM-000522", "FORM-000523", "FORM-000530", "FORM-000531",
    }
    need(len(forms) == 170, f"target FORM row count differs: {len(forms)}")
    need(len(form_after) == 9 and {row["form_id"] for row in form_after} == expected_form_ids,
         "the nine exact FORM after-value records differ")
    for row in form_after:
        source = relpath(REPO, row["P_source_path"])
        need(file_sha(source) == row["P_source_sha256"], f"FORM source hash differs: {row['form_id']}")
        lines = source.read_text(encoding="utf-8-sig").splitlines()
        line_no = int(row["P_source_line"])
        need(1 <= line_no <= len(lines), f"FORM source line out of range: {row['form_id']}")
        values = row.get("english_forms_as_written")
        if values is None:
            values = [row.get("english_after_as_written", "")]
        value_is_operation_after = False
        if row.get("P_source_text") is not None:
            need(lines[line_no - 1] == row["P_source_text"], f"FORM exact source line differs: {row['form_id']}")
            source_text = row["P_source_text"]
            if row.get("P_delta_operation") is not None:
                delta_path = relpath(REPO, row["P_delta_path"])
                need(file_sha(delta_path) == row["P_delta_sha256"], f"FORM local-delta hash differs: {row['form_id']}")
                delta_text = row["P_delta_operation"].get("new", row["P_delta_operation"].get("new_exact", ""))
                need(all(value in delta_text for value in values),
                     f"FORM local-delta after-value differs: {row['form_id']}")
                value_is_operation_after = True
        else:
            operation = row["P_after_operation"]
            need(operation["path"] == row["P_source_path"] and operation["line_number"] == line_no,
                 f"FORM P operation locator differs: {row['form_id']}")
            source_doc = json.loads(lines[line_no - 1])
            need(source_doc.get("item_id") == row["item_id"]
                 and get_pointer(source_doc, operation["field"]) == operation["old"]
                 and operation["new"] == values[0],
                 f"FORM exact P operation value differs: {row['form_id']}")
            source_text = lines[line_no - 1]
            value_is_operation_after = True
        if row["form_id"] in {"FORM-000530", "FORM-000531"}:
            retained = row["P_retained_value_record"]
            need(values == [retained["value"]], f"{row['form_id']} retained FORM value differs")
        need(values, f"FORM after-value is empty: {row['form_id']}")
        if row.get("P_source_text") is not None and not value_is_operation_after:
            need(all(value in source_text for value in values),
                 f"FORM after-value not present in exact source record: {row['form_id']}")
    form_values = {
        row["form_id"]: row.get("english_after_as_written", row.get("english_forms_as_written"))
        for row in form_after
    }
    need(form_values["FORM-000530"] == "Ordeal of the Flesh", "FORM-000530 value changed")
    need(form_values["FORM-000531"] == "Ordeal of the Bones", "FORM-000531 value changed")

    precedent = read_tsv(REPLAY / "candidate/nomenclature/precedent-item-index.tsv")
    missing_enpr = [row for row in precedent if not row["existing_ENPR_ids"]]
    need(len(precedent) == 687 and len(missing_enpr) == 415, "ENPR absence count differs")
    owners = read_tsv(REPLAY / "candidate/termbase/owner-projection.tsv")
    missing_owner = [
        row for row in owners
        if not row["current_M2_owner_id"] and not row["inherited_0079_candidate_owner_id"]
    ]
    need(len(owners) == 687 and len(missing_owner) == 399, "owner absence count differs")
    proposed_renderings = read_jsonl(REPLAY / "candidate/packages/0079/proposed-rendering-rows-before-late-A.jsonl")
    owner_map = read_tsv(REPLAY / "candidate/termbase/0079-inherited-owner-id-map.tsv")
    actual_uses = read_jsonl(REPLAY / "candidate/packages/0079/actual-use-after-realms-A.jsonl")
    effective_items = read_jsonl(REPLAY / "candidate/packages/0079/effective-items-after-realms-A.jsonl")
    need(len(proposed_renderings) == 84, "inherited 0079 proposed REND count differs")
    need(len(owner_map) == 28, "inherited 0079 owner-map count differs")
    need(len(effective_items) == 94 and len(actual_uses) == 9666, "0079 item/use projection counts differ")
    before_items = read_jsonl(REPLAY / "candidate/packages/0079/effective-items-before-late-A.jsonl")
    row952_before = next(row for row in before_items if row["item_id"] == "NOM-000952")
    row952_after = next(row for row in effective_items if row["item_id"] == "NOM-000952")
    need("use_policy" not in row952_after["current_literary_record"],
         "NOM-000952 received an item-level use_policy field")
    before_policy_masks = [row for row in row952_before["pending_field_masks"] if row["field"] == "use_policy"]
    after_policy_masks = [row for row in row952_after["pending_field_masks"] if row["field"] == "use_policy"]
    need(len(before_policy_masks) == len(after_policy_masks) == 1 and before_policy_masks == after_policy_masks,
         "NOM-000952 historical pending use_policy mask was removed or altered")
    return {
        "target_form_rows": len(forms),
        "exact_form_after_values": len(form_after),
        "FORM-000530": form_values["FORM-000530"],
        "FORM-000531": form_values["FORM-000531"],
        "missing_ENPR_rows": len(missing_enpr),
        "missing_owner_rows": len(missing_owner),
        "0079_existing_proposed_REND_rows": len(proposed_renderings),
        "0079_inherited_owner_map_rows": len(owner_map),
        "0079_item_rows": len(effective_items),
        "0079_actual_use_rows": len(actual_uses),
        "NOM-000952_item_use_policy": "absent; original pending mask preserved",
    }


def check_realms_operations_mirrors_and_uses() -> dict[str, Any]:
    p_doc = read_json(REPLAY / "candidate/source-payloads/realms-two-roots-P-operations/precise-operations.json")
    p_projection = read_json(REPLAY / "candidate/source-payloads/realms-two-roots-P-projection/successor-spec.json")
    p_uses, p_use_raw = read_jsonl_raw(REPLAY / "candidate/source-payloads/realms-two-roots-P-affected-uses/affected-uses.jsonl")
    c_doc = read_json(REPLAY / "candidate/source-payloads/realms-two-roots-C-dispositions/C-decisions.json")
    a_doc = read_json(REPLAY / "candidate/source-payloads/realms-two-roots-A-index/disposition-index.json")
    summary = read_jsonl(REPLAY / "candidate/materialization/realms-A-after-operations-mirrors-uses.jsonl")

    need((len(p_doc["operations"]), len(p_doc["projection_addresses"]), len(p_uses)) == (32, 25, 81),
         "locked P scope is not 32/25/81")
    need((len(a_doc["operations"]), len(a_doc["projection_addresses"]), len(a_doc["uses"])) == (32, 25, 81),
         "locked A scope is not 32/25/81")
    need((len(c_doc["operation_decisions"]), len(c_doc["projection_decisions"]), len(c_doc["use_decisions"])) == (32, 25, 81),
         "locked C scope is not 32/25/81")
    by_type = Counter(row["record_type"] for row in summary)
    need(by_type == Counter({
        "canonical-operation": 32,
        "projection-mirror": 25,
        "actual-use-after": 69,
        "actual-use-overlay-after": 4,
        "inherited-route-reason-after": 8,
    }), f"materialized summary types differ: {by_type}")

    # Rebuild the exact expected source JSONL documents in memory and compare the
    # complete local copies; this reads the P inputs independently of the writer.
    op_lines: dict[str, list[str]] = {}
    op_docs: dict[tuple[str, int], dict[str, Any]] = {}
    for index, p_op in enumerate(p_doc["operations"]):
        a_op = a_doc["operations"][index]
        need(a_op["P_pointer"] == f"/operations/{index}", f"operation {index + 1} A pointer differs")
        c_index = int(a_op["C_pointer"].rsplit("/", 1)[1])
        c_op = c_doc["operation_decisions"][c_index]
        need(c_op["operation"] == p_op["operation"] and c_op["reviewed_new"] == p_op["new"],
             f"operation {index + 1} P/C link differs")
        need(a_op["new_utf8_sha256"] == sha(p_op["new"].encode("utf-8")),
             f"operation {index + 1} A/P after-value hash differs")
        need(p_op["old_utf8_sha256"] == sha(p_op["old"].encode("utf-8")),
             f"operation {index + 1} P old-value hash differs")
        source = relpath(REPO, p_op["path"])
        need(file_sha(source) == p_op["file_sha256"], f"operation source file hash differs: {p_op['path']}")
        if p_op["path"] not in op_lines:
            op_lines[p_op["path"]] = source.read_text(encoding="utf-8").splitlines(keepends=True)
        line_no = int(p_op["line_number"])
        key = (p_op["path"], line_no)
        if key not in op_docs:
            op_docs[key] = json.loads(op_lines[p_op["path"]][line_no - 1].rstrip("\r\n"))
        document = op_docs[key]
        selector = p_op.get("selector", {})
        if selector.get("item_id"):
            need(document.get("item_id") == selector["item_id"], f"operation {index + 1} item selector differs")
        if selector.get("record") == "routing_manifest":
            need(document.get("record") == "routing_manifest", f"operation {index + 1} route-manifest selector differs")
            exception_index = int(p_op["field"].split("/")[2])
            need(document["local_exceptions"][exception_index]["filter_ordinal"] == selector["filter_ordinal"],
                 f"operation {index + 1} route ordinal selector differs")
        if selector.get("overlay_id"):
            need(document.get("overlay_id") == selector["overlay_id"], f"operation {index + 1} overlay selector differs")
        need(get_pointer(document, p_op["field"]) == p_op["old"], f"operation {index + 1} exact old value differs")
        set_pointer(document, p_op["field"], p_op["new"])

    op_output_paths = {}
    for source_rel, lines in op_lines.items():
        changed = sorted((line_no, doc) for (path, line_no), doc in op_docs.items() if path == source_rel)
        for line_no, document in changed:
            original = lines[line_no - 1]
            eol = "\r\n" if original.endswith("\r\n") else "\n" if original.endswith("\n") else ""
            lines[line_no - 1] = json.dumps(document, ensure_ascii=False, separators=(",", ":")) + eol
        source_path = Path(source_rel)
        output_rel = f"candidate/packages/0079/realms-source-after-A/{source_path.stem}-after-realms-A{source_path.suffix}"
        need((REPLAY / output_rel).read_bytes() == "".join(lines).encode("utf-8"),
             f"full local source copy differs after exact operations: {source_rel}")
        op_output_paths[source_rel] = output_rel
    op_summary = {row["A_record"]["operation"]: row for row in summary if row["record_type"] == "canonical-operation"}
    need(set(op_summary) == set(range(1, 33)), "canonical operation summary coverage differs")
    for index, (p_op, a_op) in enumerate(zip(p_doc["operations"], a_doc["operations"]), 1):
        row = op_summary[index]
        need(row["A_record"] == a_op and row["P_after_operation"] == p_op,
             f"operation {index} summary does not retain complete P/A records")
        need(row["job_local_P_source_copy"] == op_output_paths[p_op["path"]],
             f"operation {index} points to the wrong local P copy")
    item_operations = sum(bool(row.get("selector", {}).get("item_id")) for row in p_doc["operations"])
    route_operations = sum(row.get("selector", {}).get("record") == "routing_manifest" for row in p_doc["operations"])
    overlay_operations = sum(bool(row.get("selector", {}).get("overlay_id")) for row in p_doc["operations"])
    need((item_operations, route_operations, overlay_operations) == (20, 8, 4),
         "source operations do not split into 20 item, 8 route-reason, and 4 R06-unit edits")

    # Validate all 25 same-operation mirrors against each exact source object/line.
    mirror_output_paths: dict[str, str] = {}
    json_docs: dict[str, Any] = {}
    text_edits: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
    for index, p_mirror in enumerate(p_doc["projection_addresses"]):
        a_mirror = a_doc["projection_addresses"][index]
        need(a_mirror["P_pointer"] == f"/projection_addresses/{index}", f"projection {index + 1} A pointer differs")
        c_index = int(a_mirror["C_pointer"].rsplit("/", 1)[1])
        c_mirror = c_doc["projection_decisions"][c_index]
        need(c_mirror["of_operation"] == p_mirror["of_operation"], f"projection {index + 1} P/C operation link differs")
        need(a_mirror["destination_path"] == p_mirror["path"], f"projection {index + 1} A/P path differs")
        source = relpath(REPO, p_mirror["path"])
        need(file_sha(source) == p_mirror["file_sha256"], f"projection source hash differs: {p_mirror['path']}")
        if "new" in p_mirror:
            if p_mirror["path"] not in json_docs:
                json_docs[p_mirror["path"]] = read_json(source)
            document = json_docs[p_mirror["path"]]
            selector_id = p_mirror.get("selector", {}).get("item_id")
            field_parts = pointer_parts(p_mirror["field"])
            if len(field_parts) > 2 and field_parts[0] == "item_records":
                if not selector_id:
                    canonical = next(
                        op for op in p_doc["operations"]
                        if int(op["operation"]) == int(p_mirror["of_operation"])
                    )
                    selector_id = canonical.get("selector", {}).get("item_id")
                target = get_pointer(document, "/item_records/" + field_parts[1])
                need(target.get("item_id") == selector_id, f"projection {index + 1} JSON selector differs")
            need(get_pointer(document, p_mirror["field"]) == p_mirror["old"],
                 f"projection {index + 1} exact old JSON value differs")
            set_pointer(document, p_mirror["field"], p_mirror["new"])
        else:
            lines = source.read_bytes().decode("utf-8").splitlines(keepends=True)
            line_no = int(p_mirror["line_number"])
            need(lines[line_no - 1].rstrip("\r\n") == p_mirror["old_line"],
                 f"projection {index + 1} exact old text line differs")
            text_edits[p_mirror["path"]].append((line_no, p_mirror["old_line"], p_mirror["new_line"]))

    for source_rel, document in json_docs.items():
        stem = Path(source_rel).stem
        output_rel = f"candidate/packages/0079/projection-mirrors/{stem}-after-realms-A.json"
        need(read_json(REPLAY / output_rel) == document, f"full JSON mirror differs: {source_rel}")
        mirror_output_paths[source_rel] = output_rel
    for source_rel, edits in text_edits.items():
        raw_lines = relpath(REPO, source_rel).read_bytes().decode("utf-8").splitlines(keepends=True)
        for line_no, old_line, new_line in edits:
            original = raw_lines[line_no - 1]
            need(original.rstrip("\r\n") == old_line, f"text mirror source changed before output: {source_rel}:{line_no}")
            eol = "\r\n" if original.endswith("\r\n") else "\n" if original.endswith("\n") else ""
            raw_lines[line_no - 1] = new_line + eol
        stem, suffix = Path(source_rel).stem, Path(source_rel).suffix
        output_rel = f"candidate/packages/0079/projection-mirrors/{stem}-after-realms-A{suffix}"
        need((REPLAY / output_rel).read_bytes() == "".join(raw_lines).encode("utf-8"),
             f"full text mirror differs: {source_rel}")
        mirror_output_paths[source_rel] = output_rel
    mirror_summary = {
        row["A_record"]["projection_address"]: row
        for row in summary if row["record_type"] == "projection-mirror"
    }
    need(set(mirror_summary) == set(range(1, 26)), "projection summary coverage differs")
    for index, (p_mirror, a_mirror) in enumerate(zip(p_doc["projection_addresses"], a_doc["projection_addresses"]), 1):
        row = mirror_summary[index]
        need(row["A_record"] == a_mirror and row["P_after_projection"] == p_mirror,
             f"projection {index} summary does not retain complete P/A records")
        need(row["job_local_projection_copy"] == mirror_output_paths[p_mirror["path"]],
             f"projection {index} points to the wrong local copy")

    # Check complete use-chain records, the three join classes, and every actual
    # affected output value. The 9,666-row ED reader/use projection must stay intact.
    c_uses = c_doc["use_decisions"]
    need(len(summary) == 138, f"realms output summary row count differs: {len(summary)}")
    use_summary: dict[int, dict[str, Any]] = {}
    for row in summary:
        if row["record_type"] in {"actual-use-after", "actual-use-overlay-after", "inherited-route-reason-after"}:
            use_summary[row["A_record"]["affected_record"]] = row
    need(len(use_summary) == 81, "not all 81 A use dispositions appear in local output")
    base_count = overlay_count = route_count = 0
    for index, (p_use, a_use) in enumerate(zip(p_uses, a_doc["uses"]), 1):
        line_no = int(a_use["P_jsonl_line"])
        raw = p_use_raw[line_no - 1].rstrip(b"\r\n")
        need(sha(raw) == a_use["P_record_utf8_sha256"].upper(), f"use {index} P line hash differs")
        need(p_uses[line_no - 1] == p_use, f"use {index} P line selector differs")
        c_index = int(a_use["C_pointer"].rsplit("/", 1)[1])
        c_use = c_uses[c_index]
        need(c_use["affected_record"] == a_use["affected_record"]
             and line_no == index,
             f"use {index} C/A/P affected-record link differs")
        out = use_summary[index]
        need(out["A_record"] == a_use and out["P_after_use"] == p_use,
             f"use {index} summary omitted or changed its exact P/A record")
        if p_use.get("base_assignment"):
            base_count += 1
            need(out["record_type"] == "actual-use-after", f"use {index} base join type differs")
            base = p_use["base_assignment"]
            need(out["base_source_record_index"] == int(base["line_number"]) and out["item_id"] == p_use["item_id"],
                 f"use {index} base exact source/item join differs")
            need(out["english_after"] == p_use.get("new_selected_name")
                 and out["english_unit_after"] == p_use.get("english_unit")
                 and out["preserve_conditions"] == p_use.get("preserve"),
                 f"use {index} base English unit/limits differ")
        elif p_use.get("record") == "literary_use_overlay":
            overlay_count += 1
            need(out["record_type"] == "actual-use-overlay-after", f"use {index} overlay join type differs")
            effective = out["effective_base_use_record"]
            source_anchor = effective["exact_use_record"]["source_anchor"]
            source_span = [effective["exact_use_record"]["span_start"], effective["exact_use_record"]["span_end"]]
            need(source_anchor == p_use["source_anchor"] and source_span == p_use["source_span"]
                 and effective["exact_use_record"]["surface"] == p_use["source_surface"],
                 f"use {index} overlay anchor/span/item join differs")
            need(out["english_after"] is None and out["english_unit_after"] == p_use["english_unit"]
                 and out["preserve_conditions"] == p_use.get("preserve"),
                 f"use {index} overlay value/limits differ")
        else:
            route_count += 1
            need(out["record_type"] == "inherited-route-reason-after", f"use {index} reason-only type differs")
            need(out["base_route_after"] == p_use["base_route"] and out["reason_after"] == p_use["reason"],
                 f"use {index} inherited route/ordinal changed")
            need(out["english_route_disposition"] == "inherit exact route and ordinal; P/A state no English-unit replacement",
                 f"use {index} invented an English phrase")
    need((base_count, overlay_count, route_count) == (69, 4, 8),
         f"use classes differ: {(base_count, overlay_count, route_count)}")

    actual_before = read_jsonl(ED / "candidate/materialization/0079-actual-use-projection.jsonl")
    actual_after = read_jsonl(REPLAY / "candidate/packages/0079/actual-use-after-realms-A.jsonl")
    base_by_key = {(int(row["source_record_index"]), row["item_id"]): row for row in actual_before}
    after_by_key = {(int(row["source_record_index"]), row["item_id"]): row for row in actual_after}
    need(len(base_by_key) == len(after_by_key) == 9666 and set(base_by_key) == set(after_by_key),
         "0079 actual-use projection key coverage differs")
    need(all(base_by_key[key] == after_by_key[key] for key in base_by_key),
         "a 0079 actual-use/reader-status projection field changed")

    uses952 = [row for row in summary if row["record_type"] in {
        "actual-use-after", "actual-use-overlay-after", "inherited-route-reason-after"
    } and row["P_after_use"].get("item_id") == "NOM-000952"]
    need(len(uses952) == 13, f"NOM-000952 exact use dispositions differ: {len(uses952)}")
    a_unclosed = [
        row for row in a_doc["unclosed_or_outside"]
        if row.get("anchor") == "SU-000383-P0077"
    ]
    need(len(a_unclosed) == 1 and a_unclosed[0]["disposition"] == "inherit-bounded-unresolved"
         and "结期" in a_unclosed[0]["limit"] and "Jie Stage" in a_unclosed[0]["limit"],
         "SU-000383-P0077 bounded unresolved limit was not retained")

    overlays = {
        row["P_after_use"]["overlay_id"]: row
        for row in summary if row["record_type"] == "actual-use-overlay-after"
    }
    need(set(overlays) == {"R06-ORD-140", "R06-ORD-141", "R06-ORD-142", "R06-ORD-143"},
         "R06 overlay set differs")
    expected_units = {
        "R06-ORD-140": "original spirits at or below the level of five Profound Ordeals",
        "R06-ORD-141": "original spirits at or below the level of five Profound Ordeals",
        "R06-ORD-142": "original spirits of cultivators at or above the level of five Profound Ordeals",
        "R06-ORD-143": "there were not enough original spirits of Profound-Ordeal cultivators",
    }
    for overlay_id, row in overlays.items():
        p_use = row["P_after_use"]
        need(p_use["english_unit"] == expected_units[overlay_id], f"{overlay_id} English unit differs")
    need("九个" in overlays["R06-ORD-141"]["P_after_use"]["source_context_excerpt"],
         "R06 nine-spirit context was lost")
    need("七个" in overlays["R06-ORD-142"]["P_after_use"]["source_context_excerpt"],
         "R06 seven-spirit context was lost")
    need("一个空劫初期的元神" in overlays["R06-ORD-143"]["P_after_use"]["source_context_excerpt"],
         "R06 one-gift context was lost")
    return {
        "canonical_operations": 32,
        "operation_sources": len(op_output_paths),
        "source_operation_split": {"item_fields": item_operations, "route_reasons": route_operations, "R06_english_units": overlay_operations},
        "projection_mirrors": 25,
        "projection_source_files": len(mirror_output_paths),
        "use_dispositions": 81,
        "use_join_split": {"base": base_count, "R06_overlays": overlay_count, "reason_only": route_count},
        "0079_actual_use_records_object_equal_to_ED": len(actual_after),
        "NOM-000952_exact_use_dispositions": len(uses952),
        "NOM-000952_item_level_use_policy_after_value": "none",
        "SU-000383-P0077": "bounded unresolved retained",
        "R06_units": expected_units,
        "R06_nine_seven_one_contexts": "retained in exact P records",
    }


def check_carrier_spans() -> dict[str, Any]:
    spirit = read_json(REPLAY / "candidate/source-payloads/spirit-interfaces-A-index/adoption-index.json")
    conscience = read_json(REPLAY / "candidate/source-payloads/consciousness-spirit-A-index/adoption-index.json")
    operations = []
    for row in spirit["operations"]:
        operations.append(("spirit-shared-root", row, row["exact_P_operation"], "old", "new",
                           "span_start_utf8_byte_0based", "span_end_utf8_byte_0based",
                           "data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adjudication.md",
                           "1DDB0EC4B60A58C8B3E47358CCA166E4CC6EC60A75F04C177ED6DC69AAC6A7A5"))
    for row in conscience["adopted_operations"]:
        operations.append(("consciousness-spirit", row, row["producer_operation"], "old_english", "new_english",
                           "old_english_span_start_utf8_byte_0based", "old_english_span_end_utf8_byte_0based",
                           "data/nomenclature/batches/attempts/M3-consciousness-spirit-two-spans-20261011-final/adjudication.md",
                           "BB799F11924CA61BEF0E8D8182DDD5E27943EA69FF4DC8AF88B8158695DFA3B2"))
    need(len(operations) == 9, f"expected nine A-governed carrier spans, got {len(operations)}")
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for stream, _a_row, p, old_key, new_key, start_key, end_key, _a_path, _a_sha in operations:
        groups[p["source_path"]].append({
            "stream": stream, "p": p, "old": p[old_key], "new": p[new_key],
            "start": int(p[start_key]), "end": int(p[end_key]),
        })
    need(len(groups) == 5, f"expected five independent carrier source files, got {len(groups)}")
    expected_outputs = set()
    applied = {}
    for source_rel, spans in groups.items():
        source = relpath(REPO, source_rel)
        raw = source.read_bytes()
        expected_hashes = {span["p"]["source_sha256"] for span in spans}
        need(len(expected_hashes) == 1 and sha(raw) in expected_hashes, f"carrier source lock differs: {source_rel}")
        line_list = raw.splitlines()
        for span in spans:
            p = span["p"]
            line_no = int(p["line_1based"])
            need(1 <= line_no <= len(line_list), f"carrier source line out of range: {source_rel}:{line_no}")
            line = line_list[line_no - 1]
            need(sha(line) == p["source_line_sha256_utf8_no_eol"].upper()
                 and line.decode("utf-8") == p["source_line_exact"],
                 f"carrier exact P source line differs: {source_rel}:{line_no}")
            need(raw[span["start"]:span["end"]] == span["old"].encode("utf-8"),
                 f"carrier old byte span differs: {source_rel}:{p.get('op_id')}")
            need(raw.count(b"\n", 0, span["start"]) + 1 == line_no,
                 f"carrier byte span is outside exact source line: {source_rel}:{p.get('op_id')}")
        spans.sort(key=lambda value: value["start"])
        need(all(spans[i]["end"] <= spans[i + 1]["start"] for i in range(len(spans) - 1)),
             f"carrier spans overlap: {source_rel}")
        expected = bytearray(raw)
        for span in reversed(spans):
            expected[span["start"]:span["end"]] = span["new"].encode("utf-8")
        source_hash = next(iter(expected_hashes))
        source_path = Path(source_rel)
        output_name = f"{source_path.stem}-{source_hash[:10].lower()}{source_path.suffix}"
        stream_tag = "-".join(sorted({span["stream"] for span in spans}))
        output_rel = f"candidate/source-payloads/{stream_tag}-after-A/{output_name}"
        expected_outputs.add(output_rel)
        need((REPLAY / output_rel).read_bytes() == bytes(expected),
             f"local carrier differs outside/inside exact A spans: {source_rel}")
        applied[source_rel] = output_rel
    need(len(expected_outputs) == 5, "same-basename carrier copies collided")

    applied_records = [
        row for row in read_jsonl(REPLAY / "candidate/materialization/local-A-after-values.jsonl")
        if row.get("record_type") == "exact-A-after-carrier-span-applied"
    ]
    need(len(applied_records) == 9, f"local output after-span record count differs: {len(applied_records)}")
    by_id = {row["A_operation_id"]: row for row in applied_records}
    need(len(by_id) == 9, "carrier A operation IDs are not unique")
    for stream, a_row, p, old_key, new_key, start_key, end_key, a_path, a_sha in operations:
        op_id = a_row.get("op_id")
        if not op_id:
            op_id = a_row["producer_operation"]["op_id"]
        rec = by_id[op_id]
        source_rel = p["source_path"]
        need(rec["stream"] == stream and rec["P_source_path"] == source_rel
             and rec["P_source_sha256"] == p["source_sha256"]
             and rec["P_line_1based"] == p["line_1based"]
             and rec["span_start_utf8_byte_0based"] == p[start_key]
             and rec["span_end_utf8_byte_0based"] == p[end_key]
             and rec["old_after_source"] == p[old_key]
             and rec["new_after_A"] == p[new_key]
             and rec["A_path"] == a_path and rec["A_sha256"] == a_sha
             and rec["materialized_source_payload"] == applied[source_rel],
             f"{op_id} output after record does not retain exact A/P span linkage")
    needed_values = {
        "a strand of spiritual consciousness formed from a wisp of her original spirit",
        "his spiritual consciousness condensed into his original spirit",
        "had sealed his body, original spirit, and soul",
    }
    new_values = {row["new_after_A"] for row in applied_records}
    need(needed_values <= new_values, "1478, 1628, or Life-Sealing Ring exact construct is absent")
    same_name_sources = [src for src in groups if Path(src).name == "artifact-naming.md"]
    same_name_outputs = [applied[src] for src in same_name_sources]
    need(len(same_name_sources) == len(same_name_outputs) == 2 and len(set(same_name_outputs)) == 2,
         "same-named artifact carrier files overwrote one another")
    return {
        "A_span_count": len(operations),
        "separate_P_carrier_files": len(groups),
        "separate_local_carrier_copies": len(expected_outputs),
        "artifact-naming_same_basename_copies": sorted(same_name_outputs),
        "1478_exact_after": "a strand of spiritual consciousness formed from a wisp of her original spirit",
        "1628_exact_after": "his spiritual consciousness condensed into his original spirit",
        "Life-Sealing_Ring_exact_after": "had sealed his body, original spirit, and soul",
    }


def main() -> None:
    result = {
        "locks_and_isolation": compare_locks(),
        "main_values_and_gaps": check_main_values_and_gaps(),
        "forms_precedents_owners_0079": check_forms_precedents_owners_and_0079(),
        "realms_operations_mirrors_uses": check_realms_operations_mirrors_and_uses(),
        "carrier_spans": check_carrier_spans(),
    }
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
