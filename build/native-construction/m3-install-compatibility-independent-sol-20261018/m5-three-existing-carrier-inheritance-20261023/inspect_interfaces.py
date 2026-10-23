"""Read exact effective P/C/A interface structures, not whole-book literary QA."""
from pathlib import Path
import csv
import hashlib
import io
import json

HERE = Path(__file__).resolve().parent
ROOT = next(parent for parent in HERE.parents if (parent / "project.json").is_file())
READY = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-install-ready-20261023"
REGISTRY = READY / "successor-registry.tsv"
READS = {}

def read(path):
    path = Path(path)
    raw = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    return json.loads(raw)

def value_at(record, path):
    for key in path:
        record = record.get(key) if isinstance(record, dict) else None
    return record

def inspect():
    raw = REGISTRY.read_bytes()
    READS[REGISTRY.relative_to(ROOT).as_posix()] = {"path": REGISTRY.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    rows = list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))
    result = []
    for name in ["ARTIFACTS", "PLACES"]:
        batch = "M3-N2N4-20261011-" + name
        selected = [row for row in rows if row["scope_id"] == batch and row["status"] in {"completed", "accepted"}]
        chain = {row["role"]: row for row in selected}
        current = read(ROOT / chain["producer"]["output_path"])
        old_ref = current["final_binding_and_inheritance"]["actual_package_predecessor"]
        old = read(ROOT / old_ref["path"])
        original_ref = old["final_binding_and_inheritance"]["actual_prior_P"]
        original = read(ROOT / original_ref["path"])
        unsigned = read(ROOT / current["current_producer_confirmation"]["exact_unsigned_input_path"])
        review = read(ROOT / chain["counter-reviewer"]["output_path"])
        adjudication = read(ROOT / chain["adjudicator"]["output_path"])
        old_records = {r["item_id"]: r for r in old["item_records"]}
        original_records = {r["item_id"]: r for r in original["item_records"]}
        carriers = []
        for index, record in enumerate(current["item_records"]):
            for path in [("n4_system_review", "promotion_representation"), ("n2_correspondence",)]:
                carrier = value_at(record, path)
                if not isinstance(carrier, dict) or not carrier.get("producer_task_id") or carrier["producer_task_id"] == current["producer_task_id"]:
                    continue
                prior_record = old_records[record["item_id"]]
                origin_record = original_records[record["item_id"]]
                carriers.append({"index": index, "item_id": record["item_id"], "path": list(path), "author": carrier["producer_task_id"],
                    "whole_item_equals_package_predecessor": record == prior_record,
                    "carrier_equals_package_predecessor": carrier == value_at(prior_record, path),
                    "carrier_equals_original": carrier == value_at(origin_record, path),
                    "conditional_equals_package_predecessor": value_at(record, ("actual_uses", "conditional_carrier")) == value_at(prior_record, ("actual_uses", "conditional_carrier")),
                    "conditional_equals_original": value_at(record, ("actual_uses", "conditional_carrier")) == value_at(origin_record, ("actual_uses", "conditional_carrier"))})
        result.append({"batch": batch, "chain": chain, "current_confirmation": current["current_producer_confirmation"],
            "current_inheritance": current["final_binding_and_inheritance"], "old_author": old["producer_task_id"],
            "old_confirmation": old["current_producer_confirmation"], "original_author": original["producer_task_id"],
            "changed_items": [r["item_id"] for r in current["item_records"] if r != old_records[r["item_id"]]],
            "unsigned_metadata_changes": sorted(k for k in set(current) | set(unsigned) if current.get(k) != unsigned.get(k)),
            "review_keys": list(review), "adjudication_keys": list(adjudication),
            "reading_and_inheritance": {role: {k: d[k] for k in ["actual_reading_scope", "predecessor_literary_chain", "review_scope", "adjudication_scope"] if k in d}
                for role, d in [("C", review), ("A", adjudication)]},
            "carrier_dispositions": {role: [{k: r.get(k) for k in ["item_id", "recommendation", "disposition", "review_basis", "decision_basis", "producer_item_pointer", "producer_record_pointer", "prior_adjudication_pointer"] if k in r}
                for r in d.get("item_reviews", d.get("item_adjudications", [])) if r.get("item_id") in {c["item_id"] for c in carriers}]
                for role, d in [("C", review), ("A", adjudication)]}, "carriers": carriers})
    return result

if __name__ == "__main__":
    result = inspect()
    (HERE / "interface-inspection.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (HERE / "read-inputs.json").write_text(json.dumps({"files": list(READS.values())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps([{k: row[k] for k in ["batch", "changed_items", "unsigned_metadata_changes"]} | {"inherited_carriers": len(row["carriers"]), "all_carriers_exact": all(all(c[k] for k in c if k.endswith(("predecessor", "original"))) for c in row["carriers"])} for row in result], ensure_ascii=False, indent=2))
