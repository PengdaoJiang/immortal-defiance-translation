#!/usr/bin/env python3
"""Independent mechanical verification for the frozen EN03 partial delivery."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any


JOB = Path(__file__).resolve().parent.parent
REPO = JOB.parents[3]
SOURCE_DELIVERY = REPO / "build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-03/build/candidate-delivery"
REPLAY = JOB / "build/candidate-delivery"
SOURCE_SCRIPT = SOURCE_DELIVERY.parent / "prepare_delivery.py"
REPLAY_SCRIPT = JOB / "build/prepare_delivery.py"
OUTPUT_LOCK = JOB / "build/verification-locks.json"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


checks: list[dict[str, Any]] = []
failures: list[str] = []


def check(name: str, ok: bool, detail: Any = None) -> None:
    checks.append({"check": name, "passed": bool(ok), "detail": detail})
    if not ok:
        failures.append(name)


source_handoff = SOURCE_DELIVERY / "handoff.md"
source_lock_path = SOURCE_DELIVERY / "input-output-locks.json"
source_lock = load_json(source_lock_path)
replay_lock = load_json(REPLAY / "input-output-locks.json")
instructions_path = REPO / "AGENTS.md"

expected_source_artifacts = {
    "handoff.md": "555E5B6731CBCE1968E17A7905063D305C3786D6B5462F3B18BD5A0D7855683A",
    "input-output-locks.json": "416DF05EE5EE61DF32916971C751DA69FACC57033339FA829C8092D9D1E43B4D",
    "prepare_delivery.py": "2606D4D4984975713CA446F7BFC5D537356ADF3AADB7888B2FA17E1D3DE99FF2",
}
source_hashes = {
    "handoff.md": sha_file(source_handoff),
    "input-output-locks.json": sha_file(source_lock_path),
    "prepare_delivery.py": sha_file(SOURCE_SCRIPT),
}
check("producer handoff/lock/script match the root-received EN03 hashes",
      source_hashes == expected_source_artifacts, source_hashes)
check("isolated reproducer is byte-identical to the frozen source script",
      sha_file(REPLAY_SCRIPT) == source_hashes["prepare_delivery.py"],
      {"source": source_hashes["prepare_delivery.py"], "isolated_copy": sha_file(REPLAY_SCRIPT)})

# Revalidate each locked read input, including the inputs without a separate task hash.
source_inputs = source_lock["inputs"]
replay_inputs = replay_lock["inputs"]
source_input_map = {row["path"]: row for row in source_inputs}
replay_input_map = {row["path"]: row for row in replay_inputs}
input_records: list[dict[str, Any]] = []
all_inputs_ok = len(source_inputs) == 60 and len(source_input_map) == 60 and set(source_input_map) == set(replay_input_map)
for rel, row in sorted(source_input_map.items()):
    path = REPO / PurePosixPath(rel)
    exists = path.is_file()
    actual_sha = sha_file(path) if exists else None
    actual_bytes = path.stat().st_size if exists else None
    replay_row = replay_input_map.get(rel)
    ok = bool(
        exists
        and actual_sha == row["sha256"]
        and actual_bytes == row["bytes"]
        and replay_row is not None
        and replay_row.get("sha256") == row["sha256"]
        and replay_row.get("bytes") == row["bytes"]
    )
    all_inputs_ok = all_inputs_ok and ok
    input_records.append({
        "path": rel,
        "sha256": actual_sha,
        "bytes": actual_bytes,
        "matches_frozen_lock_and_replay": ok,
    })
check("all 60 distinct locked inputs match current bytes and isolated replay", all_inputs_ok,
      {"source_input_count": len(source_inputs), "replay_input_count": len(replay_inputs),
       "explicit_hash_lock_count": len(source_lock["explicit_task_hash_locks"])})

explicit_records: list[dict[str, Any]] = []
explicit_ok = len(source_lock["explicit_task_hash_locks"]) == 20
for row in source_lock["explicit_task_hash_locks"]:
    path = REPO / PurePosixPath(row["path"])
    actual = sha_file(path) if path.is_file() else None
    ok = actual == row["sha256"] and path.is_file() and path.stat().st_size == row["bytes"]
    explicit_ok = explicit_ok and ok
    explicit_records.append({"path": row["path"], "sha256": actual, "bytes": path.stat().st_size if path.is_file() else None, "matches_task_lock": ok})
check("all 20 explicit task hash locks match", explicit_ok)

# Exact byte comparison of every output captured by the frozen lock.
source_outputs = source_lock["outputs_excluding_this_lock"]
replay_outputs = replay_lock["outputs_excluding_this_lock"]
output_records: list[dict[str, Any]] = []
all_outputs_ok = len(source_outputs) == 16 and len(replay_outputs) == 16
for rel, row in sorted(source_outputs.items()):
    name = PurePosixPath(rel).name
    original = REPO / PurePosixPath(rel)
    reproduced = REPLAY / name
    original_sha = sha_file(original) if original.is_file() else None
    replayed_sha = sha_file(reproduced) if reproduced.is_file() else None
    original_bytes = original.stat().st_size if original.is_file() else None
    replayed_bytes = reproduced.stat().st_size if reproduced.is_file() else None
    replay_row = replay_outputs.get(str((JOB / "build" / "candidate-delivery" / name).relative_to(REPO)).replace("\\", "/"))
    ok = bool(
        original.is_file()
        and reproduced.is_file()
        and original_sha == row["sha256"] == replayed_sha
        and original_bytes == row["bytes"] == replayed_bytes
        and replay_row is not None
        and replay_row.get("sha256") == replayed_sha
        and replay_row.get("bytes") == replayed_bytes
    )
    all_outputs_ok = all_outputs_ok and ok
    output_records.append({
        "source_path": rel,
        "replay_path": str(reproduced.relative_to(REPO)).replace("\\", "/"),
        "sha256": replayed_sha,
        "bytes": replayed_bytes,
        "byte_identical_to_frozen_output": ok,
    })
check("all 16 frozen output files reproduce byte-for-byte", all_outputs_ok,
      {"source_output_count": len(source_outputs), "replay_output_count": len(replay_outputs)})
check("replayed early-check counts equal the frozen producer lock",
      replay_lock.get("counts") == source_lock.get("counts"), replay_lock.get("counts"))

# Coverage, package membership, payload linkage, and current D9A4 anchors.
uses = load_jsonl(REPLAY / "selected-rendering-uses.jsonl")
gaps = load_tsv(REPLAY / "rendering-candidates.tsv")
links = load_tsv(REPLAY / "rendering-linkage-inherited.tsv")
owners = load_jsonl(REPLAY / "owner-projection.jsonl")
anchors = load_jsonl(REPLAY / "current-source-anchor-bindings.jsonl")
package_counts = dict(sorted(Counter(row["package"] for row in uses).items()))
use_ids = [row["item_id"] for row in uses]
gap_ids = [row["item_id"] for row in gaps]
link_ids = [row["item_id"] for row in links]
coverage_ok = (
    len(uses) == 954 and len(set(use_ids)) == 954
    and len(gaps) == 898 and len(set(gap_ids)) == 898
    and len(links) == 56 and len(set(link_ids)) == 56
    and not (set(gap_ids) & set(link_ids))
    and set(gap_ids) | set(link_ids) == set(use_ids)
    and len(owners) == 954 and {r["item_id"] for r in owners} == set(use_ids)
    and len(anchors) == 954 and {r["item_id"] for r in anchors} == set(use_ids)
)
check("954 selected objects partition into 898 gap rows and 56 inherited links, with 954 linked use payloads and D9A4 anchors",
      coverage_ok, {"package_counts": package_counts, "gap_rows": len(gaps), "inherited_links": len(links), "use_payload_rows": len(uses), "anchors": len(anchors)})

anchor_types = dict(sorted(Counter(row["anchor_type"] for row in anchors).items()))
anchor_version_ok = all(row["critical_source_version_sha256"] == "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A" for row in anchors)
check("all 954 context anchors bind to installed D9A4 with expected type coverage",
      anchor_version_ok and anchor_types == {"novel-paragraph": 777, "paratext-paragraph": 14, "source-unit-heading": 152, "volume-heading": 11}, anchor_types)

forms = load_tsv(REPLAY / "forms-carryover.tsv")
single_limits = load_tsv(REPLAY / "single-field-limits.tsv")
local_terms = load_tsv(REPLAY / "local-term-owner-candidates.tsv")
unresolved_routes = sum(row.get("owner_table") == "unresolved" for row in owners)
category_gaps = sum(not row.get("category") for row in local_terms)
check("open owner/category work is retained without inferred values", len(owners) == 954 and unresolved_routes == 85 and len(local_terms) == 521 and category_gaps == 132,
      {"owner_rows": len(owners), "unresolved_owner_routes": unresolved_routes, "local_term_candidates": len(local_terms), "missing_categories": category_gaps})
check("existing forms and single-field limits are carried at locked counts", len(forms) == 176 and len(single_limits) == 6,
      {"forms": len(forms), "single_field_limits": len(single_limits)})

precedents = load_tsv(REPLAY / "english-precedent-links.tsv")
positive_precedents = [row for row in precedents if row.get("status") == "verified" and row.get("source_id")]
precedent_basis = dict(sorted(Counter(row["match_basis"] for row in positive_precedents).items()))
check("precedent projection retains 54 existing literal-match candidates only", len(positive_precedents) == 54 and precedent_basis == {"exact-string-in-locked-P-A-use-payload": 22, "selected-main-exact": 32},
      {"file_rows_including_no_match_placeholders": len(precedents), "verified_existing_links": len(positive_precedents), "match_basis": precedent_basis})

allusion_uses = [row for row in uses if row["package"] == "allusions"]
a_dispositions = [d for row in allusion_uses for d in row["package_specific_actual_use_payload"].get("A_scope_and_use_dispositions", [])]
a_unit_refs = [unit for d in a_dispositions for unit in d.get("usage_units", [])]
a_use_metrics = {"A_scope_dispositions": len(a_dispositions), "A_usage_unit_references": len(a_unit_refs), "distinct_A_usage_units": len(set(a_unit_refs))}
check("allusions use payload preserves per-unit use dispositions rather than treating 174 objects as uses",
      len(allusion_uses) == 174 and a_use_metrics == {"A_scope_dispositions": 371, "A_usage_unit_references": 197, "distinct_A_usage_units": 151}, a_use_metrics)

# NOM-002009 G22/U084/U085 and its narrowly bounded 1344P8 use.
n2009 = next((row for row in uses if row["item_id"] == "NOM-002009"), None)
n2009_payload = n2009["package_specific_actual_use_payload"] if n2009 else {}
n2009_scopes = n2009_payload.get("A_scope_and_use_dispositions", [])
u084 = next((row for row in n2009_scopes if row.get("unit_id") == "U084"), None)
u085 = next((row for row in n2009_scopes if row.get("unit_id") == "U085"), None)
n2009_ok = bool(
    n2009 and "U084,U085" in n2009_payload.get("A_item_decision_row", {}).get("line_text", "")
    and u084 and "1344P8" in u084.get("exact_effective_clause", "")
    and "though they had died and their souls had been scattered, their resentment lingered" in u084.get("exact_effective_clause", "")
    and u085 and "只在已读129段内有效" in u085.get("exact_effective_clause", "")
    and "新增1344P8也不归本缺省" in u085.get("exact_effective_clause", "")
    and n2009["effective_A"]["sha256"] == "3A75912A1AB36DCAE529406F4B02A1772487B5520D5C8DDDD3ABB82AFEF7D8E9"
)
check("NOM-002009 payload contains G22 and full U084/U085 conditions, source, and local limits", n2009_ok,
      {"effective_A": n2009["effective_A"] if n2009 else None, "U084": bool(u084), "U085": bool(u085)})

# Three late A main after-values must reach every current candidate consumer.
candidate_by_id: dict[str, list[dict[str, str]]] = {}
for row in gaps:
    candidate_by_id.setdefault(row["item_id"], []).append(row)
owner_by_id = {row["item_id"]: row for row in owners}
late_expected = {
    "NOM-003033": ("D001", "the Ancient Clans' universal kill order", "the Primordial Starfield's universal kill order"),
    "NOM-003042": ("D004", "oath of the Ancient Clan Alliance", "oath of clan allegiance in the Primordial Starfield"),
    "NOM-000936": ("D022", "Ancient Devil star marks", "Ancient Demon star marks"),
}
late_results: dict[str, Any] = {}
late_ok = True
for item_id, (op_id, before, after) in late_expected.items():
    use = next((row for row in uses if row["item_id"] == item_id), None)
    candidate_rows = candidate_by_id.get(item_id, [])
    owner = owner_by_id.get(item_id)
    direct = use.get("direct_selected_main_after") if use else None
    ok = bool(
        use and use["selected_english_before_local_A_operations"] == before
        and direct == {"before": before, "after": after, "operation_id": op_id}
        and use["english_main_after_exact_A_operations"] == after
        and len(candidate_rows) == 1 and candidate_rows[0]["english_form"] == after
        and owner and owner["selected_english_after"] == after
    )
    late_ok = late_ok and ok
    late_results[item_id] = {"operation_id": op_id, "before": before, "after": after, "all_current_consumers_agree": ok}
check("late NOM-003033/3042/936 A main after-values reach use, rendering candidate, and owner consumers", late_ok, late_results)

# Recompute culture's four exact, local line replacements.
culture = load_json(REPLAY / "culture-local-afters.json")
culture_ok = len(culture["replacements_after"]) == 4
culture_details = []
for row in culture["replacements_after"]:
    path = REPO / PurePosixPath(row["target_path"])
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    index = int(row["target_line"]) - 1
    actual_before = lines[index] if 0 <= index < len(lines) else None
    old = row.get("old_fragment")
    new = row.get("after_fragment")
    calculated = actual_before.replace(old, new, 1) if actual_before is not None and old and actual_before.count(old) == 1 else None
    ok = bool(
        actual_before == row["before_line"]
        and sha_bytes(actual_before.encode("utf-8")) == row["before_line_sha256"]
        and calculated == row["after_line"]
        and sha_bytes(calculated.encode("utf-8")) == row["after_line_sha256"]
    )
    culture_ok = culture_ok and ok
    culture_details.append({"replacement_id": row["replacement_id"], "item_id": row["item_id"], "exact_local_line_replacement": ok})
check("four culture replacements are exact one-fragment local changes on locked full lines", culture_ok, culture_details)

# Recompute D001-D056 on 45 lines, retaining every non-targeted character.
other_delta_path = REPO / "data/nomenclature/batches/attempts/M3-other-20261011-local-final/precise-delta.json"
other_delta = load_json(other_delta_path)
delta_by_id = {row["operation_id"]: row for row in other_delta["operations"]}
other_rows = load_jsonl(REPLAY / "other-local-afters.jsonl")
other_ids: list[str] = []
other_ok = len(other_rows) == 45
for row in other_rows:
    path = REPO / PurePosixPath(row["source_path"])
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    index = int(row["line_number"]) - 1
    source_line = lines[index] if 0 <= index < len(lines) else None
    calculated = row["before_line"]
    row_ok = source_line == row["before_line"] and sha_bytes(row["before_line"].encode("utf-8")) == row["before_line_sha256"]
    for operation_id in row["operation_ids"]:
        operation = delta_by_id.get(operation_id)
        other_ids.append(operation_id)
        if not operation:
            row_ok = False
            continue
        selector = operation["selector"]
        old = operation["old"]
        new = operation["new"]
        if (
            operation["path"] != row["source_path"]
            or int(selector["line_number"]) != int(row["line_number"])
            or selector["line_text"] != row["before_line"]
            or calculated.count(old) != 1
        ):
            row_ok = False
        else:
            calculated = calculated.replace(old, new, 1)
    row_ok = row_ok and calculated == row["after_line"] and sha_bytes(calculated.encode("utf-8")) == row["after_sha256"]
    other_ok = other_ok and row_ok
other_ok = other_ok and len(other_ids) == 56 and len(set(other_ids)) == 56 and set(other_ids) == {f"D{i:03d}" for i in range(1, 57)}
check("other package replays exactly adopted D001-D056 across 45 complete lines", other_ok,
      {"operations": len(other_ids), "unique_operations": len(set(other_ids)), "changed_lines": len(other_rows), "operation_ids": sorted(other_ids)})

route_after = load_json(REPLAY / "other-route-after.json")
route_delta = load_json(REPO / "data/nomenclature/batches/attempts/M3-other-20261011-local-final/route-successor-delta.json")
route_ok = (
    route_after["item_id"] == route_delta["new"]["item_id"] == "NOM-001437"
    and route_after["field_after_values"] == route_delta["new"]
    and route_after["exact_field_changes"] == route_delta["exact_field_changes_including_attribution"]
    and route_after["delta_source_sha256"] == sha_file(REPO / PurePosixPath(route_after["delta_source"]))
    and route_after["authority_status"] == "adopted in the locked local A; P/C proposal status is preserved as source history"
)
check("other route successor matches its exact adopted A delta and keeps attribution/source-history limits", route_ok,
      {"item_id": route_after["item_id"], "exact_field_changes": len(route_after["exact_field_changes"]), "authority_status": route_after["authority_status"]})

# Recompute the technique predecessor/successor order and each complete affected line.
tech = load_json(REPLAY / "techniques-root-afters.json")
overlays = tech["preceding_same_line_overlays"]
overlay_ids = [row["operation_id"] for row in overlays]
overlay_ok = overlay_ids == ["D044", "D045", "D051", "D052"]
for row in overlays:
    path = REPO / PurePosixPath(row["input_path"])
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    line = lines[int(row["line_1based"]) - 1]
    overlay_ok = overlay_ok and sha_file(path) == row["input_sha256"] and line.count(row["old_span"]) == 1
check("technique parent overlays D044/D045/D051/D052 are source-locked and ordered before successors", overlay_ok, overlay_ids)

successors = {row["operation_id"]: row for row in tech["six_adopted_English_span_after_values"]}
tech_lines_ok = len(successors) == 6 and len(tech["effective_line_after_values"]) == 5
tech_line_details = []
for row in tech["effective_line_after_values"]:
    path = REPO / PurePosixPath(row["source_path"])
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    source_line = lines[int(row["line_1based"]) - 1]
    current = row["original_line"]
    row_ok = (
        sha_file(path) == row["source_file_sha256"]
        and source_line == current
        and sha_bytes(current.encode("utf-8")) == row["original_line_sha256"]
    )
    for operation in row["upstream_operations"]:
        old, new = operation["before_span"], operation["after_span"]
        if current.count(old) != 1:
            row_ok = False
        else:
            current = current.replace(old, new, 1)
    row_ok = row_ok and current == row["upstream_A_after_line"]
    for operation_id in row["successor_operation_ids"]:
        successor = successors.get(operation_id)
        if not successor:
            row_ok = False
            continue
        if successor["source_path"] != row["source_path"] or int(successor["source_line"]) != int(row["line_1based"]) or current.count(successor["before_span"]) != 1:
            row_ok = False
        else:
            current = current.replace(successor["before_span"], successor["after_span"], 1)
    row_ok = row_ok and current == row["effective_after_line"] and sha_bytes(current.encode("utf-8")) == row["effective_after_line_sha256"]
    tech_lines_ok = tech_lines_ok and row_ok
    tech_line_details.append({"path": row["source_path"], "line": row["line_1based"], "ordered_exact_line_replay": row_ok, "upstream": [op["operation_id"] for op in row["upstream_operations"]], "successors": row["successor_operation_ids"]})
check("six technique spans replay on five full lines after parent overlays, with untouched line remainder", tech_lines_ok, tech_line_details)
check("technique payload retains four use constructs and eight combination previews", len(tech["four_necessary_English_use_constructs_after"]) == 4 and len(tech["eight_combination_preview_after_values"]) == 8,
      {"constructs": len(tech["four_necessary_English_use_constructs_after"]), "previews": len(tech["eight_combination_preview_after_values"])})

# Narrow administrative resolution is read from the current root note, not a new research task.
root_note_path = REPO / "data/nomenclature/discovery/m3-dv-v7-root-reception-20261011.md"
root_note_text = root_note_path.read_text(encoding="utf-8")
required_root_statements = [
    "1344P8实际指SU-001344-P0008“魂飞破散”挂NOM-002009",
    "第22行的670P55是另一单字源修",
    "NOM-001344仍是persons的Yunkong、锚1836P26",
]
root_statement_lines = {
    statement: [index for index, line in enumerate(root_note_text.splitlines(), 1) if statement in line]
    for statement in required_root_statements
}
root_resolution_ok = all(bool(lines) for lines in root_statement_lines.values())
scope_discrepancy = load_json(REPLAY / "scope-discrepancy.json")
selected_ids = set(use_ids)
root_resolution_ok = root_resolution_ok and scope_discrepancy["item_id"] == "NOM-001344" and scope_discrepancy["ED03_package"] == "persons" and scope_discrepancy["context_anchor"] == "SU-001836-P0026" and "NOM-001344" not in selected_ids
check("root note resolves 1344P8 versus 670P55; NOM-001344 remains outside this stream", root_resolution_ok,
      {"root_note_sha256": sha_file(root_note_path), "statement_lines": root_statement_lines, "scope_discrepancy_item": scope_discrepancy["item_id"], "selected_stream_contains_NOM001344": "NOM-001344" in selected_ids})

early = load_json(REPLAY / "early-check.json")
check("candidate remains explicitly partial, unaccepted, and without IDs/receipts", 
      early["formal_acceptance_or_receipts_written"] is False
      and all(value == 0 for value in early["official_ids_allocated"].values())
      and "not run" in early["whole_pipeline_validation"],
      {"formal_acceptance_or_receipts_written": early["formal_acceptance_or_receipts_written"], "official_ids_allocated": early["official_ids_allocated"], "whole_pipeline_validation": early["whole_pipeline_validation"]})

identity_note = "No task_id or receipt recorded: the permitted thread.started identity record is not present in this job's supplied evidence; owner/inherited IDs were not used."
lock_output = {
    "status": "independent mechanical verification; no literary C/A; not accepted",
    "identity": identity_note,
    "source_delivery": {
        "handoff_path": str(source_handoff.relative_to(REPO)).replace("\\", "/"),
        "handoff_sha256": source_hashes["handoff.md"],
        "input_output_lock_path": str(source_lock_path.relative_to(REPO)).replace("\\", "/"),
        "input_output_lock_sha256": source_hashes["input-output-locks.json"],
        "source_reproducer_path": str(SOURCE_SCRIPT.relative_to(REPO)).replace("\\", "/"),
        "source_reproducer_sha256": source_hashes["prepare_delivery.py"],
    },
    "instruction_basis": {
        "path": str(instructions_path.relative_to(REPO)).replace("\\", "/"),
        "sha256": sha_file(instructions_path),
        "bytes": instructions_path.stat().st_size,
        "reviewed_relevant_lines": [7, 11, 21, 22, 23, 24, 25, 26, 27, 52, 53, 54, 55],
    },
    "narrow_root_reception_reference": {
        "path": str(root_note_path.relative_to(REPO)).replace("\\", "/"),
        "sha256": sha_file(root_note_path),
        "relevant_line": 33,
    },
    "reviewed_scope": ["techniques", "culture", "allusions", "other"],
    "input_count": len(input_records),
    "explicit_task_hash_lock_count": len(explicit_records),
    "inputs": input_records,
    "explicit_task_hash_locks": explicit_records,
    "output_count_excluding_lock": len(output_records),
    "outputs": output_records,
    "isolated_reproducer": {
        "path": str(REPLAY_SCRIPT.relative_to(REPO)).replace("\\", "/"),
        "sha256": sha_file(REPLAY_SCRIPT),
        "byte_identical_to_source": sha_file(REPLAY_SCRIPT) == source_hashes["prepare_delivery.py"],
        "method": "copied the frozen script to this job's build/ directory; ran py -3 build/prepare_delivery.py; output resolves under this job only",
    },
    "independent_checker": {
        "path": str(Path(__file__).resolve().relative_to(REPO)).replace("\\", "/"),
        "sha256": sha_file(Path(__file__).resolve()),
    },
    "checks": checks,
    "failures": failures,
    "result": "pass" if not failures else "pass with failures",
}
OUTPUT_LOCK.parent.mkdir(parents=True, exist_ok=True)
OUTPUT_LOCK.write_text(json.dumps(lock_output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"result": lock_output["result"], "passed_checks": sum(1 for row in checks if row["passed"]), "check_count": len(checks), "failures": failures, "input_count": len(input_records), "output_count": len(output_records), "root_note_lines": root_statement_lines, "lock": str(OUTPUT_LOCK.relative_to(REPO)).replace("\\", "/")}, ensure_ascii=False, indent=2))
raise SystemExit(1 if failures else 0)
