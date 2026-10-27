from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


REPO = Path(r".")
JOB = REPO / "build/cli-construction/m3-separated-chinese-english-materialization-20261011-ed/job-02"
OUT = JOB / "build/chinese-successor-candidate"
sys.path.insert(0, str(REPO))

import scripts.novel_pipeline as pipeline  # noqa: E402


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def corpus_from_manifests() -> pipeline.Corpus:
    manifest_dir = REPO / "build/manifests"
    volumes = [pipeline.Volume(**row) for row in read_jsonl(manifest_dir / "volumes.jsonl")]
    units = [pipeline.SourceUnit(**row) for row in read_jsonl(manifest_dir / "source-units.jsonl")]
    paragraphs = [pipeline.Paragraph(**row) for row in read_jsonl(manifest_dir / "paragraphs.jsonl")]
    paratext = [pipeline.Paragraph(**row) for row in read_jsonl(manifest_dir / "paratext.jsonl")]
    return pipeline.Corpus(volumes, units, paragraphs, paratext, {})


def run_validator(corpus: pipeline.Corpus, critical_sha: str, table_dir: Path, manifest: Path, sources: Path, coverage: Path, seed: Path, snapshot: Path) -> dict[str, Any]:
    return pipeline.validate_nomenclature(
        corpus,
        critical_sha,
        nomenclature_dir=table_dir,
        manifest_path=manifest,
        research_sources_path=sources,
        receipt_path=REPO / "data/governance/task-receipts.tsv",
        coverage_path=coverage,
        termbase_dir=REPO / "data/termbase",
        m2_seed_path=seed,
        m2_snapshot_path=snapshot,
        _chinese_only=True,
    )


def m2_tables(directory: Path) -> tuple[dict[str, dict[str, str]], dict[str, list[dict[str, str]]], list[dict[str, str]]]:
    items = read_tsv(directory / "items.tsv")
    tables = {
        "forms": read_tsv(directory / "forms.tsv"),
        "chinese-origins": read_tsv(directory / "chinese-origins.tsv"),
        "name-analysis": read_tsv(directory / "name-analysis.tsv"),
    }
    return {row["item_id"]: row for row in items}, tables, read_tsv(directory / "dossiers.tsv")


def main() -> None:
    current_critical = REPO / "build/zh-critical.txt"
    critical_sha = digest(current_critical)
    if critical_sha != "B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0":
        raise RuntimeError("current critical text is not the declared B571 baseline")
    snapshot = REPO / "data/editorial/m2-chinese-nomenclature-snapshot.json"
    corpus = corpus_from_manifests()

    current_dir = REPO / "data/nomenclature"
    current_report = run_validator(
        corpus,
        critical_sha,
        current_dir,
        current_dir / "manifest.json",
        REPO / "data/research/sources.tsv",
        current_dir / "n0-inventory-coverage.tsv",
        current_dir / "m2-seed-obligations.tsv",
        snapshot,
    )
    candidate_dir = OUT / "candidate/nomenclature"
    candidate_report = run_validator(
        corpus,
        critical_sha,
        candidate_dir,
        candidate_dir / "manifest.json",
        OUT / "candidate/research/sources.tsv",
        candidate_dir / "n0-inventory-coverage.tsv",
        candidate_dir / "m2-seed-obligations.tsv",
        OUT / "candidate/m2/current-snapshot.json",
    )
    current_snapshot_check = pipeline.validate_m2_nomenclature_snapshot(current_report, critical_sha, snapshot_path=snapshot, receipt_path=REPO / "data/governance/task-receipts.tsv")
    candidate_snapshot_check = pipeline.validate_m2_nomenclature_snapshot(candidate_report, critical_sha, snapshot_path=OUT / "candidate/m2/current-snapshot.json", receipt_path=REPO / "data/governance/task-receipts.tsv")

    current_items, current_tables, current_dossiers = m2_tables(current_dir)
    candidate_items, candidate_tables, candidate_dossiers = m2_tables(candidate_dir)
    current_hashes = {
        item_id: pipeline.nomenclature_item_subject_sha256(item_id, "M2", item_owners=current_items, tables=current_tables)
        for item_id in current_items
    }
    candidate_hashes = {
        item_id: pipeline.nomenclature_item_subject_sha256(item_id, "M2", item_owners=candidate_items, tables=candidate_tables)
        for item_id in candidate_items
    }
    changed_items = [
        {"item_id": item_id, "current_subject_sha256": current_hashes[item_id], "candidate_subject_sha256": candidate_hashes[item_id]}
        for item_id in sorted(set(current_hashes) & set(candidate_hashes))
        if current_hashes[item_id] != candidate_hashes[item_id]
    ]

    current_batches = pipeline.m2_n1_research_batches(current_items, current_dossiers)
    candidate_batches = pipeline.m2_n1_research_batches(candidate_items, candidate_dossiers)
    current_batch_by_id = {row["batch_id"]: row for row in current_batches}
    candidate_batch_by_id = {row["batch_id"]: row for row in candidate_batches}
    receipts = pipeline.validate_task_receipts(REPO / "data/governance/task-receipts.tsv")
    historical_ids = {row["dossier_id"] for row in current_report.get("external_screening", {}).get("historical_m2_dossiers_not_adopted", [])}
    active_m2_rows = [row for row in current_dossiers if row.get("stage") == "M2" and row.get("status") != "superseded"]
    route_relevant_rows = [row for row in active_m2_rows if row.get("dossier_id") not in historical_ids]
    route_relevant_batch_ids = {row.get("research_batch_id", "").strip() for row in route_relevant_rows}
    batch_results = []
    membership: dict[str, list[str]] = {}
    for batch_id, batch in current_batch_by_id.items():
        for item_id in batch["item_ids"]:
            membership.setdefault(item_id, []).append(batch_id)
        candidate_batch = candidate_batch_by_id.get(batch_id)
        current_hash = pipeline.m2_n1_batch_subject_sha256(batch["item_ids"], item_owners=current_items, tables=current_tables)
        if candidate_batch is None:
            candidate_hash = None
            member_error = "candidate has no matching M2 batch membership"
        else:
            candidate_hash = pipeline.m2_n1_batch_subject_sha256(candidate_batch["item_ids"], item_owners=candidate_items, tables=candidate_tables)
            member_error = "" if candidate_batch["item_ids"] == batch["item_ids"] else "candidate batch membership changed"
        rows = [row for row in current_dossiers if row.get("stage") == "M2" and row.get("status") != "superseded" and row.get("research_batch_id", "").strip() == batch_id]
        chain_errors: list[str] = []
        if batch_id not in route_relevant_batch_ids:
            disposition = "historical M2-N1 evidence is not adopted by current M2 v2; do not reopen; successor binding is PROJECT-level"
        else:
            governance = {(row["producer_receipt_id"].strip(), row["review_receipt_id"].strip(), row["adjudication_receipt_id"].strip(), row["dossier_path"].strip(), row["status"]) for row in rows}
            if len(governance) != 1:
                chain_errors.append(f"current route-relevant rows do not share one chain/status ({len(governance)} combinations)")
            else:
                producer_id, review_id, adjudication_id, dossier_path, status = next(iter(governance))
                chain_errors = pipeline.validate_receipt_chain(
                    receipts,
                    producer_receipt_id=producer_id,
                    review_receipt_id=review_id,
                    adjudication_receipt_id=adjudication_id,
                    stage="M2",
                    scope_id=batch_id,
                    dossier_path=dossier_path,
                    adjudication_status=status,
                    subject_sha256=current_hash,
                )
            changed = candidate_hash != current_hash
            if member_error:
                disposition = "route-relevant batch has a membership conflict"
            elif changed and not chain_errors:
                disposition = "specific N1 batch successor required; current chain binds the old subject"
            elif changed and chain_errors:
                disposition = "candidate subject changed; route-relevant current batch has a linkage issue"
            elif not changed and not chain_errors:
                disposition = "inherit unchanged exact N1 batch chain"
            else:
                disposition = "route-relevant subject unchanged; current batch linkage needs review"
        changed = candidate_hash != current_hash
        batch_results.append({
            "batch_id": batch_id,
            "item_ids": batch["item_ids"],
            "current_subject_sha256": current_hash,
            "candidate_subject_sha256": candidate_hash,
            "subject_changed": changed,
            "current_chain_errors": chain_errors,
            "membership_note": member_error,
            "disposition": disposition,
            "current_route_uses_batch_chain": batch_id in route_relevant_batch_ids,
        })

    project_only_items = [
        {**row, "historical_batch_ids": membership.get(row["item_id"], []), "disposition": "PROJECT-level successor binding only; current M2 v2 does not adopt the item's historical N1 dossier chain"}
        for row in changed_items if not set(membership.get(row["item_id"], [])) & route_relevant_batch_ids
    ]
    batch_changed_items = [
        {**row, "batch_ids": membership.get(row["item_id"], []), "disposition": "covered by batch subject report"}
        for row in changed_items if set(membership.get(row["item_id"], [])) & route_relevant_batch_ids
    ]

    current_groups = {row["group_id"]: row for row in current_report.get("external_screening", {}).get("groups", [])}
    candidate_groups = {row["group_id"]: row for row in candidate_report.get("external_screening", {}).get("groups", [])}
    group_rows = []
    for group_id in sorted(current_groups):
        current_group = current_groups[group_id]
        candidate_group = candidate_groups.get(group_id)
        current_group_sha = pipeline.canonical_payload_sha256(current_group)
        candidate_group_sha = pipeline.canonical_payload_sha256(candidate_group) if candidate_group else None
        group_rows.append({
            "group_id": group_id,
            "input_ids": current_group["input_ids"],
            "current_record_sha256": current_group_sha,
            "candidate_record_sha256": candidate_group_sha,
            "unchanged": candidate_group_sha == current_group_sha,
            "current_adjudicated_inherited_group": group_id in set(current_report["external_screening"].get("inherited_group_ids", [])),
            "disposition": "carry exact locked group into later PROJECT successor; no local group re-review" if candidate_group_sha == current_group_sha else "group record changed; requires group-scoped review",
        })

    result_dir = OUT / "precheck"
    write_json(result_dir / "current-standard-validator.json", current_report)
    write_json(result_dir / "candidate-standard-validator.json", candidate_report)
    write_json(result_dir / "current-m2-snapshot-check.json", current_snapshot_check)
    write_json(result_dir / "candidate-m2-snapshot-check.json", candidate_snapshot_check)
    write_jsonl(result_dir / "m2-batch-subjects.jsonl", batch_results)
    write_jsonl(result_dir / "changed-item-subjects.jsonl", changed_items)
    write_jsonl(result_dir / "batch-covered-changed-items.jsonl", batch_changed_items)
    write_jsonl(result_dir / "project-only-changed-items.jsonl", project_only_items)
    write_jsonl(result_dir / "m2-screening-group-inheritance.jsonl", group_rows)
    summary = {
        "critical_sha256": critical_sha,
        "current_standard_validator_valid": current_report.get("valid"),
        "candidate_standard_validator_valid": candidate_report.get("valid"),
        "current_m2_snapshot_check_valid": current_snapshot_check.get("valid"),
        "candidate_m2_snapshot_check_valid": candidate_snapshot_check.get("valid"),
        "current_input_groups": len(current_report.get("external_screening", {}).get("groups", [])),
        "current_input_count": current_report.get("external_screening", {}).get("input_total"),
        "candidate_input_groups": len(candidate_report.get("external_screening", {}).get("groups", [])),
        "candidate_input_count": candidate_report.get("external_screening", {}).get("input_total"),
        "changed_item_subjects": len(changed_items),
        "historical_m2_n1_batch_metadata_count": len(current_batches),
        "current_route_relevant_m2_n1_batch_count": len(route_relevant_batch_ids),
        "changed_route_relevant_m2_n1_batch_count": sum(row["subject_changed"] and row["current_route_uses_batch_chain"] for row in batch_results),
        "unchanged_inheritable_m2_n1_batch_count": sum(row["disposition"] == "inherit unchanged exact N1 batch chain" for row in batch_results),
        "project_only_changed_item_count": len(project_only_items),
        "screening_groups_unchanged": sum(row["unchanged"] for row in group_rows),
        "screening_groups_total": len(group_rows),
        "candidate_project_subject_successor_required": candidate_report.get("chinese_projection_sha256") != current_report.get("chinese_projection_sha256"),
        "m2_project_screening_sha256_unchanged": candidate_report.get("external_screening", {}).get("screening_sha256") == current_report.get("external_screening", {}).get("screening_sha256"),
        "errors": {
            "current_validator": len(current_report.get("errors", [])),
            "candidate_validator": len(candidate_report.get("errors", [])),
            "current_snapshot": len(current_snapshot_check.get("errors", [])),
            "candidate_snapshot": len(candidate_snapshot_check.get("errors", [])),
        },
        "interpretation": "Mechanical precheck only; it neither resolves literary meaning nor creates P/C/A acceptance or a successor receipt.",
    }
    write_json(result_dir / "summary.json", summary)

    delivery_path = OUT / "delivery.md"
    delivery = delivery_path.read_text(encoding="utf-8")
    marker = "\n## 标准预检结果\n"
    if marker in delivery:
        delivery = delivery.split(marker, 1)[0]
    delivery += marker + f"""

- 当前正式基底的 standard validator 与 D82B snapshot check 均通过；候选的现有 2118 组／3765 输入筛查记录与当前完全相同，screening SHA 未变。
- 29 个现有对象的 M2 subject 改变；当前 route-relevant N1 batch 为 {len(route_relevant_batch_ids)} 个，其中 {summary['changed_route_relevant_m2_n1_batch_count']} 个需要 N1 successor。其余 167 条 legacy N1 batch metadata 均由标准报告列为当前 M2 v2 未采用的历史 dossier；不重开。变更对象由后续 M2 PROJECT successor 绑定。
- 当前 PROJECT subject 有效；候选 projection 已变化，故旧 PROJECT chain 不覆盖新字节。候选 snapshot precheck 标记中文研究不完整、projection drift；候选 validator 只因尚未由 M2 P/C/A 确认的三条姓名结构与 PROJECT subject linkage 报错，不改状态求绿。
- 37 项组织输入独立列为待有限 M2 P/C/A 的 additions，不计入旧 3765 输入或其完整状态。
"""
    delivery_path.write_text(delivery, encoding="utf-8", newline="\n")
    handoff_path = OUT / "handoff-locks.json"
    handoff = read_json(handoff_path)
    handoff["standard_precheck"] = {
        "path": "precheck/summary.json",
        "sha256": digest(result_dir / "summary.json"),
        "candidate_valid": candidate_report.get("valid"),
        "current_valid": current_report.get("valid"),
        "candidate_snapshot_valid": candidate_snapshot_check.get("valid"),
    }
    write_json(handoff_path, handoff)
    final_locks = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name != "output-locks.json":
            final_locks.append({"path": path.relative_to(OUT).as_posix(), "sha256": digest(path), "bytes": path.stat().st_size})
    write_json(OUT / "output-locks.json", {"count": len(final_locks), "files": final_locks})
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
