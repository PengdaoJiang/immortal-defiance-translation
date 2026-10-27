"""Scoped v3 delta and locked 0079 delivery verification; no literary decisions.

Does not run the previous whole v1 audit, materialize candidates, mint a guard
reuse proof, or create receipts. Pipeline calls below are public pure subject
projections only. The real 0079 M2-guard completion is inherited from root.
"""
from __future__ import annotations
import copy
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
AUDIT_V1 = OUT.parent
WORK = ROOT / "build/native-construction/m3-final-combination-astra-20261013"
V3 = WORK / "culture-species-v3"
V2 = ROOT / "build/native-construction/m3-final-single-combination-20261013/candidate-v2-culture-species/composed-output-final"
USE = WORK / "use-association-v1"
CP = ROOT / "build/native-construction/m3-p-culture-techniques-20261013/final-candidate-check-20261013"
SP = ROOT / "build/native-construction/m3-p-species-artifacts-20261013/final-candidate-check-20261013"
LC = SP.parent / "lifecycle-successor-clarification-20261013"
STD = WORK / "standard-packages-culture-species-v1"
ARCH = WORK / "evidence-archive-v1"
TARGET = "data/nomenclature/batches/attempts/M3-final-20261013-evidence"
BATCH = "M3-N2N4-20261011-0079"
BASE = f"data/nomenclature/batches/attempts/{BATCH}.final-20261013"
PKG = STD / "installation-root" / BASE
TASK = "/root/m3_final_delivery_verification_sol"
INPUTS = {}
COUNT = Counter()
KEYS = {"items":"item_id", "forms":"form_id", "chinese-origins":"claim_id", "name-analysis":"name_analysis_id",
        "dossiers":"dossier_id", "english-precedents":"precedent_id", "rendering-candidates":"rendering_id",
        "english-main-selections":"item_id", "terms":"term_id", "entities":"entity_id", "aliases":"alias_id",
        "term-variants":"term_variant_id", "relations":"relation_id", "sources":"source_id"}


def check(ok, name, detail=None):
    if not ok:
        raise AssertionError((name, detail))
    COUNT[name] += 1


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda:f.read(1048576), b""):
            h.update(part)
    return h.hexdigest().upper()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def lock(path, expected=None, size=None):
    rec = {"path":rel(path), "sha256":sha(path), "bytes":path.stat().st_size}
    check(expected is None or rec["sha256"] == expected.upper(), "locked_input_hash", rec)
    check(size is None or rec["bytes"] == size, "locked_input_size", rec)
    if rec["path"] in INPUTS:
        check(INPUTS[rec["path"]] == rec, "input_not_drifting", rec)
    INPUTS[rec["path"]] = rec
    return rec


def js(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def jl(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def manifest(path, expected, components=True):
    lock(path, expected)
    if components:
        for entry in js(path).get("files", []):
            p = ROOT / entry["path"]
            if not p.is_file():
                p = path.parent / entry["path"]
            lock(p, entry["sha256"], entry.get("bytes"))


def pointer(obj, ptr):
    for part in ptr.split("/")[1:]:
        part = part.replace("~1", "/").replace("~0", "~")
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def set_pointer(obj, ptr, value):
    parts = ptr.split("/")[1:]
    for part in parts[:-1]:
        part = part.replace("~1", "/").replace("~0", "~")
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    last = parts[-1].replace("~1", "/").replace("~0", "~")
    obj[int(last) if isinstance(obj, list) else last] = value


def save(name, obj):
    data = (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode("utf-8")
    p = OUT / name
    if p.exists() and (OUT / "output-locks.json").exists():
        check(p.read_bytes() == data, "audit_reproduces_exactly", name)
    else:
        p.write_bytes(data)


def main():
    # Reuse the frozen v1 audit, rather than rerun its 37,264 origin/link checks.
    manifest(AUDIT_V1 / "output-locks.json", "DE3A514F3F396D888857C79EEADDD73B19FB127B0202A471EA4BD999668E0C9E", False)
    lock(AUDIT_V1 / "REPORT.md", "D8D592655EEA82E82B03B8D0067143D6A4A0E63F875D2EBFC7365AD1E8DC56C0")
    manifest(V3 / "output-locks.json", "04E011FF4694F89BB637D23CCE02E6E068CF4A9D550F1E2E487BE60BDDAAB8ED")
    manifest(STD / f"{BATCH}.output-locks.json", "6A7610595F253CC6F54CAF7D24DA55FFEDA4C5C4195EED2D129CF5445B91ED84")
    manifest(CP / "output-locks.json", "C66457B858766C699A7A9F31366FA0B8D931226B557B2165BE97F855195EE0C8")
    manifest(SP / "output-locks.json", "696DF73C15CCDE6D8B1327525AFD0B875B9BD2005F393EB5B1EE7CC5AD38B120")
    manifest(LC / "output-locks.json", "DA912A6F5A61356491AC17C80D14A0C57EA93E12AA7BE0F7C2F32E59E1638096")
    manifest(ARCH / "output-locks.json", "CED986D62897936FC81FE8051A02ED55EC8567E0BA8A8AD2F0273DC84293BDD4", False)
    for path in (WORK / "compose_scoped_candidate.py", WORK / "make_standard_packages.py"):
        lock(path)
    lock(ROOT / "scripts/novel_pipeline.py", "C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750")

    def load_tables(base):
        result = {}
        for sub in ("nomenclature", "termbase", "research"):
            for path in (base / sub).glob("*.tsv"):
                if path.stem not in KEYS:
                    continue
                rows = tsv(path)
                key = KEYS[path.stem]
                check(len(rows) == len({row[key] for row in rows}), "table_row_keys_unique", rel(path))
                result[f"{sub}/{path.name}"] = {row[key]:row for row in rows}
                lock(path)
        return result

    before_tables = load_tables(V2 / "candidate-root")
    after_tables = load_tables(V3 / "candidate-root")
    expected = copy.deepcopy(before_tables)
    declared_fields = set()
    def apply(delta, target_key=None):
        tab = delta["table"]
        keyname = KEYS[Path(tab).stem]
        keys = delta.get("row_key") or delta.get("key") or {delta["key_field"]:delta["key_value"]}
        key = target_key or keys[keyname]
        field = delta["field"]
        row = expected[tab][key]
        check(row[field] in (delta["before"], delta["after"]), "P_delta_before_or_already_after_exact", (tab,key,field))
        row[field] = delta["after"]
        check(after_tables[tab][key][field] == delta["after"], "P_delta_after_exact_in_candidate", (tab,key,field))
        declared_fields.add((tab,key,field))

    culture = jl(CP / "exact-required-carrier-repairs.jsonl")
    species_owner = jl(SP / "owner-field-recommendations.jsonl")
    check(len(culture) == 276 and len(species_owner) == 209, "P_delta_counts_exact")
    for delta in culture + species_owner:
        apply(delta)
    exceptions = jl(CP / "owner-preferred-retained-exceptions.jsonl")
    check(len(exceptions) == 41, "culture_41_explicit_exceptions")
    for rec in exceptions:
        check(after_tables["termbase/terms.tsv"][rec["term_id"]]["en_preferred"] == rec["en_preferred_kept"], "culture_exception_owner_preferred_preserved", rec["item_id"])
        check(after_tables["nomenclature/english-main-selections.tsv"][rec["item_id"]]["english_main"] == rec["selected_expression_kept"], "culture_exception_selected_branch_preserved", rec["item_id"])
    reqs = js(SP / "selected-rendering-successor-requirements.json")["records"]
    allocations = jl(V3 / "successor-id-allocation.jsonl")
    check(len(reqs) == len(allocations) == 9, "nine_successor_requirements_and_allocations")
    selections = expected["nomenclature/english-main-selections.tsv"]
    renders = expected["nomenclature/rendering-candidates.tsv"]
    old_renders = before_tables["nomenclature/rendering-candidates.tsv"]
    archive_rows = {r["rendering_id"]:r for r in tsv(V3 / "candidate-root/nomenclature/history/nine-old-renderings-before-successors-20261013.tsv")}
    archive_version = js(V3 / "candidate-root/nomenclature/history/nine-old-renderings-source-version-20261013.json")
    check(archive_version["source_path"] == rel(V2 / "candidate-root/nomenclature/rendering-candidates.tsv") and
          archive_version["source_sha256"] == sha(V2 / "candidate-root/nomenclature/rendering-candidates.tsv"), "history_exact_source_version_bound")
    old_raw_lines = (V2 / "candidate-root/nomenclature/rendering-candidates.tsv").read_bytes().splitlines()
    raw_line_map = {line.split(b"\t",1)[0].decode("utf-8"):line for line in old_raw_lines[1:]}
    hist_raw_lines = (V3 / "candidate-root/nomenclature/history/nine-old-renderings-before-successors-20261013.tsv").read_bytes().splitlines()
    check(set(archive_rows) == {rec["current_selected_REND"] for rec in reqs}, "history_nine_row_set_exact")
    for line in hist_raw_lines[1:]:
        key = line.split(b"\t",1)[0].decode("utf-8")
        check(line == raw_line_map[key], "complete_old_history_line_bytes_exact", key)
    successor_by_old = {}
    for seq, (req, allocation) in enumerate(zip(reqs, allocations), 6977):
        item = req["item_id"]
        old = req["current_selected_REND"]
        new = f"REND-{seq:06d}"
        check(allocation["item_id"] == item and allocation["old_rendering_id"] == old and allocation["successor_rendering_id"] == new, "unique_outlet_allocation_exact_order_and_item", item)
        check(new not in old_renders and selections[item]["rendering_id"] == old, "successor_is_new_and_replaces_exact_old_selection", item)
        check(archive_rows[old] == old_renders[old], "complete_old_history_all_fields_exact", old)
        row = after_tables["nomenclature/rendering-candidates.tsv"][new]
        check(row["item_id"] == item and row["english_form"] == req["english_form"] and row["strategy"] == req["required_strategy"] and row["status"] == "approved", "new_successor_exact_P_fields", item)
        check(row["review_receipt_id"] == "", "new_successor_does_not_borrow_old_receipt", new)
        check(all(row[field] == "" for field in ("register","semantic_review","ecological_review","phonology_review","morphology_review","false_association_review","derivatives")), "new_successor_optional_prose_not_old_numeric_template", new)
        renders[old]["status"] = "shortlisted"
        renders[new] = copy.deepcopy(row)
        selections[item]["rendering_id"] = new
        declared_fields.add(("nomenclature/rendering-candidates.tsv",old,"status"))
        declared_fields.add(("nomenclature/english-main-selections.tsv",item,"rendering_id"))
        successor_by_old[old] = allocation
    lifecycle = jl(LC / "current-row-status-delta.jsonl")
    check(len(lifecycle) == 9, "lifecycle_status_delta_count")
    for d in lifecycle:
        check(d["field"] == "status" and d["before"] == "approved" and d["after"] == "shortlisted", "lifecycle_only_status_exact", d)
    strategies = jl(SP / "strategy-recommendations.jsonl")
    check(len(strategies) == 14 and all("inherit explicit" in d["decision"] for d in strategies[:8]) and all(d["decision"].startswith("new P") for d in strategies[8:]), "eight_inherited_six_new_P_strategy_classes_distinct")
    for d in strategies:
        target = selections[d["item_id"]]["rendering_id"]
        apply({**d,"row_key":{"rendering_id":target}}, target)
        for namekey, name in expected["nomenclature/name-analysis.tsv"].items():
            if name["item_id"] == d["item_id"]:
                name["recommended_strategy"] = d["after"]
                declared_fields.add(("nomenclature/name-analysis.tsv",namekey,"recommended_strategy"))
    check(expected == after_tables, "whole_candidate_tables_equal_only_authorized_field_actions_and_nine_rows")
    oldconds = jl(V2 / "candidate-root/materialization/conditional-forms-and-local-limits.jsonl")
    newconds = jl(V3 / "candidate-root/materialization/conditional-forms-and-local-limits.jsonl")
    cond = jl(SP / "missing-current-condition.jsonl")
    check(len(cond) == 1 and cond[0]["key"]["item_id"] == "NOM-003125" and cond[0]["before"] is None, "3125_exact_scoped_condition_insert")
    check(newconds == oldconds + [cond[0]["after"]], "all_old_conditions_and_3125_full_condition_transmitted")
    items = after_tables["nomenclature/items.tsv"]
    final_selections = after_tables["nomenclature/english-main-selections.tsv"]
    check(items["NOM-000052"]["canonical_owner_id"] == items["NOM-000053"]["canonical_owner_id"] == "TERM-0005" and
          after_tables["termbase/terms.tsv"]["TERM-0005"]["en_preferred"] == "Qi Condensation" and
          final_selections["NOM-000053"]["english_main"] == "Qi Condensation Stage", "053_shared_canonical_head_not_stage_backfill")
    check(items["NOM-000138"]["canonical_owner_id"] == "ENT-0042" and after_tables["termbase/entities.tsv"]["ENT-0042"]["en_preferred"] == "explosive core" and final_selections["NOM-000138"]["english_main"] == "green core", "138_canonical_explosive_core_distinct_from_item_green_core")
    c669 = [d for d in culture if d["item_id"] == "NOM-000669" and d["field"] == "english_main"]
    check(len(c669) == 1 and c669[0]["after"] == "Gold in Yunxia; One of the Five Elements Still Missing" and "current" in c669[0]["decision_nature"].lower(), "669_current_P_not_mislabeled_old_A")
    check(after_tables["nomenclature/rendering-candidates.tsv"][final_selections["NOM-000671"]["rendering_id"]]["strategy"] == "hybrid", "671_full_expression_hybrid_correction")

    # The old association index and raw evidence are reused by exact hashes.
    lock(V3 / "candidate-root/materialization/source-association-index.jsonl", "844832175AB5266BB4EB1DB9CC6F33642ADCAB664C4355248F8DF185E8ABA71D")
    old_current = jl(USE / "current/actual-use-payloads.jsonl")
    lock(USE / "current/actual-use-payloads.jsonl", "85BBAFF0BB3BA8728B70AFC2D0D93229984DEEA3066E1D0ED8FEDFA2154F4660")
    current = jl(V3 / "candidate-root/materialization/current-use-payloads.jsonl")
    raw_lines = (V3 / "candidate-root/materialization/actual-use-payloads.jsonl").read_bytes().splitlines()
    index = jl(V3 / "candidate-root/materialization/source-association-index.jsonl")
    projection_deltas = jl(V3 / "candidate-root/materialization/current-use-projection-deltas.jsonl")
    first_deltas = jl(USE / "applied-current-projection-deltas.jsonl")
    lock(USE / "applied-current-projection-deltas.jsonl", "AF24619914DAA6B14E52EE2B135E0200F971596A543114008D64CB19B1570189")
    check(projection_deltas[:len(first_deltas)] == first_deltas and len(first_deltas) == 106, "v1_projection_log_prefix_retained_exactly")
    increments = projection_deltas[len(first_deltas):]
    check(len(current) == len(old_current) == len(index) == 43723, "current_record_count_unchanged")
    expected_current = copy.deepcopy(old_current)
    head_changes = {d["item_id"]:d for d in culture if d["table"] == "nomenclature/english-main-selections.tsv" and d["field"] == "english_main"}
    seen = set()
    delta_kind_counts = Counter()
    for d in increments:
        n, ptr = d["line_1_based"], d["json_pointer"]
        check((n,ptr) not in seen, "new_projection_targets_unique", (n,ptr))
        seen.add((n,ptr))
        record = expected_current[n-1]
        check(hashlib.sha256(raw_lines[n-1]).hexdigest().upper() == d["record_sha256"] and pointer(record,ptr) == d["before"], "new_projection_exact_raw_hash_and_current_before", (n,ptr))
        if ptr == "/selected_english_main" or ptr.startswith("/associated_english_mains/"):
            item = record["item_id"] if ptr == "/selected_english_main" else record["associated_item_ids"][int(ptr.rsplit("/",1)[1])]
            check(item == d["item_id"] and d["before"] == head_changes[item]["before"] and d["after"] == head_changes[item]["after"], "new_head_projection_exact_P_item_and_value", (n,ptr))
            check(d["source_tuple"] == index[n-1]["source_tuple"], "new_head_projection_source_tuple_exact", n)
            delta_kind_counts["nine_full_head_fields"] += 1
        else:
            oldrid = d["before"]
            check(oldrid in successor_by_old, "new_REND_projection_is_declared_successor", (n,ptr))
            item = record["item_id"] if ptr == "/standard_rendering_id" else record["associated_item_ids"][int(ptr.rsplit("/",1)[1])]
            check(ptr == "/standard_rendering_id" or ptr.startswith("/associated_rendering_ids/"), "new_projection_only_allowed_REND_header_fields", ptr)
            check(item == d["item_id"] == successor_by_old[oldrid]["item_id"] and d["after"] == successor_by_old[oldrid]["successor_rendering_id"], "new_REND_projection_true_item_and_successor", (n,ptr))
            delta_kind_counts["nine_REND_successor_pointer_fields"] += 1
        set_pointer(record, ptr, d["after"])
    check(current == expected_current, "v3_current_equals_only_new_exact_projection_deltas")
    changed_record_numbers = [n for n,(a,b) in enumerate(zip(old_current,current),1) if a != b]
    for n,(a,b) in enumerate(zip(old_current,current),1):
        check(a["payload"] == b["payload"], "historical_payload_and_conditions_unchanged_from_v1", n)
    expected_projection_targets = set()
    for n,r in enumerate(old_current,1):
        if r.get("item_id") in head_changes and r["selected_english_main"] != head_changes[r["item_id"]]["after"]:
            expected_projection_targets.add((n,"/selected_english_main"))
        for k,item in enumerate(r.get("associated_item_ids", [])):
            if item in head_changes and r["associated_english_mains"][k] != head_changes[item]["after"]:
                expected_projection_targets.add((n,f"/associated_english_mains/{k}"))
        if r.get("standard_rendering_id") in successor_by_old:
            expected_projection_targets.add((n,"/standard_rendering_id"))
        for k,rid in enumerate(r.get("associated_rendering_ids", [])):
            if rid in successor_by_old:
                expected_projection_targets.add((n,f"/associated_rendering_ids/{k}"))
    check(seen == expected_projection_targets, "all_explicit_direct_projection_targets_are_complete")

    sys.path.insert(0,str(ROOT / "scripts"))
    import novel_pipeline as np
    np_tables = {name:tsv(V3 / "candidate-root/nomenclature" / f"{name}.tsv") for name in np.NOMENCLATURE_TABLE_SCHEMAS}
    tb = {name:tsv(V3 / "candidate-root/termbase" / f"{name}.tsv") for name in np.TERMBASE_TABLE_SCHEMAS}
    sources = after_tables["research/sources.tsv"]
    membership_rows = tsv(V3 / "candidate-root/materialization/m3-package-membership-after-reservations.tsv")
    membership = {row["item_id"]:row for row in membership_rows}
    ids = sorted(item for item,row in membership.items() if row["package"] == "0079")
    dossier_path = STD / "installation-root" / f"{BASE}.producer.json"
    doc = js(dossier_path)
    check(len(ids) == len(doc["item_records"]) == 94 and [r["item_id"] for r in doc["item_records"]] == ids, "0079_exact_94_member_set_and_order")
    check(np.M3_N2N4_PRODUCER_REQUIRED_KEYS <= doc.keys() and all(np.M3_N2N4_ITEM_RECORD_REQUIRED_KEYS <= r.keys() for r in doc["item_records"]), "0079_standard_required_keys_present")
    check(doc["mechanical_preparation"]["task_id"] == "/root/m3_final_combination_astra" and doc["mechanical_preparation"]["intended_actual_producer_task_id"] == "/root/m3_p_species_artifacts" and doc["mechanical_preparation"]["final_producer_confirmed"] is False and doc["mechanical_preparation"]["literary_authorship"] is False, "mechanical_preparation_not_actual_P_signature")
    input_doc = js(PKG / "input-manifest.json")
    snapshot_path = ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    lock(snapshot_path, "423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53")
    snapshot = js(snapshot_path)
    pure_input = {"schema_version":1,"stage":"M3","batch_id":BATCH,"m2_snapshot_sha256":sha(snapshot_path),
                  "m2_chinese_projection_sha256":snapshot["chinese_projection_sha256"],
                  "item_inputs":[{"item_id":item,"m2_item_subject_sha256":np.nomenclature_item_subject_sha256(item,"M2",item_owners=items,tables=np_tables)} for item in ids]}
    check(input_doc == pure_input and np.canonical_payload_sha256(input_doc) == doc["input_manifest_sha256"] == "A9646719365CB8283F8CBF798DDCD5A936F07141FA73E8B0CFEB64C9004937BD", "0079_exact_public_M2_projection_manifest_hash")
    formal_tables = {name:tsv(ROOT / "data/nomenclature" / f"{name}.tsv") for name in ("items","forms","chinese-origins","name-analysis")}
    for name in formal_tables:
        lock(ROOT / "data/nomenclature" / f"{name}.tsv")
    formal_items = {r["item_id"]:r for r in formal_tables["items"]}
    grouped = defaultdict(lambda:defaultdict(list))
    for name in ("rendering-candidates","name-analysis","english-precedents"):
        for row in np_tables[name]:
            grouped[name][row["item_id"]].append(row)
    uses = jl(PKG / "actual-use-current.jsonl")
    expected_indices = [entry for entry in index if "0079" in entry["packages"]]
    check(len(uses) == len(expected_indices) == 12122, "0079_all_current_package_aggregate_records_present")
    use_by_item = defaultdict(list)
    for use, association in zip(uses, expected_indices):
        n = association["aggregate_line_1_based"]
        expected_use = {"association":association,"explicit_dependency_edges":[],"current_projection":current[n-1],
                        "raw_source":{"formal_target_path":TARGET+"/actual-use/actual-use-payloads.jsonl","aggregate_line_1_based":n,"raw_record_sha256":association["raw_record_sha256"]},
                        "current_scope_roles":["existing-structural-or-original-package-route"]}
        check(use == expected_use, "0079_exact_current_use_association_conditions_and_scope_roles", n)
        for item in association["linked_item_ids"]:
            if item in ids:
                use_by_item[item].append(association["source_key_sha256"])
    shared = jl(PKG / "shared-package-bounded-records.jsonl")
    check(shared == [{"association":entry,"current_projection":current[entry["aggregate_line_1_based"]-1]} for entry in index if "shared" in entry["packages"]] and len(shared) == 47, "0079_all_shared_payloads_retained_without_owner_invention")
    check(jl(PKG / "conditional-forms-and-local-limits.jsonl") == [row for row in newconds if row["item_id"] in ids] == [], "0079_empty_separate_conditional_carrier_not_absence_of_limits")
    strategy_counts = Counter()
    for rec in doc["item_records"]:
        item = rec["item_id"]
        m2 = np.nomenclature_item_subject_sha256(item,"M2",item_owners=items,tables=np_tables)
        m3 = np.nomenclature_item_subject_sha256(item,"M3",item_owners=items,tables=np_tables,research_source_metadata=sources,termbase_tables=tb)
        check(m2 == rec["m2_item_subject_sha256"] == np.nomenclature_item_subject_sha256(item,"M2",item_owners=formal_items,tables=formal_tables) and m3 == rec["item_subject_sha256"], "0079_item_M2_and_M3_public_fingerprints_exact", item)
        sel = final_selections[item]
        candidates = grouped["rendering-candidates"][item]
        approved = [row for row in candidates if row["status"] == "approved"]
        check(len(approved) == 1 and approved[0]["rendering_id"] == sel["rendering_id"] == rec["selected_rendering_id"], "0079_one_current_selected_candidate_REND", item)
        strategy_counts[approved[0]["strategy"]] += 1
        pids = {row["source_id"] for row in grouped["english-precedents"][item] if row.get("source_id")}
        exact_projection = {"item":items[item],"selection":sel,"rendering_candidates":candidates,"name_analysis":grouped["name-analysis"][item],
                            "promotion":np.m3_item_promotion_projection(item,item_owners=items,termbase_tables=tb),"english_precedents":grouped["english-precedents"][item],
                            "linked_sources":[sources[source] for source in sorted(pids)]}
        check(rec["exact_current_projection"] == exact_projection and rec["effective_inherited_literary_chain"] == membership[item], "0079_all_exact_tables_owner_source_and_chain_projection", item)
        check(rec["actual_uses"]["source_key_sha256s"] == use_by_item[item] and rec["actual_uses"]["explicit_dependency_edges"] == [] and rec["actual_uses"]["conditional_carrier"] is None, "0079_item_use_keys_and_typed_carrier_exact", item)
        check(rec["actual_uses"]["counts_are_aggregate_records_not_unique_occurrences"] is True, "0079_use_count_limit_retained", item)
    subject = np.m3_n2n4_batch_subject_sha256(ids,item_owners=items,tables=np_tables,research_source_metadata=sources,termbase_tables=tb)
    check(subject == doc["subject_sha256"] == "4107B6F7A73F7D197A729945C6D133CB2B7C9949C0D3199F64B8E39F4DE6747F", "0079_public_batch_subject_fingerprint_exact")
    check(dict(strategy_counts) == {"semantic-calque":53,"hybrid":22,"descriptive-compound":13,"literary-neologism":6}, "0079_effective_strategy_distribution_exact")
    for asset in doc["attachments"] + doc["same_P_lifecycle_supplement"]:
        p = ROOT / asset["candidate_local_path"]
        lock(p, asset["sha256"], asset["bytes"])
        check(asset["formal_target_path"] == p.relative_to(STD / "installation-root").as_posix(), "0079_asset_target_and_local_reference_match", rel(p))
    check(doc["input_manifest"]["file_sha256"] == sha(PKG / "input-manifest.json") and doc["input_manifest"]["canonical_payload_sha256"] == doc["input_manifest_sha256"], "0079_input_manifest_file_and_canonical_hash_distinct_correct")
    reservations = tsv(V3 / "receipt-id-reservations.tsv")
    check(doc["reserved_receipts_only"] == [row for row in reservations if row["batch_id"] == BATCH] and len(doc["reserved_receipts_only"]) == 3, "0079_receipts_are_only_exact_reservations")
    check(not tsv(V3 / "candidate-root/receipts.tsv"), "candidate_has_no_new_receipt_rows")

    # Resolve this package's explicit original P/C/A and condition references.
    # Root's full archive hash check is inherited; only needed references are
    # inspected here. Formal tracked data references need not be copied again.
    archive_path = ROOT / doc["complete_literary_evidence_archive"]["candidate_local_path"]
    lock(archive_path, doc["complete_literary_evidence_archive"]["sha256"])
    archive = js(archive_path)
    check(not archive["unresolved_historical_paths"], "archive_declares_no_unresolved_historical_paths")
    refs = []
    def resolve(reference, expected_hash=None):
        match = re.fullmatch(r"(.+):([0-9]+)", reference)
        symbolic = reference.endswith(":adopted-operation")
        path_string = match.group(1) if match else reference.rsplit(":",1)[0] if symbolic else reference
        p = ROOT / path_string
        check(p.is_file(), "0079_original_reference_resolves", reference)
        value = lock(p, expected_hash)
        archived = [entry for entry in archive["files"] if entry["original_path"] == path_string or entry["sha256"] == value["sha256"]]
        copied = []
        for entry in archived:
            q = ROOT / entry["candidate_local_path"]
            check(q.is_file(), "0079_needed_archive_copy_resolves", entry["original_path"])
            copied.append(entry["formal_target_path"])
        if match:
            source_lines = p.read_text(encoding="utf-8-sig").splitlines()
            line = int(match.group(2))
            check(0 < line <= len(source_lines) and bool(source_lines[line-1].strip()), "0079_exact_selection_line_resolves", reference)
            bound_items = [item for item in ids if membership[item]["selection_locator"] == reference]
            if p.suffix == ".jsonl" and bound_items:
                source_row = json.loads(source_lines[line-1])
                check(len(bound_items) == 1 and source_row["item_id"] == bound_items[0], "0079_selection_source_line_exact_item_owner", reference)
        symbolic_binding = None
        if symbolic:
            bound_items = [item for item in ids if membership[item]["selection_locator"] == reference]
            check(bound_items == ["NOM-000952"], "0079_symbolic_adopted_operation_scope_exact", bound_items)
            operations = js(p)["operations"]
            ops = [operation for operation in operations if operation.get("selector",{}).get("item_id") == "NOM-000952" and operation.get("field") == "/producer_choice"]
            check(len(ops) == 1 and ops[0]["new"] == final_selections["NOM-000952"]["english_main"], "0079_symbolic_locator_resolves_exact_item_operation_not_invented_line", reference)
            symbolic_binding = {"item_id":"NOM-000952","operation":ops[0]["operation"],"field":ops[0]["field"]}
        refs.append({"reference":reference,"sha256":value["sha256"],"archive_formal_targets":copied,"symbolic_operation_binding":symbolic_binding,"route":"exact original path; hash-identical archive copy when listed; otherwise unchanged tracked formal evidence"})
    unique_refs = {}
    for item in ids:
        chain = membership[item]
        unique_refs[chain["selection_locator"]] = chain["selection_source_sha256"]
        unique_refs[chain["effective_package_A_path"]] = chain["effective_package_A_sha256"]
    for reference, expected_hash in sorted(unique_refs.items()):
        resolve(reference, expected_hash)
    formal_A = "data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining"
    needed = {
        formal_A+"/P-BA-field-rationale.md":"C0421F08282FC0E120DEFBE5853E522BC6B1E45260C3E17132DD4BDB7A593E24",
        formal_A+"/P-BA-effective-representation.json":"1C21798770C8064B4AB0DE3CDBB589BD5E498400386954F6849EDB8D7DDAF3CD",
        formal_A+"/C-BF-counter-review.md":"5C6365E02901D074919C5D526ED0EB911D8A7CA652D4BEEFA48C6D08890685D3",
        formal_A+"/P-n-item-choices.jsonl":"71385459C112CF883708F83C6C5E6683AED6961B753DCEB72BE1A851C96A4563",
        formal_A+"/P-n-derived-use-routing.jsonl":"2E037E112B5D7C761F751A795809E5DAA3213CFF703CC73169072462750004D9",
    }
    for reference, expected_hash in needed.items():
        resolve(reference, expected_hash)
        if reference.endswith(".json"):
            js(ROOT / reference)
        elif reference.endswith(".jsonl"):
            jl(ROOT / reference)
    check(sha(ROOT / "scripts/novel_pipeline.py") == "C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750", "pipeline_unchanged_after_pure_projection")
    result = {
        "canonical_task_id":TASK,"status":"declared v3 field deltas, outer current projections and locked 0079 fingerprints verified; not full semantic closure, final P or literary acceptance",
        "culture_field_deltas":276,"culture_retained_owner_exceptions":41,"species_owner_field_deltas":209,
        "species_strategy_inherited":8,"species_strategy_new_P":6,"successor_REND_ids":[r["successor_rendering_id"] for r in allocations],
        "old_REND_complete_history_preserved":9,"new_REND_old_receipt_copies":0,"3125_current_condition_inserted_exactly":True,
        "v1_projection_prefix_retained":106,"new_projection_field_count":len(increments),"new_projection_kind_counts":dict(delta_kind_counts),
        "new_projection_modified_aggregate_records":len(changed_record_numbers),"current_aggregate_record_count":len(current),
        "0079_members":94,"0079_package_aggregate_records":len(uses),"0079_shared_records":len(shared),
        "0079_strategy_counts":dict(strategy_counts),"0079_input_manifest_canonical_sha256":doc["input_manifest_sha256"],"0079_subject_sha256":subject,
        "0079_guard_evidence":"Root-reported genuine public-function M2 guard completed in original preparation; this audit independently recomputes pure public M2/M3 projections only, not a new M2 acceptance or forged reuse proof.",
        "0079_resolved_explicit_reference_count":len(refs),"archive_whole_hash_result_inherited_from_root":True,
        "dependency_limit":"v3 source-association index remains the exact v1 index; its known NOM356 -> NOM2005 dependency index limitation is not deemed fixed here. 0079 has no dependency edge; other packages/unlocked common outputs are not certified.",
        "known_next_successor_not_audited":"Root's subsequent update reports the actual 0079 P identified 365 current records / 542 inner fields still needing the existing Heavenly/original-spirit successors. These later repairs were not consumed by this frozen v3/0079 subject and are not independently verified here. Outer projection correctness does not certify complete semantic transmission.",
        "acceptance_limit":"M1/M2 acceptance unchanged; no final P confirmation or C/A/receipt is asserted; M3 not accepted; M4/TP5/translation not authorized.",
    }
    save("mechanical-checks.json",result)
    save("reference-checks.json",{"canonical_task_id":TASK,"scope":"0079 explicit membership selection/A references plus exact P/C and condition chain; not whole-archive literary rereading","references":refs})
    save("input-locks.json",{"canonical_task_id":TASK,"files":[INPUTS[key] for key in sorted(INPUTS)]})
    if (OUT / "REPORT.md").exists():
        names = ("REPORT.md","verify_increment.py","mechanical-checks.json","reference-checks.json","input-locks.json")
        save("output-locks.json",{"canonical_task_id":TASK,"status":"scoped increment verification artifacts; no literary acceptance","files":[{"path":rel(OUT/name),"sha256":sha(OUT/name),"bytes":(OUT/name).stat().st_size} for name in sorted(names)]})
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
