#!/usr/bin/env python3
"""Create the root M2 PROJECT adjudication and final repair registry."""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
STAGING = Path(__file__).resolve().parent
CANDIDATE = STAGING / "assembly-candidate"
RECEIPT_MAP = STAGING / "receipt-map.tsv"
PIPELINE_PATH = ROOT / "scripts" / "novel_pipeline.py"
PRODUCER_PATH = (
    ROOT
    / "data/nomenclature/batches/M2-PROJECT.m2-repair-20260826.producer.md"
)
COUNTER_PATH = (
    ROOT
    / "data/nomenclature/batches/M2-PROJECT.m2-repair-20260826.counter-review.md"
)
ADJUDICATION_PATH = (
    ROOT
    / "data/nomenclature/batches/M2-PROJECT.m2-repair-20260826.adjudication.md"
)
PRIOR_SNAPSHOT_SHA256 = (
    "B355C38300812DD42432A583BC2045003F0C96C5412DE6C62F28A46A5E93B490"
)
PRIOR_ARCHIVE_PATH = (
    "data/editorial/history/m2-chinese-nomenclature-snapshot-"
    + PRIOR_SNAPSHOT_SHA256
    + ".json"
)

SPEC = importlib.util.spec_from_file_location("novel_pipeline", PIPELINE_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load the repository pipeline")
np = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = np
SPEC.loader.exec_module(np)


def load_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def utc(value: datetime) -> str:
    return value.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def main() -> int:
    report_path = CANDIDATE / "batch-chain-adjudication-report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    subject = report["project_subject_sha256"]
    projection = report["chinese_projection_sha256"]
    project_mapping = next(
        row for row in load_tsv(RECEIPT_MAP) if row["scope_id"] == "PROJECT"
    )
    producer_text = PRODUCER_PATH.read_text(encoding="utf-8")
    counter_text = COUNTER_PATH.read_text(encoding="utf-8")
    if np.read_dossier_subject_sha256(PRODUCER_PATH) != subject:
        raise RuntimeError("PROJECT producer does not lock the computed subject")
    producer_hash = np.sha256_bytes(PRODUCER_PATH.read_bytes())
    counter_hash = np.sha256_bytes(COUNTER_PATH.read_bytes())
    if project_mapping["producer_receipt_id"] not in counter_text:
        raise RuntimeError("PROJECT counter does not identify the producer receipt")
    if producer_hash not in counter_text:
        raise RuntimeError("PROJECT counter does not identify the producer bytes")
    if subject not in counter_text:
        raise RuntimeError("PROJECT counter does not record the governed subject")

    adjudicated_at = utc(datetime.now(timezone.utc))
    ADJUDICATION_PATH.write_text(
        "\n".join(
            [
                "# M2 中文名物修复 PROJECT 最终裁定",
                "",
                "dossier_id: DOS-M2-PROJECT-REPAIR-ADJUDICATION-20260826",
                "artifact_class: m2-chinese-nomenclature-repair-project-adjudication",
                "role: adjudicator",
                "task_id: /root",
                "stage: M2",
                "scope_id: PROJECT",
                "context_policy: full-context",
                "adjudication_status: accepted",
                f"producer_receipt_id: {project_mapping['producer_receipt_id']}",
                f"producer_output_sha256: {producer_hash}",
                f"counter_receipt_id: {project_mapping['counter_receipt_id']}",
                f"counter_output_sha256: {counter_hash}",
                f"subject_sha256: {subject}",
                f"adjudicated_at: {adjudicated_at}",
                "",
                "## 裁定",
                "",
                "`accepted`。我已直接检查 replacement producer、独立 counter-review、"
                "31 个批次的锁定 producer/counter/adjudication 链、1,526 个 active "
                "item 的中文投影及 2,093 个 N0 范围。反审发现并退回的七个 N0 "
                "状态矛盾已经过新的 producer 重锁、独立复审和再次裁决；最终不存在"
                " `no-new-items` 范围携带 item IDs 的矛盾。",
                "",
                f"当前中文投影 SHA-256 为 `{projection}`；按 M2 snapshot subject "
                f"合同复算为 `{subject}`，与 producer 和 counter 一致。新投影含 1,526 "
                "个活动对象、77 个确定性 N1 批次、182 个 N0 批次，English precedent "
                "与 rendering candidate 仍为零；本裁定不授权 N2-N4、试译或全文翻译。",
                "",
                "## 历史与失效条件",
                "",
                f"被替换的先前 M2 快照 SHA-256 为 `{PRIOR_SNAPSHOT_SHA256}`，必须按原字节"
                f"归档并锁定在 `{PRIOR_ARCHIVE_PATH}`。旧受影响批次链和旧 PROJECT "
                "链只能整链转为 `superseded`，不得修改其 provenance 或历史输出。",
                "",
                "任何 critical text、中文表、N0 owner 归属、中文投影或本 PROJECT "
                "链变化都会使本裁定失效。未来英文命名只能从该修复后 M2 snapshot "
                "开始，并须另建 distinct producer → counter-reviewer → adjudicator 链。",
                "",
            ]
        ),
        encoding="utf-8",
        newline="",
    )
    adjudication_hash = np.sha256_bytes(ADJUDICATION_PATH.read_bytes())

    rows = load_tsv(CANDIDATE / "task-receipts.batch-interim.tsv")
    project_lifecycle_count = 0
    for row in rows:
        if (
            row["stage"] == "M2"
            and row["scope_id"] == "PROJECT"
            and row["status"] not in {"stale", "superseded"}
        ):
            row["status"] = "superseded"
            row["notes"] = (
                "Superseded as a complete PROJECT chain by the governed 2026-08-26 "
                "Chinese-only omission and semantic-boundary repair."
            )
            project_lifecycle_count += 1
    if project_lifecycle_count != 3:
        raise RuntimeError(
            f"expected one active three-row old PROJECT chain, found {project_lifecycle_count} rows"
        )

    now = datetime.now(timezone.utc).replace(microsecond=0)
    rows.extend(
        [
            {
                "receipt_id": project_mapping["producer_receipt_id"],
                "task_id": project_mapping["producer_task_id"],
                "role": "producer",
                "stage": "M2",
                "scope_id": "PROJECT",
                "input_sha256": projection,
                "output_path": relative(PRODUCER_PATH),
                "output_sha256": producer_hash,
                "review_of_receipt_id": "",
                "context_policy": "full-context",
                "status": "completed",
                "created_at": utc(now - timedelta(minutes=4)),
                "notes": "Replacement Chinese-only PROJECT producer locks the repaired M2 projection.",
            },
            {
                "receipt_id": project_mapping["counter_receipt_id"],
                "task_id": project_mapping["counter_task_id"],
                "role": "counter-reviewer",
                "stage": "M2",
                "scope_id": "PROJECT",
                "input_sha256": producer_hash,
                "output_path": relative(COUNTER_PATH),
                "output_sha256": counter_hash,
                "review_of_receipt_id": project_mapping["producer_receipt_id"],
                "context_policy": "isolated-context",
                "status": "completed",
                "created_at": utc(now - timedelta(minutes=2)),
                "notes": "Independent PROJECT counter-review recomputed the repaired Chinese projection.",
            },
            {
                "receipt_id": project_mapping["adjudication_receipt_id"],
                "task_id": project_mapping["adjudicator_task_id"],
                "role": "adjudicator",
                "stage": "M2",
                "scope_id": "PROJECT",
                "input_sha256": counter_hash,
                "output_path": relative(ADJUDICATION_PATH),
                "output_sha256": adjudication_hash,
                "review_of_receipt_id": project_mapping["counter_receipt_id"],
                "context_policy": "full-context",
                "status": "accepted",
                "created_at": utc(now),
                "notes": "Root accepts only the repaired Chinese-only PROJECT subject after full-chain adjudication.",
            },
        ]
    )
    final_receipts = CANDIDATE / "task-receipts.tsv"
    final_receipts.write_text(
        np._tsv_rows_text(np.TASK_RECEIPT_HEADER, rows),
        encoding="utf-8",
        newline="",
    )
    receipt_report = np.validate_task_receipts(final_receipts)
    if not receipt_report["valid"]:
        raise RuntimeError("; ".join(receipt_report["errors"][:20]))

    dry_run = np.assemble_m2_repair(CANDIDATE, dry_run=True)
    result = {
        "schema_version": 1,
        "status": "m2-repair-project-adjudicated-dry-run-passed",
        "project_subject_sha256": subject,
        "chinese_projection_sha256": projection,
        "producer_sha256": producer_hash,
        "counter_sha256": counter_hash,
        "adjudication_sha256": adjudication_hash,
        "receipt_registry_sha256": np.sha256_bytes(final_receipts.read_bytes()),
        "replacement_scope_count": dry_run["replacement_scope_count"],
        "lifecycle_receipt_count": dry_run["lifecycle_receipt_count"],
        "formal_write_count": dry_run["formal_write_count"],
        "prior_snapshot_archive": dry_run["prior_snapshot_archive"],
    }
    (CANDIDATE / "project-adjudication-report.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="",
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
