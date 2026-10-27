#!/usr/bin/env python3
"""Assemble every declared root-owned M2 adjudication from locked evidence.

This is an assembler, not a literary author: it validates the complete
producer/review topology and candidate subjects, requires an explicit ``/root``
decision document, builds every output in memory, validates the whole set, and
then performs a rollback-safe atomic replacement.  It never writes producer or
review artifacts, receipts, PROJECT dossiers, formal TSVs, or source tables.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


ROOT = Path(__file__).resolve().parents[3]
BATCH_DIR = ROOT / "data" / "nomenclature" / "batches"
CANDIDATE_ROOT = Path(__file__).resolve().parent
CANDIDATE_NOMENCLATURE = CANDIDATE_ROOT / "nomenclature"
CANDIDATE_SOURCES = CANDIDATE_ROOT / "research" / "sources.tsv"
DEFAULT_DECISION_PATH = CANDIDATE_ROOT / "adjudication-decisions.json"
FINAL_N0_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-n0-final-producer-literary-ledger.jsonl"
FINAL_N1_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl"
FINAL_RETIREMENT_LITERARY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-final-producer-retirement-literary-ledger.jsonl"
FINAL_RETIREMENT_REVIEW_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-final-counter-retirement-literary-ledger.jsonl"
FINAL_N0_REVIEW_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-n0-final-counter-review-literary-ledger.jsonl"
FINAL_N1_REVIEW_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-n1-final-counter-review-literary-ledger.jsonl"
MORPHOLOGY_LEDGER_PATH = ROOT / "data/nomenclature/discovery/m2-repair-20260828-literary-morphology-ledger.jsonl"

sys.path.insert(0, str(CANDIDATE_ROOT))
import prepare_receipts as receipt_plan  # noqa: E402
from recall_projection_loader import producer_adoption_root_lock  # noqa: E402

pipeline = receipt_plan.pipeline

PRODUCER_TASK_ID = "/root/m2_178_200_close_read"
COUNTER_TASK_ID = "/root/m2_m1_counter_refresh"
ADJUDICATOR_TASK_ID = "/root"
N0_BATCH_COUNT = sum(
    spec.scope_id.startswith("M2-N0-") for spec in receipt_plan.BATCH_SPECS
)
N1_BATCH_COUNT = sum(
    spec.scope_id.startswith("M2-N1-") for spec in receipt_plan.BATCH_SPECS
)
BATCH_COUNT = N0_BATCH_COUNT + N1_BATCH_COUNT

ANCHOR_RE = re.compile(
    r"(?:PT-\d{6}-P\d{4}|SU-\d{6}(?:-P\d{4}|#heading)|V\d{2}#heading)"
)
N0_PRODUCER_FIELDS = ("findings", "candidate_boundaries", "exclusions", "rationale")
N0_REVIEW_FIELDS = (
    "counter_reading",
    "remaining_uncertainty",
)
N1_PRODUCER_FIELDS = (
    "morphology",
    "morphology_rationale",
    "novel_sense",
    "counterexamples",
    "uncertainty_confidence",
)
N1_REVIEW_FIELDS = (
    "counter_reading",
    "remaining_uncertainty",
)
RETIREMENT_PRODUCER_KEYS = {
    "item_id",
    "zh_form",
    "disposition",
    "target_item_id",
    "target_zh_form",
    "governing_batch_id",
    "source_anchors",
    "evidence",
    "boundary",
    "historical_id_preservation",
    "source_helper_task_id",
    "producer_task_id",
    "status",
}
RETIREMENT_REVIEW_FIELDS = (
    "evidence_challenge",
    "boundary_challenge",
    "historical_preservation_challenge",
    "rationale",
)
RETIREMENT_REVIEW_KEYS = {
    "item_id",
    "governing_batch_id",
    "proposal_sha256",
    *RETIREMENT_REVIEW_FIELDS,
    "recommendation",
    "counter_reviewer_task_id",
    "status",
}
N0_COUNTER_LEDGER_KEYS = {
    "scope_id",
    "batch_id",
    "producer_record_sha256",
    *N0_REVIEW_FIELDS,
    "recommendation",
    "counter_reviewer_task_id",
    "status",
}
N1_COUNTER_LEDGER_KEYS = {
    "item_id",
    "batch_id",
    "producer_record_sha256",
    *N1_REVIEW_FIELDS,
    "recommendation",
    "counter_reviewer_task_id",
    "status",
}


@dataclass(frozen=True)
class CandidateState:
    corpus: Any
    coverage: dict[str, dict[str, str]]
    n0_batches: dict[str, dict[str, Any]]
    tables: dict[str, list[dict[str, str]]]
    items: dict[str, dict[str, str]]
    n1_batches: dict[str, dict[str, Any]]
    origins: dict[str, tuple[dict[str, str], ...]]
    paragraph_text: dict[str, str]
    retirement_proposals: dict[str, dict[str, Any]]
    retirement_targets: dict[str, str]
    retirement_reviews: dict[str, dict[str, Any]]
    n0_counter_reviews: dict[str, dict[str, Any]]
    n1_counter_reviews: dict[str, dict[str, Any]]


@dataclass(frozen=True)
class Conflict:
    member_id: str
    recommendation: str


@dataclass(frozen=True)
class LockedBatch:
    spec: Any
    kind: str
    producer_path: Path
    counter_path: Path
    adjudication_path: Path
    producer: dict[str, Any]
    counter: dict[str, Any]
    producer_sha: str
    counter_sha: str
    member_ids: tuple[str, ...]
    producer_records: dict[str, dict[str, Any]]
    review_records: dict[str, dict[str, Any]]
    conflicts: tuple[Conflict, ...]
    retirement_proposals: tuple[dict[str, Any], ...] = ()
    retirement_reviews: tuple[dict[str, Any], ...] = ()


def fail(message: str) -> None:
    raise RuntimeError(message)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical_sha(value: Any) -> str:
    data = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return sha_bytes(data)


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"required artifact is missing: {path.relative_to(ROOT).as_posix()}")
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"invalid UTF-8 JSON artifact {path}: {exc}")
    if not isinstance(value, dict):
        fail(f"expected JSON object: {path}")
    return value


def read_tsv(path: Path, header: Sequence[str]) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            if tuple(reader.fieldnames or ()) != tuple(header):
                fail(f"{path}: TSV header differs from the governed schema")
            rows = [dict(row) for row in reader]
    except FileNotFoundError:
        fail(f"required candidate table is missing: {path}")
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        fail(f"{path}: malformed TSV row")
    return rows


def read_jsonl(path: Path, *, label: str) -> list[dict[str, Any]]:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        fail(f"required {label} is missing: {path.relative_to(ROOT).as_posix()}")
    if not raw.endswith(b"\n") or b"\r\n" in raw:
        fail(f"{label} must use UTF-8 LF with one trailing LF")
    try:
        lines = raw.decode("utf-8").splitlines()
        rows = [json.loads(line) for line in lines]
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"invalid {label}: {exc}")
    if not rows or any(not isinstance(row, dict) for row in rows):
        fail(f"{label} must contain nonempty JSON-object rows")
    return rows


def load_retirement_proposals(
    items: dict[str, dict[str, str]],
    n1_batches: dict[str, dict[str, Any]],
    paragraph_text: dict[str, str],
) -> dict[str, dict[str, Any]]:
    rows = read_jsonl(
        FINAL_RETIREMENT_LITERARY_LEDGER_PATH,
        label="final retirement producer literary ledger",
    )
    item_ids = [row.get("item_id") for row in rows]
    if any(
        not isinstance(item_id, str)
        or re.fullmatch(r"NOM-[0-9]{6}", item_id) is None
        for item_id in item_ids
    ):
        fail("final retirement producer literary ledger has an invalid item ID")
    expected_order = sorted(
        set(item_ids), key=lambda value: int(value.rsplit("-", 1)[1])
    )
    if item_ids != expected_order:
        fail(
            "final retirement producer literary ledger is repeated or out of "
            "canonical order"
        )
    by_id: dict[str, dict[str, Any]] = {}
    active_batch_by_item = {
        item_id: batch_id
        for batch_id, batch in n1_batches.items()
        for item_id in batch["item_ids"]
    }
    for index, row in enumerate(rows, 1):
        label = f"retirement producer ledger line {index}"
        if set(row) != RETIREMENT_PRODUCER_KEYS:
            fail(f"{label}: schema drift")
        item_id = row["item_id"]
        target_id = row["target_item_id"]
        if not isinstance(target_id, str) or target_id == item_id:
            fail(f"{label}: invalid retirement target identity")
        if (
            row["source_helper_task_id"] != "/root/m2_novel_sense_helper"
            or row["producer_task_id"] != PRODUCER_TASK_ID
            or row["status"] != "producer-reviewed"
        ):
            fail(f"{label}: producer responsibility lock drift")
        if item_id not in items or items[item_id]["research_status"] != "deprecated":
            fail(f"{label}: source identity is not a retained deprecated item")
        if row["zh_form"] != items[item_id]["zh_form"]:
            fail(f"{label}: retired Chinese surface drift")
        if row["disposition"] not in {
            "merge",
            "merge-no-independent-surface",
            "retire-no-independent-surface",
        }:
            fail(f"{label}: invalid retirement disposition")
        if bool(target_id) != row["disposition"].startswith("merge"):
            fail(f"{label}: disposition and target presence disagree")
        expected_batch = (
            active_batch_by_item.get(target_id)
            if target_id
            else receipt_plan.n1_package_for_item(item_id)
        )
        if expected_batch is None or row["governing_batch_id"] != expected_batch:
            fail(f"{label}: disposition or governing package drift")
        if expected_batch not in {
            spec.scope_id for spec in receipt_plan.BATCH_SPECS
        }:
            fail(f"{label}: governing package is absent from the replacement chain")
        if target_id:
            if (
                target_id not in items
                or items[target_id]["research_status"] == "deprecated"
                or row["target_zh_form"] != items[target_id]["zh_form"]
            ):
                fail(f"{label}: active target identity drift")
        elif row["target_zh_form"] != "":
            fail(f"{label}: direct retirement may not invent a target surface")
        anchors = row["source_anchors"]
        if (
            not isinstance(anchors, list)
            or not anchors
            or any(
                not isinstance(anchor, str)
                or not ANCHOR_RE.fullmatch(anchor)
                or anchor not in paragraph_text
                for anchor in anchors
            )
        ):
            fail(f"{label}: invalid Chinese source anchors")
        anchor_texts = [paragraph_text[anchor] for anchor in anchors]
        if not any(row["zh_form"] in text for text in anchor_texts):
            fail(f"{label}: anchors do not attest the retired surface")
        if target_id and not any(row["target_zh_form"] in text for text in anchor_texts):
            fail(f"{label}: anchors do not attest the surviving surface")
        for field in ("evidence", "boundary", "historical_id_preservation"):
            require_text(row, field, label=label)
            validate_literary(row[field], label=f"{label}.{field}")
        by_id[item_id] = row
    return by_id


def load_retirement_reviews(
    proposals: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    rows = read_jsonl(
        FINAL_RETIREMENT_REVIEW_LEDGER_PATH,
        label="final retirement counter-review literary ledger",
    )
    expected_order = sorted(
        proposals, key=lambda value: int(value.rsplit("-", 1)[1])
    )
    if [row.get("item_id") for row in rows] != expected_order:
        fail("final retirement counter-review literary ledger has wrong coverage or order")
    by_id: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows, 1):
        label = f"retirement counter-review ledger line {index}"
        if set(row) != RETIREMENT_REVIEW_KEYS:
            fail(f"{label}: schema drift")
        item_id = row["item_id"]
        proposal = proposals[item_id]
        if (
            row["governing_batch_id"] != proposal["governing_batch_id"]
            or row["proposal_sha256"] != canonical_sha(proposal)
            or row["counter_reviewer_task_id"] != COUNTER_TASK_ID
            or row["status"] != "counter-reviewed"
        ):
            fail(f"{label}: proposal or responsibility lock drift")
        if row["recommendation"] not in {"accepted", "rework-required", "rejected"}:
            fail(f"{label}: invalid recommendation")
        for field in RETIREMENT_REVIEW_FIELDS:
            require_text(row, field, label=label)
            validate_literary(row[field], label=f"{label}.{field}")
        by_id[item_id] = row
    return by_id


def load_counter_literary_ledger(
    path: Path,
    *,
    kind: str,
    expected_pairs: Sequence[tuple[str, str]],
) -> dict[str, dict[str, Any]]:
    rows = read_jsonl(path, label=f"final {kind} counter-review literary ledger")
    id_key = "scope_id" if kind == "N0" else "item_id"
    expected_keys = N0_COUNTER_LEDGER_KEYS if kind == "N0" else N1_COUNTER_LEDGER_KEYS
    expected_order = [member_id for _, member_id in expected_pairs]
    if [row.get(id_key) for row in rows] != expected_order:
        fail(f"final {kind} counter-review literary ledger has wrong coverage or order")
    expected_batch = {member_id: batch_id for batch_id, member_id in expected_pairs}
    if len(expected_batch) != len(expected_pairs):
        fail(f"{kind} receipt topology repeats a counter-review member")
    fields = N0_REVIEW_FIELDS if kind == "N0" else N1_REVIEW_FIELDS
    by_id: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows, 1):
        label = f"{kind} counter-review ledger line {index}"
        if set(row) != expected_keys:
            fail(f"{label}: schema drift")
        member_id = row[id_key]
        if (
            row["batch_id"] != expected_batch[member_id]
            or row["counter_reviewer_task_id"] != COUNTER_TASK_ID
            or row["status"] != "counter-reviewed"
            or not isinstance(row["producer_record_sha256"], str)
            or not re.fullmatch(r"[A-F0-9]{64}", row["producer_record_sha256"])
        ):
            fail(f"{label}: package, record, or responsibility lock drift")
        if kind == "N0":
            if row["recommendation"] not in pipeline.N0_INVENTORY_STATUSES:
                fail(f"{label}: invalid N0 recommendation")
        elif row["recommendation"] not in {"accepted", "rework-required", "rejected"}:
            fail(f"{label}: invalid N1 recommendation")
        for field in fields:
            require_text(row, field, label=label)
            validate_literary(row[field], label=f"{label}.{field}")
        by_id[member_id] = row
    return by_id


def build_corpus() -> Any:
    config = pipeline.load_config()
    _, _, lines, _ = pipeline.read_and_validate_baseline(config)
    records, _ = pipeline.apply_patches(lines, config)
    return pipeline.segment_corpus(records, lines, config)


def load_candidate() -> CandidateState:
    corpus = build_corpus()
    paragraph_text = {
        paragraph.paragraph_id: paragraph.zh_critical
        for paragraph in [*corpus.paratext_paragraphs, *corpus.paragraphs]
    }
    paragraph_text.update(
        {f"{volume.volume_id}#heading": volume.heading_critical for volume in corpus.volumes}
    )
    paragraph_text.update(
        {f"{unit.source_unit_id}#heading": unit.heading_critical for unit in corpus.units}
    )
    coverage_rows = read_tsv(
        CANDIDATE_NOMENCLATURE / "n0-inventory-coverage.tsv",
        pipeline.N0_INVENTORY_HEADER,
    )
    coverage = {row["scope_id"]: row for row in coverage_rows}
    if len(coverage) != len(coverage_rows):
        fail("candidate N0 coverage contains duplicate scope IDs")
    n0_batches = {
        row["batch_id"]: row for row in pipeline.m2_n0_inventory_batches(corpus)
    }
    tables = {
        name: read_tsv(CANDIDATE_NOMENCLATURE / f"{name}.tsv", header)
        for name, header in pipeline.NOMENCLATURE_TABLE_SCHEMAS.items()
    }
    items = {row["item_id"]: row for row in tables["items"]}
    if len(items) != len(tables["items"]):
        fail("candidate items.tsv contains duplicate item IDs")
    n1_batches = {
        row["batch_id"]: row
        for row in pipeline.m2_n1_research_batches(items, tables["dossiers"])
    }
    retirement_proposals = load_retirement_proposals(
        items, n1_batches, paragraph_text
    )
    retirement_reviews = load_retirement_reviews(retirement_proposals)
    n0_pairs = [
        (spec.scope_id, scope_id)
        for spec in receipt_plan.BATCH_SPECS
        if spec.scope_id.startswith("M2-N0-")
        for scope_id in n0_batches[spec.scope_id]["scope_ids"]
    ]
    n1_pairs = [
        (spec.scope_id, item_id)
        for spec in receipt_plan.BATCH_SPECS
        if spec.scope_id.startswith("M2-N1-")
        for item_id in n1_batches[spec.scope_id]["item_ids"]
    ]
    n0_counter_reviews = load_counter_literary_ledger(
        FINAL_N0_REVIEW_LEDGER_PATH,
        kind="N0",
        expected_pairs=n0_pairs,
    )
    n1_counter_reviews = load_counter_literary_ledger(
        FINAL_N1_REVIEW_LEDGER_PATH,
        kind="N1",
        expected_pairs=n1_pairs,
    )
    sources = read_tsv(CANDIDATE_SOURCES, pipeline.RESEARCH_SOURCE_HEADER)
    sources_by_id = {row["source_id"]: row for row in sources}
    if len(sources_by_id) != len(sources):
        fail("candidate source registry contains duplicate source IDs")
    origins: dict[str, list[dict[str, str]]] = {}
    for row in tables["chinese-origins"]:
        if row["status"] != "supported":
            continue
        source = sources_by_id.get(row["source_id"])
        if source is None:
            fail(f"origin {row['claim_id']} uses an unknown source")
        if source["language"] != "zh":
            fail(f"origin {row['claim_id']} is not Chinese-language evidence")
        if not row["locator"].strip():
            fail(f"origin {row['claim_id']} has no locator")
        origins.setdefault(row["item_id"], []).append(row)
    return CandidateState(
        corpus,
        coverage,
        n0_batches,
        tables,
        items,
        n1_batches,
        {
            item_id: tuple(sorted(rows, key=lambda row: row["claim_id"]))
            for item_id, rows in origins.items()
        },
        paragraph_text,
        retirement_proposals,
        {
            item_id: row["target_item_id"]
            for item_id, row in retirement_proposals.items()
        },
        retirement_reviews,
        n0_counter_reviews,
        n1_counter_reviews,
    )


def validate_topology(state: CandidateState) -> None:
    receipt_plan.validate_recall_batch_specs()
    specs = tuple(receipt_plan.BATCH_SPECS)
    n0 = tuple(spec for spec in specs if spec.scope_id.startswith("M2-N0-"))
    n1 = tuple(spec for spec in specs if spec.scope_id.startswith("M2-N1-"))
    if (len(n0), len(n1), len(specs)) != (N0_BATCH_COUNT, N1_BATCH_COUNT, BATCH_COUNT):
        fail(f"topology must be exactly {N0_BATCH_COUNT} N0 + {N1_BATCH_COUNT} N1")
    if len({spec.scope_id for spec in specs}) != len(specs):
        fail("receipt planner contains duplicate batch IDs")
    receipt_ids = [
        value
        for spec in specs
        for value in (
            spec.producer_receipt_id,
            spec.counter_receipt_id,
            spec.adjudication_receipt_id,
        )
    ]
    if len(receipt_ids) != len(set(receipt_ids)):
        fail("receipt planner reuses a receipt ID")
    if (
        receipt_plan.PRODUCER_TASK_ID != PRODUCER_TASK_ID
        or receipt_plan.COUNTER_TASK_ID != COUNTER_TASK_ID
        or receipt_plan.ADJUDICATOR_TASK_ID != ADJUDICATOR_TASK_ID
    ):
        fail("receipt planner task identity allocation drifted")
    if len({PRODUCER_TASK_ID, COUNTER_TASK_ID, ADJUDICATOR_TASK_ID}) != 3:
        fail("producer, counter-reviewer, and adjudicator tasks must be distinct")
    expected_n0 = {spec.scope_id for spec in n0}
    expected_n1 = {spec.scope_id for spec in n1}
    # The repair plan reopens only the declared subset of stable whole-corpus
    # N0 packages; untouched packages remain governed by their earlier chains.
    # Exactness here therefore means every declared replacement package exists
    # and each of its members is covered exactly, not that the whole-corpus
    # batch planner has no additional untouched packages.
    if not expected_n0.issubset(state.n0_batches):
        fail(
            "candidate N0 package set omits receipt-plan packages: "
            f"missing={sorted(expected_n0-set(state.n0_batches))}"
        )
    if not expected_n1.issubset(state.n1_batches):
        fail(
            "candidate N1 package set omits receipt-plan packages: "
            f"missing={sorted(expected_n1-set(state.n1_batches))}"
        )


def exact_index(
    records: Any, key: str, expected_ids: Sequence[str], *, label: str
) -> dict[str, dict[str, Any]]:
    if not isinstance(records, list):
        fail(f"{label} must be a list")
    result: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            fail(f"{label}[{index}] must be an object")
        record_id = record.get(key)
        if not isinstance(record_id, str) or not record_id:
            fail(f"{label}[{index}].{key} must be a nonempty string")
        if record_id in result:
            fail(f"{label} contains duplicate {record_id}")
        result[record_id] = record
    expected, actual = set(expected_ids), set(result)
    if actual != expected:
        fail(
            f"{label} member mismatch: missing={sorted(expected-actual)}, "
            f"extra={sorted(actual-expected)}"
        )
    return result


def require_text(record: dict[str, Any], field: str, *, label: str) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        fail(f"{label}.{field} is absent")
    return value.strip()


def validate_literary(value: Any, *, label: str) -> None:
    """Literary adequacy is decided by the locked Codex review chain.

    The assembler deliberately does not infer quality, stage leakage, or
    placeholder status from prose tokens.  Structural presence and exact
    identity/hash linkage are checked elsewhere.
    """
    del value, label


def expected_hashes(
    state: CandidateState, batch_id: str, kind: str
) -> tuple[tuple[str, ...], str, str, dict[str, str]]:
    if kind == "N0":
        batch = state.n0_batches[batch_id]
        members = tuple(batch["scope_ids"])
        hashes = {
            item: pipeline.governed_subject_sha256(
                state.coverage[item], exclude_status=False
            )
            for item in members
        }
        return (
            members,
            pipeline.m2_n0_batch_input_manifest_sha256(state.corpus, batch),
            pipeline.m2_n0_batch_subject_sha256(members, state.coverage),
            hashes,
        )
    batch = state.n1_batches[batch_id]
    members = tuple(batch["item_ids"])
    hashes = {
        item: pipeline.nomenclature_item_subject_sha256(
            item, "M2", item_owners=state.items, tables=state.tables
        )
        for item in members
    }
    return (
        members,
        pipeline.m2_n1_batch_input_manifest_sha256(
            batch_id, members, item_owners=state.items, tables=state.tables
        ),
        pipeline.m2_n1_batch_subject_sha256(
            members, item_owners=state.items, tables=state.tables
        ),
        hashes,
    )


def verify_roots(
    spec: Any,
    kind: str,
    producer_path: Path,
    producer: dict[str, Any],
    counter: dict[str, Any],
    input_sha: str,
    subject_sha: str,
) -> None:
    adoption_lock = producer_adoption_root_lock()
    producer_expected = {
        "schema_version": 1,
        "stage": "M2",
        "batch_id": spec.scope_id,
        "dossier_type": "m2-n0-inventory-batch" if kind == "N0" else "m2-n1-research-batch",
        "input_manifest_sha256": input_sha,
        "subject_sha256": subject_sha,
        "recall_projection_root_lock": adoption_lock,
    }
    for field, value in producer_expected.items():
        if producer.get(field) != value:
            fail(f"{spec.scope_id}: producer {field} differs from the candidate")
    literary_ledger_path = (
        FINAL_N0_LITERARY_LEDGER_PATH if kind == "N0" else FINAL_N1_LITERARY_LEDGER_PATH
    )
    expected_literary_lock = {
        "literary_ledger_path": literary_ledger_path.relative_to(ROOT).as_posix(),
        "literary_ledger_sha256": sha(literary_ledger_path),
    }
    if any(producer.get(field) != value for field, value in expected_literary_lock.items()):
        fail(f"{spec.scope_id}: producer literary-ledger lock is wrong")
    if kind == "N1":
        expected_retirement_lock = {
            "retirement_literary_ledger_path": FINAL_RETIREMENT_LITERARY_LEDGER_PATH.relative_to(ROOT).as_posix(),
            "retirement_literary_ledger_sha256": sha(FINAL_RETIREMENT_LITERARY_LEDGER_PATH),
        }
        if any(
            producer.get(field) != value
            for field, value in expected_retirement_lock.items()
        ):
            fail(f"{spec.scope_id}: producer retirement-ledger lock is wrong")
    if producer.get("producer_task_id") != PRODUCER_TASK_ID:
        fail(f"{spec.scope_id}: producer task lock is wrong")
    if producer.get("producer_receipt_id") != spec.producer_receipt_id:
        fail(f"{spec.scope_id}: producer receipt lock is wrong")
    expected_morphology_lock = {
        "morphology_ledger_path": MORPHOLOGY_LEDGER_PATH.relative_to(ROOT).as_posix(),
        "morphology_ledger_sha256": sha(MORPHOLOGY_LEDGER_PATH),
    } if kind == "N1" else {}
    if kind == "N1" and any(
        producer.get(field) != value
        for field, value in expected_morphology_lock.items()
    ):
        fail(f"{spec.scope_id}: producer morphology-ledger lock is wrong")
    counter_expected = {
        "schema_version": 1,
        "stage": "M2",
        "batch_id": spec.scope_id,
        "dossier_type": (
            "m2-n0-inventory-counter-review"
            if kind == "N0"
            else "m2-n1-research-counter-review"
        ),
        "producer_receipt_id": spec.producer_receipt_id,
        "counter_receipt_id": spec.counter_receipt_id,
        "adjudication_receipt_id": spec.adjudication_receipt_id,
        "producer_output_sha256": sha(producer_path),
        "subject_sha256": subject_sha,
        "counter_reviewer_task_id": COUNTER_TASK_ID,
        "recall_projection_root_lock": adoption_lock,
        **expected_morphology_lock,
    }
    for field, value in counter_expected.items():
        if counter.get(field) != value:
            fail(f"{spec.scope_id}: counter-review {field} lock mismatch")
    counter_keys = {
        *counter_expected,
        "reviewed_at",
        "literary_review_ledger_path",
        "literary_review_ledger_sha256",
        "scope_reviews" if kind == "N0" else "item_reviews",
    }
    if kind == "N1":
        counter_keys.update(
            {
                "retirement_literary_ledger_path",
                "retirement_literary_ledger_sha256",
                "retirement_review_ledger_path",
                "retirement_review_ledger_sha256",
                "retirement_reviews",
            }
        )
    if set(counter) != counter_keys:
        fail(f"{spec.scope_id}: counter-review root schema drift")
    if any(
        counter.get(field) != value
        for field, value in expected_morphology_lock.items()
    ):
        fail(f"{spec.scope_id}: counter morphology-ledger lock mismatch")
    review_ledger_path = (
        FINAL_N0_REVIEW_LEDGER_PATH if kind == "N0" else FINAL_N1_REVIEW_LEDGER_PATH
    )
    expected_review_ledger_lock = {
        "literary_review_ledger_path": review_ledger_path.relative_to(ROOT).as_posix(),
        "literary_review_ledger_sha256": sha(review_ledger_path),
    }
    if any(
        counter.get(field) != value
        for field, value in expected_review_ledger_lock.items()
    ):
        fail(f"{spec.scope_id}: counter literary-review-ledger lock mismatch")
    if kind == "N1":
        expected_counter_retirement_locks = {
            "retirement_literary_ledger_path": FINAL_RETIREMENT_LITERARY_LEDGER_PATH.relative_to(ROOT).as_posix(),
            "retirement_literary_ledger_sha256": sha(FINAL_RETIREMENT_LITERARY_LEDGER_PATH),
            "retirement_review_ledger_path": FINAL_RETIREMENT_REVIEW_LEDGER_PATH.relative_to(ROOT).as_posix(),
            "retirement_review_ledger_sha256": sha(FINAL_RETIREMENT_REVIEW_LEDGER_PATH),
        }
        if any(
            counter.get(field) != value
            for field, value in expected_counter_retirement_locks.items()
        ):
            fail(f"{spec.scope_id}: counter retirement-ledger lock mismatch")
    if not isinstance(counter.get("reviewed_at"), str) or not counter["reviewed_at"].strip():
        fail(f"{spec.scope_id}: counter-review has no reviewed_at lock")


def preflight_batch(spec: Any, state: CandidateState) -> LockedBatch:
    batch_id = spec.scope_id
    kind = "N0" if batch_id.startswith("M2-N0-") else "N1"
    stem = f"{batch_id}.m2-repair-20260828"
    producer_path = BATCH_DIR / f"{stem}.producer.json"
    counter_path = BATCH_DIR / f"{stem}.counter-review.json"
    adjudication_path = BATCH_DIR / f"{stem}.adjudication.json"
    producer, counter = load_json(producer_path), load_json(counter_path)
    members, input_sha, subject_sha, hashes = expected_hashes(state, batch_id, kind)
    verify_roots(spec, kind, producer_path, producer, counter, input_sha, subject_sha)
    if kind == "N0":
        pkey, rkey, idkey, hashkey = (
            "scope_records",
            "scope_reviews",
            "scope_id",
            "scope_subject_sha256",
        )
    else:
        pkey, rkey, idkey, hashkey = (
            "item_records",
            "item_reviews",
            "item_id",
            "item_subject_sha256",
        )
    producer_records = exact_index(producer.get(pkey), idkey, members, label=f"{batch_id}.{pkey}")
    review_records = exact_index(counter.get(rkey), idkey, members, label=f"{batch_id}.{rkey}")
    conflicts: list[Conflict] = []
    retirement_proposals: tuple[dict[str, Any], ...] = ()
    retirement_reviews: tuple[dict[str, Any], ...] = ()
    for member_id in members:
        source, review = producer_records[member_id], review_records[member_id]
        if source.get(hashkey) != hashes[member_id]:
            fail(f"{batch_id}/{member_id}: producer subject drift")
        if review.get(hashkey) != hashes[member_id]:
            fail(f"{batch_id}/{member_id}: review subject drift")
        locked_review = (
            state.n0_counter_reviews[member_id]
            if kind == "N0"
            else state.n1_counter_reviews[member_id]
        )
        if locked_review["producer_record_sha256"] != canonical_sha(source):
            fail(f"{batch_id}/{member_id}: counter did not lock the producer record")
        locked_fields = (
            (*N0_REVIEW_FIELDS, "recommendation")
            if kind == "N0"
            else (*N1_REVIEW_FIELDS, "recommendation")
        )
        expected_review_keys = {
            idkey,
            hashkey,
            "producer_record_sha256",
            *locked_fields,
        }
        if set(review) != expected_review_keys:
            fail(f"{batch_id}/{member_id}: counter review schema drift")
        if any(review.get(field) != locked_review[field] for field in locked_fields):
            fail(f"{batch_id}/{member_id}: counter literary judgment projection drift")
        if kind == "N0":
            row = state.coverage[member_id]
            status = row["inventory_status"]
            if source.get("inventory_status") != status:
                fail(f"{batch_id}/{member_id}: inventory status drift")
            expected_items = [value for value in row["item_ids"].split(";") if value]
            if source.get("item_ids") != expected_items:
                fail(f"{batch_id}/{member_id}: item_ids drift")
            for field in N0_PRODUCER_FIELDS:
                require_text(source, field, label=f"{batch_id}/{member_id}.producer")
            for field in N0_REVIEW_FIELDS:
                require_text(review, field, label=f"{batch_id}/{member_id}.review")
            if review.get("recommendation") != status:
                conflicts.append(Conflict(member_id, str(review.get("recommendation"))))
        else:
            if state.items[member_id]["research_status"] == "deprecated":
                fail(f"{batch_id}/{member_id}: deprecated active N1 member")
            for field in N1_PRODUCER_FIELDS:
                require_text(source, field, label=f"{batch_id}/{member_id}.producer")
            upstream = source.get("upstream_or_no_source")
            if not isinstance(upstream, dict):
                fail(f"{batch_id}/{member_id}: upstream finding is not an object")
            if upstream.get("disposition") not in pipeline.M2_N1_UPSTREAM_DISPOSITIONS:
                fail(f"{batch_id}/{member_id}: invalid source disposition")
            require_text(upstream, "rationale", label=f"{batch_id}/{member_id}.upstream")
            for field in N1_REVIEW_FIELDS:
                require_text(review, field, label=f"{batch_id}/{member_id}.review")
            if review.get("recommendation") != "accepted":
                conflicts.append(Conflict(member_id, str(review.get("recommendation"))))
            origins = state.origins.get(member_id, ())
            if not origins:
                fail(f"{batch_id}/{member_id}: no active Chinese source locator")
            if upstream["disposition"] == "supported-upstream" and not any(
                row["source_id"] != "SRC-LOCAL-CRITICAL" for row in origins
            ):
                fail(f"{batch_id}/{member_id}: supported source lacks non-local locator")
    if kind == "N1":
        retirement_proposals = tuple(
            row
            for row in state.retirement_proposals.values()
            if row["governing_batch_id"] == batch_id
        )
        retirement_reviews = tuple(
            state.retirement_reviews[row["item_id"]]
            for row in retirement_proposals
        )
        retirement_review_by_id = {
            row["item_id"]: row for row in retirement_reviews
        }
        proposal_index = exact_index(
            producer.get("retirement_proposals"),
            "item_id",
            tuple(row["item_id"] for row in retirement_proposals),
            label=f"{batch_id}.retirement_proposals",
        )
        review_index = exact_index(
            counter.get("retirement_reviews"),
            "item_id",
            tuple(row["item_id"] for row in retirement_reviews),
            label=f"{batch_id}.retirement_reviews",
        )
        for proposal in retirement_proposals:
            item_id = proposal["item_id"]
            if proposal_index[item_id] != proposal:
                fail(f"{batch_id}/{item_id}: retirement proposal projection drift")
            review = retirement_review_by_id[item_id]
            if review_index[item_id] != review:
                fail(f"{batch_id}/{item_id}: retirement review projection drift")
            if review["recommendation"] != "accepted":
                conflicts.append(
                    Conflict(f"retirement:{item_id}", review["recommendation"])
                )
    return LockedBatch(
        spec,
        kind,
        producer_path,
        counter_path,
        adjudication_path,
        producer,
        counter,
        sha(producer_path),
        sha(counter_path),
        members,
        producer_records,
        review_records,
        tuple(conflicts),
        retirement_proposals,
        retirement_reviews,
    )


def preflight_all(state: CandidateState) -> tuple[LockedBatch, ...]:
    validate_topology(state)
    batches = tuple(preflight_batch(spec, state) for spec in receipt_plan.BATCH_SPECS)
    seen_retired: dict[str, str] = {}
    for batch in batches:
        if len(batch.retirement_proposals) != len(batch.retirement_reviews):
            fail(f"{batch.spec.scope_id}: retirement chain cardinality drift")
        for proposal in batch.retirement_proposals:
            retired, target = proposal["item_id"], proposal["target_item_id"]
            if retired in seen_retired:
                fail(f"retired item {retired} appears in more than one package")
            seen_retired[retired] = target
    if seen_retired != state.retirement_targets:
        fail(
            "retirement chain differs from the final producer census: "
            f"missing={sorted(set(state.retirement_targets)-set(seen_retired))}; "
            f"extra={sorted(set(seen_retired)-set(state.retirement_targets))}"
        )
    return batches


def chain_rows(batches: Sequence[LockedBatch]) -> list[dict[str, Any]]:
    return [
        {
            "batch_id": batch.spec.scope_id,
            "kind": batch.kind,
            "producer_task_id": PRODUCER_TASK_ID,
            "counter_reviewer_task_id": COUNTER_TASK_ID,
            "adjudicator_task_id": ADJUDICATOR_TASK_ID,
            "producer_receipt_id": batch.spec.producer_receipt_id,
            "counter_receipt_id": batch.spec.counter_receipt_id,
            "adjudication_receipt_id": batch.spec.adjudication_receipt_id,
            "producer_output_sha256": batch.producer_sha,
            "counter_output_sha256": batch.counter_sha,
            "subject_sha256": batch.producer["subject_sha256"],
            "recall_projection_root_lock": batch.producer[
                "recall_projection_root_lock"
            ],
            "member_ids": list(batch.member_ids),
            "retirement_item_ids": [
                row["item_id"] for row in batch.retirement_proposals
            ],
        }
        for batch in batches
    ]


def aggregate_sha(batches: Sequence[LockedBatch]) -> str:
    return canonical_sha(chain_rows(batches))


def decision_template(batches: Sequence[LockedBatch]) -> dict[str, Any]:
    decisions: list[dict[str, Any]] = []
    for batch in batches:
        if not batch.conflicts:
            decisions.append(
                {
                    "batch_id": batch.spec.scope_id,
                    "decision": "accept-uncontested-recommendations",
                    "adjudicator_reading": None,
                    "remaining_uncertainty": None,
                }
            )
        else:
            decisions.append(
                {
                    "batch_id": batch.spec.scope_id,
                    "decision": "resolve-challenges",
                    "adjudicator_reading": None,
                    "remaining_uncertainty": None,
                    "member_decisions": [
                        {
                            "member_id": conflict.member_id,
                            "counter_recommendation": conflict.recommendation,
                            "disposition": None,
                            "challenge_disposition": None,
                            "rationale": None,
                            "remaining_uncertainty": None,
                        }
                        for conflict in batch.conflicts
                    ],
                }
            )
    return {
        "schema_version": 1,
        "decision_type": "m2-repair-adjudication-decisions",
        "adjudicator_task_id": ADJUDICATOR_TASK_ID,
        "chain_aggregate_sha256": aggregate_sha(batches),
        "batch_decisions": decisions,
    }


def validate_decisions(
    document: dict[str, Any], batches: Sequence[LockedBatch]
) -> dict[str, dict[str, Any]]:
    expected = {
        "schema_version": 1,
        "decision_type": "m2-repair-adjudication-decisions",
        "adjudicator_task_id": ADJUDICATOR_TASK_ID,
        "chain_aggregate_sha256": aggregate_sha(batches),
    }
    for field, value in expected.items():
        if document.get(field) != value:
            fail(f"decision input {field} does not lock the current chain")
    if set(document) != {*expected, "batch_decisions"}:
        fail("decision input root schema drift")
    expected_ids = tuple(batch.spec.scope_id for batch in batches)
    indexed = exact_index(
        document.get("batch_decisions"), "batch_id", expected_ids, label="batch_decisions"
    )
    by_id = {batch.spec.scope_id: batch for batch in batches}
    retirement_ids = {
        proposal["item_id"]
        for batch in batches
        for proposal in batch.retirement_proposals
    }
    for batch_id, decision in indexed.items():
        batch = by_id[batch_id]
        for field in ("adjudicator_reading", "remaining_uncertainty"):
            value = decision.get(field)
            if not isinstance(value, str) or not value.strip():
                fail(f"{batch_id}: root decision omits {field}")
            validate_literary(value, label=f"{batch_id}.decision.{field}")
        if "member_clarifications" in decision and batch.kind != "N1":
            fail(f"{batch_id}: member clarifications are only available to active N1 members")
        if not batch.conflicts:
            expected_fields = {
                "batch_id",
                "decision",
                "adjudicator_reading",
                "remaining_uncertainty",
            }
            if batch.kind == "N1" and "member_clarifications" in decision:
                expected_fields.add("member_clarifications")
            if set(decision) != expected_fields:
                fail(f"{batch_id}: uncontested decision schema drift")
            if decision.get("decision") != "accept-uncontested-recommendations":
                fail(f"{batch_id}: uncontested chain lacks explicit root acceptance")
            if "member_decisions" in decision:
                fail(f"{batch_id}: uncontested batch may not carry overrides")
            validate_member_clarifications(
                decision,
                batch,
                retirement_ids=retirement_ids,
                conflict_ids=(),
            )
            continue
        if decision.get("decision") != "resolve-challenges":
            fail(f"{batch_id}: disagreement requires resolve-challenges")
        expected_fields = {
            "batch_id",
            "decision",
            "adjudicator_reading",
            "remaining_uncertainty",
            "member_decisions",
        }
        if batch.kind == "N1" and "member_clarifications" in decision:
            expected_fields.add("member_clarifications")
        if set(decision) != expected_fields:
            fail(f"{batch_id}: challenged decision schema drift")
        conflict_ids = tuple(conflict.member_id for conflict in batch.conflicts)
        overrides = exact_index(
            decision.get("member_decisions"),
            "member_id",
            conflict_ids,
            label=f"{batch_id}.member_decisions",
        )
        conflict_by_id = {row.member_id: row for row in batch.conflicts}
        for member_id, override in overrides.items():
            if set(override) != {
                "member_id",
                "counter_recommendation",
                "disposition",
                "challenge_disposition",
                "rationale",
                "remaining_uncertainty",
            }:
                fail(f"{batch_id}/{member_id}: override schema drift")
            if override.get("counter_recommendation") != conflict_by_id[member_id].recommendation:
                fail(f"{batch_id}/{member_id}: recommendation lock mismatch")
            if override.get("disposition") != "accepted":
                fail(f"{batch_id}/{member_id}: unresolved/rework decision cannot assemble")
            for field in ("challenge_disposition", "rationale", "remaining_uncertainty"):
                value = require_text(
                    override, field, label=f"{batch_id}/{member_id}.override"
                )
                validate_literary(
                    value, label=f"{batch_id}/{member_id}.override.{field}"
                )
        validate_member_clarifications(
            decision,
            batch,
            retirement_ids=retirement_ids,
            conflict_ids=conflict_ids,
        )
        continue
    return indexed


def validate_member_clarifications(
    decision: dict[str, Any],
    batch: LockedBatch,
    *,
    retirement_ids: set[str],
    conflict_ids: Sequence[str],
) -> None:
    """Validate optional N1-only wording refinements without reopening findings."""
    if "member_clarifications" not in decision:
        return
    records = decision["member_clarifications"]
    if not isinstance(records, list):
        fail(f"{batch.spec.scope_id}.member_clarifications must be a list")
    seen: set[str] = set()
    active_ids = set(batch.member_ids)
    conflicted_ids = set(conflict_ids)
    for index, clarification in enumerate(records, 1):
        label = f"{batch.spec.scope_id}.member_clarifications[{index}]"
        if not isinstance(clarification, dict) or set(clarification) != {
            "member_id",
            "rationale",
            "remaining_uncertainty",
        }:
            fail(f"{label}: schema drift")
        member_id = clarification["member_id"]
        if not isinstance(member_id, str):
            fail(f"{label}: invalid member ID")
        if member_id in seen:
            fail(f"{label}: duplicate {member_id}")
        seen.add(member_id)
        if member_id in retirement_ids:
            fail(f"{label}: retirement ID may not receive an active-member clarification")
        if member_id not in active_ids:
            fail(f"{label}: unknown active N1 member {member_id}")
        if member_id in conflicted_ids:
            fail(f"{label}: conflict member_decisions and member_clarifications overlap")
        for field in ("rationale", "remaining_uncertainty"):
            value = require_text(clarification, field, label=label)
            validate_literary(value, label=f"{label}.{field}")


def overrides_for(decision: dict[str, Any]) -> dict[str, dict[str, Any]]:
    if decision.get("decision") != "resolve-challenges":
        return {}
    return {row["member_id"]: row for row in decision["member_decisions"]}


def clarifications_for(decision: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        row["member_id"]: row
        for row in decision.get("member_clarifications", ())
    }


def apply_override(
    member: dict[str, Any], override: dict[str, Any] | None
) -> dict[str, Any]:
    if override is None:
        return member
    result = dict(member)
    result["challenge_disposition"] = {
        "recorded_challenges": member["challenge_disposition"],
        "root_resolution": override["challenge_disposition"],
    }
    result["rationale"] = override["rationale"]
    result["remaining_uncertainty"] = override["remaining_uncertainty"]
    return result


def apply_member_clarification(
    member: dict[str, Any], clarification: dict[str, Any] | None
) -> dict[str, Any]:
    """Apply the sole two fields an active N1 clarification may refine."""
    if clarification is None:
        return member
    result = dict(member)
    result["rationale"] = clarification["rationale"]
    result["remaining_uncertainty"] = clarification["remaining_uncertainty"]
    return result


def n0_member(
    batch: LockedBatch, scope_id: str, override: dict[str, Any] | None
) -> dict[str, Any]:
    source, review = batch.producer_records[scope_id], batch.review_records[scope_id]
    return apply_override(
        {
            "scope_id": scope_id,
            "scope_subject_sha256": source["scope_subject_sha256"],
            "disposition": source["inventory_status"],
            "accepted_findings": {
                "findings": source["findings"],
                "inventory_basis": source["rationale"],
            },
            "challenge_disposition": {
                "recommendation": review["recommendation"],
                "counter_reading": review["counter_reading"],
            },
            "governed_boundary": {
                "candidate_boundaries": source["candidate_boundaries"],
                "exclusions": source["exclusions"],
            },
            "source_disposition": {
                "source_critical_sha256": source[
                    "source_critical_sha256"
                ],
                "counter_reading": review["counter_reading"],
            },
            "rationale": review["counter_reading"],
            "remaining_uncertainty": review["remaining_uncertainty"],
        },
        override,
    )


def n1_member(
    batch: LockedBatch,
    item_id: str,
    state: CandidateState,
    override: dict[str, Any] | None,
    clarification: dict[str, Any] | None,
) -> dict[str, Any]:
    source, review = batch.producer_records[item_id], batch.review_records[item_id]
    sources = [
        {"source_id": row["source_id"], "locator": row["locator"]}
        for row in state.origins[item_id]
    ]
    member: dict[str, Any] = {
        "item_id": item_id,
        "item_subject_sha256": source["item_subject_sha256"],
        "disposition": "accepted",
        "accepted_findings": {
            "morphology": source["morphology"],
            "morphology_rationale": source["morphology_rationale"],
            "novel_sense": source["novel_sense"],
        },
        "challenge_disposition": {
            "recommendation": review["recommendation"],
            "counter_reading": review["counter_reading"],
        },
        "governed_boundary": source["counterexamples"],
        "source_disposition": {
            "finding": source["upstream_or_no_source"],
            "registered_sources": sources,
            "counter_reading": review["counter_reading"],
        },
        "rationale": review["counter_reading"],
        "remaining_uncertainty": {
            "recorded_uncertainty": source["uncertainty_confidence"],
            "reviewed_limit": review["remaining_uncertainty"],
        },
    }
    if source.get("alignment_issue_ids"):
        member["alignment_issue_ids"] = source["alignment_issue_ids"]
    return apply_member_clarification(apply_override(member, override), clarification)


def retirement_member(
    proposal: dict[str, Any],
    review: dict[str, Any],
    override: dict[str, Any] | None,
) -> dict[str, Any]:
    return apply_override(
        {
            "item_id": proposal["item_id"],
            "target_item_id": proposal["target_item_id"],
            "proposal_sha256": review["proposal_sha256"],
            "disposition": "accepted",
            "accepted_findings": {
                "retirement_route": proposal["disposition"],
                "zh_form": proposal["zh_form"],
                "target_zh_form": proposal["target_zh_form"],
                "evidence": proposal["evidence"],
            },
            "challenge_disposition": {
                "recommendation": review["recommendation"],
                "evidence": review["evidence_challenge"],
                "boundary": review["boundary_challenge"],
                "historical_preservation": review[
                    "historical_preservation_challenge"
                ],
            },
            "governed_boundary": proposal["boundary"],
            "source_disposition": {
                "source_anchors": proposal["source_anchors"],
                "reviewed_evidence_limit": review["evidence_challenge"],
            },
            "rationale": review["rationale"],
            "remaining_uncertainty": {
                "historical_id_preservation": proposal[
                    "historical_id_preservation"
                ],
                "reviewed_limit": review["historical_preservation_challenge"],
            },
            "historical_id_preservation": proposal[
                "historical_id_preservation"
            ],
        },
        override,
    )


def assemble(
    batch: LockedBatch, decision: dict[str, Any], state: CandidateState
) -> dict[str, Any]:
    overrides = overrides_for(decision)
    clarifications = clarifications_for(decision)
    payload: dict[str, Any] = {
        "schema_version": 1,
        "stage": "M2",
        "batch_id": batch.spec.scope_id,
        "producer_receipt_id": batch.spec.producer_receipt_id,
        "review_receipt_id": batch.spec.counter_receipt_id,
        "adjudication_receipt_id": batch.spec.adjudication_receipt_id,
        "adjudicator_task_id": ADJUDICATOR_TASK_ID,
        "review_output_sha256": batch.counter_sha,
        "subject_sha256": batch.producer["subject_sha256"],
        "recall_projection_root_lock": batch.producer[
            "recall_projection_root_lock"
        ],
        "disposition": "accepted",
        "adjudicator_reading": decision["adjudicator_reading"],
        "batch_remaining_uncertainty": decision["remaining_uncertainty"],
    }
    if batch.kind == "N0":
        payload["dossier_type"] = "m2-n0-inventory-adjudication"
        payload["scope_adjudications"] = [
            n0_member(batch, member_id, overrides.get(member_id))
            for member_id in batch.member_ids
        ]
        return payload
    payload["dossier_type"] = "m2-n1-research-adjudication"
    payload.update(
        morphology_ledger_path=batch.producer["morphology_ledger_path"],
        morphology_ledger_sha256=batch.producer["morphology_ledger_sha256"],
    )
    payload["item_adjudications"] = [
        n1_member(
            batch,
            member_id,
            state,
            overrides.get(member_id),
            clarifications.get(member_id),
        )
        for member_id in batch.member_ids
    ]
    retirements = [
        retirement_member(
            proposal,
            review,
            overrides.get(f"retirement:{proposal['item_id']}"),
        )
        for proposal, review in zip(
            batch.retirement_proposals, batch.retirement_reviews, strict=True
        )
    ]
    payload["retirement_adjudications"] = retirements
    return payload


def validate_member(
    batch: LockedBatch, member: dict[str, Any], state: CandidateState
) -> None:
    member_id = member.get("scope_id", member.get("item_id", "merge"))
    label = f"{batch.spec.scope_id}/{member_id}"
    fields = (
        "accepted_findings",
        "challenge_disposition",
        "governed_boundary",
        "source_disposition",
        "rationale",
        "remaining_uncertainty",
    )
    for field in fields:
        if field not in member:
            fail(f"{label}: missing {field}")
        validate_literary(member[field], label=f"{label}.{field}")
    if batch.kind == "N1":
        item_id = member["item_id"]
        anchor = state.items[item_id]["context_anchor"]
        evidence_text = json.dumps(
            {
                "accepted": member["accepted_findings"],
                "boundary": member["governed_boundary"],
                "sources": member["source_disposition"],
            },
            ensure_ascii=False,
        )
        locators = {row["locator"] for row in state.origins[item_id]}
        if anchor not in evidence_text and anchor not in locators:
            fail(f"{label}: governed Chinese anchor {anchor} is absent")
        if not member["source_disposition"]["registered_sources"]:
            fail(f"{label}: source disposition has no locator")


def validate_outputs(
    batches: Sequence[LockedBatch],
    payloads: Sequence[tuple[LockedBatch, dict[str, Any]]],
    state: CandidateState,
) -> None:
    if len(payloads) != BATCH_COUNT:
        fail(f"output set must contain exactly {BATCH_COUNT} dossiers")
    if {batch.adjudication_path for batch, _ in payloads} != {
        batch.adjudication_path for batch in batches
    }:
        fail("adjudication target set is not exact")
    retirement_count = 0
    for batch, payload in payloads:
        expected = {
            "batch_id": batch.spec.scope_id,
            "producer_receipt_id": batch.spec.producer_receipt_id,
            "review_receipt_id": batch.spec.counter_receipt_id,
            "adjudication_receipt_id": batch.spec.adjudication_receipt_id,
            "adjudicator_task_id": ADJUDICATOR_TASK_ID,
            "review_output_sha256": batch.counter_sha,
            "subject_sha256": batch.producer["subject_sha256"],
            "recall_projection_root_lock": batch.producer[
                "recall_projection_root_lock"
            ],
            "disposition": "accepted",
        }
        if batch.kind == "N1":
            expected.update(
                morphology_ledger_path=batch.producer["morphology_ledger_path"],
                morphology_ledger_sha256=batch.producer["morphology_ledger_sha256"],
            )
        for field, value in expected.items():
            if payload.get(field) != value:
                fail(f"{batch.spec.scope_id}: output {field} lock drift")
        for field in ("adjudicator_reading", "batch_remaining_uncertainty"):
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip():
                fail(f"{batch.spec.scope_id}: output omits {field}")
            validate_literary(
                value, label=f"{batch.spec.scope_id}.{field}"
            )
        key = "scope_adjudications" if batch.kind == "N0" else "item_adjudications"
        idkey = "scope_id" if batch.kind == "N0" else "item_id"
        indexed = exact_index(payload.get(key), idkey, batch.member_ids, label=f"{batch.spec.scope_id}.{key}")
        for member_id in batch.member_ids:
            member = indexed[member_id]
            validate_member(batch, member, state)
        if batch.kind == "N1":
            expected_retirement_ids = tuple(
                row["item_id"] for row in batch.retirement_proposals
            )
            retirement_index = exact_index(
                payload.get("retirement_adjudications"),
                "item_id",
                expected_retirement_ids,
                label=f"{batch.spec.scope_id}.retirement_adjudications",
            )
            review_by_id = {
                row["item_id"]: row for row in batch.retirement_reviews
            }
            proposal_by_id = {
                row["item_id"]: row for row in batch.retirement_proposals
            }
            for item_id in expected_retirement_ids:
                retirement = retirement_index[item_id]
                proposal = proposal_by_id[item_id]
                review = review_by_id[item_id]
                if (
                    retirement.get("target_item_id")
                    != proposal["target_item_id"]
                    or retirement.get("proposal_sha256")
                    != review["proposal_sha256"]
                    or retirement.get("disposition") != "accepted"
                ):
                    fail(
                        f"{batch.spec.scope_id}/{item_id}: retirement adjudication lock drift"
                    )
                for field in (
                    "accepted_findings",
                    "challenge_disposition",
                    "governed_boundary",
                    "source_disposition",
                    "rationale",
                    "remaining_uncertainty",
                    "historical_id_preservation",
                ):
                    if field not in retirement:
                        fail(
                            f"{batch.spec.scope_id}/{item_id}: retirement adjudication omits {field}"
                        )
                    validate_literary(
                        retirement[field],
                        label=(
                            f"{batch.spec.scope_id}.retirement_adjudications"
                            f"[{item_id}].{field}"
                        ),
                    )
                retirement_count += 1

    if retirement_count != len(state.retirement_targets):
        fail(
            "output set must contain exactly "
            f"{len(state.retirement_targets)} retirement adjudications"
        )

    # Repetition is not a structural defect: distinct records may legitimately
    # reach the same uncertainty or disposition.  Literary adequacy belongs to
    # the producer/counter/adjudicator chain, while this assembler verifies only
    # coverage, identity, hashes, and explicit decisions.


def render(payload: dict[str, Any]) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def atomic_commit(
    payloads: Sequence[tuple[LockedBatch, dict[str, Any]]]
) -> list[dict[str, Any]]:
    targets = [batch.adjudication_path for batch, _ in payloads]
    if any(
        path.parent != BATCH_DIR or not path.name.endswith(".adjudication.json")
        for path in targets
    ):
        fail("refusing a target outside the exact adjudication set")
    staging = Path(tempfile.mkdtemp(prefix=".m2-adjudications-", dir=BATCH_DIR))
    staged: dict[Path, Path] = {}
    backups: dict[Path, Path] = {}
    absent: set[Path] = set()
    replaced: list[Path] = []
    try:
        for index, ((batch, payload), target) in enumerate(
            zip(payloads, targets, strict=True)
        ):
            if sha(batch.producer_path) != batch.producer_sha:
                fail(f"producer changed after preflight: {batch.spec.scope_id}")
            if sha(batch.counter_path) != batch.counter_sha:
                fail(f"counter-review changed after preflight: {batch.spec.scope_id}")
            data = render(payload)
            candidate = staging / f"{index:03d}.new.json"
            with candidate.open("wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            if load_json(candidate) != payload or sha(candidate) != sha_bytes(data):
                fail(f"staged readback failed: {batch.spec.scope_id}")
            staged[target] = candidate
            if target.exists():
                backup = staging / f"{index:03d}.old.json"
                shutil.copyfile(target, backup)
                backups[target] = backup
            else:
                absent.add(target)
        # Close the preflight-to-commit race for all locked inputs before the
        # first durable target is replaced.
        for batch, _ in payloads:
            if sha(batch.producer_path) != batch.producer_sha:
                fail(f"producer changed before commit: {batch.spec.scope_id}")
            if sha(batch.counter_path) != batch.counter_sha:
                fail(f"counter-review changed before commit: {batch.spec.scope_id}")
        for target in targets:
            os.replace(staged[target], target)
            replaced.append(target)
        for batch, payload in payloads:
            if load_json(batch.adjudication_path) != payload:
                fail(f"post-commit readback failed: {batch.spec.scope_id}")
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
                "commit failed and rollback was incomplete: " + "; ".join(rollback_errors)
            )
        raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return [
        {
            "batch_id": batch.spec.scope_id,
            "member_count": len(batch.member_ids),
            "output_path": batch.adjudication_path.relative_to(ROOT).as_posix(),
            "output_sha256": sha(batch.adjudication_path),
        }
        for batch, _ in payloads
    ]


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decisions", type=Path, default=DEFAULT_DECISION_PATH)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight-only", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    state = load_candidate()
    batches = preflight_all(state)
    aggregate = aggregate_sha(batches)
    if args.preflight_only:
        print(
            json.dumps(
                {
                    "mode": "preflight-only",
                    "batch_count": len(batches),
                    "n0_batch_count": sum(batch.kind == "N0" for batch in batches),
                    "n1_batch_count": sum(batch.kind == "N1" for batch in batches),
                    "n0_member_count": sum(
                        len(batch.member_ids) for batch in batches if batch.kind == "N0"
                    ),
                    "n1_member_count": sum(
                        len(batch.member_ids) for batch in batches if batch.kind == "N1"
                    ),
                    "retirement_member_count": sum(
                        len(batch.retirement_proposals) for batch in batches
                    ),
                    "chain_aggregate_sha256": aggregate,
                    "conflict_count": sum(len(batch.conflicts) for batch in batches),
                    "decision_template": decision_template(batches),
                    "durable_writes": 0,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    decisions = validate_decisions(load_json(args.decisions), batches)
    payloads = [
        (batch, assemble(batch, decisions[batch.spec.scope_id], state))
        for batch in batches
    ]
    validate_outputs(batches, payloads, state)
    if args.dry_run:
        print(
            json.dumps(
                {
                    "mode": "dry-run",
                    "batch_count": len(payloads),
                    "n0_member_count": sum(
                        len(batch.member_ids) for batch, _ in payloads if batch.kind == "N0"
                    ),
                    "n1_member_count": sum(
                        len(batch.member_ids) for batch, _ in payloads if batch.kind == "N1"
                    ),
                    "retirement_member_count": sum(
                        len(batch.retirement_proposals) for batch, _ in payloads
                    ),
                    "chain_aggregate_sha256": aggregate,
                    "durable_writes": 0,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    written = atomic_commit(payloads)
    print(
        json.dumps(
            {
                "mode": "committed",
                "written_count": len(written),
                "chain_aggregate_sha256": aggregate,
                "artifacts": written,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
