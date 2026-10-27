"""Check selected j3 metadata only; never output literary or English candidate text."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

JOB = Path(__file__).resolve().parent
REPO = next(p for p in JOB.parents if (p / "scripts/novel_pipeline.py").is_file())
RUNS = REPO / "build/cli-construction"
J3 = RUNS / "root-m2-combined-20261004-j3"
INPUTS = {}


def register(path):
    INPUTS[path.relative_to(REPO).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest().upper()
    return path


def read_json(path):
    return json.loads(register(path).read_text(encoding="utf-8"))


document = read_json(J3 / "nomenclature/input-dispositions.json")
groups = document["dispositions"]
selected = {claim_id for group in groups for claim_id in group["required_claim_ids"]}
group_map = {}
for group in groups:
    for claim_id in group["required_claim_ids"]:
        group_map.setdefault(claim_id, []).append(group)
claims = {}
claim_occurrences = 0
with register(J3 / "nomenclature/chinese-origins.tsv").open(encoding="utf-8", newline="") as stream:
    for row in csv.DictReader(stream, delimiter="\t"):
        if row["claim_id"] in selected:
            claims[row["claim_id"]] = row
            claim_occurrences += 1
source_ids = {row["source_id"] for row in claims.values()}
sources = {}
with register(J3 / "research/sources.tsv").open(encoding="utf-8", newline="") as stream:
    for row in csv.DictReader(stream, delimiter="\t"):
        if row["source_id"] in source_ids:
            sources[row["source_id"]] = row

validation = read_json(J3 / "validation.json")
screen = validation["external_screening"]
uncertain = {key: row for key, row in claims.items()
             if row["lineage"] == "uncertain" and row["status"] == "supported"}
uncertain_groups = {group["group_id"] for key in uncertain for group in group_map[key]}
qual_errors = {match.group(1) for err in validation["errors"]
               if (match := re.fullmatch(r"(ZHOR-[0-9]+): required external evidence is not a qualified Chinese cultural source", err))}
tiers = {"primary-source", "authoritative-reference", "peer-reviewed-research",
         "scholarly-monograph", "institutional-terminology"}
uuid = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
rows = []
for claim_id, claim in sorted(uncertain.items()):
    source = sources.get(claim["source_id"], {})
    attached = group_map[claim_id]
    members = [member for group in attached
               for member in group.get("inherited_chain", {}).get("members", [])
               if member["item_id"] == claim["item_id"] and claim_id in member["claim_ids"]]
    identities = []
    for group in attached:
        chain = group.get("inherited_chain", {})
        ids = [chain.get(role, {}).get("task_id", "") for role in ("producer", "counter_review", "adjudication")]
        identities.append(len(set(ids)) == 3 and all(uuid.fullmatch(key) for key in ids))
    rows.append({
        "claim_id": claim_id, "item_id": claim["item_id"], "source_id": claim["source_id"],
        "group_ids": [g["group_id"] for g in attached],
        "source_tier": source.get("tier"), "source_authority": source.get("authority_level"),
        "source_language": source.get("language"),
        "source_qualifies_metadata": source.get("tier") in tiers
            and source.get("authority_level") in {"primary", "scholarly", "institutional"}
            and source.get("language", "").split("-", 1)[0] in {"zh", "sa", "pi", "multilingual"},
        "source_and_claim_locators_present": bool(source.get("locator", "").strip() and claim["locator"].strip()),
        "exact_current_claim_in_member": len(members) == len(attached),
        "source_in_each_member": all(claim["source_id"] in member["source_ids"] for member in members),
        "three_distinct_declared_canonical_ids": all(identities),
        "group_in_saved_inherited_group_ids": all(g["group_id"] in screen["inherited_group_ids"] for g in attached),
    })

summary = {
    "scope": "j3 selected required_claim_ids and matching claim/source metadata; saved validator structural results only",
    "selected_unique_claim_ids": len(selected), "matching_claim_rows": claim_occurrences,
    "matching_unique_claim_rows": len(claims), "disposition_groups": len(groups),
    "supported_uncertain_claims": len(uncertain), "associated_unique_groups": len(uncertain_groups),
    "saved_qualification_error_claim_count": len(qual_errors),
    "saved_error_claims_exactly_match_uncertain_selection": qual_errors == set(uncertain),
    "all_source_metadata_qualifies": all(r["source_qualifies_metadata"] for r in rows),
    "all_source_and_claim_locators_present": all(r["source_and_claim_locators_present"] for r in rows),
    "all_exact_current_claim_in_member": all(r["exact_current_claim_in_member"] for r in rows),
    "all_source_in_each_member": all(r["source_in_each_member"] for r in rows),
    "all_three_distinct_declared_canonical_ids": all(r["three_distinct_declared_canonical_ids"] for r in rows),
    "all_groups_in_saved_inherited_group_ids": uncertain_groups <= set(screen["inherited_group_ids"]),
    "saved_valid": validation["valid"], "saved_chinese_research_complete": validation["chinese_research_complete"],
    "saved_screening_complete": screen["complete"],
    "saved_published_inherited_membership_count": len(screen["inherited_membership"]),
    "saved_missing_input_errors": [err for err in validation["errors"] if "M2 screening missing inputs:" in err],
}
for name in ("root-m2-combined-20261004-j3", "root-m2-combined-20261004-k2"):
    assembly = read_json(RUNS / name / "assembly-summary.json")
    summary[name] = {key: assembly[key] for key in ("input_total", "disposed_inputs", "groups", "formal_installation")}
    summary[name]["actual_missing_count"] = len(assembly["missing_input_ids"])
    assert assembly["input_total"] - assembly["disposed_inputs"] == len(assembly["missing_input_ids"])
assert len(selected) == len(claims) == claim_occurrences == 1617
assert len(uncertain) == 121 and len(uncertain_groups) == 119
assert qual_errors == set(uncertain)
assert all(summary[key] for key in summary if key.startswith("all_"))
out = {"summary": summary, "selected_uncertain_metadata": rows, "input_sha256": INPUTS,
       "limit": "No new full-pool validation or literary/source review. Declared UUID structure and saved group checks do not independently authenticate all historical runtimes."}
(JOB / "structured-observation.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
