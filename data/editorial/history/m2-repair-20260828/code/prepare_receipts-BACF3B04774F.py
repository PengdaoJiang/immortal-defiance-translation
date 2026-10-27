#!/usr/bin/env python3
"""Prepare the bounded 2026-08-28 M2 repair receipt-registry candidate.

This helper is deliberately mechanical.  It reads the formal registry and the
already-authored durable review artifacts, verifies their byte hashes and
receipt edges, lifecycle-closes only the affected active M2 chains, and writes
only ``build/staging/m2-repair-20260828-candidate/task-receipts.tsv``.

The existing 303 scope-to-receipt triples are immutable and recovered from
their durable counter-review artifacts under an exact mapping digest.  The
three later N0 scopes use explicit reserved triples after that frozen block;
the already-issued PROJECT triplet remains RCP-20260828-0910..0912 even though
it is written last.  A batch-only registry is explicitly non-final and is not
passed to the formal M2 repair assembler.
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator, Sequence


ROOT = Path(__file__).resolve().parents[3]
CANDIDATE_ROOT = ROOT / "build" / "staging" / "m2-repair-20260828-candidate"
CANDIDATE_NOMENCLATURE = CANDIDATE_ROOT / "nomenclature"
CANDIDATE_SOURCES = CANDIDATE_ROOT / "research" / "sources.tsv"
CANDIDATE_REGISTRY = CANDIDATE_ROOT / "task-receipts.tsv"
FORMAL_REGISTRY = ROOT / "data" / "governance" / "task-receipts.tsv"
BATCH_DIRECTORY = ROOT / "data" / "nomenclature" / "batches"

sys.path.insert(0, str(ROOT / "scripts"))
import novel_pipeline as pipeline  # noqa: E402


def load_recall_specs() -> Any:
    """Load the sibling declaration module without relying on caller sys.path."""
    path = CANDIDATE_ROOT / "recall_specs.py"
    spec = importlib.util.spec_from_file_location("m2_repair_20260828_recall_specs", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load recall declarations: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RECALL = load_recall_specs()


SHA256_PATTERN = re.compile(r"[A-F0-9]{64}")
UTC_SECONDS_PATTERN = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z"
)

PRODUCER_TASK_ID = "/root/m2_178_200_close_read"
COUNTER_TASK_ID = "/root/m2_m1_counter_refresh"
ADJUDICATOR_TASK_ID = "/root"
PROJECT_PRODUCER_TASK_ID = PRODUCER_TASK_ID
PROJECT_COUNTER_TASK_ID = COUNTER_TASK_ID
PROJECT_ADJUDICATOR_TASK_ID = ADJUDICATOR_TASK_ID


@dataclass(frozen=True)
class BatchSpec:
    scope_id: str
    producer_receipt_id: str
    counter_receipt_id: str
    adjudication_receipt_id: str


def fail(message: str) -> None:
    raise RuntimeError(message)


FROZEN_EXISTING_BATCH_COUNT = 303
FROZEN_EXISTING_MAPPING_SHA256 = (
    "68B5985E0F97E8CA8BC25AD64E99F946A3AEC413782F813BB3FBEC448A240693"
)
FROZEN_COUNTER_ARTIFACT_GLOB = "*.m2-repair-20260828.counter-review.json"

NEW_N0_BATCH_SPECS = (
    BatchSpec(
        "M2-N0-V06-07",
        "RCP-20260828-0913",
        "RCP-20260828-0914",
        "RCP-20260828-0915",
    ),
    BatchSpec(
        "M2-N0-V11-14",
        "RCP-20260828-0916",
        "RCP-20260828-0917",
        "RCP-20260828-0918",
    ),
    BatchSpec(
        "M2-N0-V12-09",
        "RCP-20260828-0919",
        "RCP-20260828-0920",
        "RCP-20260828-0921",
    ),
)

PROJECT_SPEC = BatchSpec(
    "PROJECT",
    "RCP-20260828-0910",
    "RCP-20260828-0911",
    "RCP-20260828-0912",
)


def receipt_ids(spec: BatchSpec) -> tuple[str, str, str]:
    return (
        spec.producer_receipt_id,
        spec.counter_receipt_id,
        spec.adjudication_receipt_id,
    )


def receipt_number(receipt_id: str) -> int:
    match = re.fullmatch(r"RCP-20260828-([0-9]{4})", receipt_id)
    if match is None:
        raise RuntimeError(f"invalid M2 repair receipt ID: {receipt_id!r}")
    return int(match.group(1))


def load_frozen_existing_batch_specs() -> tuple[BatchSpec, ...]:
    """Recover and hash-lock the 303 already-authored scope mappings."""
    new_scope_ids = {spec.scope_id for spec in NEW_N0_BATCH_SPECS}
    specs: list[BatchSpec] = []
    for path in sorted(BATCH_DIRECTORY.glob(FROZEN_COUNTER_ARTIFACT_GLOB)):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(
                f"cannot read frozen receipt evidence {path}: {exc}"
            ) from exc
        if not isinstance(document, dict):
            raise RuntimeError(f"frozen receipt evidence is not an object: {path}")
        batch_id = document.get("batch_id")
        if batch_id in new_scope_ids:
            # The explicit 0913..0921 reservation, not a later artifact scan,
            # remains authoritative for these three new scopes.
            continue
        values = (
            batch_id,
            document.get("producer_receipt_id"),
            document.get("counter_receipt_id"),
            document.get("adjudication_receipt_id"),
        )
        if any(not isinstance(value, str) for value in values):
            raise RuntimeError(
                f"frozen receipt evidence lacks its exact mapping: {path}"
            )
        assert isinstance(batch_id, str)
        expected_name = f"{batch_id}.m2-repair-20260828.counter-review.json"
        if path.name != expected_name:
            raise RuntimeError(f"frozen receipt evidence filename drift: {path.name}")
        spec = BatchSpec(*values)  # type: ignore[arg-type]
        numbers = tuple(receipt_number(value) for value in receipt_ids(spec))
        if numbers != tuple(range(numbers[0], numbers[0] + 3)):
            raise RuntimeError(f"non-consecutive frozen receipt triple: {batch_id}")
        specs.append(spec)

    specs.sort(key=lambda value: receipt_number(value.producer_receipt_id))
    if len(specs) != FROZEN_EXISTING_BATCH_COUNT:
        raise RuntimeError(
            "frozen M2 batch mapping count drift: "
            f"{len(specs)} != {FROZEN_EXISTING_BATCH_COUNT}"
        )
    scope_ids = [spec.scope_id for spec in specs]
    if len(scope_ids) != len(set(scope_ids)):
        raise RuntimeError("frozen M2 batch mapping contains duplicate scopes")
    allocated = [value for spec in specs for value in receipt_ids(spec)]
    expected = [f"RCP-20260828-{number:04d}" for number in range(1, 910)]
    if allocated != expected:
        raise RuntimeError("frozen M2 batch mapping no longer owns exactly 0001..0909")
    canonical = "".join(
        "\t".join((spec.scope_id, *receipt_ids(spec))) + "\n" for spec in specs
    ).encode("utf-8")
    digest = hashlib.sha256(canonical).hexdigest().upper()
    if digest != FROZEN_EXISTING_MAPPING_SHA256:
        raise RuntimeError(f"frozen M2 scope-to-receipt mapping drift: {digest}")
    return tuple(specs)


# Backward-compatible name used throughout the receipt writer: unlike the old
# 37-entry prefix, this now denotes every one of the 303 existing batch chains.
LOCKED_BATCH_SPECS = load_frozen_existing_batch_specs()


def n1_package_for_item(item_id: str) -> str:
    number = int(item_id.rsplit("-", 1)[1])
    return f"M2-N1-{((number - 1) // 20) + 1:04d}"


def recall_legacy_n1_packages() -> tuple[str, ...]:
    """Return old twenty-ID packages whose M2 item subjects are relocked.

    M2 item subjects contain the item row, forms, Chinese origins, and name
    analysis.  Ordinary directional relations are absent from that hash
    projection; symmetric distinct-homograph boundaries are the exception
    because the literary dossier for each endpoint must protect the split.
    """
    new_item_ids = {row["item_id"] for row in RECALL.NEW_ITEMS}
    touched: set[str] = set(RECALL.EXISTING_ITEM_CORRECTIONS)
    touched.update(RECALL.EXISTING_NAME_CORRECTIONS)
    touched.update(
        row["item_id"]
        for row in RECALL.FORMS
        if row["item_id"] not in new_item_ids
    )
    for change in RECALL.N0_CHANGES.values():
        for mode in ("additions", "relabels", "removals"):
            for item_ids in change.get(mode, {}).values():
                touched.update(
                    item_id for item_id in item_ids if item_id not in new_item_ids
                )
    for relation in RECALL.RELATIONS:
        # The producer projection writes every relation into the subject's
        # fresh dossier notes.  Existing subjects therefore require a reopened
        # natural N1 package even for ordinary directional relations.
        if relation["subject_id"] not in new_item_ids:
            touched.add(relation["subject_id"])
        if relation["relation"].startswith("distinct-homograph"):
            # These disambiguation claims are reciprocal: both owners' N1
            # dossiers must state the protected boundary, including a legacy
            # object paired with a newly recalled subject.
            if relation["object_id"] not in new_item_ids:
                touched.add(relation["object_id"])
    return tuple(sorted(
        {n1_package_for_item(item_id) for item_id in touched}
        | set(RECALL.GOVERNED_REOPEN_N1_PACKAGES)
    ))


def required_recall_scope_ids() -> tuple[str, ...]:
    """Return recall scopes in editorial allocation order, without duplicates."""
    n0_scopes = tuple(RECALL.BATCH_SCOPES)
    legacy_n1 = recall_legacy_n1_packages()
    natural_n1 = tuple(
        sorted(
            set(RECALL.N1_MEMBERSHIP.values()),
            key=lambda value: int(value.rsplit("-", 1)[1]),
        )
    )
    ordered = (*n0_scopes, *legacy_n1, *natural_n1)
    return tuple(dict.fromkeys(ordered))


def batch_specs_for_required_scopes(
    required_scopes: Sequence[str],
) -> tuple[BatchSpec, ...]:
    """Resolve only the frozen 303 topology or its exact three-scope extension."""
    ordered_required = tuple(required_scopes)
    required = set(ordered_required)
    if len(required) != len(ordered_required):
        fail("the recall declaration contains duplicate batch scopes")
    locked = {spec.scope_id for spec in LOCKED_BATCH_SPECS}
    reserved = {spec.scope_id for spec in NEW_N0_BATCH_SPECS}
    if locked & reserved:
        fail(f"new N0 reservations overlap frozen scopes: {sorted(locked & reserved)}")
    missing_locked = locked - required
    if missing_locked:
        fail(f"recall topology dropped frozen batch scopes: {sorted(missing_locked)}")
    additions = required - locked
    if additions not in (set(), reserved):
        unknown = additions - reserved
        partial = reserved - additions
        details = []
        if unknown:
            details.append(f"unknown={sorted(unknown)}")
        if additions & reserved and partial:
            details.append(f"partial-new-N0={sorted(partial)}")
        fail(
            "recall topology differs from the exact frozen extension: "
            + ", ".join(details)
        )
    return (
        *LOCKED_BATCH_SPECS,
        *(NEW_N0_BATCH_SPECS if additions else ()),
    )


BATCH_SPECS = batch_specs_for_required_scopes(required_recall_scope_ids())
ADDITIONAL_BATCH_SPECS = BATCH_SPECS[len(LOCKED_BATCH_SPECS) :]


def validate_recall_batch_specs() -> None:
    """Prove exact one-chain coverage of the current recall declaration."""
    RECALL.validate_specs()
    required_scopes = required_recall_scope_ids()
    expected_specs = batch_specs_for_required_scopes(required_scopes)
    if BATCH_SPECS != expected_specs:
        fail("active BatchSpecs differ from the exact frozen scope mapping")
    if len(BATCH_SPECS) != len(required_scopes):
        fail(
            "replacement batch topology differs from the current literary recall: "
            f"{len(BATCH_SPECS)} != {len(required_scopes)}"
        )
    expected_n1_count = len(
        {scope_id for scope_id in required_scopes if scope_id.startswith("M2-N1-")}
    )
    actual_n1_count = sum(
        spec.scope_id.startswith("M2-N1-") for spec in BATCH_SPECS
    )
    if actual_n1_count != expected_n1_count:
        fail(
            f"replacement topology must contain {expected_n1_count} N1 scopes, "
            f"got {actual_n1_count}"
        )
    locked_ids = [value for spec in LOCKED_BATCH_SPECS for value in receipt_ids(spec)]
    expected_locked_ids = [f"RCP-20260828-{number:04d}" for number in range(1, 910)]
    if locked_ids != expected_locked_ids:
        fail("the immutable RCP-20260828-0001..0909 allocation drifted")

    expected_scope_ids = [spec.scope_id for spec in expected_specs]
    actual_scope_ids = [spec.scope_id for spec in BATCH_SPECS]
    if actual_scope_ids != expected_scope_ids:
        fail("BatchSpec order or recall scope coverage drifted")
    if len(actual_scope_ids) != len(set(actual_scope_ids)):
        fail("a recall scope has more than one active BatchSpec")
    required = set(required_scopes)
    if required != set(actual_scope_ids):
        fail(
            "BatchSpecs differ from recall scopes: "
            f"{sorted(required ^ set(actual_scope_ids))}"
        )

    reserved_new_ids = [
        value for spec in NEW_N0_BATCH_SPECS for value in receipt_ids(spec)
    ]
    expected_new_ids = [f"RCP-20260828-{number:04d}" for number in range(913, 922)]
    if reserved_new_ids != expected_new_ids:
        fail("the exact three-scope RCP-20260828-0913..0921 reservation drifted")
    project_ids = list(receipt_ids(PROJECT_SPEC))
    expected_project_ids = [
        "RCP-20260828-0910",
        "RCP-20260828-0911",
        "RCP-20260828-0912",
    ]
    if project_ids != expected_project_ids:
        fail("the frozen PROJECT RCP-20260828-0910..0912 allocation drifted")
    all_batch_ids = [value for spec in BATCH_SPECS for value in receipt_ids(spec)]
    if len(all_batch_ids) != len(set(all_batch_ids)):
        fail("active batch receipt allocation contains duplicate IDs")
    if set(all_batch_ids) & set(project_ids):
        fail("batch and PROJECT receipt allocations overlap")
    if set(locked_ids) & set(reserved_new_ids):
        fail("frozen and newly reserved batch receipt allocations overlap")
    if set(reserved_new_ids) & set(project_ids):
        fail("new batch and PROJECT receipt reservations overlap")
    if (
        PRODUCER_TASK_ID != "/root/m2_178_200_close_read"
        or COUNTER_TASK_ID != "/root/m2_m1_counter_refresh"
        or ADJUDICATOR_TASK_ID != "/root"
        or PROJECT_PRODUCER_TASK_ID != "/root/m2_178_200_close_read"
    ):
        fail("repair task identity allocation drifted")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def require_sha256(value: Any, *, label: str) -> str:
    if not isinstance(value, str) or SHA256_PATTERN.fullmatch(value) is None:
        fail(f"{label} must be an uppercase SHA-256")
    return value


def load_json_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"required artifact is missing: {path.relative_to(ROOT).as_posix()}")
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"invalid UTF-8 JSON artifact {path.relative_to(ROOT).as_posix()}: {exc}")
    if not isinstance(value, dict):
        fail(f"expected a JSON object: {path.relative_to(ROOT).as_posix()}")
    return value


def require_recall_projection_root_lock(
    value: Any, *, label: str
) -> dict[str, str]:
    """Require the exact producer-adopted projection root on one chain artifact."""
    expected = RECALL.producer_adoption_root_lock()
    if not isinstance(value, dict) or value != expected:
        fail(f"{label} recall_projection_root_lock mismatch")
    return expected


def relative_durable_path(path: Path) -> str:
    resolved = path.resolve()
    try:
        relative = resolved.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        fail(f"artifact escapes the workspace: {path}")
    if not relative.startswith(("data/", "docs/")):
        fail(f"receipt output is not a durable data/docs artifact: {relative}")
    if pipeline._receipt_output_path_is_staging(relative):
        fail(f"receipt output points into staging: {relative}")
    if not resolved.exists() or not resolved.is_file() or not resolved.read_bytes():
        fail(f"receipt output is missing or empty: {relative}")
    try:
        resolved.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(f"receipt output is not readable UTF-8: {relative}")
    return relative


def read_official_rows() -> list[dict[str, str]]:
    with FORMAL_REGISTRY.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if tuple(reader.fieldnames or ()) != pipeline.TASK_RECEIPT_HEADER:
            fail("formal task receipt registry header does not match the contract")
        rows = list(reader)
    if not rows:
        fail("formal task receipt registry is empty")
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        fail("formal task receipt registry contains a malformed row")
    return rows


def parse_created_at(value: str, *, label: str) -> datetime:
    if UTC_SECONDS_PATTERN.fullmatch(value) is None:
        fail(f"{label} must be UTC RFC-3339 with seconds")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        fail(f"{label} is not a real timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        fail(f"{label} must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def utc_seconds(value: datetime) -> str:
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace(
        "+00:00", "Z"
    )


def receipt_times(start: datetime, count: int) -> list[str]:
    return [utc_seconds(start + timedelta(seconds=index)) for index in range(count)]


def load_repair_context(
    accidental_prewrite_recovery_manifest: Path | None = None,
) -> tuple[
    list[dict[str, str]],
    dict[str, Any],
    dict[str, Any],
    Any,
    str,
]:
    official_rows = read_official_rows()
    receipts = pipeline.validate_task_receipts(FORMAL_REGISTRY)
    if not receipts.get("valid"):
        fail(
            "formal task receipt registry is invalid: "
            + "; ".join(receipts.get("errors", [])[:16])
        )
    if len(receipts["by_id"]) != len(official_rows):
        fail("formal registry row count differs from its validated receipt index")
    if [row["receipt_id"] for row in official_rows] != list(receipts["by_id"]):
        fail("formal registry read order differs from the validated receipt index")

    _, _, _, _, corpus, critical_sha256 = pipeline._current_corpus_for_assembly()
    current_report = pipeline.validate_nomenclature(corpus, critical_sha256)
    resolved_prestate = pipeline._resolve_m2_repair_prestate(
        current_report,
        critical_sha256,
        corpus=corpus,
        accidental_prewrite_recovery_manifest=(
            accidental_prewrite_recovery_manifest
        ),
    )
    prestate = resolved_prestate["repair_prestate"]
    return official_rows, receipts, prestate, corpus, critical_sha256


def resolve_chain_ids(
    receipts: dict[str, Any], adjudication_receipt_id: str
) -> tuple[str, str, str]:
    by_id = receipts["by_id"]
    adjudication = by_id.get(adjudication_receipt_id)
    if adjudication is None or adjudication.get("role") != "adjudicator":
        fail(f"cannot resolve adjudication receipt {adjudication_receipt_id}")
    counter_id = adjudication.get("review_of_receipt_id", "")
    counter = by_id.get(counter_id)
    if counter is None or counter.get("role") != "counter-reviewer":
        fail(f"cannot resolve counter-review upstream of {adjudication_receipt_id}")
    producer_id = counter.get("review_of_receipt_id", "")
    producer = by_id.get(producer_id)
    if producer is None or producer.get("role") != "producer":
        fail(f"cannot resolve producer upstream of {adjudication_receipt_id}")
    return producer_id, counter_id, adjudication_receipt_id


def lifecycle_prefix(
    official_rows: Sequence[dict[str, str]],
    receipts: dict[str, Any],
    preclosed_chains: dict[str, frozenset[str]],
    specs: Sequence[BatchSpec],
) -> tuple[list[dict[str, str]], set[str], set[str]]:
    prefix = copy.deepcopy(list(official_rows))
    prefix_by_id = {row["receipt_id"]: row for row in prefix}
    closure_ids: set[str] = set()
    preserved_preclosed_scopes: set[str] = set()

    for spec in specs:
        accepted_adjudications = [
            receipt_id
            for receipt_id, row in receipts["by_id"].items()
            if row["stage"] == "M2"
            and row["scope_id"] == spec.scope_id
            and row["role"] == "adjudicator"
            and row["status"] == "accepted"
        ]
        if len(accepted_adjudications) > 1:
            fail(
                f"scope {spec.scope_id} has multiple active accepted adjudications: "
                + ", ".join(accepted_adjudications)
            )
        if not accepted_adjudications:
            declared = preclosed_chains.get(spec.scope_id)
            if declared is None:
                historical_scope_rows = [
                    row
                    for row in receipts["by_id"].values()
                    if row["stage"] == "M2" and row["scope_id"] == spec.scope_id
                ]
                if not historical_scope_rows:
                    # A natural package introduced by this recall has no prior
                    # lifecycle to close.  This is categorically different
                    # from a previously governed scope whose active chain has
                    # disappeared without the explicit governance preclose.
                    continue
                fail(
                    f"scope {spec.scope_id} has no active accepted chain and is not "
                    "authorized as a governance-preclosed scope"
                )
            if len(declared) != 3:
                fail(f"preclosed scope {spec.scope_id} does not identify three receipts")
            preserved_preclosed_scopes.add(spec.scope_id)
            continue

        old_chain = resolve_chain_ids(receipts, accepted_adjudications[0])
        old_rows = [receipts["by_id"][receipt_id] for receipt_id in old_chain]
        if [row["role"] for row in old_rows] != [
            "producer",
            "counter-reviewer",
            "adjudicator",
        ]:
            fail(f"active chain roles are malformed for {spec.scope_id}")
        if [row["status"] for row in old_rows] != [
            "completed",
            "completed",
            "accepted",
        ]:
            fail(f"active chain statuses are malformed for {spec.scope_id}")
        if len({row["task_id"] for row in old_rows}) != 3:
            fail(f"active chain task identities are not distinct for {spec.scope_id}")
        for receipt_id in old_chain:
            candidate = prefix_by_id[receipt_id]
            old_note = candidate["notes"].strip()
            transition = (
                "Lifecycle transition: superseded by the bounded 2026-08-28 "
                f"Chinese-only M2 repair ending at {spec.adjudication_receipt_id}."
            )
            candidate["status"] = "superseded"
            candidate["notes"] = f"{old_note} {transition}".strip()
            closure_ids.add(receipt_id)

    return prefix, closure_ids, preserved_preclosed_scopes


def batch_paths(spec: BatchSpec) -> tuple[Path, Path, Path]:
    stem = f"{spec.scope_id}.m2-repair-20260828"
    return (
        BATCH_DIRECTORY / f"{stem}.producer.json",
        BATCH_DIRECTORY / f"{stem}.counter-review.json",
        BATCH_DIRECTORY / f"{stem}.adjudication.json",
    )


def project_paths() -> tuple[Path, Path, Path]:
    stem = "M2-PROJECT.m2-repair-20260828"
    return (
        BATCH_DIRECTORY / f"{stem}.producer.md",
        BATCH_DIRECTORY / f"{stem}.counter-review.md",
        BATCH_DIRECTORY / f"{stem}.adjudication.md",
    )


def required_batch_artifacts() -> list[Path]:
    return [path for spec in BATCH_SPECS for path in batch_paths(spec)]


def validate_batch_artifacts(spec: BatchSpec) -> dict[str, str]:
    producer_path, counter_path, adjudication_path = batch_paths(spec)
    for path in (producer_path, counter_path, adjudication_path):
        relative_durable_path(path)

    producer = load_json_object(producer_path)
    counter = load_json_object(counter_path)
    adjudication = load_json_object(adjudication_path)
    producer_hash = sha256(producer_path)
    counter_hash = sha256(counter_path)
    adjudication_hash = sha256(adjudication_path)
    producer_projection_lock = require_recall_projection_root_lock(
        producer.get("recall_projection_root_lock"),
        label=f"{spec.scope_id} producer",
    )
    counter_projection_lock = require_recall_projection_root_lock(
        counter.get("recall_projection_root_lock"),
        label=f"{spec.scope_id} counter-review",
    )
    adjudication_projection_lock = require_recall_projection_root_lock(
        adjudication.get("recall_projection_root_lock"),
        label=f"{spec.scope_id} adjudication",
    )
    if not (
        producer_projection_lock
        == counter_projection_lock
        == adjudication_projection_lock
    ):
        fail(f"recall projection chain lock mismatch for {spec.scope_id}")
    morphology_path = (
        ROOT
        / "data/nomenclature/discovery/"
        "m2-repair-20260828-literary-morphology-ledger.jsonl"
    )
    morphology_lock = {
        "morphology_ledger_path": morphology_path.relative_to(ROOT).as_posix(),
        "morphology_ledger_sha256": sha256(morphology_path),
    }
    if spec.scope_id.startswith("M2-N1-"):
        for artifact, label in (
            (producer, "producer"),
            (counter, "counter-review"),
            (adjudication, "adjudication"),
        ):
            if any(artifact.get(field) != value for field, value in morphology_lock.items()):
                fail(f"morphology ledger chain lock mismatch for {spec.scope_id} {label}")
    subject_sha256 = require_sha256(
        producer.get("subject_sha256"), label=f"{spec.scope_id} producer subject_sha256"
    )
    input_manifest_sha256 = require_sha256(
        producer.get("input_manifest_sha256"),
        label=f"{spec.scope_id} producer input_manifest_sha256",
    )
    if (
        producer.get("stage") != "M2"
        or producer.get("batch_id") != spec.scope_id
        or producer.get("producer_task_id") != PRODUCER_TASK_ID
        or producer.get("producer_receipt_id") != spec.producer_receipt_id
    ):
        fail(f"producer stage/batch mismatch for {spec.scope_id}")
    if (
        counter.get("stage") != "M2"
        or counter.get("batch_id") != spec.scope_id
        or counter.get("producer_receipt_id") != spec.producer_receipt_id
        or counter.get("counter_receipt_id") != spec.counter_receipt_id
        or counter.get("adjudication_receipt_id") != spec.adjudication_receipt_id
        or counter.get("producer_output_sha256") != producer_hash
        or counter.get("subject_sha256") != subject_sha256
        or counter.get("counter_reviewer_task_id") != COUNTER_TASK_ID
    ):
        fail(f"counter-review lock mismatch for {spec.scope_id}")
    if (
        adjudication.get("stage") != "M2"
        or adjudication.get("batch_id") != spec.scope_id
        or adjudication.get("producer_receipt_id") != spec.producer_receipt_id
        or adjudication.get("review_receipt_id") != spec.counter_receipt_id
        or adjudication.get("review_output_sha256") != counter_hash
        or adjudication.get("subject_sha256") != subject_sha256
        or adjudication.get("disposition") != "accepted"
        or adjudication.get("adjudicator_task_id") != ADJUDICATOR_TASK_ID
    ):
        fail(f"adjudication lock mismatch for {spec.scope_id}")
    return {
        "producer_path": relative_durable_path(producer_path),
        "producer_hash": producer_hash,
        "producer_input": input_manifest_sha256,
        "counter_path": relative_durable_path(counter_path),
        "counter_hash": counter_hash,
        "adjudication_path": relative_durable_path(adjudication_path),
        "adjudication_hash": adjudication_hash,
        "subject_sha256": subject_sha256,
    }


def receipt_row(
    *,
    receipt_id: str,
    task_id: str,
    role: str,
    scope_id: str,
    input_sha256: str,
    output_path: str,
    output_sha256: str,
    review_of_receipt_id: str,
    context_policy: str,
    status: str,
    created_at: str,
    notes: str,
) -> dict[str, str]:
    row = {
        "receipt_id": receipt_id,
        "task_id": task_id,
        "role": role,
        "stage": "M2",
        "scope_id": scope_id,
        "input_sha256": input_sha256,
        "output_path": output_path,
        "output_sha256": output_sha256,
        "review_of_receipt_id": review_of_receipt_id,
        "context_policy": context_policy,
        "status": status,
        "created_at": created_at,
        "notes": notes,
    }
    if any("\t" in value or "\n" in value or "\r" in value for value in row.values()):
        fail(f"receipt {receipt_id} contains a TSV delimiter or newline")
    return row


def build_batch_rows(start: datetime) -> tuple[list[dict[str, str]], datetime]:
    times = iter(receipt_times(start, len(BATCH_SPECS) * 3))
    rows: list[dict[str, str]] = []
    for spec in BATCH_SPECS:
        artifact = validate_batch_artifacts(spec)
        rows.extend(
            (
                receipt_row(
                    receipt_id=spec.producer_receipt_id,
                    task_id=PRODUCER_TASK_ID,
                    role="producer",
                    scope_id=spec.scope_id,
                    input_sha256=artifact["producer_input"],
                    output_path=artifact["producer_path"],
                    output_sha256=artifact["producer_hash"],
                    review_of_receipt_id="",
                    context_policy="full-context",
                    status="completed",
                    created_at=next(times),
                    notes="Locked 2026-08-28 Chinese-only M2 repair producer artifact.",
                ),
                receipt_row(
                    receipt_id=spec.counter_receipt_id,
                    task_id=COUNTER_TASK_ID,
                    role="counter-reviewer",
                    scope_id=spec.scope_id,
                    input_sha256=artifact["producer_hash"],
                    output_path=artifact["counter_path"],
                    output_sha256=artifact["counter_hash"],
                    review_of_receipt_id=spec.producer_receipt_id,
                    context_policy="isolated-context",
                    status="completed",
                    created_at=next(times),
                    notes="Independent review of the exact locked repair producer bytes.",
                ),
                receipt_row(
                    receipt_id=spec.adjudication_receipt_id,
                    task_id=ADJUDICATOR_TASK_ID,
                    role="adjudicator",
                    scope_id=spec.scope_id,
                    input_sha256=artifact["counter_hash"],
                    output_path=artifact["adjudication_path"],
                    output_sha256=artifact["adjudication_hash"],
                    review_of_receipt_id=spec.counter_receipt_id,
                    context_policy="full-context",
                    status="accepted",
                    created_at=next(times),
                    notes="Root adjudication of the locked Chinese-only repair chain.",
                ),
            )
        )
    return rows, start + timedelta(seconds=len(rows))


@contextmanager
def temporary_registry(rows: Sequence[dict[str, str]]) -> Iterator[Path]:
    CANDIDATE_ROOT.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(
        prefix=".prepare-receipts-", suffix=".tsv", dir=CANDIDATE_ROOT
    )
    path = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows))
        yield path
    finally:
        path.unlink(missing_ok=True)


def validate_registry_bytes(rows: Sequence[dict[str, str]]) -> dict[str, Any]:
    with temporary_registry(rows) as path:
        report = pipeline.validate_task_receipts(path)
    if not report.get("valid"):
        fail(
            "generated receipt registry is invalid: "
            + "; ".join(report.get("errors", [])[:24])
        )
    return report


def read_nomenclature_rows(
    root: Path, table_name: str
) -> list[dict[str, str]]:
    path = root / f"{table_name}.tsv"
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        expected = pipeline.NOMENCLATURE_TABLE_SCHEMAS[table_name]
        if reader.fieldnames != list(expected):
            fail(f"{path}: header drifted")
        return [dict(row) for row in reader]


def validate_frozen_reopened_english_history(
    rows: Sequence[dict[str, str]],
) -> None:
    """Prove that ``english_work_started`` means frozen history only here."""
    formal_root = pipeline.NOMENCLATURE_DIR
    for table_name in ("english-precedents", "rendering-candidates"):
        formal_path = formal_root / f"{table_name}.tsv"
        candidate_path = CANDIDATE_NOMENCLATURE / f"{table_name}.tsv"
        if candidate_path.read_bytes() != formal_path.read_bytes():
            fail(f"reopened M2 candidate altered historical {table_name}.tsv")

    formal_items = {
        row["item_id"]: row for row in read_nomenclature_rows(formal_root, "items")
    }
    candidate_items = {
        row["item_id"]: row
        for row in read_nomenclature_rows(CANDIDATE_NOMENCLATURE, "items")
    }
    candidate_dossiers = read_nomenclature_rows(
        CANDIDATE_NOMENCLATURE, "dossiers"
    )
    lifecycle_deprecations = {
        row["item_id"]
        for row in candidate_dossiers
        if row["stage"] == "M2"
        and row["status"] == "superseded"
        and ".m2-repair-20260828.producer.json" in row["dossier_path"]
    }
    incident = pipeline.load_json(pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH)
    receipt_report = validate_registry_bytes(rows)
    new_batch_receipt_ids = {
        receipt_id
        for spec in BATCH_SPECS
        for receipt_id in (
            spec.producer_receipt_id,
            spec.counter_receipt_id,
            spec.adjudication_receipt_id,
        )
    }
    final_n1_authority, retirement_authority = (
        pipeline._load_m2_owner_clear_authorities(
            {
                "receipt_report": receipt_report,
                "new_ids": new_batch_receipt_ids,
            }
        )
    )
    owner_errors: list[str] = []
    owner_categories = {
        **{
            row["entity_id"]: row["category"]
            for row in pipeline._load_termbase_table(
                pipeline.TERMBASE_DIR, "entities", owner_errors
            )
        },
        **{
            row["term_id"]: row["category"]
            for row in pipeline._load_termbase_table(
                pipeline.TERMBASE_DIR, "terms", owner_errors
            )
        },
    }
    if owner_errors:
        fail(
            "M2 receipt preflight cannot validate canonical-owner categories: "
            + "; ".join(owner_errors[:12])
        )
    owner_clear_classification = pipeline._classify_m2_governed_owner_clears(
        list(formal_items.values()),
        list(candidate_items.values()),
        final_n1_ledger=final_n1_authority,
        retirement_ledger=retirement_authority,
        incident_owner_clear_ids=set(
            pipeline._m2_inherited_incident_owner_clear_transitions(incident)
        ),
        owner_categories=owner_categories,
    )
    allowed_owner_clears = owner_clear_classification["actual"]
    for item_id, old in formal_items.items():
        new = candidate_items.get(item_id)
        if new is None or (
            new["research_status"] != old["research_status"]
            and not (
                item_id in lifecycle_deprecations
                and new["research_status"] == "deprecated"
            )
        ):
            fail(f"reopened M2 candidate changed historical English item state: {item_id}")
        if new["canonical_owner_id"] != old["canonical_owner_id"] and not (
            item_id in allowed_owner_clears
            and bool(old["canonical_owner_id"])
            and new["canonical_owner_id"] == ""
        ):
            fail(f"reopened M2 candidate changed an unrecorded M3 owner: {item_id}")
    english_stage_statuses = {
        "en-researching", "en-reviewed", "rendering-review", "approved"
    }
    for item_id in set(candidate_items) - set(formal_items):
        if candidate_items[item_id]["research_status"] in english_stage_statuses:
            fail(f"reopened M2 candidate started English work for new item {item_id}")

    formal_names = {
        row["name_analysis_id"]: row
        for row in read_nomenclature_rows(formal_root, "name-analysis")
    }
    candidate_names = read_nomenclature_rows(
        CANDIDATE_NOMENCLATURE, "name-analysis"
    )
    for row in candidate_names:
        old = formal_names.get(row["name_analysis_id"])
        is_english = (
            row["status"] == "approved"
            or bool(row["pinyin_form"].strip())
            or bool(row["recommended_strategy"].strip())
        )
        if old is None and is_english:
            fail(
                "reopened M2 candidate appended an English-stage name decision: "
                + row["name_analysis_id"]
            )
        if old is not None and (
            old["status"] == "approved"
            or bool(old["pinyin_form"].strip())
            or bool(old["recommended_strategy"].strip())
        ) and row != old:
            fail(
                "reopened M2 candidate altered frozen English-stage name history: "
                + row["name_analysis_id"]
            )

    formal_m3 = [
        row
        for row in read_nomenclature_rows(formal_root, "dossiers")
        if row["stage"] == "M3"
    ]
    candidate_m3 = [
        row
        for row in read_nomenclature_rows(CANDIDATE_NOMENCLATURE, "dossiers")
        if row["stage"] == "M3"
    ]
    if candidate_m3 != formal_m3:
        fail("reopened M2 candidate altered historical M3 dossier rows")
    if any(row["status"] != "superseded" for row in candidate_m3):
        fail("reopened M2 candidate contains active M3 dossier authority")


def candidate_nomenclature_report(
    rows: Sequence[dict[str, str]], corpus: Any, critical_sha256: str
) -> dict[str, Any]:
    with temporary_registry(rows) as path:
        report = pipeline.validate_nomenclature(
            corpus,
            critical_sha256,
            nomenclature_dir=CANDIDATE_NOMENCLATURE,
            manifest_path=CANDIDATE_NOMENCLATURE / "manifest.json",
            research_sources_path=CANDIDATE_SOURCES,
            receipt_path=path,
            coverage_path=CANDIDATE_NOMENCLATURE / "n0-inventory-coverage.tsv",
            termbase_dir=pipeline.TERMBASE_DIR,
            m2_seed_path=pipeline.M2_SEED_OBLIGATIONS_PATH,
            m2_snapshot_path=pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH,
        )
    historical_english_only = False
    if report.get("english_work_started"):
        validate_frozen_reopened_english_history(rows)
        historical_english_only = report.get("accepted_m3_dossiers") == 0
    if (
        not report.get("valid")
        or not report.get("chinese_research_complete")
        or (report.get("english_work_started") and not historical_english_only)
        or report.get("english_naming_complete")
    ):
        fail(
            "batch receipt candidate does not bind a complete Chinese-only projection: "
            + "; ".join(report.get("errors", [])[:24])
        )
    return report


def build_project_rows(
    start: datetime,
    *,
    chinese_projection_sha256: str,
    expected_subject_sha256: str,
) -> list[dict[str, str]]:
    producer_path, counter_path, adjudication_path = project_paths()
    for path in (producer_path, counter_path, adjudication_path):
        relative_durable_path(path)
    predecessor = pipeline.load_json(pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH)
    prior_snapshot_sha256 = sha256(pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH)
    prior_archive_relative = (
        Path("data")
        / "editorial"
        / "history"
        / f"m2-chinese-nomenclature-snapshot-{prior_snapshot_sha256}.json"
    ).as_posix()
    disclosure_tokens = {
        pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_ID,
        pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH.relative_to(ROOT).as_posix(),
        pipeline.M2_ACCIDENTAL_PREWRITE_INCIDENT_SHA256,
        pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_ID,
        pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH.relative_to(ROOT).as_posix(),
        pipeline.M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256,
        predecessor["leaked_formal_bundle"]["aggregate_sha256"],
        prior_snapshot_sha256,
        prior_archive_relative,
    }
    for role, path in zip(
        ("producer", "counter-reviewer", "adjudicator"),
        (producer_path, counter_path, adjudication_path),
        strict=True,
    ):
        text = path.read_text(encoding="utf-8")
        missing = sorted(token for token in disclosure_tokens if token not in text)
        if missing:
            fail(
                f"PROJECT {role} omits predecessor/continuation recovery disclosure: "
                + ", ".join(missing)
            )
    actual_subject = pipeline.read_dossier_subject_sha256(producer_path)
    if actual_subject != expected_subject_sha256:
        fail(
            "PROJECT producer subject_sha256 does not match the exact candidate "
            f"snapshot subject: expected {expected_subject_sha256}, found {actual_subject}"
        )
    producer_hash = sha256(producer_path)
    counter_hash = sha256(counter_path)
    adjudication_hash = sha256(adjudication_path)
    times = receipt_times(start, 3)
    return [
        receipt_row(
            receipt_id=PROJECT_SPEC.producer_receipt_id,
            task_id=PROJECT_PRODUCER_TASK_ID,
            role="producer",
            scope_id="PROJECT",
            input_sha256=chinese_projection_sha256,
            output_path=relative_durable_path(producer_path),
            output_sha256=producer_hash,
            review_of_receipt_id="",
            context_policy="full-context",
            status="completed",
            created_at=times[0],
            notes="Locked replacement M2 Chinese-only PROJECT producer dossier.",
        ),
        receipt_row(
            receipt_id=PROJECT_SPEC.counter_receipt_id,
            task_id=PROJECT_COUNTER_TASK_ID,
            role="counter-reviewer",
            scope_id="PROJECT",
            input_sha256=producer_hash,
            output_path=relative_durable_path(counter_path),
            output_sha256=counter_hash,
            review_of_receipt_id=PROJECT_SPEC.producer_receipt_id,
            context_policy="isolated-context",
            status="completed",
            created_at=times[1],
            notes="Independent review of the exact locked replacement PROJECT producer bytes.",
        ),
        receipt_row(
            receipt_id=PROJECT_SPEC.adjudication_receipt_id,
            task_id=PROJECT_ADJUDICATOR_TASK_ID,
            role="adjudicator",
            scope_id="PROJECT",
            input_sha256=counter_hash,
            output_path=relative_durable_path(adjudication_path),
            output_sha256=adjudication_hash,
            review_of_receipt_id=PROJECT_SPEC.counter_receipt_id,
            context_policy="full-context",
            status="accepted",
            created_at=times[2],
            notes="Root adjudication of the locked replacement M2 PROJECT chain.",
        ),
    ]


def assert_new_row_contract(
    rows: Sequence[dict[str, str]], *, include_project: bool
) -> None:
    expected_specs = [*BATCH_SPECS, *([PROJECT_SPEC] if include_project else [])]
    expected_ids = [
        receipt_id
        for spec in expected_specs
        for receipt_id in (
            spec.producer_receipt_id,
            spec.counter_receipt_id,
            spec.adjudication_receipt_id,
        )
    ]
    actual_ids = [row["receipt_id"] for row in rows]
    if actual_ids != expected_ids:
        fail("new receipt IDs are not the exact ordered 2026-08-28 allocation")
    if len(set(actual_ids)) != len(actual_ids):
        fail("new receipt IDs are not unique")
    created = [parse_created_at(row["created_at"], label=row["receipt_id"]) for row in rows]
    if any(later <= earlier for earlier, later in zip(created, created[1:])):
        fail("new receipt created_at values must be strictly increasing")
    for offset in range(0, len(rows), 3):
        chain = rows[offset : offset + 3]
        if [row["role"] for row in chain] != [
            "producer",
            "counter-reviewer",
            "adjudicator",
        ]:
            fail(f"new receipt chain at offset {offset} has invalid roles")
        if len({row["task_id"] for row in chain}) != 3:
            fail(f"new receipt chain for {chain[0]['scope_id']} lacks distinct tasks")
        if (
            chain[1]["review_of_receipt_id"] != chain[0]["receipt_id"]
            or chain[2]["review_of_receipt_id"] != chain[1]["receipt_id"]
            or chain[1]["input_sha256"] != chain[0]["output_sha256"]
            or chain[2]["input_sha256"] != chain[1]["output_sha256"]
        ):
            fail(f"new receipt hash edge is broken for {chain[0]['scope_id']}")


def assert_candidate_lifecycle(
    official_rows: Sequence[dict[str, str]],
    candidate_rows: Sequence[dict[str, str]],
    closure_ids: set[str],
    specs: Sequence[BatchSpec],
) -> None:
    if len(candidate_rows) <= len(official_rows):
        fail("candidate registry does not append receipt rows")
    immutable = [
        field
        for field in pipeline.TASK_RECEIPT_HEADER
        if field not in {"status", "notes"}
    ]
    for official, candidate in zip(
        official_rows, candidate_rows[: len(official_rows)], strict=True
    ):
        receipt_id = official["receipt_id"]
        if any(official[field] != candidate[field] for field in immutable):
            fail(f"candidate mutates provenance for formal receipt {receipt_id}")
        if receipt_id in closure_ids:
            if candidate["status"] != "superseded" or candidate["notes"] == official["notes"]:
                fail(f"candidate does not lifecycle-close formal receipt {receipt_id}")
        elif candidate != official:
            fail(f"candidate mutates unrelated formal receipt {receipt_id}")

    report = validate_registry_bytes(candidate_rows)
    appended_ids = {
        row["receipt_id"] for row in candidate_rows[len(official_rows) :]
    }
    for spec in specs:
        active = [
            receipt_id
            for receipt_id, row in report["by_id"].items()
            if row["stage"] == "M2"
            and row["scope_id"] == spec.scope_id
            and row["role"] == "adjudicator"
            and row["status"] == "accepted"
        ]
        if active != [spec.adjudication_receipt_id]:
            fail(
                f"scope {spec.scope_id} does not resolve exactly its new accepted chain: "
                + ", ".join(active)
            )
        if spec.adjudication_receipt_id not in appended_ids:
            fail(f"scope {spec.scope_id} replacement adjudication was not appended")


def write_candidate(rows: Sequence[dict[str, str]]) -> None:
    if CANDIDATE_REGISTRY.resolve() == FORMAL_REGISTRY.resolve():
        fail("candidate registry unexpectedly resolves to the formal registry")
    CANDIDATE_ROOT.mkdir(parents=True, exist_ok=True)
    text = pipeline._tsv_rows_text(pipeline.TASK_RECEIPT_HEADER, rows)
    fd, name = tempfile.mkstemp(
        prefix=".task-receipts.", suffix=".tmp", dir=CANDIDATE_ROOT
    )
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, CANDIDATE_REGISTRY)
    finally:
        temporary.unlink(missing_ok=True)


def choose_mode(requested: str) -> tuple[bool, list[str]]:
    paths = project_paths()
    present = [path.exists() for path in paths]
    relative_missing = [
        path.relative_to(ROOT).as_posix()
        for path, exists in zip(paths, present, strict=True)
        if not exists
    ]
    if requested == "full":
        if relative_missing:
            fail(
                "full mode requires all three PROJECT artifacts; missing: "
                + ", ".join(relative_missing)
            )
        return True, []
    if requested == "batch-only":
        return False, relative_missing
    if any(present) and not all(present):
        fail(
            "PROJECT artifact set is partial; refusing to infer or fabricate the "
            "missing chain: "
            + ", ".join(relative_missing)
        )
    return all(present), relative_missing


def audit_payload(
    official_rows: Sequence[dict[str, str]],
    receipts: dict[str, Any],
    prestate: dict[str, Any],
) -> dict[str, Any]:
    all_specs = [*BATCH_SPECS, PROJECT_SPEC]
    _, closure_ids, preserved = lifecycle_prefix(
        official_rows,
        receipts,
        prestate["preclosed_chains"],
        all_specs,
    )
    active_scopes = sorted(
        {
            receipts["by_id"][receipt_id]["scope_id"]
            for receipt_id in closure_ids
            if receipts["by_id"][receipt_id]["role"] == "adjudicator"
        }
    )
    return {
        "formal_receipt_count": len(official_rows),
        "formal_registry_valid": True,
        "repair_scope_count": len(all_specs),
        "batch_scope_count": len(BATCH_SPECS),
        "active_scopes_to_supersede": active_scopes,
        "active_chain_count": len(active_scopes),
        "active_receipts_to_supersede": len(closure_ids),
        "governance_preclosed_scopes": sorted(preserved),
        "preclose_authority": prestate["reopen_adjudication_receipt_id"],
        "candidate_output": CANDIDATE_REGISTRY.relative_to(ROOT).as_posix(),
        "formal_output_unchanged": FORMAL_REGISTRY.relative_to(ROOT).as_posix(),
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mode",
        choices=("auto", "batch-only", "full"),
        default="auto",
        help=(
            "auto builds a full candidate when all PROJECT artifacts exist and "
            "otherwise a non-final batch-only candidate"
        ),
    )
    parser.add_argument(
        "--created-at",
        help=(
            "UTC RFC-3339 issuance time for RCP-20260828-0001; subsequent rows "
            "advance by one second (default: the earliest second that makes the "
            "last generated receipt current UTC)"
        ),
    )
    parser.add_argument(
        "--audit-registry",
        action="store_true",
        help="audit the formal lifecycle/preclose topology without reading artifacts or writing",
    )
    parser.add_argument(
        "--accidental-prewrite-recovery-manifest",
        type=Path,
        default=None,
        help=(
            "recover only the exact code-locked M2 accidental-prewrite predecessor "
            "plus M1 governance continuation; "
            "ordinary receipt preparation remains strict"
        ),
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    validate_recall_batch_specs()
    official_rows, receipts, prestate, corpus, critical_sha256 = load_repair_context(
        args.accidental_prewrite_recovery_manifest
    )
    if args.audit_registry:
        print(
            json.dumps(
                audit_payload(official_rows, receipts, prestate),
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    missing_batch = [
        path.relative_to(ROOT).as_posix()
        for path in required_batch_artifacts()
        if not path.exists()
    ]
    if missing_batch:
        fail(
            "batch receipt generation is blocked until all "
            f"{len(BATCH_SPECS) * 3} locked artifacts exist; "
            f"missing {len(missing_batch)}: " + ", ".join(missing_batch)
        )
    include_project, missing_project = choose_mode(args.mode)

    appended_count = len(BATCH_SPECS) * 3 + (3 if include_project else 0)
    issuance_now = datetime.now(timezone.utc).replace(microsecond=0)
    start = (
        parse_created_at(args.created_at, label="--created-at")
        if args.created_at
        else issuance_now - timedelta(seconds=appended_count - 1)
    )
    formal_latest = max(
        parse_created_at(row["created_at"], label=row["receipt_id"])
        for row in official_rows
    )
    if start <= formal_latest:
        fail(
            "--created-at must be later than every formal receipt; latest formal "
            f"timestamp is {utc_seconds(formal_latest)}"
        )
    final_created_at = start + timedelta(seconds=appended_count - 1)
    if final_created_at > issuance_now:
        fail(
            "the ordered receipt timeline would end in the future; choose an earlier "
            "--created-at or omit it"
        )

    all_target_specs = [*BATCH_SPECS, PROJECT_SPEC]
    prefix, closure_ids, preserved_preclosed = lifecycle_prefix(
        official_rows,
        receipts,
        prestate["preclosed_chains"],
        all_target_specs,
    )
    batch_rows, project_start = build_batch_rows(start)
    assert_new_row_contract(batch_rows, include_project=False)
    batch_candidate = [*prefix, *batch_rows]
    assert_candidate_lifecycle(
        official_rows,
        batch_candidate,
        closure_ids,
        BATCH_SPECS,
    )
    nomenclature_report = candidate_nomenclature_report(
        batch_candidate, corpus, critical_sha256
    )

    new_rows = list(batch_rows)
    if include_project:
        expected_subject = pipeline.m2_nomenclature_snapshot_subject_sha256(
            nomenclature_report, critical_sha256
        )
        new_rows.extend(
            build_project_rows(
                project_start,
                chinese_projection_sha256=require_sha256(
                    nomenclature_report.get("chinese_projection_sha256"),
                    label="candidate Chinese projection",
                ),
                expected_subject_sha256=expected_subject,
            )
        )

    assert_new_row_contract(new_rows, include_project=include_project)
    final_rows = [*prefix, *new_rows]
    included_specs = [*BATCH_SPECS, *([PROJECT_SPEC] if include_project else [])]
    assert_candidate_lifecycle(
        official_rows,
        final_rows,
        closure_ids,
        included_specs,
    )

    if include_project:
        with temporary_registry(final_rows) as path:
            pipeline._prepare_m2_repair_registry(
                path,
                registry_path=FORMAL_REGISTRY,
                preclosed_chains=prestate["preclosed_chains"],
            )
    write_candidate(final_rows)
    final_report = pipeline.validate_task_receipts(CANDIDATE_REGISTRY)
    if not final_report.get("valid"):
        fail("candidate registry drifted immediately after its atomic write")

    result = {
        "mode": "full" if include_project else "batch-only-nonfinal",
        "candidate_path": CANDIDATE_REGISTRY.relative_to(ROOT).as_posix(),
        "formal_registry_written": False,
        "formal_receipt_count": len(official_rows),
        "candidate_receipt_count": len(final_rows),
        "appended_receipt_count": len(new_rows),
        "replacement_scope_count": len(included_specs),
        "lifecycle_receipt_count": len(closure_ids),
        "preclosed_scopes_preserved": sorted(preserved_preclosed),
        "first_created_at": new_rows[0]["created_at"],
        "last_created_at": new_rows[-1]["created_at"],
        "chinese_projection_sha256": nomenclature_report[
            "chinese_projection_sha256"
        ],
        "project_artifacts_missing": missing_project,
        "final_repair_route_validated": include_project,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
