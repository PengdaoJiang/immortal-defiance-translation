"""Read only the nine declared local screening consumers; no stage validator."""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

CANDIDATE = ROOT / "build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-next-locals-m2-final-bound-20261025/candidate-root"
READS = {}


def raw(path):
    path = path.resolve()
    value = path.read_bytes()
    READS[path.relative_to(ROOT).as_posix()] = {"sha256": p.sha256_bytes(value), "bytes": len(value)}
    return value


def doc(path):
    return json.loads(raw(path))


def tsv(path):
    return list(csv.DictReader(raw(path).decode("utf-8").splitlines(), delimiter="\t"))


def load():
    manifest = doc(CANDIDATE / "nomenclature/manifest.json")
    screening = doc(ROOT / manifest["screening_evidence"]["path"])
    groups = [g for g in screening["dispositions"] if g["group_id"].startswith("M2-SCREEN-M5-NEXT-LOCALS-")]
    assert len(groups) == 9
    tables = {name: tsv(CANDIDATE / f"nomenclature/{name}.tsv") for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    items = {row["item_id"]: row for row in tables["items"]}
    sources = {row["source_id"]: row for row in tsv(CANDIDATE / "research/sources.tsv")}
    receipt_rows = tsv(CANDIDATE / "task-receipts.tsv")
    # Raw actual registry rows, not an invented validate_task_receipts result.
    receipts = {"by_id": {row["receipt_id"]: row for row in receipt_rows}}
    return groups, tables, items, sources, receipts


def main():
    groups, tables, items, sources, receipts = load()
    results = []
    for group in groups:
        chain = group.get("inherited_chain", {})
        if not chain:
            results.append({"group_id": group["group_id"], "mode": group["mode"],
                "required_claim_ids": group["required_claim_ids"], "inherited_chain": {},
                "members": {}, "errors": [], "not_called": "no inherited_chain; standard outer consumer does not call this helper"})
            continue
        refs = {(r["path"], r["sha256"]) for r in group["evidence"]}
        anchors = {r["anchor"]: r["sha256"] for r in group["local_anchors"]}
        members, errors = p._validate_m2_external_inherited_chain(group,
            item_owners=items, tables=tables, source_metadata=sources, evidence_refs=refs,
            group_anchors=anchors, receipts=receipts, actual_addition_ids={g["item_ids"][0] for g in groups if g["item_ids"] != ["NOM-000199"]})
        results.append({"group_id": group["group_id"], "mode": group["mode"],
            "required_claim_ids": group["required_claim_ids"], "inherited_chain": chain,
            "members": members, "errors": errors})
    selected = {member["item_id"] for g in groups for member in g.get("inherited_chain", {}).get("members", [])}
    local_required = {key for g in groups if g["mode"] in {"reuse", "new-research"} for key in g["item_ids"]}
    inherited = {key for r in results for key in r["members"]}
    n1_required = local_required - inherited
    batches = p.m2_n1_research_batches(items, tables["dossiers"])
    selected_batches = [b for b in batches if set(b["item_ids"]) & n1_required]
    bad_batch_rows = [r for r in tables["dossiers"] if r["stage"] == "M2" and r["status"] != "superseded" and r["research_batch_id"] in {b["batch_id"] for b in selected_batches}]
    downstream = {"local_required_item_ids": sorted(local_required), "actual_helper_inherited_item_ids": sorted(inherited),
        "non_inherited_required_item_ids": sorted(n1_required), "selected_N1_batches": selected_batches,
        "missing_dossier_items": sorted(n1_required - {r["item_id"] for r in tables["dossiers"] if r["stage"] == "M2" and r["status"] != "superseded"}),
        "selected_batch_chain_tuples": [list(t) for t in sorted({tuple(r[k] for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id", "dossier_path")) for r in bad_batch_rows})],
        "unknown_selected_receipts": sorted({r[k] for r in bad_batch_rows for k in ("producer_receipt_id", "review_receipt_id", "adjudication_receipt_id") if r[k] not in receipts["by_id"]}),
        "supported_claim_receipt_status": [{"claim_id":r["claim_id"], "item_id":r["item_id"], "evidence_receipt_id":r["evidence_receipt_id"],
            "inherited_now": r["item_id"] in inherited, "required_now":r["item_id"] in local_required,
            "source_meets_structural_qualification": sources[r["source_id"]]["tier"] in p.UPSTREAM_CHINESE_SOURCE_TIERS
                and sources[r["source_id"]]["authority_level"] in {"primary", "scholarly", "institutional"}
                and sources[r["source_id"]]["language"].split("-",1)[0] in {"zh", "sa", "pi", "multilingual"}}
            for r in tables["chinese-origins"] if r["item_id"] in selected and r["status"] == "supported" and r["claim_id"] in {k for g in groups for k in g["required_claim_ids"]}]}
    result = {"scope": "nine actual inherited-chain helper calls only; group anchor precondition supplied from signed declarations, not revalidated corpus; raw actual registry rows, no registry/stage validator",
        "groups": results, "downstream_selection": downstream, "claims": [row for row in tables["chinese-origins"] if row["item_id"] in selected],
        "names": [row for row in tables["name-analysis"] if row["item_id"] in selected],
        "dossiers": [row for row in tables["dossiers"] if row["stage"] == "M2" and row["item_id"] in selected],
        "direct_reads": READS}
    (HERE / "probe-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps([{k: r[k] for k in ("group_id", "errors")} for r in results], ensure_ascii=False, indent=2))
    print(json.dumps(downstream, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
