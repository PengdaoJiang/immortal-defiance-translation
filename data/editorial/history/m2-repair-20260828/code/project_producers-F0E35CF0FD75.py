#!/usr/bin/env python3
"""Atomically publish the complete, already-authored M2 producer package set.

The literary prose is supplied by the durable producer ledgers and projected by
``prepare_candidate.py``.  This helper only checks package identity, receipt and
ledger locks, then replaces the exact declared producer targets with rollback.
It never creates or edits a literary judgment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any, Sequence

import prepare_receipts as plan
from recall_projection_loader import producer_adoption_root_lock


ROOT = plan.ROOT
CANDIDATE_BATCH_DIR = plan.CANDIDATE_NOMENCLATURE / "batches"
FORMAL_BATCH_DIR = plan.BATCH_DIRECTORY
PRODUCER_TASK_ID = plan.PRODUCER_TASK_ID
SHA_RE = re.compile(r"[A-F0-9]{64}")
N0_LEDGER = ROOT / "data/nomenclature/discovery/m2-n0-final-producer-literary-ledger.jsonl"
N1_LEDGER = ROOT / "data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl"
RETIREMENT_LEDGER = ROOT / "data/nomenclature/discovery/m2-final-producer-retirement-literary-ledger.jsonl"
MORPHOLOGY_LEDGER = ROOT / "data/nomenclature/discovery/m2-repair-20260828-literary-morphology-ledger.jsonl"


def fail(message: str) -> None:
    raise RuntimeError(message)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"cannot read producer package {path}: {exc}")
    if not isinstance(value, dict):
        fail(f"producer package is not an object: {path}")
    return value


def ledger_lock(
    payload: dict[str, Any],
    *,
    kind: str,
    batch_id: str,
    adoption_lock: dict[str, str],
) -> None:
    ledger = N0_LEDGER if kind == "N0" else N1_LEDGER
    expected_path = ledger.relative_to(ROOT).as_posix()
    if (
        payload.get("literary_ledger_path") != expected_path
        or payload.get("literary_ledger_sha256") != sha(ledger)
    ):
        fail(f"{batch_id}: producer literary-ledger lock drift")
    if kind == "N1" and (
        payload.get("retirement_literary_ledger_path")
        != RETIREMENT_LEDGER.relative_to(ROOT).as_posix()
        or payload.get("retirement_literary_ledger_sha256")
        != sha(RETIREMENT_LEDGER)
    ):
        fail(f"{batch_id}: producer retirement-ledger lock drift")
    if payload.get("recall_projection_root_lock") != adoption_lock:
        fail(f"{batch_id}: producer recall-projection adoption lock drift")
    if kind == "N1" and (
        payload.get("morphology_ledger_path")
        != MORPHOLOGY_LEDGER.relative_to(ROOT).as_posix()
        or payload.get("morphology_ledger_sha256") != sha(MORPHOLOGY_LEDGER)
    ):
        fail(f"{batch_id}: producer morphology-ledger lock drift")


def validate_source(
    spec: Any, adoption_lock: dict[str, str]
) -> tuple[Any, Path, Path, str]:
    batch_id = spec.scope_id
    kind = "N0" if batch_id.startswith("M2-N0-") else "N1"
    filename = f"{batch_id}.m2-repair-20260828.producer.json"
    source = CANDIDATE_BATCH_DIR / filename
    target = FORMAL_BATCH_DIR / filename
    payload = load(source)
    expected = {
        "schema_version": 1,
        "stage": "M2",
        "batch_id": batch_id,
        "dossier_type": (
            "m2-n0-inventory-batch" if kind == "N0" else "m2-n1-research-batch"
        ),
        "producer_task_id": PRODUCER_TASK_ID,
        "producer_receipt_id": spec.producer_receipt_id,
    }
    for field, value in expected.items():
        if payload.get(field) != value:
            fail(f"{batch_id}: producer {field} drift")
    for field in ("input_manifest_sha256", "subject_sha256"):
        if not isinstance(payload.get(field), str) or not SHA_RE.fullmatch(payload[field]):
            fail(f"{batch_id}: producer {field} is invalid")
    record_key = "scope_records" if kind == "N0" else "item_records"
    id_key = "scope_id" if kind == "N0" else "item_id"
    records = payload.get(record_key)
    if not isinstance(records, list) or not records:
        fail(f"{batch_id}: producer has no {record_key}")
    member_ids = [row.get(id_key) for row in records if isinstance(row, dict)]
    if len(member_ids) != len(records) or len(member_ids) != len(set(member_ids)):
        fail(f"{batch_id}: producer member identity is malformed or repeated")
    ledger_lock(
        payload,
        kind=kind,
        batch_id=batch_id,
        adoption_lock=adoption_lock,
    )
    return spec, source, target, sha(source)


def build_sources() -> list[tuple[Any, Path, Path, str]]:
    adoption_lock = producer_adoption_root_lock()
    rows = [
        validate_source(spec, adoption_lock)
        for spec in plan.BATCH_SPECS
    ]
    targets = [target for _, _, target, _ in rows]
    if len(rows) != len(plan.BATCH_SPECS) or len(targets) != len(set(targets)):
        fail("producer package topology is not exact")
    if any(
        target.parent.resolve() != FORMAL_BATCH_DIR.resolve()
        or not target.name.endswith(".producer.json")
        for target in targets
    ):
        fail("refusing a producer target outside the governed batch directory")
    return rows


def atomic_commit(rows: Sequence[tuple[Any, Path, Path, str]]) -> list[dict[str, str]]:
    staging = Path(tempfile.mkdtemp(prefix=".m2-producers-", dir=FORMAL_BATCH_DIR))
    staged: dict[Path, Path] = {}
    backups: dict[Path, Path] = {}
    absent: set[Path] = set()
    replaced: list[Path] = []
    try:
        for index, (_, source, target, source_sha) in enumerate(rows):
            if sha(source) != source_sha:
                fail(f"producer source changed before staging: {source.name}")
            staged_path = staging / f"{index:03d}.new.json"
            shutil.copyfile(source, staged_path)
            if sha(staged_path) != source_sha or load(staged_path) != load(source):
                fail(f"staged producer readback failed: {source.name}")
            staged[target] = staged_path
            if target.exists():
                backup = staging / f"{index:03d}.old.json"
                shutil.copyfile(target, backup)
                backups[target] = backup
            else:
                absent.add(target)
        for _, source, _, source_sha in rows:
            if sha(source) != source_sha:
                fail(f"producer source changed before commit: {source.name}")
        for _, _, target, _ in rows:
            os.replace(staged[target], target)
            replaced.append(target)
        for _, source, target, source_sha in rows:
            if sha(target) != source_sha or load(target) != load(source):
                fail(f"producer post-commit readback failed: {target.name}")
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
                "producer commit failed and rollback was incomplete: "
                + "; ".join(rollback_errors)
            )
        raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return [
        {
            "batch_id": spec.scope_id,
            "output_path": target.relative_to(ROOT).as_posix(),
            "output_sha256": sha(target),
        }
        for spec, _, target, _ in rows
    ]


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    rows = build_sources()
    result: dict[str, Any] = {
        "mode": "dry-run" if args.dry_run else "commit",
        "batch_count": len(rows),
        "durable_writes": 0,
    }
    if not args.dry_run:
        outputs = atomic_commit(rows)
        result["durable_writes"] = len(outputs)
        result["outputs"] = outputs
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
