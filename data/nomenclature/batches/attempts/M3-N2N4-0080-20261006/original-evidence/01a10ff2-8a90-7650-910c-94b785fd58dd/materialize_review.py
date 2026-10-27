"""Materialize the already-authored literary decisions against locked candidate rows.

This script performs linkage, coverage, count, and hash checks only. It does not
infer the meaning or identity of a use; those judgments are in
reviewed-exceptions.json, local-short-form-decisions.jsonl, and use-review.md.
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
from pathlib import Path


JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
LOCK = json.loads((JOB / "scope-lock.json").read_text(encoding="utf-8"))
TASK_ID = LOCK["task_id"]


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def write_jsonl(path: Path, rows: list[dict]) -> None:
    data = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)
    path.write_text(data, encoding="utf-8", newline="\n")


def pinyin_source_order(row: dict) -> tuple:
    meta = row.get("source_metadata", {})
    ordinal = meta.get("source_unit_ordinal", 10**9)
    anchor = row["anchor"]
    if anchor.endswith("#heading"):
        return ordinal, 0, 0, anchor
    m = re.search(r"-P(\d+)$", anchor)
    return ordinal, 1, int(m.group(1)) if m else 10**9, anchor


def main() -> None:
    input_locks = LOCK["inputs"]
    for input_name, input_record in input_locks.items():
        input_path = ROOT / input_record["path"]
        if not input_path.exists() or sha256(input_path) != input_record["sha256"]:
            raise SystemExit(f"Locked input mismatch: {input_name}")
    candidate_path = ROOT / input_locks["use_candidates"]["path"]
    naming_path = ROOT / input_locks["naming_proposals"]["path"]
    census_path = ROOT / input_locks["item_census"]["path"]
    selected_claims_path = ROOT / input_locks["m2_selected_claims"]["path"]
    candidates_all = read_jsonl(candidate_path)
    names_all = read_jsonl(naming_path)
    census = read_jsonl(census_path)
    claim_rows = read_jsonl(selected_claims_path)
    item_ids = LOCK["scope"]["item_ids"]
    item_id_set = set(item_ids)
    census_scope = {row["item_id"] for row in census if row.get("candidate_use_count", 10**9) <= 100}
    if len(census_scope) != 219 or census_scope != item_id_set:
        raise SystemExit("Locked scope is not exactly the <=100 temporary partition from item-census.jsonl.")
    names = {row["item_id"]: row for row in names_all if row["item_id"] in item_id_set}
    rows = [row for row in candidates_all if row["item_id"] in item_id_set]
    if len(names) != 219 or set(names) != item_id_set:
        raise SystemExit("Locked naming proposal scope is not exactly the 219-item scope.")
    if len(rows) != LOCK["counts"]["candidate_mapping_rows"]:
        raise SystemExit("Candidate row count differs from scope-lock.json.")
    if sha256(candidate_path) != input_locks["use_candidates"]["sha256"]:
        raise SystemExit("Locked use-candidates.jsonl hash mismatch.")
    if sha256(naming_path) != input_locks["naming_proposals"]["sha256"]:
        raise SystemExit("Locked naming.jsonl hash mismatch.")
    common_path = ROOT / "data/cli-construction/m3-han-uses-continuation-common-20261006.txt"
    agents_path = ROOT / "AGENTS.md"
    if sha256(common_path) != "1FB1F21EA152B02394E659069F05FBF3B17DFE5525EBF76760F8194EBEA6FCC8":
        raise SystemExit("The assigned common instructions changed during this task.")
    if sha256(agents_path) != "8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5":
        raise SystemExit("The repository AGENTS.md changed during this task.")
    paragraph_path = ROOT / input_locks["paragraphs"]["path"]
    paragraphs = read_jsonl(paragraph_path)
    paragraph_by_id = {row["paragraph_id"]: row for row in paragraphs}
    for row in rows:
        if row["source_kind"] == "critical-paragraph":
            source_paragraph = paragraph_by_id.get(row.get("paragraph_id"))
            if not source_paragraph or source_paragraph.get("zh_critical") != row.get("passage_text_zh_critical"):
                raise SystemExit(f"Candidate/source critical-text mismatch: {row['candidate_id']}")
    local_form_rows = read_jsonl(JOB / "local-short-form-decisions.jsonl")
    if len({row["local_form_id"] for row in local_form_rows}) != len(local_form_rows):
        raise SystemExit("Duplicate local short-form decision ID.")
    for row in local_form_rows:
        if row["item_id"] not in item_id_set or any(anchor not in paragraph_by_id for anchor in row["anchors"]):
            raise SystemExit(f"Unlinked local short-form decision: {row['local_form_id']}")

    exception_doc = json.loads((JOB / "reviewed-exceptions.json").read_text(encoding="utf-8"))
    exceptions = exception_doc["exceptions"]
    default_dispositions = exception_doc["default_dispositions"]
    exception_matches: dict[str, dict] = {}
    exception_ids: set[str] = set()
    for exception in exceptions:
        eid = exception["exception_id"]
        if eid in exception_ids:
            raise SystemExit(f"Duplicate exception ID: {eid}")
        exception_ids.add(eid)
        selector = exception["selector"]
        selected = []
        excluded = set(selector.get("exclude_candidate_ids", []))
        for row in rows:
            if row["item_id"] != exception["item_id"] or row["review_status"] != "unreviewed-candidate":
                continue
            if "surface" in selector and row["surface"] != selector["surface"]:
                continue
            if "anchors" in selector and row["anchor"] not in set(selector["anchors"]):
                continue
            if row["candidate_id"] in excluded:
                continue
            selected.append(row)
        expected = exception.get("expected_candidate_rows")
        if expected is not None and len(selected) != expected:
            raise SystemExit(f"{eid}: expected {expected} exact candidates, found {len(selected)}")
        if not selected:
            raise SystemExit(f"{eid}: selector matched no fresh candidate rows")
        for row in selected:
            cid = row["candidate_id"]
            if cid in exception_matches:
                raise SystemExit(f"Candidate {cid} assigned to two literary exceptions.")
            exception_matches[cid] = exception

    claim_by_id = {claim["claim_id"]: claim for claim in claim_rows}
    rows_by_item: dict[str, list[dict]] = collections.defaultdict(list)
    map_rows: list[dict] = []
    new_anchor_rows: dict[str, dict] = {}
    for row in rows:
        rows_by_item[row["item_id"]].append(row)
        item = names[row["item_id"]]
        cid = row["candidate_id"]
        form_notes = {f["form_id"]: f for f in item.get("current_forms", [])}
        roles = row.get("surface_roles", [])
        registered_ids = [r.get("form_id") for r in roles if r.get("role") == "registered-form" and r.get("form_id")]
        if cid in exception_matches:
            exc = exception_matches[cid]
            disposition = exc["disposition"]
            decision_ref = exc["exception_id"]
            source_note = exc["local_reading"]
            english_effect = exc["english_use_effect"]
            decision_origin = "this-task-literary-reading"
        elif row["review_status"] == "reviewed-as-resolved-referent":
            disposition = "inherited-exact-upstream-reviewed-resolved-referent"
            decision_ref = "PARENT-SIX-CLUSTER-REVIEW"
            source_note = "Exact row and status inherited from the locked parent review for one of its six completed same-spelling clusters; not re-read or re-adjudicated here."
            english_effect = "Carry only the upstream row's exact item mapping and limits."
            decision_origin = "inherited-exact-upstream-review"
        elif row["review_status"] == "reviewed-as-other-or-non-name-candidate":
            disposition = "inherited-exact-upstream-reviewed-other-or-non-name"
            decision_ref = "PARENT-SIX-CLUSTER-REVIEW"
            source_note = "Exact row and status inherited from the locked parent review for one of its six completed same-spelling clusters; not re-read or re-adjudicated here."
            english_effect = "Retain the upstream non-target or non-name disposition at this exact row."
            decision_origin = "inherited-exact-upstream-review"
        else:
            if row["review_status"] != "unreviewed-candidate":
                raise SystemExit(f"Unrecognized candidate review status: {row['review_status']}")
            if any(role.get("role") == "item-canonical" for role in roles):
                disposition = default_dispositions["item-canonical"]
                source_note = "The complete local critical-text paragraph/heading was read. In this context the canonical name points to the item-specific referent; item-specific uncertainty and disclosure limits remain those in the locked current name analysis."
                english_effect = default_dispositions["english_effect"]
            else:
                relation_types = {role.get("relation_type") for role in roles if role.get("role") == "registered-form"}
                if "title-surface" in relation_types:
                    disposition = default_dispositions["registered-title-surface"]
                elif "alias-surface" in relation_types or "abbreviation" in relation_types:
                    disposition = default_dispositions["registered-alias-or-abbreviation-surface"]
                else:
                    disposition = default_dispositions["registered-other-surface"]
                english_effect = default_dispositions["english_effect"]
                notes = [form_notes[fid].get("notes", "") for fid in registered_ids if fid in form_notes]
                source_note = "Locked registered form(s): " + " | ".join(notes) if notes else "Complete local paragraph/heading read; role/form boundary judged in context and linked to the locked item-specific N3 profile."
            decision_ref = "ITEM-" + row["item_id"]
            decision_origin = "this-task-literary-reading"
        meta = row.get("source_metadata", {})
        map_rows.append({
            "candidate_id": cid,
            "item_id": row["item_id"],
            "decision_ref": decision_ref,
            "decision_origin": decision_origin,
            "disposition": disposition,
            "english_candidate_status": "locked N3 proposal; unaccepted",
            "english_candidate": item.get("candidate"),
            "source": {
                "source_kind": row["source_kind"],
                "source_unit_id": row.get("source_unit_id"),
                "anchor": row["anchor"],
                "paragraph_id": row.get("paragraph_id"),
                "span_0_based": row.get("span_0_based"),
                "surface": row["surface"],
                "surface_roles": roles,
                "review_status_before_this_task": row["review_status"],
                "source_metadata": meta,
                "passage_sha256": hashlib.sha256(row.get("passage_text_zh_critical", "").encode("utf-8")).hexdigest().upper()
            },
            "registered_form_ids": registered_ids,
            "local_decision_note": source_note,
            "english_use_effect": english_effect,
            "inherited_review_record": ({
                "task_id": "01a10fc8-75c1-7751-bff0-ef7cccc21a13",
                "review_path": input_locks["use_review"]["path"],
                "review_sha256": input_locks["use_review"]["sha256"],
                "handoff_sha256": input_locks["use_handoff"]["sha256"],
                "scope": "only exact rows from the six completed same-spelling clusters"
            } if decision_origin == "inherited-exact-upstream-review" else None)
        })
        if row["review_status"] == "unreviewed-candidate":
            new_anchor_rows.setdefault(row["anchor"], row)

    if len(map_rows) != 4700 or len({row["candidate_id"] for row in map_rows}) != 4700:
        raise SystemExit("The exact candidate map must contain 4,700 unique rows.")
    new_rows = [row for row in rows if row["review_status"] == "unreviewed-candidate"]
    if len(new_rows) != 4498:
        raise SystemExit("Fresh candidate row coverage failed.")
    inherited = [row for row in rows if row["review_status"] != "unreviewed-candidate"]
    if len(inherited) != 202:
        raise SystemExit("Inherited row count differs from scope lock.")
    inherited_anchors = {row["anchor"] for row in inherited}
    overlap_anchors = set(new_anchor_rows) & inherited_anchors
    if len(inherited_anchors) != LOCK["counts"]["inherited_anchors"]:
        raise SystemExit("Inherited anchor count differs from scope lock.")

    # Fresh candidate rows define the new reading scope. Inherited rows remain
    # unreviewed here even when another selected item puts their paragraph in
    # the fresh reading scope.
    coverage = []
    for anchor, first in sorted(new_anchor_rows.items(), key=lambda kv: pinyin_source_order(kv[1])):
        same_anchor = [r for r in new_rows if r["anchor"] == anchor]
        coverage.append({
            "anchor": anchor,
            "source_kind": first["source_kind"],
            "source_unit_id": first.get("source_unit_id"),
            "paragraph_id": first.get("paragraph_id"),
            "source_unit_ordinal": first.get("source_metadata", {}).get("source_unit_ordinal"),
            "candidate_rows_read_together": len(same_anchor),
            "candidate_ids": [r["candidate_id"] for r in same_anchor],
            "reading_disposition": "complete critical paragraph read" if first["source_kind"] == "critical-paragraph" else "complete source-unit heading read"
        })
    expected_anchors = LOCK["counts"]["new_body_paragraph_anchors"] + LOCK["counts"]["source_unit_heading_rows"]
    if len(coverage) != expected_anchors or len(coverage) != 3780:
        raise SystemExit(f"Expected 3,780 fresh anchors, found {len(coverage)}")
    heading_count = sum(1 for row in coverage if row["source_kind"] == "source-unit-heading")
    body_count = sum(1 for row in coverage if row["source_kind"] == "critical-paragraph")
    if heading_count != 13 or body_count != 3767:
        raise SystemExit("Fresh heading/body anchor distribution differs from locked scope.")

    # One per locked item, with actual use counts/surfaces and the exact N3
    # limits attached. The prose judgment is shared only where the complete
    # reading found no listed local exception; all rows remain addressable.
    item_decisions = []
    for item_id in item_ids:
        item = names[item_id]
        own_rows = rows_by_item[item_id]
        use_counts = collections.Counter(r["surface"] for r in own_rows)
        role_counts = collections.Counter(
            role.get("relation_type", role.get("role", ""))
            for r in own_rows for role in r.get("surface_roles", [])
        )
        required = item.get("selected_m2_disposition", {}).get("required_claim_ids", [])
        selected = []
        for claim_id in required:
            claim = claim_by_id.get(claim_id)
            if claim:
                selected.append({
                    "claim_id": claim_id,
                    "status": claim.get("status"),
                    "claim_text": claim.get("claim_text"),
                    "source_id": claim.get("source_id"),
                    "locator": claim.get("locator"),
                    "accessed_at": claim.get("accessed_at"),
                    "evidence_limit": claim.get("notes")
                })
            else:
                raise SystemExit(f"Selected M2 claim is absent from locked input: {claim_id}")
        relevant_exceptions = [
            ex["exception_id"] for ex in exceptions if ex["item_id"] == item_id
        ]
        item_decisions.append({
            "decision_id": "ITEM-" + item_id,
            "task_id": TASK_ID,
            "item_id": item_id,
            "item_surface_zh": item["item_surface_zh"],
            "locked_english_candidate": item.get("candidate"),
            "candidate_status": item.get("n3", {}).get("proposal_status"),
            "candidate_mapping_rows": len(own_rows),
            "fresh_rows_read": sum(1 for r in own_rows if r["review_status"] == "unreviewed-candidate"),
            "inherited_exact_rows": sum(1 for r in own_rows if r["review_status"] != "unreviewed-candidate"),
            "surface_counts": dict(sorted(use_counts.items())),
            "source_role_counts": dict(sorted(role_counts.items())),
            "full_name_use_judgment": "All fresh mapped anchors for this item were read in full. Each non-exception canonical-name row is a direct personal-name reference to the item in its local context. Every different referent, non-name span, or source spelling competition is listed under the exact exception ID(s) below. Registered titles, aliases, abbreviations, disclosure, and speaker voice follow the attached locked item forms and the source's local boundary.",
            "english_naturalness_judgment": "The locked proposal functions naturally as an uninflected personal name in English prose. Keep the source's actual full-name, surname-only, given-name-only, title, intimate vocative, and first-person boundaries; do not add syllable meanings or mechanically repeat the canonical full name in address. This is use adaptation, not approval of the candidate.",
            "current_name_analysis": item.get("current_name_analysis"),
            "current_item_notes": item.get("current_item_notes"),
            "locked_current_forms_and_notes": item.get("current_forms", []),
            "n3_limits": {
                "strategy": item.get("n3", {}).get("strategy"),
                "spelling_rule": item.get("n3", {}).get("spelling_rule"),
                "source_basis": item.get("n3", {}).get("source_basis"),
                "conditional_structure_note": item.get("n3", {}).get("conditional_structure_note"),
                "item_specific_residuals": item.get("n3", {}).get("item_specific_residuals", []),
                "pronunciation": item.get("n3", {}).get("pronunciation")
            },
            "selected_m2_claims_only": selected,
            "exception_ids": relevant_exceptions,
            "review_state": "complete for this assigned use slice; production support only; not an accepted M3 package"
        })

    write_jsonl(JOB / "use-map.jsonl", map_rows)
    write_jsonl(JOB / "reading-coverage.jsonl", coverage)
    write_jsonl(JOB / "item-use-decisions.jsonl", item_decisions)

    # Counts are a summary of authored decisions, not quality scores/gates.
    by_disposition = collections.Counter(row["disposition"] for row in map_rows)
    summary = {
        "schema": "m3-han-use-continuation-materialization-summary-v1",
        "task_id": TASK_ID,
        "status": "complete assigned reading and use mapping; not accepted",
        "item_count": len(item_decisions),
        "mapping_rows": len(map_rows),
        "fresh_mapping_rows": len(new_rows),
        "inherited_exact_rows": len(inherited),
        "anchors_containing_both_fresh_and_inherited_rows": len(overlap_anchors),
        "fresh_unique_anchors_read": len(coverage),
        "fresh_body_paragraph_anchors_read": body_count,
        "fresh_source_unit_headings_read": heading_count,
        "volume_heading_candidates": 0,
        "paratext_candidates": 0,
        "exception_candidate_rows": len(exception_matches),
        "exception_group_count": len(exceptions),
        "disposition_counts": dict(sorted(by_disposition.items())),
        "scope_ids_sha256": LOCK["scope"]["ids_sha256_utf8_lf_final_newline"]
    }
    (JOB / "materialization-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    output_files = [
        "use-review.md",
        "reviewed-exceptions.json",
        "local-short-form-decisions.jsonl",
        "materialize_review.py",
        "use-map.jsonl",
        "reading-coverage.jsonl",
        "item-use-decisions.jsonl",
        "materialization-summary.json"
    ]
    # handoff-locks.json is itself the receipt artifact and does not self-hash.
    handoff = {
        "schema": "m3-han-use-continuation-handoff-v1",
        "task_id": TASK_ID,
        "task_id_source": "this job stdout.jsonl thread.started.thread_id",
        "status": "complete assigned production support; submitted for parent absorption; not accepted",
        "scope_lock": {
            "path": "scope-lock.json",
            "sha256": sha256(JOB / "scope-lock.json"),
            "item_ids_sha256_utf8_lf_final_newline": LOCK["scope"]["ids_sha256_utf8_lf_final_newline"],
            "item_count": 219
        },
        "inputs": [
            {"path": value["path"], "sha256": value["sha256"]}
            for value in input_locks.values()
        ] + [
            {"path": "AGENTS.md", "sha256": sha256(agents_path)},
            {"path": "data/cli-construction/m3-han-uses-continuation-common-20261006.txt", "sha256": sha256(common_path)}
        ],
        "upstream_identity": {
            "use_task_id": "01a10fc8-75c1-7751-bff0-ef7cccc21a13",
            "use_handoff_sha256": input_locks["use_handoff"]["sha256"],
            "naming_task_id": "01a10fcf-7643-7061-b3a4-5d6d54fcb17c",
            "naming_handoff_sha256": input_locks["naming_handoff"]["sha256"]
        },
        "reading": {
            "fresh_unique_anchors": len(coverage),
            "fresh_candidate_rows": len(new_rows),
            "inherited_exact_rows": len(inherited),
            "anchors_containing_both_fresh_and_inherited_rows": len(overlap_anchors),
            "fresh_body_paragraph_anchors": body_count,
            "fresh_source_unit_headings": heading_count,
            "volume_heading_candidates": 0,
            "paratext_candidates": 0,
            "reading_order": "source-unit ordinal, then source-unit heading and paragraph order; paragraphs at an anchor read once with all selected candidates together"
        },
        "artifacts": [
            {"path": name, "sha256": sha256(JOB / name)}
            for name in output_files
        ],
        "parent_review_note": "Counter-review must examine this locked production output as a whole. The inherited 202 rows remain attributed to the locked upstream review. This artifact does not assert package acceptance, formal receipt, or English approval."
    }
    (JOB / "handoff-locks.json").write_text(json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
