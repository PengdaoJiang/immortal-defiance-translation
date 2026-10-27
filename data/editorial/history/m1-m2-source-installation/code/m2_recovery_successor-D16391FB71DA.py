"""Validate the bounded M0 transition over the immutable M2 continuation.

This module grants no literary acceptance and writes no project artifacts.
It reconstructs the exact prior registry bytes, verifies the accepted M0
chain, and exposes an in-memory composite authority to the existing recovery
validator. The old diagnostic, M1 authority and incident remain untouched.
"""

from __future__ import annotations

import copy
import csv
import io
import json
from typing import Any


def restore_registry_bytes(raw: bytes, transition: dict[str, Any]) -> bytes:
    """Reverse only explicitly recorded lifecycle changes and appended rows."""
    lines = raw.splitlines(keepends=True)
    columns = next(csv.reader([lines[0].decode("utf-8").rstrip("\r\n")], delimiter="\t"))
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    appended = transition["appended_rows"]
    changes = {row["receipt_id"]: row for row in transition["lifecycle_changes"]}
    if len(changes) != 3 or len(appended) != 3:
        raise ValueError("successor must describe exactly three lifecycle and three appended rows")
    if len(rows) != transition["after_row_count"] or rows[-3:] != appended:
        raise ValueError("successor registry append boundary differs")
    if transition["before_row_count"] != len(rows) - 3:
        raise ValueError("successor registry predecessor census differs")
    seen: set[str] = set()
    restored = [lines[0]]
    for line, row in zip(lines[1:-3], rows[:-3], strict=True):
        change = changes.get(row["receipt_id"])
        if change:
            seen.add(row["receipt_id"])
            if set(change) != {"receipt_id", "before", "after"}:
                raise ValueError("successor lifecycle schema differs")
            if any(set(change[key]) != {"status", "notes"} for key in ("before", "after")):
                raise ValueError("successor lifecycle attempts a provenance change")
            if {key: row[key] for key in ("status", "notes")} != change["after"]:
                raise ValueError("successor lifecycle current values differ")
            if change["after"]["status"] != "stale":
                raise ValueError("successor only authorizes the declared stale transition")
            row = {**row, **change["before"]}
            ending = "\r\n" if line.endswith(b"\r\n") else "\n"
            stream = io.StringIO(newline="")
            writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t", lineterminator=ending)
            writer.writerow(row)
            line = stream.getvalue().encode("utf-8")
        restored.append(line)
    if seen != set(changes):
        raise ValueError("successor lifecycle row missing")
    return b"".join(restored)


def composite_authority(p: Any, path: Any, receipts: dict[str, Any], gate: dict[str, Any]) -> dict[str, Any]:
    if path.resolve() != p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH.resolve():
        raise p.PipelineError("M2 recovery successor path differs")
    if p.sha256_bytes(path.read_bytes()) != p.M2_RECOVERY_ROUTE_SUCCESSOR_SHA256:
        raise p.PipelineError("M2 recovery successor manifest hash has drifted")
    successor = p.load_json(path)
    prior_path = p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH
    if successor["predecessor"] != {
        "path": prior_path.relative_to(p.ROOT).as_posix(),
        "sha256": p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256,
    } or p.sha256_bytes(prior_path.read_bytes()) != p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_SHA256:
        raise p.PipelineError("M2 recovery successor predecessor has drifted")
    if successor["successor_id"] != p.M2_RECOVERY_ROUTE_SUCCESSOR_ID or successor["schema_version"] != 1:
        raise p.PipelineError("M2 recovery successor identity differs")
    prior = p.load_json(prior_path)
    current = successor["current_governance_prestate"]
    for key, actual in (("task_receipts", p.TASK_RECEIPTS_PATH), ("gate", p.GATE_PATH), ("m2_snapshot", p.M2_NOMENCLATURE_SNAPSHOT_PATH)):
        raw = actual.read_bytes()
        if current[key] != {"path": actual.relative_to(p.ROOT).as_posix(), "length": len(raw), "sha256": p.sha256_bytes(raw)}:
            raise p.PipelineError(f"M2 recovery successor current boundary has drifted: {key}")
    if current["m2_snapshot"] != prior["current_governance_prestate"]["m2_snapshot"]:
        raise p.PipelineError("M2 recovery successor changes historical snapshot")
    try:
        restored = restore_registry_bytes(p.TASK_RECEIPTS_PATH.read_bytes(), successor["registry_transition"])
    except (KeyError, ValueError) as exc:
        raise p.PipelineError(str(exc)) from exc
    old_registry = prior["current_governance_prestate"]["task_receipts"]
    if len(restored) != old_registry["length"] or p.sha256_bytes(restored) != old_registry["sha256"]:
        raise p.PipelineError("M2 recovery successor contains undeclared historical registry changes")

    authority = successor["m0_authority"]
    for locked in authority["locked_files"]:
        actual = p.ROOT / locked["path"]
        if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != locked["sha256"]:
            raise p.PipelineError(f"M2 recovery successor M0 evidence has drifted: {locked['path']}")
    if not receipts.get("valid"):
        raise p.PipelineError("M2 recovery successor requires a valid receipt registry")
    chain = [receipts["by_id"].get(rid) for rid in authority["receipt_ids"]]
    if any(row is None for row in chain) or len(chain) != 3:
        raise p.PipelineError("M2 recovery successor M0 chain is missing")
    producer, review, adjudicator = chain
    if ([row["role"] for row in chain] != ["producer", "counter-reviewer", "adjudicator"]
        or [row["status"] for row in chain] != ["completed", "completed", "accepted"]
        or any(row["stage"] != "M0" or row["scope_id"] != "PROJECT" for row in chain)
        or len({row["task_id"] for row in chain}) != 3
        or producer["input_sha256"] != authority["subject_sha256"]
        or review["review_of_receipt_id"] != producer["receipt_id"]
        or review["input_sha256"] != producer["output_sha256"]
        or adjudicator["review_of_receipt_id"] != review["receipt_id"]
        or adjudicator["input_sha256"] != review["output_sha256"]):
        raise p.PipelineError("M2 recovery successor accepted M0 chain differs")
    actual_old_locks = gate["artifact_locks"]["full_text_alignment_completed"]
    expected_old_locks = [{"path": row["path"], "sha256": row["from_sha256"]}
                          for row in prior["m1_relock_authority"]["artifact_lock_transitions"]]
    if actual_old_locks != expected_old_locks:
        raise p.PipelineError("M2 recovery successor silently relocks M1")
    composite = copy.deepcopy(prior)
    composite["current_governance_prestate"] = current
    return composite


if __name__ == "__main__":
    import novel_pipeline as pipeline

    *_, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    report = pipeline.validate_nomenclature(corpus, critical_sha)
    state = pipeline._resolve_m2_repair_prestate(
        report, critical_sha, corpus=corpus,
        accidental_prewrite_recovery_manifest=pipeline.M2_RECOVERY_ROUTE_SUCCESSOR_PATH,
    )
    print(json.dumps({"valid": True, "literary_acceptance": False,
                      "registry_rows": len(state["receipts"]["by_id"]),
                      "historical_error_count": len(report["errors"]),
                      "m1_relock_pending": True}, ensure_ascii=False, indent=2))
