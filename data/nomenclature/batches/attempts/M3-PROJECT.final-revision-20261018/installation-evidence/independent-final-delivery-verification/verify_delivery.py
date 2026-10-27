"""Independent, scoped delivery audit. No literary decisions or formal writes.

Run from any directory with Python 3. This does not import or run the producer's
association script, and writes only next to this audit script. Frozen outputs
are checked for exact reproducibility rather than overwritten.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
TASK = "/root/m3_final_delivery_verification_sol"
DELIVERY = ROOT / "build/native-construction/m3-final-combination-astra-20261013/use-association-v1"
PREPARER = DELIVERY.parent / "prepare_use_association.py"
V2 = ROOT / "build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final"
FS = ROOT / "build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination"
CULTURE = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013"
INHERITED = ROOT / "build/native-construction/m3-final-independent-channel-20261013/fs01-transfer-verification-20261013"
ID = re.compile(r"NOM-[0-9]{6}\Z")
INPUTS: dict[str, dict] = {}
CHECKS = Counter()


def require(condition, label, detail=None):
    if not condition:
        raise AssertionError((label, detail))
    CHECKS[label] += 1


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest().upper()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def lock_input(path, expected=None, expected_bytes=None):
    data = {"path": rel(path), "sha256": digest(path), "bytes": path.stat().st_size}
    if expected:
        require(data["sha256"] == expected.upper(), "input_hash_matches", data)
    if expected_bytes is not None:
        require(data["bytes"] == expected_bytes, "input_size_matches", data)
    if data["path"] in INPUTS:
        require(INPUTS[data["path"]] == data, "input_consistent_during_run", data)
    INPUTS[data["path"]] = data
    return data


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def lines(path):
    return path.read_bytes().splitlines()


def records(path):
    return [json.loads(line) for line in lines(path) if line.strip()]


def table(path, key):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    result = {row[key]: row for row in rows}
    require(len(rows) == len(result), "table_keys_unique", (rel(path), key))
    lock_input(path)
    return result


def resolve_declared(lock, name):
    # Root-relative declarations take priority; inherited locks have local names.
    path = ROOT / name
    return path if path.is_file() else lock.parent / name


def verify_manifest(lock, expected):
    lock_input(lock, expected)
    manifest = read_json(lock)
    declared = []
    for entry in manifest.get("files", []):
        path = resolve_declared(lock, entry["path"])
        lock_input(path, entry["sha256"], entry.get("bytes"))
        declared.append(rel(path))
    require(len(declared) == len(set(declared)), "manifest_paths_unique", rel(lock))
    return declared


def source_tuple(row):
    record_number = row.get("record_number", row.get("source_record_number"))
    require(isinstance(record_number, int) and not isinstance(record_number, bool),
            "source_record_number_is_integer", record_number)
    return row["route"], row["source_path"], row["source_sha256"], record_number


def exact_ids(obj):
    """Collect literal structured NOM strings/keys, never prose substrings."""
    if isinstance(obj, str):
        return {obj} if ID.fullmatch(obj) else set()
    if isinstance(obj, list):
        return set().union(*(exact_ids(value) for value in obj)) if obj else set()
    if isinstance(obj, dict):
        return set().union(*(exact_ids(key) | exact_ids(value) for key, value in obj.items())) if obj else set()
    return set()


def unescape(part):
    return part.replace("~1", "/").replace("~0", "~")


def ptr_get(obj, pointer):
    for segment in pointer.split("/")[1:]:
        segment = unescape(segment)
        obj = obj[int(segment)] if isinstance(obj, list) else obj[segment]
    return obj


def ptr_set(obj, pointer, after):
    parts = pointer.split("/")[1:]
    for segment in parts[:-1]:
        segment = unescape(segment)
        obj = obj[int(segment)] if isinstance(obj, list) else obj[segment]
    leaf = unescape(parts[-1])
    obj[int(leaf) if isinstance(obj, list) else leaf] = after


def pointer_diff(before, after, pointer=""):
    if type(before) is not type(after):
        return [pointer]
    if isinstance(before, dict):
        if set(before) != set(after):
            return [pointer]
        result = []
        for key in before:
            escaped = key.replace("~", "~0").replace("/", "~1")
            result.extend(pointer_diff(before[key], after[key], pointer + "/" + escaped))
        return result
    if isinstance(before, list):
        if len(before) != len(after):
            return [pointer]
        return [changed for n, (left, right) in enumerate(zip(before, after))
                for changed in pointer_diff(left, right, pointer + "/" + str(n))]
    return [] if before == after else [pointer]


def dependency_fields(obj, pointer=""):
    if isinstance(obj, dict):
        for key, value in obj.items():
            escaped = key.replace("~", "~0").replace("/", "~1")
            child = pointer + "/" + escaped
            if key == "cross_package_dependencies":
                yield child, value
            yield from dependency_fields(value, child)
    elif isinstance(obj, list):
        for n, value in enumerate(obj):
            yield from dependency_fields(value, pointer + "/" + str(n))


def frozen_json(name, obj):
    data = (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    frozen_bytes(name, data)


def frozen_jsonl(name, rows):
    data = b"".join((json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8") for row in rows)
    frozen_bytes(name, data)


def frozen_bytes(name, data):
    path = OUT / name
    if path.exists() and (OUT / "output-locks.json").exists():
        require(path.read_bytes() == data, "audit_output_reproduces_exactly", name)
    else:
        path.write_bytes(data)


def main():
    verify_manifest(DELIVERY / "output-locks.json", "01A6208DD84735C46101449A80F73C9BA1AA711B13BC9398C87F7349EEB97312")
    inherited_files = verify_manifest(INHERITED / "output-locks.json", "93189364BD11B2969EA16FAE282226A1811B691D3EB388BF80C2092619CE9D65")
    lock_input(INHERITED / "REPORT.md", "96D8ADDADE24560C862C043CC2E959825761A6D5CF62BB4C72E0F56186F5F531")
    supplied_inputs = read_json(DELIVERY / "input-locks.json")
    require(supplied_inputs["mechanical_task_id"] == "/root/m3_final_combination_astra", "preparer_identity_matches")
    lock_input(PREPARER, supplied_inputs["script_sha256"])
    # Recheck declared locks mechanically, without redoing their literary contents.
    for entry in supplied_inputs["locks"]:
        lock_input(ROOT / entry["path"], entry["sha256"])
        for component in entry["files"]:
            lock_input(ROOT / component["path"], component["sha256"], component.get("bytes"))
    lock_input(CULTURE / "current-use-head-projection-deltas.jsonl", "24E1ED2266803B68FB8B0F0909FB3B41D42BEB19F55C435D358B2BE963DBD96F")
    lock_input(CULTURE / "carrier-and-root-choices.json", "09054B3E8D5729B394C21114AE4E0DDAF7BE0D74F5A8A559BBA2C46E30E81623")
    lock_input(CULTURE / "producer-strategy-supplement.md", "C9A53B951F9C584D0FA1A1596DBEB0138E55A78A609D72AECDE5992003EA308F")
    lock_input(CULTURE / "build_supplement.py", "0B0C58DC8179C410ABBCFCAC7B79A365298B5E792A14F1685267ED09EFE95DFC")

    raw_path = DELIVERY / "raw/actual-use-payloads.jsonl"
    fs_path = FS / "materialization/actual-use-payloads.jsonl"
    v2_path = V2 / "candidate-root/materialization/actual-use-payloads.jsonl"
    for path in (fs_path, v2_path):
        lock_input(path, "8983FFBD486381D039395C8778A690D4276BB86494D91D46A7830C0556AB3C27", 66945631)
        require(raw_path.read_bytes() == path.read_bytes(), "raw_aggregate_byte_identity", rel(path))
    for name in ("actual-use-routing-index.jsonl", "unrouted-actual-use-records.jsonl"):
        old = V2 / "candidate-root/materialization" / name
        require((DELIVERY / "raw" / name).read_bytes() == old.read_bytes(), "raw_routing_wrapper_byte_identity", name)

    raw_lines = lines(raw_path)
    raw = [json.loads(line) for line in raw_lines]
    current = records(DELIVERY / "current/actual-use-payloads.jsonl")
    index = records(DELIVERY / "source-association-index.jsonl")
    routes = records(DELIVERY / "raw/actual-use-routing-index.jsonl")
    wrappers = records(DELIVERY / "raw/unrouted-actual-use-records.jsonl")
    membership = table(V2 / "candidate-root/materialization/m3-package-membership-after-reservations.tsv", "item_id")
    selections = table(V2 / "candidate-root/nomenclature/english-main-selections.tsv", "item_id")
    renderings = table(V2 / "candidate-root/nomenclature/rendering-candidates.tsv", "rendering_id")
    fs_selections = table(FS / "nomenclature/english-main-selections.tsv", "item_id")
    fs_renderings = table(FS / "nomenclature/rendering-candidates.tsv", "rendering_id")
    require(len(raw) == len(current) == len(index) == 43723, "full_aggregate_and_index_counts")
    require(len(membership) == 3355, "active_membership_count")
    package_by_item = {item: row["package"] for item, row in membership.items()}
    require(len(set(package_by_item.values())) == 18, "active_package_count")
    keys = [source_tuple(row) for row in raw]
    require(len(keys) == len(set(keys)), "all_source_tuples_unique")
    by_key = {key: n for n, key in enumerate(keys, 1)}
    routes_by_key = {source_tuple(row): row for row in routes}
    require(len(routes) == len(routes_by_key) == len(wrappers) == 6459, "inherited_routing_unique_and_complete")
    require(set(routes_by_key) <= set(by_key), "inherited_routes_have_exact_raw_records")
    wrapper_keys = set()
    for wrapper in wrappers:
        n = int(wrapper["source_line_1_based"])
        require(raw[n - 1] == wrapper["source_record"], "inherited_wrapper_raw_record_equal", n)
        key = source_tuple(raw[n - 1])
        require(routes_by_key[key]["source_record_key"] == wrapper["source_record_key"], "inherited_route_wrapper_key_equal", n)
        wrapper_keys.add(key)
    require(wrapper_keys == set(routes_by_key), "inherited_wrapper_keys_exact")

    direct_count = routed_count = 0
    expected_packages = defaultdict(list)
    item_counts = Counter()
    literal_support_count = 0
    rendering_slots_checked = 0
    structured_missing = []
    origins = {}
    local_key_ids = defaultdict(set)
    for row in raw:
        p = row["payload"]
        if row["source_path"].endswith("organizations-37-use-after.jsonl") and p.get("local_key") and p.get("reserved_item_id"):
            local_key_ids[p["local_key"]].add(p["reserved_item_id"])
    for n, (row, idx) in enumerate(zip(raw, index), 1):
        associated = row.get("associated_item_ids", [])
        require(isinstance(associated, list) and all(isinstance(item, str) and ID.fullmatch(item) for item in associated), "associated_ids_are_structured_list", n)
        require(len(associated) == len(set(associated)), "associated_ids_no_duplicates", n)
        associated_renderings = row.get("associated_rendering_ids", [])
        associated_mains = row.get("associated_english_mains", [])
        require(isinstance(associated_renderings, list) and isinstance(associated_mains, list) and
                len(associated) == len(associated_renderings) == len(associated_mains), "association_parallel_arrays_have_exact_cardinality", n)
        for item, rendering in zip(associated, associated_renderings):
            require(rendering in renderings and renderings[rendering]["item_id"] == item,
                    "associated_rendering_belongs_to_exact_item", (n, item, rendering))
            rendering_slots_checked += 1
        if row.get("item_id") and row.get("standard_rendering_id"):
            rendering = row["standard_rendering_id"]
            require(rendering in renderings and renderings[rendering]["item_id"] == row["item_id"],
                    "direct_rendering_belongs_to_exact_item", n)
        direct = set(associated)
        if row.get("item_id"):
            require(ID.fullmatch(row["item_id"]) is not None, "direct_item_id_shape", n)
            direct.add(row["item_id"])
        route = routes_by_key.get(keys[n - 1])
        require(bool(direct) != bool(route), "direct_and_exact_route_exclusive_complete", n)
        linked = set(route.get("linked_item_ids", [])) | set(route.get("cross_package_item_ids", [])) if route else set()
        all_items = direct | linked
        require(all_items <= membership.keys(), "associated_objects_in_active_membership", (n, sorted(all_items - membership.keys())))
        packages = {package_by_item[item] for item in all_items}
        if route:
            packages.add(route["package"])
        require(bool(packages), "every_source_retains_package_or_shared_route", n)
        expected = {
            "aggregate_line_1_based": n,
            "source_key_sha256": sha_bytes(json.dumps(keys[n - 1], ensure_ascii=False, separators=(",", ":")).encode("utf-8")),
            "source_tuple": list(keys[n - 1]),
            "raw_record_sha256": sha_bytes(raw_lines[n - 1]),
            "raw_record_path": "raw/actual-use-payloads.jsonl",
            "current_record_path": "current/actual-use-payloads.jsonl",
            "direct_item_ids": sorted(direct),
            "routing_item_ids": sorted(linked),
            "linked_item_ids": sorted(all_items),
            "packages": sorted(packages),
            "original_routing": route,
            "association_rule": "existing structural IDs plus exact locked routing only; no English-string matching",
        }
        require(idx == expected, "exact_association_record_transmission", n)
        for package in packages:
            expected_packages[package].append(idx)
        item_counts.update(all_items)
        direct_count += bool(direct)
        routed_count += bool(route)
        if direct:
            source = row["source_path"]
            if source not in origins:
                path = ROOT / source
                lock_input(path, row["source_sha256"])
                origins[source] = records(path) if path.suffix == ".jsonl" else [read_json(path)]
            origin = origins[source][row["record_number"] - 1]
            require(row["payload"] == origin, "direct_origin_payload_complete_equal", n)
            missing = direct - exact_ids(origin)
            if missing:
                structured_missing.append((n, row, missing))
            else:
                literal_support_count += 1
            if isinstance(origin, dict) and origin.get("package"):
                require(origin["package"] in packages, "explicit_payload_package_retained", n)
    require(direct_count == 37264 and routed_count == 6459, "direct_routed_counts_match")
    # These already-associated FN NIE after-consumer records were explicitly
    # verified by the inherited channel. They are not re-linked by English text.
    inherited_nie_count = 0
    nie_path = FS / "candidate-root/packages/M3-N2N4-20261011-PLACES/after-consumer-sources/nie-trial-uses-after-combination.jsonl"
    lock_input(nie_path, "0CCFE3D530F59FC8F6B7F534A13E202735AB81649410C8FBA654A652CC5D9A8B", 428219)
    nie_after = records(nie_path)
    require(len(nie_after) == 175, "inherited_nie_after_consumer_count_exact")
    upstream_maps = {}
    nie_after_id_counts = Counter()
    org_local_key_count = 0
    for n, row, missing in structured_missing:
        if row["source_path"].endswith("effective-use-after/places/uses.jsonl"):
            payload = row["payload"]
            matches = [after for after in nie_after if after["source_use_record"] == payload]
            require(len(matches) == 1, "inherited_nie_after_consumer_full_record_join_unique", n)
            after_item = matches[0]["item_id"]
            binding = payload["exact_P_binding"]
            upstream = binding["upstream_source_file"]
            if upstream not in upstream_maps:
                lock_input(ROOT / upstream)
                upstream_maps[upstream] = records(ROOT / upstream)
            prior = upstream_maps[upstream][binding["upstream_line_1_based"] - 1]
            require(prior["source_anchor"] == binding["source_anchor"] and
                    [prior["span_start"], prior["span_end"]] == binding["upstream_span"] and
                    prior["surface"] == binding["upstream_surface"], "NIE_upstream_exact_anchor_span_surface_join", n)
            require(missing == set(prior["candidate_item_ids"]) | {after_item}, "NIE_existing_structured_upstream_and_after_IDs_equal", n)
            nie_after_id_counts[after_item] += 1
            inherited_nie_count += 1
        elif row["source_path"].endswith("organizations-five-span-adoption.jsonl"):
            unit_keys = {unit["local_key"] for unit in row["payload"]["exact_adoptions"]["units"]}
            require(all(len(local_key_ids[key]) == 1 for key in unit_keys), "organization_local_key_one_to_one", unit_keys)
            require(missing == set().union(*(local_key_ids[key] for key in unit_keys)), "organization_existing_exact_local_keys_support", n)
            org_local_key_count += 1
        else:
            raise AssertionError(("unsupported_direct_association", n, row["source_path"], sorted(missing)))
    require(inherited_nie_count == 175 and org_local_key_count == 1, "direct_support_scoped_exceptions_exact")
    package_files = {path.parent.name: path for path in (DELIVERY / "packages").glob("*/actual-use-index.jsonl")}
    require(set(package_files) == set(expected_packages), "package_index_file_set_complete")
    for package, expected in expected_packages.items():
        require(records(package_files[package]) == expected, "package_index_exact_rows_order_and_conditions", package)

    delta_path = CULTURE / "current-use-head-projection-deltas.jsonl"
    deltas = records(delta_path)
    applied = records(DELIVERY / "applied-current-projection-deltas.jsonl")
    require(len(deltas) == len(applied) == 106, "projection_delta_count_exact")
    choices = {change["item_id"]: change for change in read_json(CULTURE / "carrier-and-root-choices.json")["changes"]}
    require(len(choices) == 26, "culture_head_choice_count_exact")
    target_keys = {(delta["line_1_based"], delta["json_pointer"]) for delta in deltas}
    require(len(target_keys) == 106, "projection_targets_unique")
    expected_current = copy.deepcopy(raw)
    expected_by_record = defaultdict(set)
    for number, (delta, application) in enumerate(zip(deltas, applied), 1):
        n = delta["line_1_based"]
        before = raw[n - 1]
        pointer = delta["json_pointer"]
        item = delta["item_id"]
        require(sha_bytes(raw_lines[n - 1]) == delta["record_sha256"], "delta_exact_raw_line_hash", (n, pointer))
        require(before["route"] == delta["route"] and before["record_number"] == delta["record_number"], "delta_exact_route_record_number", n)
        require(ptr_get(expected_current[n - 1], pointer) == delta["before"], "projection_before_exact", (n, pointer))
        require(delta["before"] == choices[item]["before"] and delta["after"] == choices[item]["after"], "projection_exact_P_choice", (n, pointer))
        require(isinstance(delta["after"], str), "projection_after_scalar_not_json_array_string", (n, pointer))
        if pointer == "/selected_english_main":
            require(before["item_id"] == item, "selected_projection_true_item_owner", n)
        else:
            match = re.fullmatch(r"/associated_english_mains/([0-9]+)", pointer)
            require(match is not None, "projection_only_declared_header_fields", pointer)
            k = int(match.group(1))
            require(before["associated_item_ids"][k] == item, "associated_projection_exact_positional_item_owner", n)
        require(selections[item]["english_main"] == delta["after"], "projected_header_matches_current_candidate_selection", item)
        expected_application = {"delta_source_path": rel(delta_path), "delta_source_sha256": digest(delta_path), "delta_source_record_number": number, **delta}
        require(application == expected_application, "applied_delta_full_metadata_equal", number)
        ptr_set(expected_current[n - 1], pointer, delta["after"])
        expected_by_record[n].add(pointer)
    require(current == expected_current, "whole_current_record_projection_exact")
    actual_changed = {}
    for n, (before, after) in enumerate(zip(raw, current), 1):
        require(before["payload"] == after["payload"], "historical_payload_and_all_conditions_unchanged", n)
        diff = set(pointer_diff(before, after))
        if diff:
            actual_changed[n] = sorted(diff)
        require(diff == expected_by_record.get(n, set()), "no_undeclared_current_field_changes", n)
    require(len(actual_changed) == 53, "changed_record_count_exact")
    retained_condition_count = 0
    for item, choice in choices.items():
        current_selection = selections[item]
        current_rendering = renderings[current_selection["rendering_id"]]
        require(current_rendering["item_id"] == item and current_rendering["english_form"] == choice["after"], "head_rendering_identity_matches", item)
        if choice.get("retained_condition"):
            old_selection = fs_selections[item]
            old_rendering = fs_renderings[old_selection["rendering_id"]]
            require(current_selection["conditional_limit"] == old_selection["conditional_limit"] + " | " + choice["retained_condition"], "four_carrier_conditions_exactly_appended_to_selection", item)
            require(current_rendering["notes"] == old_rendering["notes"] + " | " + choice["retained_condition"], "four_carrier_conditions_exactly_appended_to_rendering", item)
            retained_condition_count += 1
    require(retained_condition_count == 4, "four_explanatory_tail_conditions_retained")

    edges = []
    dependency_field_counts = Counter()
    for n, row in enumerate(raw, 1):
        for pointer, value in dependency_fields(row):
            require(isinstance(value, list), "declared_cross_package_dependencies_are_lists", (n, pointer))
            dependency_field_counts["declared_fields"] += 1
            dependency_field_counts["nonempty_fields" if value else "empty_fields"] += 1
            require(ptr_get(current[n - 1], pointer) == value, "explicit_dependency_field_retained_in_current", (n, pointer))
            for k, target in enumerate(value):
                require(isinstance(target, str) and ID.fullmatch(target) and target in membership, "dependency_target_exact_structured_active_ID", (n, pointer, target))
                idx = index[n - 1]
                target_package = package_by_item[target]
                package_present = any(candidate["aggregate_line_1_based"] == n for candidate in expected_packages.get(target_package, []))
                edges.append({
                    "aggregate_line_1_based": n,
                    "source_tuple": list(keys[n - 1]),
                    "source_key_sha256": idx["source_key_sha256"],
                    "json_pointer": pointer + "/" + str(k),
                    "declared_dependency_item_id": target,
                    "dependency_target_package": target_package,
                    "record_direct_item_ids": idx["direct_item_ids"],
                    "record_linked_item_ids": idx["linked_item_ids"],
                    "record_index_packages": idx["packages"],
                    "dependency_field_complete_in_raw_and_current": True,
                    "dependency_edge_explicitly_indexed": "cross_package_dependencies" in idx or "dependency_item_ids" in idx,
                    "aggregate_record_present_in_dependency_target_package_index": package_present,
                    "limit": "Dependency only, not a reassignment of owner or proof of a direct naming use for the target item. No English-string inference.",
                })

    qa = read_json(DELIVERY / "qa.json")
    recomputed = {
        "aggregate_source_record_count": len(raw),
        "direct_structural_association_records": direct_count,
        "existing_exact_routing_records": routed_count,
        "routed_without_item_ids": sum(not row["linked_item_ids"] for row in index if row["original_routing"]),
        "unique_source_tuples": len(set(keys)),
        "duplicate_source_tuples": {},
        "applied_current_projection_deltas": len(deltas),
        "modified_aggregate_records": len(actual_changed),
        "raw_byte_identity": True,
        "package_record_counts": {package: len(rows) for package, rows in sorted(expected_packages.items())},
        "items_with_structural_uses": len(item_counts),
        "use_counts_are_aggregate_records_not_unique_textual_occurrences": True,
        "shared_records_are_retained_without_invented_item_links": True,
        "no_acceptance_or_receipts": True,
    }
    for key, value in recomputed.items():
        require(qa[key] == value, "qa_field_independently_recomputed", key)
    require(len(item_counts) == 1373, "reported_structurally_associated_item_count_exact")
    shared = expected_packages["shared"]
    require(len(shared) == 47 and all(row["original_routing"] for row in shared), "shared_records_remain_original_routes")
    output = {
        "canonical_task_id": TASK,
        "role": "independent scoped delivery verification; not literary C/A or formal acceptance",
        "status": "declared direct association and 106-field current projection verified; explicit dependency retained but not indexed",
        "delivery_output_lock_sha256": digest(DELIVERY / "output-locks.json"),
        "inherited_report_sha256": digest(INHERITED / "REPORT.md"),
        "recomputed_delivery_qa": recomputed,
        "direct_origin_source_files_checked": len(origins),
        "direct_origin_payload_records_equal": direct_count,
        "associated_item_REND_positions_with_exact_item_ownership_checked": rendering_slots_checked,
        "direct_literal_structured_ID_support_records": literal_support_count,
        "direct_existing_exact_organization_local_key_support_records": org_local_key_count,
        "direct_NIE_bindings_inherited_without_English_inference": inherited_nie_count,
        "NIE_direct_association_source_bound_after_consumer_ID_counts": dict(nie_after_id_counts),
        "four_new_carrier_condition_suffixes_exactly_retained": retained_condition_count,
        "explicit_cross_package_dependency_fields": dict(dependency_field_counts),
        "explicit_dependency_edge_count": len(edges),
        "dependency_edges_not_explicitly_indexed": sum(not edge["dependency_edge_explicitly_indexed"] for edge in edges),
        "scope_limits": [
            "43,723 are aggregate source records and unique source tuples, not unique original-text uses.",
            "1,373 structurally associated items do not certify all naming uses of 3,355 literary members are closed.",
            "4,447 inherited package/shared/excluded/other dispositions were hash/content-transfer checked, not exhaustively re-reviewed.",
            "NIE, NAME-270, FN02 and ENPR-21 prior checks are inherited at the prior report's scope, not claimed as newly judged.",
            "Only the effective 106 culture P header-pointer changes were inspected; the later culture/species P final-candidate-check locks were not consumed by v1 or verified here.",
            "Dependency targets are not promoted to literary owners or direct naming-use associations.",
            "M1 and M2 acceptance is unchanged; M3 is not accepted; M4/TP5 and translation are not authorized.",
        ],
    }
    # The counter is excluded from output so a second reproducibility run does
    # not change artifacts merely because frozen-file equality was also checked.
    frozen_json("mechanical-checks.json", output)
    frozen_jsonl("dependency-edges.jsonl", edges)
    frozen_json("input-locks.json", {"canonical_task_id": TASK, "files": [INPUTS[key] for key in sorted(INPUTS)]})
    if (OUT / "REPORT.md").exists():
        names = ["REPORT.md", "verify_delivery.py", "mechanical-checks.json", "input-locks.json", "dependency-edges.jsonl"]
        frozen_json("output-locks.json", {
            "canonical_task_id": TASK,
            "status": "independent scoped delivery-verification artifacts; no literary acceptance",
            "files": [{"path": rel(OUT / name), "sha256": digest(OUT / name), "bytes": (OUT / name).stat().st_size}
                      for name in sorted(names)],
        })
    print(json.dumps({"task_id": TASK, "mechanical_check_types": len(CHECKS), "checked_assertions": sum(CHECKS.values()),
                      "summary": output}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
