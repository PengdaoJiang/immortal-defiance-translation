"""Exact six selected actual PROJECT outputs and the existing NAME reader only."""
import json
from datetime import datetime, timezone
import probe

p, ROOT, HERE = probe.p, probe.ROOT, probe.HERE
groups, tables, items, sources, raw_receipts = probe.load()
snapshot = probe.doc(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
old_ids = [snapshot[k] for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id")]
new_ids = ["RCP-20261025-7731", "RCP-20261025-7732", "RCP-20261025-7733"]
selected_old = p._pipeline_governance.validate_selected_task_receipts(old_ids,
    receipt_path=p.TASK_RECEIPTS_PATH, workspace_root=ROOT)
assert selected_old["valid"], selected_old["errors"]
selected = p._pipeline_governance.validate_selected_task_receipts(new_ids,
    receipt_path=probe.CANDIDATE / "task-receipts.tsv", workspace_root=ROOT)
assert selected["valid"], selected["errors"]
assert set(selected["validated_output_receipt_ids"]) == set(new_ids)
assert set(selected_old["validated_output_receipt_ids"]) == set(old_ids)
witness = p._m2_external_name_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=selected_old)
old_name = next(row for row in witness if row["name_analysis_id"] == "NAME-000996")
current_name = next(row for row in tables["name-analysis"] if row["name_analysis_id"] == "NAME-000996")
assert old_name == current_name
by_id = selected["by_id"]
role_docs = [probe.doc(ROOT / by_id[key]["output_path"]) for key in new_ids]
producer, counter, adjudication = role_docs
errors = p.validate_receipt_chain(selected, producer_receipt_id=new_ids[0], review_receipt_id=new_ids[1],
    adjudication_receipt_id=new_ids[2], stage="M2", scope_id="PROJECT", dossier_path=by_id[new_ids[0]]["output_path"],
    subject_sha256=producer["subject_sha256"])
assert not errors, errors
review_by_group = {row["group_id"]: row for row in counter["group_reviews"]}
adjudication_by_group = {row["group_id"]: row for row in adjudication["group_adjudications"]}
group_results = []
for group in groups:
    key = group["group_id"]
    digest = p.canonical_payload_sha256(group)
    c, a = review_by_group[key], adjudication_by_group[key]
    assert c["record_sha256"] == a["record_sha256"] == digest
    assert c["disposition"] == "pass" and a["disposition"] == "accepted"
    assert c["checked_input_ids"] == a["checked_input_ids"] == group["input_ids"]
    group_results.append({"group_id":key, "record_sha256":digest, "C":"pass", "A":"accepted",
        "C_reason":c.get("reason"), "A_reason":a.get("reason")})
result = {"recorded_at":datetime.now(timezone.utc).isoformat(),
    "scope":"actual selected-six registry output hashes/identity/chain and existing exact current-M2 NAME witness reader, not full registry outputs, full Chinese validation or a new acceptance",
    "selected_old_receipt_ids": selected_old["validated_output_receipt_ids"], "selected_old_valid":selected_old["valid"],
    "selected_new_receipt_ids": selected["validated_output_receipt_ids"], "selected_new_valid":selected["valid"],
    "official_registry_sha256":selected_old["registry_sha256"], "candidate_registry_sha256":selected["registry_sha256"], "actual_new_PROJECT_chain_errors":errors,
    "actual_NAME_000996_old_witness_equals_candidate_all_fields":True,
    "NAME_000996_status":current_name["status"], "NAME_000996_review_receipt_id":current_name["review_receipt_id"],
    "new_group_C_A_exact_current_record_matches":group_results, "direct_reads":probe.READS}
(HERE / "witness-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({key:value for key,value in result.items() if key not in {"new_group_C_A_exact_current_record_matches","direct_reads"}},ensure_ascii=False,indent=2))
