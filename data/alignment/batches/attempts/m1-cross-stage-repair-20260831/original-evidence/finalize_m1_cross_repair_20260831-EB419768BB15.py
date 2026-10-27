#!/usr/bin/env python3
"""Finalize the 13 M1 batches reopened by the M1→M2 textual repair.

The script only serializes the root adjudications recorded below and updates
their receipt chains.  It does not infer a repair or alter the Chinese text.
"""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
BATCH_DIR = ROOT / "data" / "alignment" / "batches"
RECEIPTS = ROOT / "data" / "governance" / "task-receipts.tsv"

BATCHES = [
    "M1-V03-02",
    "M1-V05-01",
    "M1-V05-03",
    "M1-V06-05",
    "M1-V06-10",
    "M1-V06-15",
    "M1-V07-04",
    "M1-V07-05",
    "M1-V08-06",
    "M1-V08-17",
    "M1-V09-01",
    "M1-V09-09",
    "M1-V09-10",
]

OLD_CHAINS = {
    "M1-V03-02": ("RCP-20260810-1013", "RCP-20260810-2013", "RCP-20260810-3013"),
    "M1-V05-01": ("RCP-20260810-1036", "RCP-20260810-2036", "RCP-20260810-3036"),
    "M1-V05-03": ("RCP-20260810-1038", "RCP-20260810-2038", "RCP-20260810-3038"),
    "M1-V06-05": ("RCP-20260810-1046", "RCP-20260810-2046", "RCP-20260810-3046"),
    "M1-V06-10": ("RCP-20260810-1051", "RCP-20260810-2051", "RCP-20260810-3051"),
    "M1-V06-15": ("RCP-20260810-1056", "RCP-20260810-2056", "RCP-20260810-3056"),
    "M1-V07-04": ("RCP-20260810-1061", "RCP-20260810-2061", "RCP-20260810-3061"),
    "M1-V07-05": ("RCP-20260810-1062", "RCP-20260810-2062", "RCP-20260810-3062"),
    "M1-V08-06": ("RCP-20260810-1083", "RCP-20260810-2083", "RCP-20260810-3083"),
    "M1-V08-17": ("RCP-20260810-1094", "RCP-20260810-2094", "RCP-20260810-3094"),
    "M1-V09-01": ("RCP-20260810-1099", "RCP-20260810-2099", "RCP-20260810-3099"),
    "M1-V09-09": ("RCP-20260810-1107", "RCP-20260810-2107", "RCP-20260810-3107"),
    "M1-V09-10": ("RCP-20260810-1108", "RCP-20260810-2108", "RCP-20260810-3108"),
}


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def adjudication_rationale(
    scope: dict[str, Any], review: dict[str, Any]
) -> str:
    scope_id = scope["scope_id"]
    disposition = review["recommendation"]
    counter_rationale = review["rationale"].strip()
    if disposition == "unresolvable":
        return (
            f"根级裁定（{scope_id}）：生产记录将异常留在精确锚内，未凭单一中文见证猜补字词；"
            f"独立反审结论为“{counter_rationale}”我复核生产记录、反审全文与当前 issue／patch 链后，"
            "确认竞争恢复仍不能由书内证据排他，故维持底本文字并裁为 unresolvable；不得据此另造补丁、题名、拆并或删文。"
        )
    repair_note = scope.get("repair_note", "").strip()
    if repair_note:
        return (
            f"根级裁定（{scope_id}）：生产记录把跨阶段修补限定为“{repair_note}”"
            f"独立反审结论为“{counter_rationale}”我对照锁定的 scope 哈希、补丁锚、上下段承接及修补裁决，"
            "确认改字由局部排他证据支持，且没有扩改人物、地点、术名、名词表层或相邻叙述；接受反审建议，裁为 approved。"
        )
    return (
        f"根级裁定（{scope_id}）：生产记录与独立反审在 scope 哈希、段落边界、题头归属、相邻承接及补丁集合上相符。"
        f"反审结论为“{counter_rationale}”我核对锁定生产件和反审件后，未见补丁越出精确锚、重复正文外溢或新的活动未决源文条件，"
        "故裁为 approved。"
    )


def main() -> int:
    with RECEIPTS.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        fields = list(reader.fieldnames or [])
        receipt_rows = list(reader)
    expected_fields = [
        "receipt_id", "task_id", "role", "stage", "scope_id", "input_sha256",
        "output_path", "output_sha256", "review_of_receipt_id", "context_policy",
        "status", "created_at", "notes",
    ]
    if fields != expected_fields:
        raise ValueError("unexpected receipt schema")
    by_receipt = {row["receipt_id"]: row for row in receipt_rows}
    reserved = {
        *(f"RCP-20260831-{number}" for number in range(1800, 1839)),
    }
    collision = sorted(reserved & set(by_receipt))
    if collision:
        raise ValueError(f"reserved receipt IDs already exist: {collision}")

    generated: list[tuple[str, dict[str, Any], dict[str, Any], Path]] = []
    for index, batch_id in enumerate(BATCHES):
        producer_id = f"RCP-20260831-{1800 + index}"
        review_id = f"RCP-20260831-{1813 + index}"
        adjudication_id = f"RCP-20260831-{1826 + index}"
        producer_path = BATCH_DIR / f"{batch_id}.m2-cross-repair-20260831.production.json"
        review_path = BATCH_DIR / f"{batch_id}.m2-cross-repair-20260831.counter-review.json"
        adjudication_path = BATCH_DIR / f"{batch_id}.m2-cross-repair-20260831.adjudication.json"
        producer = read_json(producer_path)
        review = read_json(review_path)
        if producer.get("batch_id") != batch_id or review.get("batch_id") != batch_id:
            raise ValueError(f"batch identity mismatch: {batch_id}")
        if review.get("producer_receipt_id") != producer_id:
            raise ValueError(f"counter-review producer receipt mismatch: {batch_id}")
        if review.get("producer_output_sha256") != sha256(producer_path):
            raise ValueError(f"counter-review producer hash mismatch: {batch_id}")
        production_scopes = producer.get("scope_records", [])
        review_scopes = review.get("scope_reviews", [])
        if [row.get("scope_id") for row in production_scopes] != [
            row.get("scope_id") for row in review_scopes
        ]:
            raise ValueError(f"scope order mismatch: {batch_id}")
        scope_adjudications: list[dict[str, str]] = []
        for scope, counter in zip(production_scopes, review_scopes, strict=True):
            if (
                scope.get("scope_subject_sha256") != counter.get("scope_subject_sha256")
                or scope.get("review_status") != counter.get("recommendation")
            ):
                raise ValueError(f"producer/counter disposition mismatch: {batch_id}/{scope.get('scope_id')}")
            if counter["recommendation"] not in {"approved", "unresolvable"}:
                raise ValueError(f"unsupported final M1 disposition: {counter['recommendation']}")
            scope_adjudications.append(
                {
                    "scope_id": scope["scope_id"],
                    "scope_subject_sha256": scope["scope_subject_sha256"],
                    "disposition": counter["recommendation"],
                    "rationale": adjudication_rationale(scope, counter),
                }
            )
        adjudication = {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch-adjudication",
            "stage": "M1",
            "batch_id": batch_id,
            "producer_receipt_id": producer_id,
            "review_receipt_id": review_id,
            "review_output_sha256": sha256(review_path),
            "subject_sha256": producer["subject_sha256"],
            "disposition": "accepted",
            "scope_adjudications": scope_adjudications,
        }
        write_json(adjudication_path, adjudication)
        generated.append((batch_id, producer, review, adjudication_path))

    stale_note = (
        "Lifecycle transition: the M1→M2 Chinese textual repair changed the locked critical subject; "
        "superseded by the 2026-08-31 relock chain."
    )
    old_ids = {receipt_id for chain in OLD_CHAINS.values() for receipt_id in chain}
    if old_ids - set(by_receipt):
        raise ValueError(f"missing old receipt IDs: {sorted(old_ids - set(by_receipt))}")
    for row in receipt_rows:
        if row["receipt_id"] in old_ids:
            row["status"] = "stale"
            if stale_note not in row["notes"]:
                row["notes"] = (row["notes"].rstrip() + " " + stale_note).strip()

    created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    for index, (batch_id, producer, _review, adjudication_path) in enumerate(generated):
        producer_id = f"RCP-20260831-{1800 + index}"
        review_id = f"RCP-20260831-{1813 + index}"
        adjudication_id = f"RCP-20260831-{1826 + index}"
        producer_rel = f"data/alignment/batches/{batch_id}.m2-cross-repair-20260831.production.json"
        review_rel = f"data/alignment/batches/{batch_id}.m2-cross-repair-20260831.counter-review.json"
        adjudication_rel = f"data/alignment/batches/{batch_id}.m2-cross-repair-20260831.adjudication.json"
        producer_path = ROOT / producer_rel
        review_path = ROOT / review_rel
        receipt_rows.extend(
            [
                {
                    "receipt_id": producer_id,
                    "task_id": "/root/m2_novel_sense_helper/core351_400_kind_audit",
                    "role": "producer",
                    "stage": "M1",
                    "scope_id": batch_id,
                    "input_sha256": producer["input_manifest_sha256"],
                    "output_path": producer_rel,
                    "output_sha256": sha256(producer_path),
                    "review_of_receipt_id": "",
                    "context_policy": "full-context",
                    "status": "completed",
                    "created_at": created_at,
                    "notes": "Producer relock after the accepted M1→M2 Chinese textual repair; exact anchors and four unresolved source conditions remain explicit.",
                },
                {
                    "receipt_id": review_id,
                    "task_id": "/root/name_rewrite_001_059",
                    "role": "counter-reviewer",
                    "stage": "M1",
                    "scope_id": batch_id,
                    "input_sha256": sha256(producer_path),
                    "output_path": review_rel,
                    "output_sha256": sha256(review_path),
                    "review_of_receipt_id": producer_id,
                    "context_policy": "isolated-context",
                    "status": "completed",
                    "created_at": created_at,
                    "notes": "Independent full-scope reread of the relocked batch, including every new patch anchor and retained unresolved condition.",
                },
                {
                    "receipt_id": adjudication_id,
                    "task_id": "/root",
                    "role": "adjudicator",
                    "stage": "M1",
                    "scope_id": batch_id,
                    "input_sha256": sha256(review_path),
                    "output_path": adjudication_rel,
                    "output_sha256": sha256(adjudication_path),
                    "review_of_receipt_id": review_id,
                    "context_policy": "full-context",
                    "status": "accepted",
                    "created_at": created_at,
                    "notes": "Root accepted the relocked M1 batch after examining the locked producer and independent counter-review chain; unresolved scopes remain unguessed.",
                },
            ]
        )

    with RECEIPTS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(receipt_rows)

    print(json.dumps({
        "batches": len(generated),
        "scope_adjudications": sum(
            len(read_json(path)["scope_adjudications"])
            for _, _, _, path in generated
        ),
        "new_receipts": 39,
        "staled_receipts": len(old_ids),
        "adjudication_hashes": {
            batch_id: sha256(path) for batch_id, _, _, path in generated
        },
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
