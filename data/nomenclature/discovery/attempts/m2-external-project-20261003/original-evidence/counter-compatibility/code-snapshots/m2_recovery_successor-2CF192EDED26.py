"""Validate bounded M0 and accepted M1 source deltas over immutable M2 history.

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


def restore_registry_bytes(raw: bytes, transition: dict[str, Any], *, expected_count: int = 3,
                           expected_stage: str | None = None) -> bytes:
    """Reverse only explicitly recorded lifecycle changes and appended rows."""
    lines = raw.splitlines(keepends=True)
    columns = next(csv.reader([lines[0].decode("utf-8").rstrip("\r\n")], delimiter="\t"))
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    appended = transition["appended_rows"]
    changes = {row["receipt_id"]: row for row in transition["lifecycle_changes"]}
    if (len(changes) != expected_count or len(transition["lifecycle_changes"]) != expected_count
        or len(appended) != expected_count):
        raise ValueError("successor must describe exactly three lifecycle and three appended rows"
                         if expected_count == 3 else "successor must describe exactly 546 lifecycle and appended rows")
    if len(rows) != transition["after_row_count"] or rows[-expected_count:] != appended:
        raise ValueError("successor registry append boundary differs")
    if transition["before_row_count"] != len(rows) - expected_count:
        raise ValueError("successor registry predecessor census differs")
    if expected_stage is not None and any(row["stage"] != expected_stage for row in appended):
        raise ValueError("successor appended stage differs")
    seen: set[str] = set()
    restored = [lines[0]]
    for line, row in zip(lines[1:-expected_count], rows[:-expected_count], strict=True):
        change = changes.get(row["receipt_id"])
        if change:
            if expected_stage is not None and row["stage"] != expected_stage:
                raise ValueError("successor lifecycle stage differs")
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


def m0_operational_compatibility(p: Any, audit: dict[str, Any] | None,
                                receipts: dict[str, Any]) -> dict[str, Any]:
    """Bind one exact current foundation to unchanged accepted v6 evidence.

    This is technical inheritance, not acceptance of a new literary subject.
    The old schema bytes are unavailable; digest attribution is labelled as such.
    """
    path = p.M0_OPERATIONAL_COMPATIBILITY_PATH
    if path.resolve() != (p.ROOT / 'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json').resolve():
        raise p.PipelineError('M0 operational compatibility path differs')
    if not path.is_file() or p.sha256_bytes(path.read_bytes()) != p.M0_OPERATIONAL_COMPATIBILITY_SHA256:
        raise p.PipelineError('M0 operational compatibility evidence hash has drifted or is missing')
    evidence = p.load_json(path)
    if evidence['schema_version'] != 1 or evidence['compatibility_id'] != 'M0-OPERATIONAL-COMPATIBILITY-20261003':
        raise p.PipelineError('M0 operational compatibility identity differs')
    for locked in evidence['current_files']:
        actual = p.ROOT / locked['path']
        if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != locked['sha256']:
            raise p.PipelineError(f"M0 operational compatibility current file has drifted: {locked['path']}")
    for ref, actual in (
        (evidence['predecessor'], p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH),
        (evidence['continuation'], p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH),
        (evidence['incident'], p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH),
    ):
        if (ref['path'] != actual.relative_to(p.ROOT).as_posix()
            or not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != ref['sha256']):
            raise p.PipelineError('M0 operational compatibility historical evidence has drifted')
    prior = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    authority = prior['m0_authority']
    changes = {row['path']: row for row in evidence['known_operational_deltas']}
    if set(changes) != {'data/governance/schema.md', 'docs/workflow/route-revision-20260919.md'}:
        raise p.PipelineError('M0 operational compatibility extends the known delta boundary')
    seen = set()
    for locked in authority['locked_files']:
        actual = p.ROOT / locked['path']
        expected = locked['sha256']
        if locked['path'] in changes:
            change = changes[locked['path']]
            if expected != change['historical_sha256']:
                raise p.PipelineError('M0 operational compatibility historical lock differs')
            expected = change['current_sha256']
            seen.add(locked['path'])
        if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != expected:
            raise p.PipelineError(f"M0 operational compatibility M0 evidence has drifted: {locked['path']}")
    if seen != set(changes):
        raise p.PipelineError('M0 operational compatibility historical delta missing')
    if audit is None:
        config = p.load_config()
        raw, source_text, lines, stats = p.read_and_validate_baseline(config)
        del raw, source_text
        records, patch_log = p.apply_patches(lines, config)
        corpus = p.segment_corpus(records, lines, config)
        text = '\r\n'.join(row.text for row in records) + '\r\n'
        audit = p.build_audit(stats, text.encode('utf-8'), text, corpus, patch_log)
    payload = p.m0_foundation_payload(audit)
    current_subject = p.canonical_payload_sha256(payload)
    foundation = evidence['foundation']
    if current_subject != foundation['current_subject_sha256'] or payload != foundation['current_payload']:
        raise p.PipelineError('M0 operational compatibility current foundation has drifted')
    stable = {key: value for key, value in payload.items() if key != 'receipt_contract_sha256'}
    if p.canonical_payload_sha256(stable) != foundation['stable_projection_sha256']:
        raise p.PipelineError('M0 operational compatibility stable foundation has drifted')
    attributed = {**payload, 'receipt_contract_sha256': changes['data/governance/schema.md']['historical_sha256']}
    old_subject = authority['subject_sha256']
    if old_subject != foundation['accepted_historical_subject_sha256'] or p.canonical_payload_sha256(attributed) != old_subject:
        raise p.PipelineError('M0 operational compatibility digest attribution differs')
    historical = p.resolve_accepted_receipt_scope(receipts, stage='M0', scope_id='PROJECT', subject_sha256=old_subject)
    if not historical['valid']:
        raise p.PipelineError('M0 operational compatibility accepted M0 chain differs: ' + '; '.join(historical['errors']))
    # Exact original rows also protect task IDs, provenance, dates, notes and edges.
    for row in prior['registry_transition']['appended_rows']:
        actual_row = receipts['by_id'].get(row['receipt_id'], {})
        if {key: actual_row.get(key) for key in p.TASK_RECEIPT_HEADER} != row:
            raise p.PipelineError('M0 operational compatibility accepted M0 chain differs')
    if (authority['receipt_ids'] != [row['receipt_id'] for row in prior['registry_transition']['appended_rows']]
        or historical['adjudication_receipt_id'] != authority['receipt_ids'][2]):
        raise p.PipelineError('M0 operational compatibility accepted M0 chain differs')
    return {**historical,
            'binding': 'inherited-v6-with-fixed-operational-compatibility',
            'current_subject_sha256': current_subject,
            'accepted_historical_subject_sha256': old_subject,
            'compatibility_path': path.relative_to(p.ROOT).as_posix(),
            'compatibility_sha256': p.M0_OPERATIONAL_COMPATIBILITY_SHA256,
            'new_literary_acceptance': False,
            'historical_schema_bytes_recovered': False,
            'receipt_input_rewritten': False}


def _route_authority(p: Any, path: Any, receipts: dict[str, Any], gate: dict[str, Any],
                     *, boundary: dict[str, bytes] | None = None) -> dict[str, Any]:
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
        raw = boundary[key] if boundary is not None else actual.read_bytes()
        if current[key] != {"path": actual.relative_to(p.ROOT).as_posix(), "length": len(raw), "sha256": p.sha256_bytes(raw)}:
            raise p.PipelineError(f"M2 recovery successor current boundary has drifted: {key}")
    if current["m2_snapshot"] != prior["current_governance_prestate"]["m2_snapshot"]:
        raise p.PipelineError("M2 recovery successor changes historical snapshot")
    try:
        restored = restore_registry_bytes(boundary["task_receipts"] if boundary is not None else p.TASK_RECEIPTS_PATH.read_bytes(), successor["registry_transition"])
    except (KeyError, ValueError) as exc:
        raise p.PipelineError(str(exc)) from exc
    old_registry = prior["current_governance_prestate"]["task_receipts"]
    if len(restored) != old_registry["length"] or p.sha256_bytes(restored) != old_registry["sha256"]:
        raise p.PipelineError("M2 recovery successor contains undeclared historical registry changes")

    authority = successor["m0_authority"]
    operational_drift = False
    for locked in authority["locked_files"]:
        actual = p.ROOT / locked["path"]
        if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != locked["sha256"]:
            if locked["path"] in {"data/governance/schema.md", "docs/workflow/route-revision-20260919.md"}:
                operational_drift = True
            else:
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
    if operational_drift:
        m0_operational_compatibility(p, None, receipts)
    actual_old_locks = gate["artifact_locks"]["full_text_alignment_completed"]
    expected_old_locks = [{"path": row["path"], "sha256": row["from_sha256"]}
                          for row in prior["m1_relock_authority"]["artifact_lock_transitions"]]
    if actual_old_locks != expected_old_locks:
        raise p.PipelineError("M2 recovery successor silently relocks M1")
    composite = copy.deepcopy(prior)
    composite["current_governance_prestate"] = current
    return composite


def post_m1_authority(p: Any, path: Any, receipts: dict[str, Any], gate: dict[str, Any]) -> dict[str, Any]:
    """Compose one accepted source delta without accepting any M2 judgment."""
    if path.resolve() != p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve():
        raise p.PipelineError("M2 post-M1 successor path differs")
    if not path.is_file() or p.sha256_bytes(path.read_bytes()) != p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_SHA256:
        raise p.PipelineError("M2 post-M1 successor manifest hash has drifted")
    evidence = p.load_json(path)
    if (evidence["schema_version"] != 1
        or evidence["successor_id"] != p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_ID
        or evidence["new_literary_acceptance"] is not False):
        raise p.PipelineError("M2 post-M1 successor identity differs")

    def checked_bytes(ref: dict[str, Any], expected_path: Any) -> bytes:
        if ref["path"] != expected_path.relative_to(p.ROOT).as_posix():
            raise p.PipelineError("M2 post-M1 evidence path differs")
        if not expected_path.is_file():
            raise p.PipelineError("M2 post-M1 evidence is missing: " + ref["path"])
        raw = expected_path.read_bytes()
        if ref != {"path": ref["path"], "length": len(raw), "sha256": p.sha256_bytes(raw)}:
            raise p.PipelineError("M2 post-M1 evidence has drifted: " + ref["path"])
        return raw

    checked_bytes(evidence["predecessor"], p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    if evidence["predecessor"]["sha256"] != p.M2_RECOVERY_ROUTE_SUCCESSOR_SHA256:
        raise p.PipelineError("M2 post-M1 predecessor hash differs")
    route = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    merge_root = p.ROOT / "build/cli-construction/root-m1-merge-20261003-a"
    plan_raw = checked_bytes(evidence["merge_plan"], merge_root / "merge-plan.json")
    if p.sha256_bytes(plan_raw) != "52D0E4482E11A2D2F31846AFCF46A1B11DB064394DA94615CFD2A8DB059C1692":
        raise p.PipelineError("M2 post-M1 merge authority differs")
    plan = json.loads(plan_raw)
    result = json.loads(checked_bytes(evidence["formal_result"], merge_root / "formal-result.json"))
    if (result["merge_plan_sha256"] != evidence["merge_plan"]["sha256"]
        or result["critical_sha256"] != plan["critical"]
        or result["M0"] != "accepted" or result["M1"] != "accepted"
        or result["M2_promoted"] is not False
        or result["baseline_and_M2_inputs_unchanged"] is not True):
        raise p.PipelineError("M2 post-M1 formal result differs")
    # The locked plan supplies all accepted M1 artifact hashes, including the
    # real identity binding and the readable P/C/A chain. Source code and tests
    # are deliberately excluded here: this patch replaces their operational bytes.
    for target in plan["targets"]:
        if target["path"].startswith("data/"):
            actual = p.ROOT / target["path"]
            if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != target["after"]:
                raise p.PipelineError("M2 post-M1 accepted artifact has drifted: " + target["path"])
    for relative, expected in plan["protected"].items():
        actual = p.ROOT / relative
        if not actual.is_file() or p.sha256_bytes(actual.read_bytes()) != expected:
            raise p.PipelineError("M2 post-M1 protected artifact has drifted: " + relative)

    current = evidence["current_governance_prestate"]
    boundary = {key: checked_bytes(current[key], actual) for key, actual in (
        ("task_receipts", p.TASK_RECEIPTS_PATH), ("gate", p.GATE_PATH),
        ("m2_snapshot", p.M2_NOMENCLATURE_SNAPSHOT_PATH))}
    if gate != json.loads(boundary["gate"]):
        raise p.PipelineError("M2 post-M1 current gate differs")
    if current["m2_snapshot"] != route["current_governance_prestate"]["m2_snapshot"]:
        raise p.PipelineError("M2 post-M1 changes historical snapshot")
    if not receipts.get("valid"):
        raise p.PipelineError("M2 post-M1 requires a valid receipt registry")
    raw_rows = list(csv.DictReader(io.StringIO(boundary["task_receipts"].decode("utf-8")), delimiter="\t"))
    if (set(receipts["by_id"]) != {row["receipt_id"] for row in raw_rows}
        or any({key: receipts["by_id"][row["receipt_id"]].get(key) for key in p.TASK_RECEIPT_HEADER} != row for row in raw_rows)):
        raise p.PipelineError("M2 post-M1 receipt identity or lock differs")
    transition = evidence["registry_transition"]
    if transition["before_row_count"] != 1737 or transition["after_row_count"] != 2283:
        raise p.PipelineError("M2 post-M1 registry census differs")
    try:
        restored = restore_registry_bytes(boundary["task_receipts"], transition, expected_count=546, expected_stage="M1")
    except (KeyError, ValueError) as exc:
        raise p.PipelineError(str(exc)) from exc
    old_registry = route["current_governance_prestate"]["task_receipts"]
    if (len(restored) != old_registry["length"] or p.sha256_bytes(restored) != old_registry["sha256"]
        or plan["registry_before"] != old_registry["sha256"]
        or plan["registry_after"] != current["task_receipts"]["sha256"]):
        raise p.PipelineError("M2 post-M1 contains undeclared historical registry changes")
    old_gate_raw = checked_bytes(evidence["before_gate"], merge_root / "before/data/editorial/gate.json")
    if evidence["before_gate"]["sha256"] != route["current_governance_prestate"]["gate"]["sha256"]:
        raise p.PipelineError("M2 post-M1 historical gate differs")
    old_gate = json.loads(old_gate_raw)
    expected_gate = copy.deepcopy(old_gate)
    expected_gate["artifact_locks"]["full_text_alignment_completed"] = gate["artifact_locks"]["full_text_alignment_completed"]
    expected_gate["notes"] = gate["notes"]
    if gate != expected_gate:
        raise p.PipelineError("M2 post-M1 changes unrelated gate authority")
    inherited = _route_authority(p, p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH, receipts, old_gate,
                                 boundary={"task_receipts": restored, "gate": old_gate_raw, "m2_snapshot": boundary["m2_snapshot"]})
    historical_transition = inherited["critical_transition"]
    historical_authority = p.ROOT / historical_transition["authority_path"]
    if (evidence["historical_critical_transition"] != historical_transition
        or not historical_authority.is_file()
        or p.sha256_bytes(historical_authority.read_bytes()) != historical_transition["authority_sha256"]):
        raise p.PipelineError("M2 post-M1 historical source authority differs")
    expected_transition = {**historical_transition, "to_sha256": plan["critical"],
                           "authority_path": evidence["merge_plan"]["path"], "authority_sha256": evidence["merge_plan"]["sha256"]}
    if evidence["critical_transition"] != expected_transition:
        raise p.PipelineError("M2 post-M1 source authority differs")
    m1 = evidence["m1_relock_authority"]
    expected_locks = [{"path": row["path"], "from_sha256": row["sha256"], "to_sha256": row["sha256"]}
                      for row in gate["artifact_locks"]["full_text_alignment_completed"]]
    if m1["artifact_lock_transitions"] != expected_locks or m1["allowed_active_lock_drift"] != []:
        raise p.PipelineError("M2 post-M1 accepted M1 locks differ")
    if set(m1["stale_predecessor_receipt_ids"]) != {row["receipt_id"] for row in transition["lifecycle_changes"]}:
        raise p.PipelineError("M2 post-M1 stale M1 lifecycle membership differs")
    chains = m1["accepted_batch_chains"]
    if ({rid for chain in chains for rid in chain["receipt_ids"]}
        != {row["receipt_id"] for row in transition["appended_rows"]}):
        raise p.PipelineError("M2 post-M1 accepted M1 chain membership differs")
    composite = copy.deepcopy(inherited)
    for field in ("critical_transition", "current_governance_prestate", "m1_relock_authority", "current_invalid_report"):
        composite[field] = copy.deepcopy(evidence[field])
    return composite


def composite_authority(p: Any, path: Any, receipts: dict[str, Any], gate: dict[str, Any]) -> dict[str, Any]:
    if path.resolve() == p.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH.resolve():
        return post_m1_authority(p, path, receipts, gate)
    return _route_authority(p, path, receipts, gate)


if __name__ == "__main__":
    import novel_pipeline as pipeline

    *_, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    report = pipeline.validate_nomenclature(corpus, critical_sha)
    state = pipeline._resolve_m2_repair_prestate(
        report, critical_sha, corpus=corpus,
        accidental_prewrite_recovery_manifest=pipeline.M2_RECOVERY_M1_SOURCE_SUCCESSOR_PATH,
    )
    print(json.dumps({"valid": True, "literary_acceptance": False,
                      "registry_rows": len(state["receipts"]["by_id"]),
                      "historical_error_count": len(report["errors"]),
                      "m1_relock_pending": False}, ensure_ascii=False, indent=2))
