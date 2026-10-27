"""Create a fresh build copy with only actually issued PROJECT receipts.

This does not accept, promote, or edit any formal artifact. The production
pipeline remains the validator and the sole formal M2 assembly route.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

PRODUCER = ROOT / "data/nomenclature/discovery/m2-external-project-20261004.producer.json"
APPEND = ROOT / "data/governance/m2-external-project-20261004.receipts.tsv"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    out = (ROOT / args.out).resolve()
    if not out.is_relative_to(ROOT / "build") or out.exists():
        raise ValueError("Use a fresh build directory")
    producer = p.load_json(PRODUCER)
    if p.sha256_bytes(PRODUCER.read_bytes()) != "9997E9A82429F59FAB12F58B9B78E06B1353196927ED362A361AFDD0AE816BC4":
        raise ValueError("Locked PROJECT production changed")
    inputs = producer["input_manifest"]
    input_path = ROOT / inputs["path"]
    if p.sha256_bytes(input_path.read_bytes()) != inputs["sha256"]:
        raise ValueError("Input manifest changed")
    for entry in p.load_json(input_path)["files"]:
        if p.sha256_bytes((ROOT / entry["path"]).read_bytes()) != entry["sha256"]:
            raise ValueError(f"Locked production input changed: {entry['path']}")
    source = ROOT / producer["candidate_root"]
    base = p._read_exact_tsv_rows(source / "task-receipts.tsv", p.TASK_RECEIPT_HEADER, label="locked base receipts")
    incoming = p._read_exact_tsv_rows(APPEND, p.TASK_RECEIPT_HEADER, label="actually issued PROJECT receipts")
    if not 1 <= len(incoming) <= 3 or {r["role"] for r in incoming} != set(
            ("producer", "counter-reviewer", "adjudicator")[:len(incoming)]):
        raise ValueError("Require the actual P, then C, then A prefix without placeholders")
    if any(r["stage"] != "M2" or r["scope_id"] != "PROJECT" for r in incoming):
        raise ValueError("Only current PROJECT receipts are in this finite operation")
    if {r["receipt_id"] for r in base} & {r["receipt_id"] for r in incoming}:
        raise ValueError("Receipt identity already exists")
    by_role = {r["role"]: r for r in incoming}
    if by_role["producer"]["output_sha256"] != p.sha256_bytes(PRODUCER.read_bytes()):
        raise ValueError("Actual P receipt does not bind production")
    for role, receipt in by_role.items():
        artifact = ROOT / receipt["output_path"]
        if p.sha256_bytes(artifact.read_bytes()) != receipt["output_sha256"]:
            raise ValueError(f"Actual receipt artifact lock mismatch: {role}")
        if p.load_json(artifact).get("task_id") != receipt["task_id"]:
            raise ValueError(f"Actual receipt task differs from its artifact: {role}")
    out.mkdir(parents=True)
    shutil.copytree(source / "nomenclature", out / "nomenclature")
    shutil.copytree(source / "research", out / "research")
    registry = out / "task-receipts.tsv"
    registry.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER, base + incoming), encoding="utf-8", newline="")
    checked = p.validate_task_receipts(registry)
    if not checked["valid"]:
        raise ValueError("Actual registry validation failed: " + "; ".join(checked["errors"][:8]))
    changes = []
    claim_ids = {f"ZHOR-{number:06d}" for number in range(19252, 19264)} | {"ZHOR-019266"}
    name_payload = p.load_json(ROOT / "build/cli-construction/resume-m2-current-name106-counter-20261004-o/job-01/name-fields-before-after.json")
    name_ids = {r["name_analysis_id"] for r in name_payload["rows"]}
    assignments = [("chinese-origins", "claim_id", claim_ids, "evidence_receipt_id", by_role["producer"])]
    if "counter-reviewer" in by_role:
        assignments.append(("name-analysis", "name_analysis_id", name_ids, "review_receipt_id", by_role["counter-reviewer"]))
    for table, id_field, ids, field, receipt in assignments:
        path = out / "nomenclature" / f"{table}.tsv"
        header = p.NOMENCLATURE_TABLE_SCHEMAS[table]
        rows = p._read_exact_tsv_rows(path, header, label=table)
        found = set()
        for row in rows:
            if row[id_field] in ids:
                found.add(row[id_field])
                changes.append({"table": table, "id": row[id_field], "field": field,
                                "before": row[field], "after": receipt["receipt_id"]})
                row[field] = receipt["receipt_id"]
        if found != ids:
            raise ValueError(f"Exact current PROJECT linkage scope missing: {table}")
        path.write_text(p._tsv_rows_text(header, rows), encoding="utf-8", newline="")
    p.write_json(out / "receipt-linkage.json", {
        "producer": {"path": PRODUCER.relative_to(ROOT).as_posix(), "sha256": p.sha256_bytes(PRODUCER.read_bytes())},
        "source_candidate": source.relative_to(ROOT).as_posix(),
        "receipt_input": {"path": APPEND.relative_to(ROOT).as_posix(), "sha256": p.sha256_bytes(APPEND.read_bytes())},
        "issued_receipts": [r["receipt_id"] for r in incoming], "changes": changes,
        "expected_subject_sha256": producer["subject_sha256"],
        "formal_installation": False,
        "note": "Only actual receipt columns and appended registry rows differ; validate the complete chain and subject before standard m2-repair-assemble."
    })
    print({"receipt_count": checked["receipt_count"], "new_receipts": len(incoming),
           "assigned_fields": len(changes), "formal_installation": False})


if __name__ == "__main__":
    main()
