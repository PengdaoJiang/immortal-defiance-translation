#!/usr/bin/env python3
"""Relock only M1-V06-07 after the bounded 莫厉海 source correction.

The default mode is a read-only dry run.  ``--execute`` is the sole commit
switch.  Both formal TSVs are replaced only after a candidate receipt registry
passes the shared governance validator and that registry can assemble a fully
valid M1 ledger into a temporary path.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import novel_pipeline as pipeline  # noqa: E402
from scripts import pipeline_governance as governance  # noqa: E402


BATCH_ID = "M1-V06-07"
SCOPE_IDS = tuple(f"SU-{number:06d}" for number in range(530, 542))

RECEIPTS_PATH = ROOT / "data" / "governance" / "task-receipts.tsv"
ZH_REVIEW_PATH = ROOT / "data" / "alignment" / "zh-review.tsv"

# These are the exact formal prestate bytes this one-purpose transaction may
# replace.  Any intervening registry or M1-ledger edit must be reconciled by a
# new audited finalizer rather than silently merged here.
EXPECTED_RECEIPTS_SHA256 = (
    "DE5C4807B74233839248D3133280955D4742F923E976B45D11E9B3ECDD2B7E56"
)
EXPECTED_ZH_REVIEW_SHA256 = (
    "B29987551DCE1DFF90E176235DA9D31E8A97EC3B5B669EF985A24117E1296C55"
)

OLD_CHAIN = (
    "RCP-20260810-1048",
    "RCP-20260810-2048",
    "RCP-20260810-3048",
)
NEW_CHAIN = (
    "RCP-20260831-1839",
    "RCP-20260831-1840",
    "RCP-20260831-1841",
)
TASK_IDS = (
    "/root/m2_178_200_close_read",
    "/root/m2_m1_counter_refresh",
    "/root",
)
ARTIFACT_PATHS = (
    "data/alignment/batches/"
    "M1-V06-07.m2-molihai-repair-20260831.production.json",
    "data/alignment/batches/"
    "M1-V06-07.m2-molihai-repair-20260831.counter-review.json",
    "data/alignment/batches/"
    "M1-V06-07.m2-molihai-repair-20260831.adjudication.json",
)

EXPECTED_OLD_CHAIN = {
    OLD_CHAIN[0]: {
        "role": "producer",
        "status": "completed",
        "output_path": "data/alignment/batches/M1-V06-07.production.json",
        "output_sha256": (
            "AA2848EB362EBA583FAB8DAC9C8EDFBCD5703A5F6CE89C38E0C3CDCC4EC91445"
        ),
        "review_of_receipt_id": "",
    },
    OLD_CHAIN[1]: {
        "role": "counter-reviewer",
        "status": "completed",
        "output_path": "data/alignment/batches/M1-V06-07.counter-review.json",
        "output_sha256": (
            "C5614615B72D161D7557D7D753ED227908470DD03365BDA5C4BDA196341A29C9"
        ),
        "review_of_receipt_id": OLD_CHAIN[0],
    },
    OLD_CHAIN[2]: {
        "role": "adjudicator",
        "status": "accepted",
        "output_path": "data/alignment/batches/M1-V06-07.adjudication.json",
        "output_sha256": (
            "D69983DA5C6EAE2E15626A9DA0337F67DD3C0620EDAC97C2D926DC4E6162E71C"
        ),
        "review_of_receipt_id": OLD_CHAIN[1],
    },
}

STALE_NOTE = (
    "Lifecycle transition: the bounded 莫厉海 source correction changed the "
    "M1-V06-07 locked critical subject; superseded by the 2026-08-31 "
    "RCP-20260831-1839/1840/1841 relock chain."
)


class FinalizationError(RuntimeError):
    """A closed precondition failure: formal files must remain untouched."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_path(path: Path) -> str:
    try:
        return sha256_bytes(path.read_bytes())
    except FileNotFoundError as exc:
        raise FinalizationError(f"required file is missing: {path}") from exc


def require_sha(path: Path, expected: str, *, label: str) -> bytes:
    try:
        data = path.read_bytes()
    except FileNotFoundError as exc:
        raise FinalizationError(f"{label} is missing: {path}") from exc
    actual = sha256_bytes(data)
    if actual != expected:
        raise FinalizationError(
            f"{label} prestate drift: expected {expected}, found {actual}"
        )
    return data


def read_json_object(path: Path, *, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise FinalizationError(f"{label} is not locked yet: {path}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FinalizationError(f"{label} is not valid UTF-8 JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise FinalizationError(f"{label} root must be an object")
    return value


def read_tsv_bytes(
    data: bytes, header: Sequence[str], *, label: str
) -> list[dict[str, str]]:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise FinalizationError(f"{label} must be UTF-8") from exc
    rows = list(csv.reader(text.splitlines(), delimiter="\t"))
    if not rows or tuple(rows[0]) != tuple(header):
        raise FinalizationError(f"{label} has an unexpected header")
    parsed: list[dict[str, str]] = []
    for line_number, values in enumerate(rows[1:], start=2):
        if len(values) != len(header):
            raise FinalizationError(
                f"{label}:{line_number} has {len(values)} fields; expected {len(header)}"
            )
        parsed.append(dict(zip(header, values, strict=True)))
    return parsed


def serialize_tsv(rows: Sequence[dict[str, str]], header: Sequence[str]) -> bytes:
    lines = ["\t".join(header)]
    for row in rows:
        if any("\t" in row[field] or "\r" in row[field] or "\n" in row[field] for field in header):
            raise FinalizationError("candidate TSV field contains a tab or newline")
        lines.append("\t".join(row[field] for field in header))
    return ("\n".join(lines) + "\n").encode("utf-8")


def require_digest(value: Any, *, label: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-F0-9]{64}", value):
        raise FinalizationError(f"{label} must be an uppercase SHA-256 digest")
    return value


def require_root_fields(
    document: dict[str, Any], expected: dict[str, Any], *, label: str
) -> None:
    for field, value in expected.items():
        if document.get(field) != value:
            raise FinalizationError(
                f"{label}.{field} must be {value!r}, found {document.get(field)!r}"
            )


def index_scope_records(
    value: Any, *, field: str, label: str
) -> dict[str, dict[str, Any]]:
    if not isinstance(value, list):
        raise FinalizationError(f"{label}.{field} must be a list")
    indexed: dict[str, dict[str, Any]] = {}
    for position, record in enumerate(value):
        if not isinstance(record, dict) or not isinstance(record.get("scope_id"), str):
            raise FinalizationError(
                f"{label}.{field}[{position}] must be an object with scope_id"
            )
        scope_id = record["scope_id"]
        if scope_id in indexed:
            raise FinalizationError(f"{label}.{field} repeats {scope_id}")
        indexed[scope_id] = record
    if tuple(indexed) != SCOPE_IDS:
        raise FinalizationError(
            f"{label}.{field} must cover {list(SCOPE_IDS)} in canonical order"
        )
    return indexed


def load_and_validate_artifacts() -> tuple[list[dict[str, Any]], list[str]]:
    paths = [ROOT / relative_path for relative_path in ARTIFACT_PATHS]
    documents = [
        read_json_object(path, label=label)
        for path, label in zip(
            paths,
            ("producer artifact", "counter-review artifact", "adjudication artifact"),
            strict=True,
        )
    ]
    hashes = [sha256_path(path) for path in paths]
    producer, review, adjudication = documents
    subject = require_digest(producer.get("subject_sha256"), label="producer subject")
    producer_input = require_digest(
        producer.get("input_manifest_sha256"), label="producer input manifest"
    )
    require_root_fields(
        producer,
        {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch",
            "stage": "M1",
            "batch_id": BATCH_ID,
        },
        label="producer artifact",
    )
    require_root_fields(
        review,
        {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch-counter-review",
            "stage": "M1",
            "batch_id": BATCH_ID,
            "producer_receipt_id": NEW_CHAIN[0],
            "producer_output_sha256": hashes[0],
            "subject_sha256": subject,
        },
        label="counter-review artifact",
    )
    require_root_fields(
        adjudication,
        {
            "schema_version": 1,
            "dossier_type": "m1-alignment-batch-adjudication",
            "stage": "M1",
            "batch_id": BATCH_ID,
            "producer_receipt_id": NEW_CHAIN[0],
            "review_receipt_id": NEW_CHAIN[1],
            "review_output_sha256": hashes[1],
            "subject_sha256": subject,
            "disposition": "accepted",
        },
        label="adjudication artifact",
    )

    producer_scopes = index_scope_records(
        producer.get("scope_records"), field="scope_records", label="producer artifact"
    )
    review_scopes = index_scope_records(
        review.get("scope_reviews"), field="scope_reviews", label="counter-review artifact"
    )
    adjudication_scopes = index_scope_records(
        adjudication.get("scope_adjudications"),
        field="scope_adjudications",
        label="adjudication artifact",
    )
    for scope_id in SCOPE_IDS:
        produced = producer_scopes[scope_id]
        reviewed = review_scopes[scope_id]
        adjudicated = adjudication_scopes[scope_id]
        scope_subject = require_digest(
            produced.get("scope_subject_sha256"),
            label=f"producer {scope_id} scope subject",
        )
        status = produced.get("review_status")
        if status not in pipeline.CHINESE_REVIEW_FINAL_STATUSES:
            raise FinalizationError(f"producer {scope_id} has non-final status {status!r}")
        if reviewed.get("scope_subject_sha256") != scope_subject:
            raise FinalizationError(f"counter-review {scope_id} subject hash breaks")
        if reviewed.get("recommendation") != status:
            raise FinalizationError(f"counter-review {scope_id} disposition breaks")
        if adjudicated.get("scope_subject_sha256") != scope_subject:
            raise FinalizationError(f"adjudication {scope_id} subject hash breaks")
        if adjudicated.get("disposition") != status:
            raise FinalizationError(f"adjudication {scope_id} disposition breaks")

    # If a dossier elects to repeat task identity, it must agree with the
    # canonical receipt identity.  The receipt registry remains authoritative.
    declared_task_fields = (
        (producer, ("producer_task_id", "task_id"), TASK_IDS[0], "producer"),
        (
            review,
            ("counter_reviewer_task_id", "reviewer_task_id", "task_id"),
            TASK_IDS[1],
            "counter-review",
        ),
        (
            adjudication,
            ("adjudicator_task_id", "task_id"),
            TASK_IDS[2],
            "adjudication",
        ),
    )
    for document, fields, expected_task_id, label in declared_task_fields:
        for field in fields:
            if field in document and document[field] != expected_task_id:
                raise FinalizationError(
                    f"{label} artifact declares inconsistent {field}: {document[field]!r}"
                )
    return documents, [producer_input, *hashes]


def make_candidate_receipts(
    original: bytes,
    *,
    artifact_values: list[str],
    created_at: str,
) -> bytes:
    header = governance.TASK_RECEIPT_HEADER
    rows = read_tsv_bytes(original, header, label="task receipt registry")
    by_id = {row["receipt_id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise FinalizationError("task receipt registry contains duplicate IDs")
    collisions = sorted(set(NEW_CHAIN) & set(by_id))
    if collisions:
        raise FinalizationError(f"new receipt ID collision: {collisions}")
    missing = sorted(set(OLD_CHAIN) - set(by_id))
    if missing:
        raise FinalizationError(f"old M1 receipt chain is missing: {missing}")
    for receipt_id, expected in EXPECTED_OLD_CHAIN.items():
        row = by_id[receipt_id]
        for field, value in expected.items():
            if row[field] != value:
                raise FinalizationError(
                    f"old receipt {receipt_id}.{field} drifted from {value!r}"
                )
        if row["stage"] != "M1" or row["scope_id"] != BATCH_ID:
            raise FinalizationError(f"old receipt {receipt_id} changed stage or scope")
    current_accepted = [
        row["receipt_id"]
        for row in rows
        if row["stage"] == "M1"
        and row["scope_id"] == BATCH_ID
        and row["role"] == "adjudicator"
        and row["status"] == "accepted"
    ]
    if current_accepted != [OLD_CHAIN[2]]:
        raise FinalizationError(
            f"unexpected accepted M1-V06-07 adjudications: {current_accepted}"
        )

    for receipt_id in OLD_CHAIN:
        row = by_id[receipt_id]
        row["status"] = "stale"
        row["notes"] = (row["notes"].rstrip() + " " + STALE_NOTE).strip()

    producer_input, producer_hash, review_hash, adjudication_hash = artifact_values
    notes = (
        "Producer relock of all twelve M1-V06-07 scopes after the bounded 莫厉海 "
        "critical-text correction; exact anchors, issue links, and scope hashes remain readable.",
        "Independent reread of the locked twelve-scope producer output, including the "
        "莫厉海 identity chain and the correction's no-overreach boundary.",
        "Root adjudication after examining the locked producer and counter-review chain; "
        "all twelve M1-V06-07 scopes are relocked to the corrected critical text.",
    )
    rows.extend(
        [
            {
                "receipt_id": NEW_CHAIN[0],
                "task_id": TASK_IDS[0],
                "role": "producer",
                "stage": "M1",
                "scope_id": BATCH_ID,
                "input_sha256": producer_input,
                "output_path": ARTIFACT_PATHS[0],
                "output_sha256": producer_hash,
                "review_of_receipt_id": "",
                "context_policy": "full-context",
                "status": "completed",
                "created_at": created_at,
                "notes": notes[0],
            },
            {
                "receipt_id": NEW_CHAIN[1],
                "task_id": TASK_IDS[1],
                "role": "counter-reviewer",
                "stage": "M1",
                "scope_id": BATCH_ID,
                "input_sha256": producer_hash,
                "output_path": ARTIFACT_PATHS[1],
                "output_sha256": review_hash,
                "review_of_receipt_id": NEW_CHAIN[0],
                "context_policy": "isolated-context",
                "status": "completed",
                "created_at": created_at,
                "notes": notes[1],
            },
            {
                "receipt_id": NEW_CHAIN[2],
                "task_id": TASK_IDS[2],
                "role": "adjudicator",
                "stage": "M1",
                "scope_id": BATCH_ID,
                "input_sha256": review_hash,
                "output_path": ARTIFACT_PATHS[2],
                "output_sha256": adjudication_hash,
                "review_of_receipt_id": NEW_CHAIN[1],
                "context_policy": "full-context",
                "status": "accepted",
                "created_at": created_at,
                "notes": notes[2],
            },
        ]
    )
    return serialize_tsv(rows, header)


def validate_zh_delta(original: bytes, candidate: bytes) -> dict[str, Any]:
    header = pipeline.CHINESE_REVIEW_HEADER
    before = read_tsv_bytes(original, header, label="formal zh-review ledger")
    after = read_tsv_bytes(candidate, header, label="candidate zh-review ledger")
    before_ids = [row["scope_id"] for row in before]
    after_ids = [row["scope_id"] for row in after]
    if before_ids != after_ids or len(before_ids) != len(set(before_ids)):
        raise FinalizationError("temporary M1 assembly changed scope topology or order")
    before_by_id = {row["scope_id"]: row for row in before}
    after_by_id = {row["scope_id"]: row for row in after}
    changed = [scope_id for scope_id in before_ids if before_by_id[scope_id] != after_by_id[scope_id]]
    if tuple(changed) != SCOPE_IDS:
        raise FinalizationError(
            f"temporary M1 assembly changed scopes outside {BATCH_ID}: {changed}"
        )
    identity_fields = (
        "scope_id",
        "kind",
        "volume_id",
        "declared_chapter",
        "declared_occurrence",
    )
    for scope_id in SCOPE_IDS:
        prior = before_by_id[scope_id]
        current = after_by_id[scope_id]
        for field in identity_fields:
            if current[field] != prior[field]:
                raise FinalizationError(f"{scope_id}.{field} changed during relock")
        expected_pointer = {
            "producer_receipt_id": NEW_CHAIN[0],
            "review_receipt_id": NEW_CHAIN[1],
            "adjudication_receipt_id": NEW_CHAIN[2],
            "dossier_path": ARTIFACT_PATHS[0],
        }
        for field, value in expected_pointer.items():
            if current[field] != value:
                raise FinalizationError(
                    f"{scope_id}.{field} does not point to the new chain"
                )
    return {"row_count": len(after), "changed_scope_ids": changed}


def build_and_validate_candidates(
    receipt_bytes: bytes,
    zh_review_bytes: bytes,
    *,
    temporary_root: Path,
) -> tuple[bytes, dict[str, Any], dict[str, Any]]:
    candidate_receipts = temporary_root / "task-receipts.tsv"
    candidate_zh_review = temporary_root / "zh-review.tsv"
    candidate_receipts.write_bytes(receipt_bytes)
    candidate_zh_review.write_bytes(zh_review_bytes)

    receipt_report = governance.validate_task_receipts(
        candidate_receipts, workspace_root=ROOT
    )
    if not receipt_report["valid"]:
        raise FinalizationError(
            "candidate receipt registry failed shared validation: "
            + "; ".join(receipt_report["errors"][:12])
        )

    config = pipeline.load_config()
    _, _, baseline_lines, _ = pipeline.read_and_validate_baseline(config)
    records, _ = pipeline.apply_patches(baseline_lines, config)
    corpus = pipeline.segment_corpus(records, baseline_lines, config)
    prior_receipt_path = pipeline.TASK_RECEIPTS_PATH
    try:
        pipeline.TASK_RECEIPTS_PATH = candidate_receipts
        m1_report = pipeline.assemble_m1_alignment_ledger(
            corpus, output_path=candidate_zh_review
        )
    except pipeline.PipelineError as exc:
        raise FinalizationError(f"temporary M1 assembly failed: {exc}") from exc
    finally:
        pipeline.TASK_RECEIPTS_PATH = prior_receipt_path
    assembled = candidate_zh_review.read_bytes()
    delta_report = validate_zh_delta(zh_review_bytes, assembled)
    return assembled, receipt_report, {**m1_report, **delta_report}


def materialize_sibling(path: Path, data: bytes) -> Path:
    handle = tempfile.NamedTemporaryFile(
        mode="wb", prefix=f".{path.name}.", suffix=".candidate", dir=path.parent, delete=False
    )
    temporary = Path(handle.name)
    try:
        with handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        return temporary
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def commit_pair(
    receipt_candidate: bytes,
    zh_candidate: bytes,
    *,
    original_receipts: bytes,
    original_zh_review: bytes,
) -> None:
    receipt_temp = materialize_sibling(RECEIPTS_PATH, receipt_candidate)
    zh_temp = materialize_sibling(ZH_REVIEW_PATH, zh_candidate)
    committed = False
    try:
        # Close the race window after candidate validation.
        require_sha(
            RECEIPTS_PATH, EXPECTED_RECEIPTS_SHA256, label="task receipt registry"
        )
        require_sha(
            ZH_REVIEW_PATH, EXPECTED_ZH_REVIEW_SHA256, label="zh-review ledger"
        )
        os.replace(receipt_temp, RECEIPTS_PATH)
        os.replace(zh_temp, ZH_REVIEW_PATH)
        committed = True
        post_receipts = governance.validate_task_receipts(
            RECEIPTS_PATH, workspace_root=ROOT
        )
        if not post_receipts["valid"]:
            raise FinalizationError(
                "post-commit receipt validation failed: "
                + "; ".join(post_receipts["errors"][:12])
            )
        post_zh = pipeline.validate_chinese_alignment(
            build_current_corpus(), status_path=ZH_REVIEW_PATH
        )
        if not post_zh["valid"] or not post_zh["complete_for_translation"]:
            raise FinalizationError(
                "post-commit M1 validation failed: "
                + "; ".join(post_zh["errors"][:12])
            )
    except Exception:
        if committed or sha256_path(RECEIPTS_PATH) != EXPECTED_RECEIPTS_SHA256:
            pipeline.atomic_write_bytes(RECEIPTS_PATH, original_receipts)
        if committed or sha256_path(ZH_REVIEW_PATH) != EXPECTED_ZH_REVIEW_SHA256:
            pipeline.atomic_write_bytes(ZH_REVIEW_PATH, original_zh_review)
        raise
    finally:
        receipt_temp.unlink(missing_ok=True)
        zh_temp.unlink(missing_ok=True)


def build_current_corpus() -> pipeline.Corpus:
    config = pipeline.load_config()
    _, _, baseline_lines, _ = pipeline.read_and_validate_baseline(config)
    records, _ = pipeline.apply_patches(baseline_lines, config)
    return pipeline.segment_corpus(records, baseline_lines, config)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Validate and optionally commit only the M1-V06-07 "
            "RCP-20260831-1839/1840/1841 relock transaction."
        )
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="atomically replace task-receipts.tsv and zh-review.tsv after all checks",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        original_receipts = require_sha(
            RECEIPTS_PATH, EXPECTED_RECEIPTS_SHA256, label="task receipt registry"
        )
        original_zh_review = require_sha(
            ZH_REVIEW_PATH, EXPECTED_ZH_REVIEW_SHA256, label="zh-review ledger"
        )
        _documents, artifact_values = load_and_validate_artifacts()
        created_at = (
            datetime.now(timezone.utc)
            .replace(microsecond=0)
            .isoformat()
            .replace("+00:00", "Z")
        )
        receipt_candidate = make_candidate_receipts(
            original_receipts,
            artifact_values=artifact_values,
            created_at=created_at,
        )
        with tempfile.TemporaryDirectory(
            prefix="m1-v06-07-finalize-", dir=ROOT / "build" / "staging"
        ) as temporary_name:
            zh_candidate, receipt_report, m1_report = build_and_validate_candidates(
                receipt_candidate,
                original_zh_review,
                temporary_root=Path(temporary_name),
            )
        result = {
            "mode": "execute" if args.execute else "dry-run",
            "batch_id": BATCH_ID,
            "old_chain_staled": list(OLD_CHAIN),
            "new_chain": list(NEW_CHAIN),
            "candidate_task_receipts_sha256": sha256_bytes(receipt_candidate),
            "candidate_zh_review_sha256": sha256_bytes(zh_candidate),
            "receipt_count": receipt_report["receipt_count"],
            "accepted_chains": receipt_report["accepted_chains"],
            "m1_scope_count": m1_report["row_count"],
            "changed_scope_ids": m1_report["changed_scope_ids"],
            "committed": False,
        }
        if args.execute:
            commit_pair(
                receipt_candidate,
                zh_candidate,
                original_receipts=original_receipts,
                original_zh_review=original_zh_review,
            )
            result["committed"] = True
            result["task_receipts_sha256"] = sha256_path(RECEIPTS_PATH)
            result["zh_review_sha256"] = sha256_path(ZH_REVIEW_PATH)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (FinalizationError, OSError, ValueError) as exc:
        print(f"finalization blocked; no formal write: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
