#!/usr/bin/env python3
"""Project task-authored counter-review ledgers into all declared M2 packages.

This helper never composes literary prose.  It verifies that every durable
counter judgment hashes the exact producer record it reviews, copies those
judgments into their governed package, and replaces the complete counter set
atomically.  Adjudications, receipts, PROJECT dossiers, and formal tables are
outside its write scope.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Sequence

import finalize_adjudications as final


ROOT = final.ROOT
BATCH_DIR = final.BATCH_DIR


def render(payload: dict[str, Any]) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def validate_reviewed_at(value: str) -> str:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        final.fail(f"--reviewed-at must be timezone-aware ISO 8601: {exc}")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        final.fail("--reviewed-at must include a timezone")
    return value


def producer_root_lock(
    spec: Any,
    kind: str,
    producer: dict[str, Any],
    *,
    input_sha: str,
    subject_sha: str,
) -> dict[str, str]:
    expected = {
        "schema_version": 1,
        "stage": "M2",
        "batch_id": spec.scope_id,
        "dossier_type": (
            "m2-n0-inventory-batch" if kind == "N0" else "m2-n1-research-batch"
        ),
        "producer_task_id": final.PRODUCER_TASK_ID,
        "producer_receipt_id": spec.producer_receipt_id,
        "input_manifest_sha256": input_sha,
        "subject_sha256": subject_sha,
    }
    for field, value in expected.items():
        if producer.get(field) != value:
            final.fail(f"{spec.scope_id}: producer {field} lock drift")
    ledger_path = (
        final.FINAL_N0_LITERARY_LEDGER_PATH
        if kind == "N0"
        else final.FINAL_N1_LITERARY_LEDGER_PATH
    )
    if (
        producer.get("literary_ledger_path")
        != ledger_path.relative_to(ROOT).as_posix()
        or producer.get("literary_ledger_sha256") != final.sha(ledger_path)
    ):
        final.fail(f"{spec.scope_id}: producer literary-ledger lock drift")
    if kind == "N1" and (
        producer.get("retirement_literary_ledger_path")
        != final.FINAL_RETIREMENT_LITERARY_LEDGER_PATH.relative_to(ROOT).as_posix()
        or producer.get("retirement_literary_ledger_sha256")
        != final.sha(final.FINAL_RETIREMENT_LITERARY_LEDGER_PATH)
    ):
        final.fail(f"{spec.scope_id}: producer retirement-ledger lock drift")
    adoption_lock = final.producer_adoption_root_lock()
    if producer.get("recall_projection_root_lock") != adoption_lock:
        final.fail(
            f"{spec.scope_id}: producer recall-projection adoption lock drift"
        )
    return adoption_lock


def build_payloads(
    state: final.CandidateState, *, reviewed_at: str
) -> list[tuple[Any, Path, Path, str, dict[str, Any]]]:
    payloads: list[tuple[Any, Path, Path, str, dict[str, Any]]] = []
    for spec in final.receipt_plan.BATCH_SPECS:
        batch_id = spec.scope_id
        kind = "N0" if batch_id.startswith("M2-N0-") else "N1"
        stem = f"{batch_id}.m2-repair-20260828"
        producer_path = BATCH_DIR / f"{stem}.producer.json"
        target = BATCH_DIR / f"{stem}.counter-review.json"
        producer = final.load_json(producer_path)
        members, input_sha, subject_sha, hashes = final.expected_hashes(
            state, batch_id, kind
        )
        adoption_lock = producer_root_lock(
            spec,
            kind,
            producer,
            input_sha=input_sha,
            subject_sha=subject_sha,
        )
        if kind == "N0":
            producer_key, id_key, hash_key = (
                "scope_records",
                "scope_id",
                "scope_subject_sha256",
            )
            review_key = "scope_reviews"
            review_fields = final.N0_REVIEW_FIELDS
            ledger = state.n0_counter_reviews
            dossier_type = "m2-n0-inventory-counter-review"
        else:
            producer_key, id_key, hash_key = (
                "item_records",
                "item_id",
                "item_subject_sha256",
            )
            review_key = "item_reviews"
            review_fields = final.N1_REVIEW_FIELDS
            ledger = state.n1_counter_reviews
            dossier_type = "m2-n1-research-counter-review"
        producer_records = final.exact_index(
            producer.get(producer_key),
            id_key,
            members,
            label=f"{batch_id}.{producer_key}",
        )
        reviews: list[dict[str, Any]] = []
        for member_id in members:
            source = producer_records[member_id]
            locked = ledger[member_id]
            if source.get(hash_key) != hashes[member_id]:
                final.fail(f"{batch_id}/{member_id}: producer subject drift")
            if locked["producer_record_sha256"] != final.canonical_sha(source):
                final.fail(
                    f"{batch_id}/{member_id}: counter ledger does not lock this producer record"
                )
            reviews.append(
                {
                    id_key: member_id,
                    hash_key: hashes[member_id],
                    "producer_record_sha256": locked["producer_record_sha256"],
                    **{field: locked[field] for field in review_fields},
                    "recommendation": locked["recommendation"],
                }
            )
        review_ledger_path = (
            final.FINAL_N0_REVIEW_LEDGER_PATH
            if kind == "N0"
            else final.FINAL_N1_REVIEW_LEDGER_PATH
        )
        payload: dict[str, Any] = {
            "schema_version": 1,
            "stage": "M2",
            "batch_id": batch_id,
            "dossier_type": dossier_type,
            "producer_receipt_id": spec.producer_receipt_id,
            "counter_receipt_id": spec.counter_receipt_id,
            "adjudication_receipt_id": spec.adjudication_receipt_id,
            "producer_output_sha256": final.sha(producer_path),
            "subject_sha256": subject_sha,
            "recall_projection_root_lock": adoption_lock,
            "counter_reviewer_task_id": final.COUNTER_TASK_ID,
            "reviewed_at": reviewed_at,
            "literary_review_ledger_path": review_ledger_path.relative_to(ROOT).as_posix(),
            "literary_review_ledger_sha256": final.sha(review_ledger_path),
            review_key: reviews,
        }
        if kind == "N1":
            expected_morphology_lock = {
                "morphology_ledger_path": final.MORPHOLOGY_LEDGER_PATH.relative_to(ROOT).as_posix(),
                "morphology_ledger_sha256": final.sha(final.MORPHOLOGY_LEDGER_PATH),
            }
            if any(
                producer.get(field) != value
                for field, value in expected_morphology_lock.items()
            ):
                final.fail(f"{batch_id}: producer morphology-ledger lock drift")
            payload.update(expected_morphology_lock)
            proposals = [
                row
                for row in state.retirement_proposals.values()
                if row["governing_batch_id"] == batch_id
            ]
            if producer.get("retirement_proposals") != proposals:
                final.fail(f"{batch_id}: producer retirement proposal projection drift")
            payload.update(
                {
                    "retirement_literary_ledger_path": final.FINAL_RETIREMENT_LITERARY_LEDGER_PATH.relative_to(ROOT).as_posix(),
                    "retirement_literary_ledger_sha256": final.sha(
                        final.FINAL_RETIREMENT_LITERARY_LEDGER_PATH
                    ),
                    "retirement_review_ledger_path": final.FINAL_RETIREMENT_REVIEW_LEDGER_PATH.relative_to(ROOT).as_posix(),
                    "retirement_review_ledger_sha256": final.sha(
                        final.FINAL_RETIREMENT_REVIEW_LEDGER_PATH
                    ),
                    "retirement_reviews": [
                        state.retirement_reviews[row["item_id"]]
                        for row in proposals
                    ],
                }
            )
        payloads.append(
            (spec, producer_path, target, final.sha(producer_path), payload)
        )
    return payloads


def atomic_commit(
    payloads: Sequence[tuple[Any, Path, Path, str, dict[str, Any]]]
) -> list[dict[str, str]]:
    targets = [target for _, _, target, _, _ in payloads]
    if len(payloads) != final.BATCH_COUNT or len(targets) != len(set(targets)):
        final.fail("counter-review target topology is not exact")
    if any(
        target.parent != BATCH_DIR
        or not target.name.endswith(".counter-review.json")
        for target in targets
    ):
        final.fail("refusing a counter-review target outside the governed batch directory")
    staging = Path(tempfile.mkdtemp(prefix=".m2-counter-reviews-", dir=BATCH_DIR))
    staged: dict[Path, Path] = {}
    backups: dict[Path, Path] = {}
    absent: set[Path] = set()
    replaced: list[Path] = []
    try:
        for index, (_, producer_path, target, producer_sha, payload) in enumerate(
            payloads
        ):
            if final.sha(producer_path) != producer_sha:
                final.fail(f"producer changed before staging: {producer_path.name}")
            data = render(payload)
            staged_path = staging / f"{index:03d}.new.json"
            with staged_path.open("wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            if final.load_json(staged_path) != payload:
                final.fail(f"staged counter-review readback failed: {target.name}")
            staged[target] = staged_path
            if target.exists():
                backup = staging / f"{index:03d}.old.json"
                shutil.copyfile(target, backup)
                backups[target] = backup
            else:
                absent.add(target)
        for _, producer_path, _, producer_sha, _ in payloads:
            if final.sha(producer_path) != producer_sha:
                final.fail(f"producer changed before commit: {producer_path.name}")
        for target in targets:
            os.replace(staged[target], target)
            replaced.append(target)
        for _, _, target, _, payload in payloads:
            if final.load_json(target) != payload:
                final.fail(f"counter-review post-commit readback failed: {target.name}")
    except Exception:
        rollback_errors: list[str] = []
        for target in reversed(replaced):
            try:
                if target in backups:
                    os.replace(backups[target], target)
                elif target in absent:
                    target.unlink(missing_ok=True)
            except OSError as exc:
                rollback_errors.append(f"{target.name}: {exc}")
        if rollback_errors:
            raise RuntimeError(
                "counter-review commit failed and rollback was incomplete: "
                + "; ".join(rollback_errors)
            )
        raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return [
        {
            "batch_id": spec.scope_id,
            "output_path": target.relative_to(ROOT).as_posix(),
            "output_sha256": final.sha(target),
        }
        for spec, _, target, _, _ in payloads
    ]


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed-at", required=True)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    reviewed_at = validate_reviewed_at(args.reviewed_at)
    state = final.load_candidate()
    final.validate_topology(state)
    payloads = build_payloads(state, reviewed_at=reviewed_at)
    summary: dict[str, Any] = {
        "mode": "dry-run" if args.dry_run else "commit",
        "batch_count": len(payloads),
        "n0_review_count": sum(
            len(payload["scope_reviews"])
            for _, _, _, _, payload in payloads
            if "scope_reviews" in payload
        ),
        "n1_review_count": sum(
            len(payload["item_reviews"])
            for _, _, _, _, payload in payloads
            if "item_reviews" in payload
        ),
        "retirement_review_count": sum(
            len(payload.get("retirement_reviews", []))
            for _, _, _, _, payload in payloads
        ),
        "durable_writes": 0,
    }
    if not args.dry_run:
        outputs = atomic_commit(payloads)
        summary["durable_writes"] = len(outputs)
        summary["outputs"] = outputs
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
