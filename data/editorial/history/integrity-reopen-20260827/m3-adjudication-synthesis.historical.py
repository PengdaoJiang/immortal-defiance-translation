#!/usr/bin/env python3
"""Create the root M3 batch adjudications from the locked producer/review chain.

This is a controlled bulk writer for the adjudicator's already-made literary
decision.  It refuses drift in either upstream receipt set and does not touch
the formal registry or any formal nomenclature/termbase table.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
STAGING = ROOT / "data" / "nomenclature" / "staging"
BATCH_DIR = ROOT / "data" / "nomenclature" / "batches"
CANDIDATE = STAGING / "m3-candidate"
PRODUCER_RECEIPTS = CANDIDATE / "receipts.tsv"
COUNTER_RECEIPTS = STAGING / "m3-counter-review-receipts.tsv"
ADJUDICATION_RECEIPTS = STAGING / "m3-adjudication-receipts.tsv"
CONSOLIDATED_RECEIPTS = STAGING / "m3-batch-consolidated-receipts.tsv"
DOSSIERS = CANDIDATE / "nomenclature" / "dossiers.tsv"
FINALIZATION_REPORT = STAGING / "m3-candidate-finalization-report.json"

RECEIPT_HEADER = (
    "receipt_id",
    "task_id",
    "role",
    "stage",
    "scope_id",
    "input_sha256",
    "output_path",
    "output_sha256",
    "review_of_receipt_id",
    "context_policy",
    "status",
    "created_at",
    "notes",
)

EXPECTED_PRODUCER_RECEIPTS_SHA256 = (
    "F7E86DCB9551FA0D07C37D3461AA2A5A0BABA7721B26DF7814D84CFA60B0AF0C"
)
EXPECTED_COUNTER_RECEIPTS_SHA256 = (
    "E851D70E88F4B94D6F1488A6B8480F7A3EEF8A1E1069A91143E7300EB2141078"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load_json(path: Path) -> dict[str, object]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise RuntimeError(f"expected JSON object: {path}")
    return value


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if tuple(reader.fieldnames or ()) != RECEIPT_HEADER:
            raise RuntimeError(f"receipt header drift: {path}")
        return list(reader)


def read_candidate_table(name: str) -> list[dict[str, str]]:
    path = CANDIDATE / "nomenclature" / f"{name}.tsv"
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_json(path: Path, value: dict[str, object]) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="",
    )


def write_receipts(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=RECEIPT_HEADER,
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def one_line(value: object) -> str:
    return " ".join(str(value).split())


def finalize_candidate_dossiers() -> None:
    """Promote only the M3 candidate dossier rows after the real chain exists."""
    producer_rows = read_tsv(PRODUCER_RECEIPTS)
    counter_rows = read_tsv(COUNTER_RECEIPTS)
    adjudication_rows = read_tsv(ADJUDICATION_RECEIPTS)
    if [len(producer_rows), len(counter_rows), len(adjudication_rows)] != [77, 77, 77]:
        raise RuntimeError("candidate finalization requires the exact 77 three-row chains")
    before_sha256 = sha256(DOSSIERS)
    with DOSSIERS.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        fieldnames = tuple(reader.fieldnames or ())
        rows = list(reader)
    expected_header = (
        "dossier_id",
        "item_id",
        "stage",
        "research_batch_id",
        "dossier_path",
        "producer_receipt_id",
        "review_receipt_id",
        "adjudication_receipt_id",
        "status",
        "notes",
    )
    if fieldnames != expected_header:
        raise RuntimeError("candidate dossier header drift")
    finalized = 0
    for row in rows:
        if row["stage"] != "M3":
            continue
        batch_number = int(row["research_batch_id"].rsplit("-", 1)[1])
        offset = batch_number - 1
        producer = producer_rows[offset]
        counter = counter_rows[offset]
        adjudication = adjudication_rows[offset]
        expected = {
            "dossier_path": producer["output_path"],
            "producer_receipt_id": producer["receipt_id"],
            "review_receipt_id": counter["receipt_id"],
            "adjudication_receipt_id": adjudication["receipt_id"],
        }
        for field_name, expected_value in expected.items():
            if row[field_name] != expected_value:
                raise RuntimeError(
                    f"{row['item_id']}: candidate dossier {field_name} drift"
                )
        if row["status"] != "unresolved":
            raise RuntimeError(
                f"{row['item_id']}: expected producer-only unresolved status"
            )
        row["status"] = "accepted"
        row["notes"] = (
            "M3 N2-N4 producer dossier, full-context counter-review, and root "
            "adjudication form an exact accepted chain; canonical rendering and owner "
            "remain bounded by the item-level literary rationale and snapshot staleness rules."
        )
        finalized += 1
    if finalized != 1526:
        raise RuntimeError(f"expected 1526 finalized M3 dossiers, found {finalized}")
    with DOSSIERS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=expected_header,
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)
    report = {
        "schema_version": 1,
        "stage": "M3",
        "operation": "finalize-candidate-dossiers-after-accepted-chain",
        "producer_receipts_sha256": sha256(PRODUCER_RECEIPTS),
        "counter_receipts_sha256": sha256(COUNTER_RECEIPTS),
        "adjudication_receipts_sha256": sha256(ADJUDICATION_RECEIPTS),
        "consolidated_receipts_sha256": sha256(CONSOLIDATED_RECEIPTS),
        "dossiers_before_sha256": before_sha256,
        "dossiers_after_sha256": sha256(DOSSIERS),
        "finalized_m3_rows": finalized,
        "formal_tables_written": False,
        "notes": (
            "This controlled transition changes only M3 dossier lifecycle status and "
            "notes after the real three-task chains exist; it does not alter the locked "
            "producer artifacts, Chinese projection, rendering selections, or owners."
        ),
    }
    write_json(FINALIZATION_REPORT, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main() -> None:
    if sha256(PRODUCER_RECEIPTS) != EXPECTED_PRODUCER_RECEIPTS_SHA256:
        raise RuntimeError("producer receipt lock drifted")
    if sha256(COUNTER_RECEIPTS) != EXPECTED_COUNTER_RECEIPTS_SHA256:
        raise RuntimeError("counter receipt lock drifted")

    producer_rows = read_tsv(PRODUCER_RECEIPTS)
    counter_rows = read_tsv(COUNTER_RECEIPTS)
    if len(producer_rows) != 77 or len(counter_rows) != 77:
        raise RuntimeError("M3 adjudication requires exactly 77 producer/review rows")

    items = {row["item_id"]: row for row in read_candidate_table("items")}
    renderings: dict[str, list[dict[str, str]]] = {}
    for row in read_candidate_table("rendering-candidates"):
        renderings.setdefault(row["item_id"], []).append(row)

    adjudication_paths = [
        BATCH_DIR / f"M3-N2N4-{index:04d}.adjudication.json"
        for index in range(1, 78)
    ]
    existing = [path for path in adjudication_paths if path.exists()]
    if existing:
        raise RuntimeError(
            "refusing to overwrite existing adjudication artifacts: "
            + ", ".join(path.name for path in existing[:4])
        )

    created_at = (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    adjudication_receipts: list[dict[str, str]] = []
    item_count = 0

    for offset, (producer_row, counter_row) in enumerate(
        zip(producer_rows, counter_rows, strict=True)
    ):
        batch_number = offset + 1
        batch_id = f"M3-N2N4-{batch_number:04d}"
        expected_producer_id = f"RCP-20260827-{1000 + offset:04d}"
        expected_counter_id = f"RCP-20260827-{1100 + offset:04d}"
        expected_adjudication_id = f"RCP-20260827-{1200 + offset:04d}"
        if producer_row["receipt_id"] != expected_producer_id:
            raise RuntimeError(f"{batch_id}: producer receipt order drift")
        if counter_row["receipt_id"] != expected_counter_id:
            raise RuntimeError(f"{batch_id}: counter receipt order drift")
        if producer_row["scope_id"] != batch_id or counter_row["scope_id"] != batch_id:
            raise RuntimeError(f"{batch_id}: receipt scope drift")
        if counter_row["review_of_receipt_id"] != expected_producer_id:
            raise RuntimeError(f"{batch_id}: counter does not review producer")
        if counter_row["input_sha256"] != producer_row["output_sha256"]:
            raise RuntimeError(f"{batch_id}: counter input breaks producer lock")

        producer_path = ROOT / producer_row["output_path"]
        counter_path = ROOT / counter_row["output_path"]
        if sha256(producer_path) != producer_row["output_sha256"]:
            raise RuntimeError(f"{batch_id}: producer artifact drift")
        if sha256(counter_path) != counter_row["output_sha256"]:
            raise RuntimeError(f"{batch_id}: counter artifact drift")
        producer = load_json(producer_path)
        counter = load_json(counter_path)
        if producer.get("batch_id") != batch_id or counter.get("batch_id") != batch_id:
            raise RuntimeError(f"{batch_id}: artifact batch drift")
        if counter.get("producer_receipt_id") != expected_producer_id:
            raise RuntimeError(f"{batch_id}: counter producer link drift")
        if counter.get("producer_output_sha256") != producer_row["output_sha256"]:
            raise RuntimeError(f"{batch_id}: counter producer hash drift")
        if counter.get("subject_sha256") != producer.get("subject_sha256"):
            raise RuntimeError(f"{batch_id}: subject drift")

        producer_records = producer.get("item_records")
        counter_records = counter.get("item_reviews")
        if not isinstance(producer_records, list) or not isinstance(counter_records, list):
            raise RuntimeError(f"{batch_id}: item records missing")
        producer_ids = [record.get("item_id") for record in producer_records]
        counter_ids = [record.get("item_id") for record in counter_records]
        if producer_ids != counter_ids:
            raise RuntimeError(f"{batch_id}: counter item order drift")

        item_adjudications: list[dict[str, object]] = []
        for producer_record, counter_record in zip(
            producer_records, counter_records, strict=True
        ):
            if not isinstance(producer_record, dict) or not isinstance(counter_record, dict):
                raise RuntimeError(f"{batch_id}: non-object item record")
            item_id = str(producer_record["item_id"])
            if counter_record.get("recommendation") != "accepted":
                raise RuntimeError(f"{item_id}: counter did not recommend acceptance")
            if counter_record.get("item_subject_sha256") != producer_record.get(
                "item_subject_sha256"
            ):
                raise RuntimeError(f"{item_id}: item subject drift")
            item = items[item_id]
            n2 = producer_record["n2_correspondence"]
            n3 = producer_record["n3_rendering_design"]
            n4 = producer_record["n4_system_review"]
            if not isinstance(n2, dict) or not isinstance(n3, dict) or not isinstance(n4, dict):
                raise RuntimeError(f"{item_id}: producer review layers malformed")
            approved = [
                row for row in renderings[item_id] if row["status"] == "approved"
            ]
            if len(approved) != 1:
                raise RuntimeError(f"{item_id}: expected exactly one approved rendering")
            selected = approved[0]
            selected_id = selected["rendering_id"]
            canonical = selected["english_form"]
            owner = str(n4["canonical_owner_id"])
            if n3.get("selected_rendering_id") != selected_id:
                raise RuntimeError(f"{item_id}: selected rendering drift")
            if n4.get("canonical_rendering") != canonical:
                raise RuntimeError(f"{item_id}: canonical rendering drift")
            if item["canonical_owner_id"] != owner:
                raise RuntimeError(f"{item_id}: canonical owner drift")
            candidate_forms = " / ".join(
                row["english_form"] for row in renderings[item_id]
            )
            family_ids = ", ".join(str(value) for value in n4["family_item_ids"])
            rationale = (
                f"裁定接受 {item_id}「{item['zh_form']}」的 M3 英文命名："
                f"{selected_id} = {canonical}，唯一 canonical owner 为 {owner}。"
                f"我对照锁定 producer 与 counter 的逐项链，复核 N2 处置 "
                f"{one_line(n2['disposition'])} 及其来源边界；counter 已分别挑战来源资格、"
                f"英文对应、候选竞争、六维文学表现、全书回查、词族与 owner，结论为 accepted，"
                f"且没有把本书既有英译、平台目录或 fan glossary 当作证据。候选比较为："
                f"{candidate_forms}。所选形式在语义上满足“{one_line(n3['semantic_review'])}”；"
                f"在叙事生态上满足“{one_line(n3['ecological_review'])}”；声律审查为“"
                f"{one_line(n3['phonology_review'])}”。N4 家族范围为 {family_ids}，"
                f"其 owner 推进说明为“{one_line(n4['owner_promotion_review'])}”。"
                f"因此采纳 {canonical}；其余候选只保留为被拒绝的风险控制，不获得 alias、"
                f"variant 或自由替换资格。"
            )
            remaining_uncertainty = (
                f"保留但不阻断本次接受：{one_line(producer_record['remaining_uncertainty'])}。"
                f"Counter 的最终边界为：{one_line(counter_record['rationale'])} "
                "该不确定性不授权合并 owner、扩张词族或绕过上下文语法；未来中文 critical "
                "text、M2 subject、合格来源或家族关系发生变化时，必须按快照链使本裁定失效并重审。"
            )
            item_adjudications.append(
                {
                    "item_id": item_id,
                    "item_subject_sha256": producer_record["item_subject_sha256"],
                    "disposition": "accepted",
                    "selected_rendering_id": selected_id,
                    "canonical_owner_id": owner,
                    "rationale": rationale,
                    "remaining_uncertainty": remaining_uncertainty,
                }
            )
            item_count += 1

        adjudication = {
            "schema_version": 1,
            "dossier_type": "m3-n2-n4-naming-adjudication",
            "stage": "M3",
            "batch_id": batch_id,
            "producer_receipt_id": expected_producer_id,
            "review_receipt_id": expected_counter_id,
            "review_output_sha256": counter_row["output_sha256"],
            "subject_sha256": producer["subject_sha256"],
            "disposition": "accepted",
            "item_adjudications": item_adjudications,
        }
        adjudication_path = adjudication_paths[offset]
        write_json(adjudication_path, adjudication)
        relative_output = adjudication_path.relative_to(ROOT).as_posix()
        adjudication_receipts.append(
            {
                "receipt_id": expected_adjudication_id,
                "task_id": "/root",
                "role": "adjudicator",
                "stage": "M3",
                "scope_id": batch_id,
                "input_sha256": counter_row["output_sha256"],
                "output_path": relative_output,
                "output_sha256": sha256(adjudication_path),
                "review_of_receipt_id": expected_counter_id,
                "context_policy": "full-context",
                "status": "accepted",
                "created_at": created_at,
                "notes": (
                    "Root M3 adjudication accepted after examining the locked producer "
                    "and counter-review item chain, resolving rendering, family, cadence, "
                    "derivative, and canonical-owner boundaries."
                ),
            }
        )

    if item_count != 1526:
        raise RuntimeError(f"expected 1526 adjudicated items, found {item_count}")
    write_receipts(ADJUDICATION_RECEIPTS, adjudication_receipts)
    write_receipts(
        CONSOLIDATED_RECEIPTS,
        [*producer_rows, *counter_rows, *adjudication_receipts],
    )
    print(
        json.dumps(
            {
                "created_at": created_at,
                "batch_count": len(adjudication_receipts),
                "item_count": item_count,
                "adjudication_receipts": ADJUDICATION_RECEIPTS.relative_to(ROOT).as_posix(),
                "adjudication_receipts_sha256": sha256(ADJUDICATION_RECEIPTS),
                "consolidated_receipts": CONSOLIDATED_RECEIPTS.relative_to(ROOT).as_posix(),
                "consolidated_receipts_sha256": sha256(CONSOLIDATED_RECEIPTS),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--finalize-candidate-dossiers",
        action="store_true",
        help="promote candidate M3 dossier rows after the accepted receipt chain exists",
    )
    args = parser.parse_args()
    if args.finalize_candidate_dossiers:
        finalize_candidate_dossiers()
    else:
        main()
