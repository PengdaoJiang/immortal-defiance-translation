"""Only two actual local naming interfaces; no literary decision or full scan."""
from pathlib import Path
import csv
import hashlib
import io
import json
from candidate_loader import ROOT, HERE

READS = {}
def read(path):
    raw = path.read_bytes()
    key = path.relative_to(ROOT).as_posix()
    READS[key] = {"path": key, "sha256": hashlib.sha256(raw).hexdigest().upper(), "bytes": len(raw)}
    return raw
registry = list(csv.DictReader(io.StringIO(read(ROOT / "data/governance/task-receipts.tsv").decode()), delimiter="\t"))
by_id = {r["receipt_id"]: r for r in registry}
dossiers = list(csv.DictReader(io.StringIO(read(ROOT / "data/nomenclature/dossiers.tsv").decode()), delimiter="\t"))
items = [r for r in csv.DictReader(io.StringIO(read(ROOT / "data/nomenclature/items.tsv").decode()), delimiter="\t") if r["item_id"] in {"NOM-000103", "NOM-002029"}]
forms = [r for r in csv.DictReader(io.StringIO(read(ROOT / "data/nomenclature/forms.tsv").decode()), delimiter="\t") if r["form_id"] == "FORM-000266"]
manifest = json.loads(read(ROOT / "data/nomenclature/manifest.json"))
screen_ref = manifest["screening_evidence"]
screening = json.loads(read(ROOT / screen_ref["path"]))
snapshot = json.loads(read(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"))
project_chain = [by_id[snapshot[key]] for key in ["producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"]]
for receipt in project_chain:
    raw = read(ROOT / receipt["output_path"])
    assert hashlib.sha256(raw).hexdigest().upper() == receipt["output_sha256"]
result = []
for item in items:
    chains = []
    for row in dossiers:
        if row["item_id"] != item["item_id"] or row["status"] != "accepted" or row["stage"] not in {"M2", "M3"}: continue
        ids = [row[key] for key in ["producer_receipt_id", "review_receipt_id", "adjudication_receipt_id"]]
        if any(key not in by_id for key in ids):
            raw = read(ROOT / row["dossier_path"])
            producer = json.loads(raw)
            selected = [r for r in producer.get("item_records", []) if r.get("item_id") == item["item_id"]]
            chains.append({"stage": row["stage"], "legacy_dossier_id": row["dossier_id"], "legacy_receipt_ids_not_current_registry": ids,
                "producer_reference": {"path": row["dossier_path"], "sha256": hashlib.sha256(raw).hexdigest().upper()},
                "novel_sense_only": [{k: value for k, value in record.items() if k in {"item_id", "novel_sense", "morphology", "counterexamples", "search_scope", "uncertainty_confidence"}} for record in selected],
                "not_claimed": "These legacy IDs are not a current active registered P/C/A; effective M2 is v2 PROJECT plus the exact screening evidence below."})
            continue
        chain = [by_id[key] for key in ids]
        for receipt in chain:
            raw = read(ROOT / receipt["output_path"])
            assert hashlib.sha256(raw).hexdigest().upper() == receipt["output_sha256"]
        producer = json.loads((ROOT / chain[0]["output_path"]).read_bytes())
        pointers = []
        for key, values in producer.items():
            if isinstance(values, list):
                for index, value in enumerate(values):
                    if isinstance(value, dict) and value.get("item_id") == item["item_id"]:
                        pointers.append({"pointer": f"/{key}/{index}", "record_fields": list(value), "record_sha256": hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest().upper()})
                        pointers[-1]["selected_rendering_id"] = value.get("selected_rendering_id")
                        pointers[-1]["selected_english_main"] = value.get("exact_current_projection", {}).get("selection", {}).get("english_main")
                        pointers[-1]["source_bound_asset_references"] = {k: v for k, v in value.get("actual_uses", {}).items() if isinstance(v, str) and (k.endswith("asset") or k.endswith("path"))}
                        asset_rows = []
                        for asset in sorted(set(pointers[-1]["source_bound_asset_references"].values())):
                            raw_asset = read(ROOT / asset)
                            for line_number, line in enumerate(raw_asset.splitlines(), 1):
                                record = json.loads(line)
                                association = record.get("association", {})
                                if item["item_id"] not in association.get("linked_item_ids", []): continue
                                payload = record.get("current_projection", {}).get("payload", {})
                                asset_rows.append({"asset": asset, "line": line_number, "source_key_sha256": association.get("source_key_sha256"),
                                    "record_sha256": hashlib.sha256(line).hexdigest().upper(),
                                    "direct_payload_context_anchor": payload.get("context_anchor") if isinstance(payload, dict) else None,
                                    "direct_payload_critical_sha256": payload.get("critical_text_sha256") if isinstance(payload, dict) else None,
                                    "direct_payload_global_source_sha256": payload.get("critical_source_version_sha256") if isinstance(payload, dict) else None})
                        pointers[-1]["observed_actual_asset_rows_for_item"] = asset_rows
        chains.append({"stage": row["stage"], "dossier_id": row["dossier_id"], "chain": chain, "producer_item_pointers": pointers})
    groups = []
    for index, group in enumerate(screening["dispositions"]):
        if item["item_id"] not in group["item_ids"]: continue
        for ref in group.get("evidence", []):
            assert hashlib.sha256(read(ROOT / ref["path"])).hexdigest().upper() == ref["sha256"]
        groups.append({"group_id": group["group_id"], "pointer": f"/dispositions/{index}", "mode": group["mode"],
            "evidence": group.get("evidence", []), "group_has_other_members": len(group["item_ids"]) > 1,
            "local_anchors_in_SU47_SU48": [r for r in group.get("local_anchors", []) if r.get("anchor", "").startswith(("SU-000047", "SU-000048"))]})
    result.append({"item": item, "chains": chains, "effective_M2_project_chain": project_chain,
        "effective_M2_screening_reference": screen_ref, "effective_M2_screening_groups": groups})
paragraph_path = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-allocation-20261022/source-neighbors.json"
old_paragraphs = {record["paragraph_id"]: record for record in json.loads(read(paragraph_path))["paragraphs"]
    if record["paragraph_id"] in {"SU-000047-P0021", "SU-000048-P0012"}}
new_path = HERE.parent / "m5-eight-source-materialization-20261023/source/paragraphs.changed.jsonl"
new_paragraphs = {r["paragraph_id"]: r for r in [json.loads(line) for line in read(new_path).decode().splitlines()] if r["paragraph_id"] in old_paragraphs}
data = {"scope": "Two naming consumers; no literary adoption or new source-chain acceptance", "interfaces": result, "form": forms,
    "source_before_after": {key: {"before": old_paragraphs[key], "after": new_paragraphs[key]} for key in old_paragraphs}}
(HERE / "literary-interfaces.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
(HERE / "literary-inputs.json").write_text(json.dumps({"files": list(READS.values())}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"items": [r["item"]["item_id"] for r in result], "source_paragraphs": list(old_paragraphs), "source_before_after": data["source_before_after"], "M2_group_ids": [[g["group_id"] for g in r["effective_M2_screening_groups"]] for r in result]}, ensure_ascii=False, indent=2))
