"""Read the exact 41 carrier witnesses; no candidate patch or acceptance tested."""
from pathlib import Path
import csv
import hashlib
import io
import json
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "project.json").is_file())
BASE = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-install-ready-20261023"
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p
READS = {}


def read(path):
    path = ROOT / path if isinstance(path, str) else path
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = {"path": path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    return raw


def locked(ref):
    raw = read(ref.get("path", ref.get("output_path")))
    assert hashlib.sha256(raw).hexdigest().upper() == ref.get("sha256", ref.get("output_sha256"))
    return json.loads(raw)


if __name__ == "__main__":
    binding = json.loads(read(BASE / "current-package-bindings.json"))
    registry = BASE / "successor-registry.tsv"
    rows = list(csv.DictReader(io.StringIO(read(registry).decode("utf-8-sig")), delimiter="\t"))
    by_id = {row["receipt_id"]: row for row in rows}
    ids = [package[key]["receipt_id"] for package in binding["packages"] for key in ("producer", "counter", "adjudicator")]
    receipts = p._pipeline_governance.validate_selected_task_receipts(ids, registry, workspace_root=ROOT)
    assert receipts["valid"], receipts["errors"]
    results = []
    for package in binding["packages"]:
        pr, cr, ar = [by_id[package[key]["receipt_id"]] for key in ("producer", "counter", "adjudicator")]
        producer, review, adjudication = [locked(row) for row in (pr, cr, ar)]
        assert not p.validate_receipt_chain(receipts, producer_receipt_id=pr["receipt_id"],
            review_receipt_id=cr["receipt_id"], adjudication_receipt_id=ar["receipt_id"], stage="M3",
            scope_id=package["batch_id"], dossier_path=pr["output_path"], subject_sha256=producer["subject_sha256"])
        confirmation = producer["current_producer_confirmation"]
        assert confirmation["confirmed"] is True and confirmation["task_id"] == producer["producer_task_id"] == pr["task_id"]
        assert confirmation["context_policy"] == producer["context_policy"] == pr["context_policy"] == "isolated-context"
        unsigned = locked({"path": confirmation["exact_unsigned_input_path"], "sha256": confirmation["exact_unsigned_input_sha256"]})
        for key in ("item_records", "attachments", "input_manifest_sha256", "subject_sha256", "batch_id"):
            assert producer[key] == unsigned[key]
        for doc, fields in ((review, ("readable_review", "actual_reading_scope")),
                            (adjudication, ("readable_adjudication", "actual_reading_scope"))):
            for field in fields:
                ref = doc[field]
                raw = read(ref["path"])
                assert hashlib.sha256(raw).hexdigest().upper() == ref["sha256"]
        predecessor_ref = producer["final_binding_and_inheritance"]["actual_package_predecessor"]
        predecessor = locked(predecessor_ref)
        old_by_item = {r["item_id"]: r for r in predecessor["item_records"]}
        review_by_item = {r["item_id"]: (i, r) for i, r in enumerate(review["item_reviews"])}
        a_by_item = {r["item_id"]: r for r in adjudication["item_adjudications"]}
        changed = set(producer["final_binding_and_inheritance"]["current_literary_change_item_ids"])
        assert changed == set(review["review_scope"]["current_literary_successor_items"]) == set(package["literary_changed_items"])
        assert review["review_scope"]["inherited_review"].strip()
        for index, record in enumerate(producer["item_records"]):
            declaration = record.get("n4_system_review", {}).get("promotion_representation")
            if not isinstance(declaration, dict):
                continue
            item = record["item_id"]
            assert item not in changed and record == old_by_item[item]
            _, c = review_by_item[item]
            a = a_by_item[item]
            assert c["recommendation"] == "accepted" and c["review_basis"] == "unchanged-complete-effective-P-C-A-inherited-not-newly-reread"
            assert c["producer_item_pointer"] == f"/item_records/{index}"
            assert c["item_subject_sha256"] == a["item_subject_sha256"] == record["item_subject_sha256"]
            assert a["disposition"] == "accepted" and a["reason"].strip() and a["selected_rendering_id"] == record["selected_rendering_id"]
            path, current = predecessor_ref, predecessor
            steps = []
            while True:
                matching = [row for row in rows if row["output_path"] == path["path"] and row["output_sha256"] == path["sha256"]
                            and row["stage"] == "M3" and row["scope_id"] == package["batch_id"] and row["role"] == "producer"]
                assert len(matching) == 1 and matching[0]["status"] in {"completed", "superseded"}
                assert current["producer_task_id"] == matching[0]["task_id"]
                prior_record = next(row for row in current["item_records"] if row["item_id"] == item)
                assert prior_record["selected_rendering_id"] == record["selected_rendering_id"]
                assert prior_record["n4_system_review"]["promotion_representation"] == declaration
                assert prior_record.get("actual_uses", {}).get("conditional_carrier") == record.get("actual_uses", {}).get("conditional_carrier")
                steps.append({"path": path["path"], "sha256": path["sha256"], "receipt_id": matching[0]["receipt_id"],
                              "producer_task_id": current["producer_task_id"]})
                if current["producer_task_id"] == declaration["producer_task_id"]:
                    break
                assert len(steps) < 4
                path = current["final_binding_and_inheritance"]["actual_prior_P"]
                current = locked(path)
            results.append({"batch_id": package["batch_id"], "item_id": item, "producer_pointer": f"/item_records/{index}",
                            "selected_rendering_id": record["selected_rendering_id"], "historical_carrier_author": declaration["producer_task_id"],
                            "registered_exact_steps": steps})
    assert len(results) == 41
    (HERE / "preread-results.json").write_text(json.dumps({"status": "evidence-only-patch-not-yet-reviewed",
        "current_selected_six_chain_valid": True, "exact_carriers": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for path in (ROOT / "scripts/novel_pipeline.py", Path(__file__), BASE / "output-locks.json"):
        read(path)
    (HERE / "preread-input-locks.json").write_text(json.dumps({"files": list(READS.values())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Actual current chain, confirmation, 41 unchanged carrier records and registered historical author paths verified.")
