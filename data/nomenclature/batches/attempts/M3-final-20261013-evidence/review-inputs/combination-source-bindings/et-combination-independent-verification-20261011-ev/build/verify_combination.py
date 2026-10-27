from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

SCRIPT = Path(__file__).resolve()
JOB = SCRIPT.parents[1]
REPO = SCRIPT.parents[5]
BUILD = JOB / "build"
TARGET_BUILD = REPO / "build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build"
TARGET = TARGET_BUILD / "candidate-combination"
REPLAY = BUILD / "candidate-combination"
REPORT = BUILD / "replay-comparison.json"


def digest(path: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest().upper(), size


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_tsv(root: Path, rel: str) -> list[dict[str, str]]:
    with (root / rel).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def read_jsonl(root: Path, rel: str) -> list[dict]:
    with (root / rel).open(encoding="utf-8-sig") as f:
        return [json.loads(line) for line in f if line.strip()]


def unlisted_files(root: Path, lock: dict) -> list[str]:
    listed = {row["path"] for row in lock["files"]}
    return sorted(
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and p.name != "output-locks.json"
        and p.relative_to(root).as_posix() not in listed
    )


def main() -> None:
    failures: list[str] = []
    observations: list[str] = []

    target_lock_path = TARGET / "output-locks.json"
    replay_lock_path = REPLAY / "output-locks.json"
    target_lock = read_json(target_lock_path)
    replay_lock = read_json(replay_lock_path)
    if target_lock != replay_lock:
        failures.append("target and replay output-lock JSON differ")
    target_bad: list[str] = []
    replay_bad: list[str] = []
    for row in target_lock["files"]:
        for root, bad in ((TARGET, target_bad), (REPLAY, replay_bad)):
            p = root / row["path"]
            if not p.is_file():
                bad.append(row["path"] + " (missing)")
                continue
            actual, size = digest(p)
            if actual != row["sha256"] or size != row["bytes"]:
                bad.append(row["path"])
    if target_bad:
        failures.append(f"{len(target_bad)} target output files fail the frozen lock")
    if replay_bad:
        failures.append(f"{len(replay_bad)} replay files fail the replay lock")
    target_extra = unlisted_files(TARGET, target_lock)
    replay_extra = unlisted_files(REPLAY, replay_lock)
    if target_extra or replay_extra:
        failures.append("unlisted files exist under one or both candidate roots")

    same_handoff = (TARGET_BUILD / "handoff.md").read_bytes() == (BUILD / "handoff.md").read_bytes()
    same_manifest = (TARGET / "manifest.json").read_bytes() == (REPLAY / "manifest.json").read_bytes()
    if not same_handoff:
        failures.append("target and replay handoffs differ")
    if not same_manifest:
        failures.append("target and replay manifests differ")

    selections = read_tsv(REPLAY, "nomenclature/english-main-selections.tsv")
    selected = {r["item_id"]: r for r in selections}
    if len(selected) != len(selections):
        failures.append("main selection item IDs are not unique")
    blank_owner = [r for r in selections if not r["standard_owner_id"]]
    blank_owner_groups = Counter((r["selection_route"], r["package"]) for r in blank_owner)
    rendering_rows = read_tsv(REPLAY, "nomenclature/rendering-candidates.tsv")
    rendering_by_id = {r["rendering_id"]: r for r in rendering_rows}
    if len(rendering_by_id) != len(rendering_rows) or len(rendering_rows) != 6331:
        failures.append("REND IDs are duplicated or the combined row count is not 6331")
    linked = [r for r in selections if r["rendering_id"]]
    rendering_bad = [
        r["item_id"] for r in linked
        if r["rendering_id"] not in rendering_by_id
        or rendering_by_id[r["rendering_id"]]["item_id"] != r["item_id"]
        or rendering_by_id[r["rendering_id"]]["english_form"] != r["english_main"]
    ]
    if len(selections) != 3355 or len(linked) != 3348 or len(selections) - len(linked) != 7:
        failures.append("main selection / linked rendering counts differ from the frozen scope")
    if len(blank_owner) != 1236:
        failures.append("standard_owner_id blank count is not 1236")
    if rendering_bad:
        failures.append(f"{len(rendering_bad)} selected rendering links do not match the item/value")

    base_renderings = read_tsv(REPLAY, "evidence/ED03-base/candidate/nomenclature/rendering-candidates.tsv")
    base_rendering_by_id = {r["rendering_id"]: r for r in base_renderings}
    if len(base_rendering_by_id) != len(base_renderings):
        failures.append("inherited REND IDs are not unique")
    rendering_diffs = [
        rid for rid, row in base_rendering_by_id.items()
        if rid not in rendering_by_id or rendering_by_id[rid] != row
    ]
    new_rendering_ids = set(rendering_by_id) - set(base_rendering_by_id)
    if len(rendering_diffs) or len(new_rendering_ids) != 2621:
        failures.append("inherited/new REND row reconciliation failed")

    terms = read_tsv(REPLAY, "termbase/terms.tsv")
    base_terms = read_tsv(REPLAY, "evidence/ED03-base/candidate/termbase/terms.tsv")
    terms_by_id = {r["term_id"]: r for r in terms}
    base_terms_by_id = {r["term_id"]: r for r in base_terms}
    if len(terms_by_id) != len(terms) or len(terms) != 1309 or len(base_terms_by_id) != len(base_terms):
        failures.append("TERM IDs are duplicated or combined row count differs from 1309")
    new_term_ids = set(terms_by_id) - set(base_terms_by_id)
    changed_term_rows = []
    for term_id in set(terms_by_id) & set(base_terms_by_id):
        changed = [k for k in terms_by_id[term_id] if terms_by_id[term_id][k] != base_terms_by_id[term_id][k]]
        if changed:
            changed_term_rows.append((term_id, changed, base_terms_by_id[term_id]["status"], terms_by_id[term_id]["status"]))
    status_proposals = read_tsv(REPLAY, "termbase/term-status-representation-proposal.tsv")
    new_term_rows = [terms_by_id[i] for i in new_term_ids]
    if len(new_term_ids) != 521 or len(changed_term_rows) != 28:
        failures.append("TERM new-ID / status-only reconciliation failed")
    if any(changed != ["status"] or old != "proposed" or new != "provisional" for _, changed, old, new in changed_term_rows):
        failures.append("inherited TERM changes are not exactly proposed-to-provisional status changes")

    owner_reconciliation = []
    owner_specs = [
        ("EN01", "evidence/streams/EN01/owner-projection.jsonl", "jsonl", "canonical_owner_id"),
        ("EN02", "evidence/streams/EN02/candidate/termbase/owner-projection.tsv", "tsv", "current_M2_owner_id"),
        ("EN04", "evidence/streams/EN04/candidate/item-owner-projection.jsonl", "jsonl", "canonical_owner_id"),
    ]
    for route, rel, fmt, field in owner_specs:
        rows = read_jsonl(REPLAY, rel) if fmt == "jsonl" else read_tsv(REPLAY, rel)
        mismatches = []
        for row in rows:
            item_id = row["item_id"]
            expected = row.get(field, "") or ""
            if route == "EN02" and not expected:
                expected = row.get("inherited_0079_candidate_owner_id", "") or ""
            actual = selected.get(item_id, {}).get("standard_owner_id", "")
            if expected != actual:
                mismatches.append(item_id)
        owner_reconciliation.append({"route": route, "rows": len(rows), "owner_value_mismatches": len(mismatches)})
    en03_owner_after = read_tsv(REPLAY, "materialization/item-owner-projection-after.tsv")
    en03_mismatch = [
        r["item_id"] for r in en03_owner_after
        if r["candidate_standard_owner_id"] != selected[r["item_id"]]["standard_owner_id"]
    ]
    owner_reconciliation.append({"route": "EN03", "rows": len(en03_owner_after), "owner_value_mismatches": len(en03_mismatch)})
    if any(r["owner_value_mismatches"] for r in owner_reconciliation):
        failures.append("one or more explicit route owner values were not consumed exactly")

    local_id_map = read_tsv(REPLAY, "materialization/local-to-standard-id-map.tsv")
    unresolved_owner_routes = [r for r in local_id_map if r["key_type"] == "owner-table/category unresolved"]
    pending_fields = read_tsv(REPLAY, "materialization/pending-term-fields.tsv")
    category_holds = read_tsv(REPLAY, "materialization/owner-category-holds.tsv")
    single_holds = read_jsonl(REPLAY, "materialization/single-field-holds-for-P.jsonl")
    if len(unresolved_owner_routes) != 85 or len(category_holds) != 132 or len(pending_fields) != 521 or len(single_holds) != 7:
        failures.append("pending owner/category/term/expression field counts differ from the handoff")

    aggregate = read_jsonl(REPLAY, "materialization/actual-use-payloads.jsonl")
    aggregate_routes = Counter(r["route"] for r in aggregate)
    primary_misses = primary_main_mismatches = primary_rend_mismatches = 0
    associated_slots = associated_misses = associated_value_mismatches = 0
    for row in aggregate:
        item_id = row.get("item_id")
        if item_id:
            if item_id not in selected:
                primary_misses += 1
            else:
                s = selected[item_id]
                if row.get("selected_english_main") and row["selected_english_main"] != s["english_main"]:
                    primary_main_mismatches += 1
                if row.get("standard_rendering_id") and row["standard_rendering_id"] != s["rendering_id"]:
                    primary_rend_mismatches += 1
        ids = row.get("associated_item_ids") or []
        mains = row.get("associated_english_mains") or []
        rends = row.get("associated_rendering_ids") or []
        for index, associated_id in enumerate(ids):
            associated_slots += 1
            if associated_id not in selected:
                associated_misses += 1
                continue
            s = selected[associated_id]
            if index < len(mains) and mains[index] and mains[index] != s["english_main"]:
                associated_value_mismatches += 1
            if index < len(rends) and rends[index] and rends[index] != s["rendering_id"]:
                associated_value_mismatches += 1
    if len(aggregate) != 43723 or primary_misses or primary_main_mismatches or primary_rend_mismatches or associated_misses or associated_value_mismatches:
        failures.append("aggregate after payloads do not link to the selected English/REND values")

    # Check the EN02 local A-after source stream against its materialized aggregate
    # envelopes. A/C/P adjudication rows and after-operation rows are distinct
    # evidence records; only count the explicitly typed operation rows as spans.
    en02_local_a_rel = "evidence/streams/EN02/candidate/materialization/local-A-after-values.jsonl"
    en02_local_a = read_jsonl(REPLAY, en02_local_a_rel)
    en02_aggregate = [
        row for row in aggregate
        if row.get("source_path", "").endswith("/candidate/materialization/local-A-after-values.jsonl")
    ]
    en02_source_payloads = [json.dumps(row, ensure_ascii=False, sort_keys=True) for row in en02_local_a]
    en02_aggregate_payloads = [json.dumps(row.get("payload"), ensure_ascii=False, sort_keys=True) for row in en02_aggregate]
    en02_local_a_matches = (
        len(en02_local_a) == 222
        and len(en02_aggregate) == len(en02_local_a)
        and Counter(en02_aggregate_payloads) == Counter(en02_source_payloads)
    )
    en02_span_operations = [
        row for row in en02_local_a
        if row.get("record_type") == "exact-A-after-carrier-span-applied"
    ]
    en02_operation_ids = [row.get("A_operation_id") for row in en02_span_operations]
    if not en02_local_a_matches or len(en02_span_operations) != 9 or len(set(en02_operation_ids)) != 9:
        failures.append("EN02 local A-after source rows do not reconcile to nine distinct carried span operations")

    use_0079 = read_jsonl(REPLAY, "packages/0079/actual-use-after-combination.jsonl")
    use_0079_bad = []
    for row in use_0079:
        s = selected.get(row.get("item_id"))
        if not s or row.get("english_main_after_combination") != s["english_main"] or row.get("rendering_id_after_combination") != s["rendering_id"]:
            use_0079_bad.append(row.get("item_id"))
    bx = read_jsonl(REPLAY, "packages/0079/cross-package-fields-after.jsonl")
    nie_uses = read_jsonl(REPLAY, "packages/places/nie-trial-uses-after-combination.jsonl")
    nie_counts = Counter(r["item_id"] for r in nie_uses)
    if len(use_0079) != 9666 or use_0079_bad or len(bx) != 7 or len(nie_uses) != 175 or nie_counts != {"NOM-001389": 98, "NOM-001390": 77}:
        failures.append("0079 or Nie actual after consumer counts/values differ")

    package_counts = {}
    for rel in (
        "packages/0079/realm-operations-after.jsonl",
        "packages/0079/derived-use-routing-after-realms-A.jsonl",
        "packages/0080/name-analysis-after.jsonl",
        "packages/0080/use-delta-after.jsonl",
        "packages/0080/use-coverage-after.jsonl",
        "packages/organizations/actual-use-after.jsonl",
        "packages/organizations/five-span-adoption-after.jsonl",
        "packages/organizations/use-units-after.jsonl",
        "packages/titles/inherited-use-delta-after.jsonl",
        "packages/titles/daomo-use-after.jsonl",
        "packages/titles/interface-use-after.jsonl",
        "packages/species/context-use-map-after.jsonl",
        "packages/species/linked-use-records-after.jsonl",
        "packages/species/supplement-use-map-after.jsonl",
    ):
        package_counts[rel] = len(read_jsonl(REPLAY, rel))

    key_items = {i: {k: selected[i].get(k, "") for k in ("english_main", "rendering_id", "standard_owner_id", "selection_route", "selection_state", "conditional_constructions", "conditional_limit")} for i in (
        "NOM-001389", "NOM-001390", "NOM-003126", "NOM-001452", "NOM-001107", "NOM-003033", "NOM-003042", "NOM-000936"
    )}
    expected_values = {
        "NOM-001389": "Heavenly Venerable’s Nie Trials",
        "NOM-001390": "the grounds of the Heavenly Venerable’s Nie Trials",
        "NOM-003126": "the Temple of the Green Demon Scorpion",
        "NOM-001107": "Mirror of Deadly Thunder",
        "NOM-003033": "the Primordial Starfield's universal kill order",
        "NOM-003042": "oath of clan allegiance in the Primordial Starfield",
        "NOM-000936": "Ancient Demon star marks",
    }
    for item_id, value in expected_values.items():
        if key_items.get(item_id, {}).get("english_main") != value:
            failures.append(f"specified current main mismatch for {item_id}")
    if key_items["NOM-001452"]["rendering_id"] != "REND-004264":
        failures.append("NOM-001452 does not reuse REND-004264")

    # Reconcile the formal Chinese item table against active candidate membership.
    items = read_tsv(REPLAY, "nomenclature/items.tsv")
    membership = read_tsv(REPLAY, "materialization/m3-package-membership-after-reservations.tsv")
    item_ids = {r["item_id"] for r in items}
    member_ids = {r["item_id"] for r in membership}
    retired_ids = {r["retired_item_id"] for r in read_tsv(REPLAY, "materialization/retired-destination-index.tsv")}
    reserved_ids = {f"NOM-{n:06d}" for n in range(3359, 3396)}
    if len(item_ids) != len(items) or len(member_ids) != len(membership) or len(items) != 3338 or len(membership) != 3355:
        failures.append("item table or membership IDs are duplicated or row counts differ")
    if member_ids - item_ids != reserved_ids or item_ids - member_ids != retired_ids:
        failures.append("item table / membership / reservation / retired reconciliation failed")

    # Verify dispatch digest copies and retain the discrepancy as an observation, not input drift.
    correct_digest = "BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C"
    wrong_digest = "BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129CD9591A3A89C"
    current_prompt = (JOB / "prompt.txt").read_text(encoding="utf-8-sig")
    original_prompt = (TARGET_BUILD.parent / "prompt.txt").read_text(encoding="utf-8-sig")
    manifest = read_json(REPLAY / "manifest.json")
    note = manifest["input_lock_validation"]["EN04_lock_digest_note"]
    lock_digest = digest(REPLAY / "evidence/streams/EN04/handoff-locks.json")[0]
    prompt_digest_check = {
        "current_prompt_sha256": digest(JOB / "prompt.txt")[0],
        "ET02_original_prompt_sha256": digest(TARGET_BUILD.parent / "prompt.txt")[0],
        "current_prompt_has_correct_64": current_prompt.count(correct_digest) == 1,
        "ET02_prompt_has_correct_64": original_prompt.count(correct_digest) == 1,
        "EN04_actual_lock_sha256": lock_digest,
        "generator_expected_lock_sha256": correct_digest,
        "manifest_written_dispatch_digest": note["dispatch_digest"],
        "manifest_written_digest_length": len(note["dispatch_digest"]),
        "manifest_written_length_field": note["dispatch_digest_length"],
        "wrong_digest_is_input": wrong_digest in current_prompt or wrong_digest in original_prompt,
    }
    if lock_digest != correct_digest or not prompt_digest_check["current_prompt_has_correct_64"] or not prompt_digest_check["ET02_prompt_has_correct_64"]:
        failures.append("EN04 dispatch/lock digest source cross-check failed")
    if note["dispatch_digest"] == wrong_digest and note["dispatch_digest_length"] == 63:
        observations.append("Generator-authored manifest/handoff digest note is a 63-character typo; both prompts, generator lock constant, and actual EN04 lock carry the same correct 64-character SHA-256.")

    enpr_rows = read_tsv(REPLAY, "nomenclature/english-precedents.tsv")
    base_enpr_rows = read_tsv(REPLAY, "evidence/ED03-base/candidate/nomenclature/english-precedents.tsv")
    organization_source_keys = read_jsonl(REPLAY, "evidence/streams/EN01/organizations-37-local-precedent-keys.jsonl")
    enpr_n2_state = {
        "candidate_ENPR_rows": len(enpr_rows),
        "base_ENPR_rows": len(base_enpr_rows),
        "rows_unchanged": enpr_rows == base_enpr_rows,
        "organization_N2_source_keys": len(organization_source_keys),
    }
    if not enpr_n2_state["rows_unchanged"] or enpr_n2_state["organization_N2_source_keys"] != 65:
        failures.append("organization N2 source-key / ENPR non-addition reconciliation failed")

    field_confirmations = read_tsv(REPLAY, "materialization/standard-field-confirmations.tsv")
    source_rows = read_tsv(REPLAY, "research/sources.tsv")
    fgs = [r for r in source_rows if r["source_id"] == "SRC-M3-0079-FGS-GLOSSARY-2015"]
    fgs_holds = read_jsonl(REPLAY, "materialization/source-representation-hold.jsonl")
    fgs_binding_rows = [r for r in read_tsv(REPLAY, "evidence/streams/EN02/candidate/nomenclature/explicit-n2-source-bindings.tsv") if r["source_id"] == "SRC-M3-0079-FGS-GLOSSARY-2015"]
    version_pending = read_json(REPLAY / "materialization/current-version-binding-pending.json")
    if len(fgs) != 1 or not fgs_binding_rows:
        failures.append("FGS source registry/binding evidence is missing")
    if fgs and fgs[0].get("tier") == "institutional-terminology" and fgs[0].get("source_kind") == "dictionary":
        observations.append("FGS source metadata remains unchanged despite the tier/kind incompatibility; the locked source row says PDF text was read, while screenshot/visual page verification and the original online entry were not obtained.")
    if version_pending.get("current_M2_producer_candidate", {}).get("formally_accepted") is not False:
        failures.append("candidate version is not explicitly pending M2 acceptance")
    if len(status_proposals) != 28:
        failures.append("TERM status proposal count is not 28")

    summary = {
        "status": "PASS_WITH_TWO_BOUNDED_ARTIFACT_NOTES" if not failures else "FAIL",
        "failures": failures,
        "observations": observations + [
            "43,723 is the aggregate count of heterogeneous payload records, not a deduplicated count of distinct novel uses.",
            "EN04 report is a separate EN04-scope verification; it does not substitute for this combination check.",
            "No literary adjudication, formal write, or acceptance was performed; replay reused the frozen mapping and this verifier allocated no IDs.",
        ],
        "replay": {
            "target_candidate_root": str(TARGET),
            "replay_candidate_root": str(REPLAY),
            "target_output_lock_sha256": digest(target_lock_path)[0],
            "replay_output_lock_sha256": digest(replay_lock_path)[0],
            "file_count": len(target_lock["files"]),
            "target_files_verified": len(target_lock["files"]) - len(target_bad),
            "replay_files_verified": len(replay_lock["files"]) - len(replay_bad),
            "target_bad_files": target_bad,
            "replay_bad_files": replay_bad,
            "target_unlisted_files": target_extra,
            "replay_unlisted_files": replay_extra,
            "handoff_byte_identical": same_handoff,
            "handoff_sha256": digest(TARGET_BUILD / "handoff.md")[0],
            "manifest_byte_identical": same_manifest,
            "manifest_sha256": digest(TARGET / "manifest.json")[0],
            "generator_sha256": digest(BUILD / "combine_candidate.py")[0],
        },
        "inputs_validated_by_reproducer": manifest["input_lock_validation"],
        "selection_and_ids": {
            "selection_rows": len(selections),
            "linked_main_rows": len(linked),
            "single_field_holds_without_REND": len(selections) - len(linked),
            "standard_owner_id_blank_rows": len(blank_owner),
            "blank_owner_by_route_package": [
                {"route": route, "package": package, "count": count}
                for (route, package), count in sorted(blank_owner_groups.items())
            ],
            "selected_rendering_link_mismatches": len(rendering_bad),
            "existing_REND_row_differences": len(rendering_diffs),
            "new_REND_count": len(new_rendering_ids),
            "term_rows": len(terms),
            "new_TERM_count": len(new_term_ids),
            "new_TERM_pinyin_blank": sum(not r.get("pinyin", "").strip() for r in new_term_rows),
            "new_TERM_category_blank": sum(not r.get("category", "").strip() for r in new_term_rows),
            "inherited_TERM_status_only_changes": len(changed_term_rows),
            "unresolved_owner_table_routes": len(unresolved_owner_routes),
            "pending_term_field_rows": len(pending_fields),
            "owner_category_hold_rows": len(category_holds),
            "single_expression_hold_rows": len(single_holds),
            "owner_source_reconciliation": owner_reconciliation,
            "items_table_rows": len(items),
            "membership_rows": len(membership),
            "reserved_ids_only_in_membership": len(member_ids - item_ids),
            "retired_ids_only_in_items_table": len(item_ids - member_ids),
        },
        "actual_use_payloads": {
            "aggregate_records": len(aggregate),
            "records_by_route": dict(sorted(aggregate_routes.items())),
            "records_with_primary_item": sum(bool(r.get("item_id")) for r in aggregate),
            "records_without_single_primary_item": sum(not r.get("item_id") for r in aggregate),
            "associated_item_slots": associated_slots,
            "primary_link_misses": primary_misses,
            "primary_english_mismatches": primary_main_mismatches,
            "primary_REND_mismatches": primary_rend_mismatches,
            "associated_link_misses": associated_misses,
            "associated_english_or_REND_mismatches": associated_value_mismatches,
            "0079_effective_use_rows": len(use_0079),
            "0079_after_value_mismatches": len(use_0079_bad),
            "EN04_BX_after_fields": len(bx),
            "Nie_trial_use_rows": len(nie_uses),
            "Nie_trial_use_items": dict(sorted(nie_counts.items())),
            "EN02_local_A_after_source_rows": len(en02_local_a),
            "EN02_local_A_after_aggregate_rows": len(en02_aggregate),
            "EN02_local_A_after_payloads_exactly_reconciled": en02_local_a_matches,
            "EN02_exact_after_carrier_span_operations": len(en02_span_operations),
            "EN02_after_operation_ids": en02_operation_ids,
            "EN02_after_operation_values": [
                {"operation_id": row.get("A_operation_id"), "new_after_A": row.get("new_after_A")}
                for row in en02_span_operations
            ],
            "package_after_row_counts": package_counts,
        },
        "key_item_after_values": key_items,
        "dispatch_digest_cross_check": prompt_digest_check,
        "ENPR_and_organization_N2": enpr_n2_state,
        "standard_field_confirmation_rows": field_confirmations,
        "FGS_source_record": {
            "row_count": len(fgs),
            "explicit_EN02_binding_rows": len(fgs_binding_rows),
            "hold_rows": len([r for r in fgs_holds if r.get("source_id") == "SRC-M3-0079-FGS-GLOSSARY-2015"]),
            "tier": fgs[0].get("tier") if fgs else "",
            "source_kind": fgs[0].get("source_kind") if fgs else "",
            "allowed_use": fgs[0].get("allowed_use") if fgs else "",
            "notes": fgs[0].get("notes") if fgs else "",
        },
        "M2_version_binding": version_pending,
    }
    REPORT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": summary["status"],
        "failures": failures,
        "verified_files": len(target_lock["files"]) - len(target_bad),
        "output_lock_sha256": digest(replay_lock_path)[0],
        "report_path": str(REPORT),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
