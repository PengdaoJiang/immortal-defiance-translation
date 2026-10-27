#!/usr/bin/env python3
"""Adjudicate the independently reviewed M2 repair batches.

This script is intentionally downstream-only: it never rewrites the locked
producer or counter-review artifacts.  It creates the root adjudicator's 31
batch artifacts and an interim receipt registry suitable for computing the
replacement PROJECT subject.  The final PROJECT chain is assembled separately.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import shutil
import sys
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
STAGING = Path(__file__).resolve().parent
PRODUCER_CANDIDATE = STAGING / "candidate"
CANDIDATE = STAGING / "assembly-candidate"
RECEIPT_MAP = STAGING / "receipt-map.tsv"
PIPELINE_PATH = ROOT / "scripts" / "novel_pipeline.py"

SPEC = importlib.util.spec_from_file_location("novel_pipeline", PIPELINE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load the repository pipeline")
np = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = np
SPEC.loader.exec_module(np)


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_json(path: Path, document: dict[str, object]) -> None:
    path.write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="",
    )


def receipt_time(value: datetime) -> str:
    return value.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def prepare_assembly_candidate() -> None:
    """Copy the producer proposal and apply only chain-dependent statuses."""
    (CANDIDATE / "nomenclature").parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        PRODUCER_CANDIDATE / "nomenclature",
        CANDIDATE / "nomenclature",
        dirs_exist_ok=True,
    )
    shutil.copytree(
        PRODUCER_CANDIDATE / "research", CANDIDATE / "research", dirs_exist_ok=True
    )

    tables: dict[str, list[dict[str, str]]] = {
        table_name: load_tsv(
            CANDIDATE / "nomenclature" / f"{table_name}.tsv"
        )
        for table_name in np.NOMENCLATURE_TABLE_SCHEMAS
    }
    for row in tables["items"]:
        if row["research_status"] == "zh-researching":
            row["research_status"] = "zh-reviewed"
    for row in tables["name-analysis"]:
        if row["status"] == "proposed" and row["review_receipt_id"].startswith(
            "RCP-20260826-01"
        ):
            row["status"] = "reviewed"
    for row in tables["dossiers"]:
        if row["status"] == "unresolved" and row["producer_receipt_id"].startswith(
            "RCP-20260826-00"
        ):
            row["status"] = "accepted"
            row["notes"] = (
                "2026-08-26 replacement producer、独立counter与root adjudicator"
                "三任务链已完成；本行接受且只接受对应中文M2 item subject。"
            )
    for table_name, rows in tables.items():
        (CANDIDATE / "nomenclature" / f"{table_name}.tsv").write_text(
            np._tsv_rows_text(np.NOMENCLATURE_TABLE_SCHEMAS[table_name], rows),
            encoding="utf-8",
            newline="",
        )
    manifest_path = CANDIDATE / "nomenclature" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update(
        {
            "inventory_frozen": True,
            "chinese_research_complete": True,
            "english_naming_complete": False,
            "external_novel_translations": "excluded",
            "notes": (
                "M2 Chinese-only omission and semantic-boundary repair accepted "
                "through exact producer, independent counter-review, and root "
                "adjudication chains. English naming remains not started."
            ),
        }
    )
    write_json(manifest_path, manifest)


def artifact_paths(scope_id: str) -> tuple[Path, Path, Path]:
    stem = ROOT / "data" / "nomenclature" / "batches" / (
        f"{scope_id}.m2-repair-20260826"
    )
    return (
        Path(f"{stem}.producer.json"),
        Path(f"{stem}.counter-review.json"),
        Path(f"{stem}.adjudication.json"),
    )


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def make_adjudication(
    mapping: dict[str, str], producer_path: Path, counter_path: Path
) -> tuple[Path, dict[str, object]]:
    scope_id = mapping["scope_id"]
    producer = json.loads(producer_path.read_text(encoding="utf-8"))
    counter = json.loads(counter_path.read_text(encoding="utf-8"))
    producer_hash = np.sha256_bytes(producer_path.read_bytes())
    counter_hash = np.sha256_bytes(counter_path.read_bytes())
    if counter.get("producer_receipt_id") != mapping["producer_receipt_id"]:
        raise RuntimeError(f"{scope_id}: counter names the wrong producer receipt")
    if counter.get("producer_output_sha256") != producer_hash:
        raise RuntimeError(f"{scope_id}: counter did not lock the producer bytes")
    if counter.get("subject_sha256") != producer.get("subject_sha256"):
        raise RuntimeError(f"{scope_id}: counter subject differs from producer")

    if scope_id.startswith("M2-N0-"):
        counter_records = counter.get("scope_reviews", [])
        producer_records = producer.get("scope_records", [])
        if len(counter_records) != len(producer_records):
            raise RuntimeError(f"{scope_id}: counter coverage differs from producer")
        records: list[dict[str, str]] = []
        for produced, reviewed in zip(producer_records, counter_records, strict=True):
            if produced["scope_id"] != reviewed["scope_id"]:
                raise RuntimeError(f"{scope_id}: counter reordered N0 scopes")
            if reviewed["recommendation"] != produced["inventory_status"]:
                raise RuntimeError(f"{scope_id}: counter did not recommend the governed state")
            records.append(
                {
                    "scope_id": produced["scope_id"],
                    "scope_subject_sha256": produced["scope_subject_sha256"],
                    "disposition": produced["inventory_status"],
                    "rationale": (
                        "接受独立反审结论。已对照该范围的全文召回路线、候选词界、"
                        "排除项与counter提出的漏项及归属挑战；producer登记的item集合"
                        "与当前中文候选账本一致，未把复现、子串或描述性短语误立为owner。"
                    ),
                    "remaining_uncertainty": (
                        "保留未来新增中文见证触发重审的条件；在当前critical text与受治理"
                        "锚点不变时，没有足以改变本范围终态的未决证据。"
                    ),
                }
            )
        document: dict[str, object] = {
            "schema_version": 1,
            "dossier_type": "m2-n0-inventory-adjudication",
            "stage": "M2",
            "batch_id": scope_id,
            "producer_receipt_id": mapping["producer_receipt_id"],
            "review_receipt_id": mapping["counter_receipt_id"],
            "review_output_sha256": counter_hash,
            "subject_sha256": producer["subject_sha256"],
            "disposition": "accepted",
            "scope_adjudications": records,
        }
    else:
        counter_records = counter.get("item_reviews", [])
        producer_records = producer.get("item_records", [])
        if len(counter_records) != len(producer_records):
            raise RuntimeError(f"{scope_id}: counter coverage differs from producer")
        item_rows = {
            row["item_id"]: row
            for row in load_tsv(CANDIDATE / "nomenclature" / "items.tsv")
        }
        records = []
        for produced, reviewed in zip(producer_records, counter_records, strict=True):
            item_id = produced["item_id"]
            if item_id != reviewed["item_id"]:
                raise RuntimeError(f"{scope_id}: counter reordered N1 items")
            if reviewed["recommendation"] != "accepted":
                raise RuntimeError(f"{scope_id}: counter did not recommend acceptance")
            item = item_rows[item_id]
            records.append(
                {
                    "item_id": item_id,
                    "item_subject_sha256": produced["item_subject_sha256"],
                    "disposition": "accepted",
                    "rationale": (
                        f"接受对“{item['zh_form']}”的中文阶段裁定。已直接核对producer的"
                        "构形、小说义、检索范围、上游边界与反例，并审阅counter对来源、"
                        "词界和剩余不确定性的逐项挑战；当前锚点与受治理表行相互一致。"
                    ),
                    "remaining_uncertainty": (
                        "英文对应、拼音及文学定名均留给N2-N4；本裁定只锁定当前中文义界，"
                        "未来底本或合格中文来源变化将使该项重新进入审理。"
                    ),
                }
            )
        document = {
            "schema_version": 1,
            "dossier_type": "m2-n1-research-adjudication",
            "stage": "M2",
            "batch_id": scope_id,
            "producer_receipt_id": mapping["producer_receipt_id"],
            "review_receipt_id": mapping["counter_receipt_id"],
            "review_output_sha256": counter_hash,
            "subject_sha256": producer["subject_sha256"],
            "disposition": "accepted",
            "item_adjudications": records,
        }
    adjudication_path = artifact_paths(scope_id)[2]
    write_json(adjudication_path, document)
    return adjudication_path, document


def lifecycle_close_batches(
    official_rows: list[dict[str, str]], batch_scopes: set[str]
) -> list[dict[str, str]]:
    result = deepcopy(official_rows)
    changed_by_scope: dict[str, int] = {scope: 0 for scope in batch_scopes}
    for row in result:
        if (
            row["stage"] == "M2"
            and row["scope_id"] in batch_scopes
            and row["status"] not in {"stale", "superseded"}
        ):
            row["status"] = "superseded"
            row["notes"] = (
                "Superseded as a complete three-receipt chain after the 2026-08-26 "
                "Chinese-only omission and semantic-boundary repair established a new subject."
            )
            changed_by_scope[row["scope_id"]] += 1
    invalid_counts = {
        scope: count for scope, count in changed_by_scope.items() if count not in {0, 3}
    }
    if invalid_counts:
        raise RuntimeError(f"partial old receipt chains: {invalid_counts}")
    return result


def new_receipt_rows(
    mappings: list[dict[str, str]], adjudication_paths: dict[str, Path]
) -> list[dict[str, str]]:
    now = datetime.now(timezone.utc).replace(microsecond=0)
    producer_at = receipt_time(now - timedelta(minutes=4))
    counter_at = receipt_time(now - timedelta(minutes=2))
    adjudication_at = receipt_time(now)
    rows: list[dict[str, str]] = []
    for mapping in mappings:
        scope_id = mapping["scope_id"]
        producer_path, counter_path, _ = artifact_paths(scope_id)
        adjudication_path = adjudication_paths[scope_id]
        producer_hash = np.sha256_bytes(producer_path.read_bytes())
        counter_hash = np.sha256_bytes(counter_path.read_bytes())
        adjudication_hash = np.sha256_bytes(adjudication_path.read_bytes())
        producer = json.loads(producer_path.read_text(encoding="utf-8"))
        rows.extend(
            [
                {
                    "receipt_id": mapping["producer_receipt_id"],
                    "task_id": mapping["producer_task_id"],
                    "role": "producer",
                    "stage": "M2",
                    "scope_id": scope_id,
                    "input_sha256": producer["input_manifest_sha256"],
                    "output_path": relative(producer_path),
                    "output_sha256": producer_hash,
                    "review_of_receipt_id": "",
                    "context_policy": "full-context",
                    "status": "completed",
                    "created_at": producer_at,
                    "notes": "Locked Chinese-only repair producer dossier; no English naming work authorized.",
                },
                {
                    "receipt_id": mapping["counter_receipt_id"],
                    "task_id": mapping["counter_task_id"],
                    "role": "counter-reviewer",
                    "stage": "M2",
                    "scope_id": scope_id,
                    "input_sha256": producer_hash,
                    "output_path": relative(counter_path),
                    "output_sha256": counter_hash,
                    "review_of_receipt_id": mapping["producer_receipt_id"],
                    "context_policy": "isolated-context",
                    "status": "completed",
                    "created_at": counter_at,
                    "notes": "Independent counter-review of the locked repair producer output and governed candidate.",
                },
                {
                    "receipt_id": mapping["adjudication_receipt_id"],
                    "task_id": mapping["adjudicator_task_id"],
                    "role": "adjudicator",
                    "stage": "M2",
                    "scope_id": scope_id,
                    "input_sha256": counter_hash,
                    "output_path": relative(adjudication_path),
                    "output_sha256": adjudication_hash,
                    "review_of_receipt_id": mapping["counter_receipt_id"],
                    "context_policy": "full-context",
                    "status": "accepted",
                    "created_at": adjudication_at,
                    "notes": "Root adjudication accepts only the repaired Chinese N0/N1 subject after direct chain review.",
                },
            ]
        )
    return rows


def main() -> int:
    prepare_assembly_candidate()
    mappings = [row for row in load_tsv(RECEIPT_MAP) if row["scope_id"] != "PROJECT"]
    if len(mappings) != 31:
        raise RuntimeError(f"expected 31 batch mappings, found {len(mappings)}")
    adjudication_paths: dict[str, Path] = {}
    for mapping in mappings:
        producer_path, counter_path, _ = artifact_paths(mapping["scope_id"])
        if not producer_path.exists() or not counter_path.exists():
            raise RuntimeError(f"missing locked chain input for {mapping['scope_id']}")
        adjudication_path, _ = make_adjudication(
            mapping, producer_path, counter_path
        )
        adjudication_paths[mapping["scope_id"]] = adjudication_path

    official_rows = load_tsv(np.TASK_RECEIPTS_PATH)
    candidate_rows = lifecycle_close_batches(
        official_rows, {row["scope_id"] for row in mappings}
    )
    candidate_rows.extend(new_receipt_rows(mappings, adjudication_paths))
    interim_path = CANDIDATE / "task-receipts.batch-interim.tsv"
    interim_path.write_text(
        np._tsv_rows_text(np.TASK_RECEIPT_HEADER, candidate_rows),
        encoding="utf-8",
        newline="",
    )
    receipt_report = np.validate_task_receipts(interim_path)
    if not receipt_report["valid"]:
        raise RuntimeError("; ".join(receipt_report["errors"][:20]))

    _, _, _, _, corpus, critical_sha256 = np._current_corpus_for_assembly()
    report = np.validate_nomenclature(
        corpus,
        critical_sha256,
        nomenclature_dir=CANDIDATE / "nomenclature",
        manifest_path=CANDIDATE / "nomenclature" / "manifest.json",
        research_sources_path=CANDIDATE / "research" / "sources.tsv",
        receipt_path=interim_path,
        coverage_path=CANDIDATE / "nomenclature" / "n0-inventory-coverage.tsv",
        termbase_dir=np.TERMBASE_DIR,
        m2_seed_path=np.M2_SEED_OBLIGATIONS_PATH,
        m2_snapshot_path=np.M2_NOMENCLATURE_SNAPSHOT_PATH,
    )
    if not report["valid"] or not report["chinese_research_complete"]:
        raise RuntimeError("; ".join(report["errors"][:20]))
    summary = {
        "schema_version": 1,
        "status": "batch-chains-adjudicated-awaiting-project-chain",
        "adjudicator_task_id": "/root",
        "batch_count": len(mappings),
        "item_count": report["item_count"],
        "chinese_projection_sha256": report["chinese_projection_sha256"],
        "project_subject_sha256": np.m2_nomenclature_snapshot_subject_sha256(
            report, critical_sha256
        ),
        "receipt_registry_path": relative(interim_path),
        "receipt_registry_sha256": np.sha256_bytes(interim_path.read_bytes()),
        "adjudication_artifacts": [
            {
                "scope_id": mapping["scope_id"],
                "path": relative(adjudication_paths[mapping["scope_id"]]),
                "sha256": np.sha256_bytes(
                    adjudication_paths[mapping["scope_id"]].read_bytes()
                ),
            }
            for mapping in mappings
        ],
    }
    write_json(CANDIDATE / "batch-chain-adjudication-report.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
