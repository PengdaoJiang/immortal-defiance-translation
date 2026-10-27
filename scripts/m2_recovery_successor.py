"""Validate the bounded M0 transition over the immutable M2 continuation.

This module grants no literary acceptance and writes no project artifacts.
It reconstructs the exact prior registry bytes, verifies the accepted M0
chain, and exposes an in-memory composite authority to the existing recovery
validator. The old diagnostic, M1 authority and incident remain untouched.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import re
from typing import Any

try:
    from scripts.project_paths import Path
except ModuleNotFoundError:
    from project_paths import Path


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


LEGACY_ASSET_COMPATIBILITY_ID = "M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004"
LEGACY_ASSET_PRODUCER_ID = "01a10449-3ecb-7af0-97fb-ad0b15e74bad"
LEGACY_ASSET_PRODUCER = {
    "path": "build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/handoff.md",
    "sha256": "B023B8387A740BB91156C8C0D5F2CDF5B6F687BE2313CC5497834ABCF88D249D",
}
LEGACY_ASSET_CANDIDATE = {
    "path": "build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate/compatibility-candidate.json",
    "sha256": "0BC550B5FA9E016DADCBD12D060E4C190F55D7B3E9AECA627B201DD6FD7214A1",
}
LEGACY_ASSET_PREDECESSOR = {
    "path": "data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json",
    "sha256": "6625A7810B50E6BB4AA2FECB789DC8826AA6B67D27A65BBBF30C8E6B9CA846A1",
}
LEGACY_ASSET_CORRECTIONS = {
    "A": ("build/cli-construction/legacy-A-jisi-counter-20261004-a/job-01/corrected-edits.json",
          "01824C06749A98DBFE0F3B525459B3DE3FFF6DB42DE47257A77CF5BEEF0C61FA"),
    "B": ("build/cli-construction/legacy-assets-B-counter-20261004-a/job-01/corrected-edits.json",
          "2696919C2244BE4FDF963DE696D6018E5FCDA142694EE23BCF28252C05BE7B3C"),
    "H": ("build/cli-construction/legacy-assets-H-counter-20261004-a/job-01/corrected-edits.json",
          "A339B783E17C859DE313454449C483208677C21716B928CF1456A371C88E8EA1"),
}
LEGACY_ASSET_ADJUDICATIONS = (
    "data/governance/incidents/legacy-assets-A-20261004.adjudication.md",
    "data/governance/incidents/legacy-assets-B-20261004.adjudication.md",
    "data/governance/incidents/legacy-assets-H-20261004.adjudication.md",
)
LEGACY_ASSET_INPUTS = {
    "AGENTS.md": "628ABD831B83B236DC84E54F94244D55B75E656C85B1A5C4D3C3910DE49CBA48",
    "docs/editorial/codex-governance.md": "6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242",
    "data/editorial/milestones.json": "03DDB6FC687453802C1C2180253EAE58F3D26EB42C10B9DAA2B5B9CC2DC32E56",
}

_LEGACY_AUTHORIZED_AGENTS_OPERATIONAL_OLD = (
    b"At most eight temporary helpers may run across invocations, including native helpers; "
    b"create no persistent coordination tasks, mailboxes, services or automation."
)
_LEGACY_AUTHORIZED_AGENTS_OPERATIONAL_NEW = (
    b"Under the 2026-10-07 resumption authorization, at most sixteen construction helpers may run "
    b"across invocations, including native helpers; the main task is not counted. Completed TP "
    b"permissions and limits are unchanged. Create no persistent coordination tasks, mailboxes, "
    b"services or automation."
)


def _legacy_sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


_LEGACY_AUTHORIZED_AGENTS_DISPATCH_OLD = (
    "Use only the [current execution entry](docs/workflow/continuation-20260919.md#当前执行入口) for "
    "current dispatch; read historical material only for a specific dependency. The main task "
    "alone dispatches and formally writes. At most eight temporary helpers may run across "
    "invocations, including native helpers; create no persistent coordination tasks, mailboxes, "
    "services or automation. M2 screening and focused research use GPT-6 Luna/max; independent "
    "review of proposed external conclusions uses GPT-6 Astra/xhigh. Reuse valid completed "
    "screening, research and review. The main task reads locked P/C, explicitly adjudicates and "
    "merges without becoming a fourth researcher; if it produced or reviewed a conclusion, "
    "another real task adjudicates it."
).encode("utf-8")
_LEGACY_AUTHORIZED_AGENTS_DISPATCH_NEW = (
    "Use the [current execution entry](docs/workflow/continuation-20260919.md#当前执行入口) for current "
    "dispatch; the main task also uses its following construction snapshot. Other roles receive "
    "only their assigned scope and exact effective inputs; history is read for a specific "
    "dependency, not as a prerequisite. The main task alone dispatches and formally writes. At "
    "most sixteen construction helpers may run across invocations, including native helpers; the "
    "main task is not counted. Helpers do not spawn helpers or message one another. Create no "
    "persistent coordination tasks, mailboxes, services or automation. Completed TP permissions "
    "and limits are unchanged."
    "\n\n"
    "M2 screening and focused research use GPT-6 Luna/max; independent review of proposed "
    "external conclusions uses GPT-6 Astra/xhigh. Reuse valid completed work. Current M3 "
    "role/model allocation and safe handoffs are in the main-task snapshot, not repeated in every "
    "helper prompt. Delegated adjudicators are actual final adjudicators for their assigned "
    "scope: they read the complete effective locked P/C chain, explicitly dispose of its "
    "conclusions and actual uses, and retain real distinct identities. Inherit unchanged valid "
    "adjudications without reopening or branching them. The main task checks scope, versions and "
    "cross-package interfaces without repeating whole-package literary adjudication; it must not "
    "adjudicate a conclusion it produced or reviewed. Mechanical preparation does not confer "
    "literary authorship: the literary producer confirms and freezes the exact output. Keep one "
    "final candidate combination/ID-allocation outlet and one formal writer. Safe partial "
    "handoffs may precede complete validation but never confer acceptance or remove final "
    "independent checks."
).encode("utf-8")

def _legacy_authorized_agents_operational_successor(reviewed_after: bytes) -> bytes | None:
    """Apply only the exact 2026-10-07 authorized operations sentence to locked bytes."""
    old = _LEGACY_AUTHORIZED_AGENTS_OPERATIONAL_OLD
    new = _LEGACY_AUTHORIZED_AGENTS_OPERATIONAL_NEW
    if reviewed_after.count(old) != 1 or new in reviewed_after:
        return None
    return reviewed_after.replace(old, new, 1)


def _legacy_authorized_agents_dispatch_successor(reviewed_after: bytes) -> bytes | None:
    """Apply only the unique, exact current execution-entry change to locked bytes."""
    old = _LEGACY_AUTHORIZED_AGENTS_DISPATCH_OLD
    new = _LEGACY_AUTHORIZED_AGENTS_DISPATCH_NEW
    if reviewed_after.count(old) != 1 or new in reviewed_after:
        return None
    return reviewed_after.replace(old, new, 1)


def _legacy_live_target_matches(path: str, reviewed_after: bytes, live: bytes) -> bool:
    """Accept locked bytes or an exact, authorized AGENTS operations successor."""
    if live == reviewed_after:
        return True
    if path != "AGENTS.md":
        return False
    operational = _legacy_authorized_agents_operational_successor(reviewed_after)
    if operational is not None and live == operational:
        return True
    dispatch = _legacy_authorized_agents_dispatch_successor(reviewed_after)
    if dispatch is None:
        return False
    if live == dispatch:
        return True
    # Human turn 01a14d38-6c90-74e2-b063-c81021736dd5 authorized M4/TP5.
    # Turns 01a14dd1-3e49-7760-9870-2b4fdf3ff51d and
    # 01a14dea-b63e-7e11-863e-b2585949bc57 authorized cultural-transfer
    # correction; the rules-v2 P/C/A locks the second exact successor.
    # These are complete byte versions, not a waiver for arbitrary route edits.
    # The 2026-10-22 authorized M5/resumption and portability successor retains
    # its exact current bytes; do not restore either older AGENTS version.
    return (
        _legacy_sha256(dispatch) == "94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1"
        and _legacy_sha256(live) in {
            "F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A",
            "68D65327F7B1600D34AFD80BA55469C57191C9C64DA4D8A28A92509F03A07E66",
            "BA0C2ADEC5B97B7E117DE69FF13FD537B9F92A804ED4C5DFE3153928B8BDD930",
            # Current authorized M5 route plus accepted rules-v2 operation 2;
            # the obsolete operation 1 is deliberately not installed.
            "4F7C7677616F395B6A268CCD30A958CD4582DE78BCD12061C70C69D91613CFB5",
        }
    )


def _legacy_canonical_sha256(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return _legacy_sha256(raw)


def _legacy_reviewed_bytes(root: Path, path: str, raw: bytes) -> bytes:
    """Recompute only the seven accepted byte edits from their locked P/C artifacts."""
    def artifact(group: str) -> dict:
        rel, expected = LEGACY_ASSET_CORRECTIONS[group]
        source = root / rel
        data = source.read_bytes()
        if _legacy_sha256(data) != expected:
            raise ValueError(f"locked {group} correction artifact drifted")
        return json.loads(data.decode("utf-8"))

    if path == "AGENTS.md":
        item = artifact("A")
        edits = [row for row in item["edits"] if row["id"] in {"A01", "A02"}]
        if [row["id"] for row in edits] != ["A01", "A02"]:
            raise ValueError("A compatibility edit set differs")
        text = raw.decode("utf-8")
        for edit in edits:
            locator = edit["locator"]
            start_marker = locator["replace_entire_heading_range_start"]
            stop_marker = locator["stop_before_heading"]
            if text.count(start_marker) != 1 or text.count(stop_marker) != 1:
                raise ValueError(f"{edit['id']} heading anchor is not unique")
            start, stop = text.index(start_marker), text.index(stop_marker)
            old = text[start:stop]
            if _legacy_sha256(old.encode("utf-8")) != edit["old_range_sha256"]:
                raise ValueError(f"{edit['id']} old range hash differs")
            text = text[:start] + edit["new_text"] + "\n\n" + text[stop:]
        return text.encode("utf-8")

    if path == "docs/editorial/codex-governance.md":
        item = artifact("B")
        edits = [row for row in item["edits"] if row.get("edit_id") in {"B06", "B07", "B08"}]
        if [row["edit_id"] for row in edits] != ["B06", "B07", "B08"]:
            raise ValueError("B compatibility edit set differs")
        text = raw.decode("utf-8")
        for edit in edits:
            if edit["operation"] != "replace_exact" or text.count(edit["old"]) != 1:
                raise ValueError(f"{edit['edit_id']} exact old text is not unique")
            text = text.replace(edit["old"], edit["new"], 1)
        return text.encode("utf-8")

    if path == "data/editorial/milestones.json":
        item = artifact("H")
        edits = [row for row in item["proposals"] if row["id"] in {"H-02", "H-03"}]
        if [row["id"] for row in edits] != ["H-02", "H-03"]:
            raise ValueError("H compatibility edit set differs")
        text = raw.decode("utf-8")
        document = json.loads(text)
        if document["milestones"][2]["milestone_id"] != "M2":
            raise ValueError("H locators no longer identify M2")
        for edit in edits:
            if edit["id"] == "H-02":
                if edit["json_path"] != "$.milestones[2].deliverables[5]" or document["milestones"][2]["deliverables"][5] != edit["old"]:
                    raise ValueError("H-02 M2 deliverable differs")
                token = json.dumps(edit["old"], ensure_ascii=False)
                text, count = re.subn(r"(?m)^[ \t]*" + re.escape(token) + r",\r?\n", "", text, count=1)
                if count != 1:
                    raise ValueError("H-02 exact JSON line is not unique")
                del document["milestones"][2]["deliverables"][5]
            else:
                if edit["json_path"] != "$.milestones[2].exit_criteria[3]" or document["milestones"][2]["exit_criteria"][3] != edit["old"]:
                    raise ValueError("H-03 M2 exit criterion differs")
                old_token = json.dumps(edit["old"], ensure_ascii=False)
                new_token = json.dumps(edit["new"], ensure_ascii=False)
                if text.count(old_token) != 1:
                    raise ValueError("H-03 exact JSON text is not unique")
                text = text.replace(old_token, new_token, 1)
                document["milestones"][2]["exit_criteria"][3] = edit["new"]
        if json.loads(text) != document:
            raise ValueError("H byte edit result differs from its declared JSON object")
        return text.encode("utf-8")

    raise ValueError(f"unapproved compatibility path: {path}")


def _validate_legacy_technical_proof(p: Any, root: Path, proof: dict[str, Any]) -> None:
    technical = proof.get("technical_evidence")
    if not isinstance(technical, list) or len(technical) != 2:
        raise p.PipelineError("inherited technical proof must contain its original independent P/C pair")
    subject = _legacy_canonical_sha256({key: value for key, value in proof.items() if key not in {"technical_evidence", "notes"}})
    records = []
    for row in technical:
        if set(row) != {"task_id", "artifact"} or not p._pipeline_governance.is_canonical_codex_task_id(row["task_id"]):
            raise p.PipelineError("inherited technical proof task identity differs")
        artifact = row["artifact"]
        path = (root / artifact["path"]).resolve()
        if not path.is_relative_to(root) or _legacy_sha256(path.read_bytes()) != artifact["sha256"]:
            raise p.PipelineError("inherited technical proof artifact lock differs")
        records.append(json.loads(path.read_text(encoding="utf-8")))
    producer, review = records
    ids = [row["task_id"] for row in technical]
    if (ids[0] == ids[1] or producer.get("task_id") != ids[0] or review.get("task_id") != ids[1]
        or producer.get("subject_sha256") != subject or review.get("subject_sha256") != subject
        or review.get("producer_output_sha256") != technical[0]["artifact"]["sha256"]
        or review.get("disposition") != "verified-technical-only"):
        raise p.PipelineError("inherited technical P/C chain differs")
    for document in records:
        readable = document.get("readable_evidence", {})
        readable_path = (root / readable.get("path", "")).resolve()
        if not readable_path.is_relative_to(root) or _legacy_sha256(readable_path.read_bytes()) != readable.get("sha256"):
            raise p.PipelineError("inherited readable technical evidence lock differs")


def _validate_inherited_m0_receipts(p: Any, receipts: dict[str, Any]) -> dict[str, Any]:
    if not receipts.get("valid"):
        raise p.PipelineError("legacy asset compatibility requires the unchanged valid receipt registry")
    recovery = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    authority = recovery["m0_authority"]
    chain = [receipts["by_id"].get(rid) for rid in authority["receipt_ids"]]
    if any(row is None for row in chain) or len(chain) != 3:
        raise p.PipelineError("legacy asset compatibility inherited M0 chain is missing")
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
        raise p.PipelineError("legacy asset compatibility inherited M0 chain differs")
    operational_path = p.ROOT / "data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json"
    operational = p.load_json(operational_path)
    historical_subject = operational["foundation"]["accepted_historical_subject_sha256"]
    historical = p.resolve_accepted_receipt_scope(receipts, stage="M0", scope_id="PROJECT", subject_sha256=historical_subject)
    if not historical["valid"] or historical["adjudication_receipt_id"] != authority["receipt_ids"][2]:
        raise p.PipelineError("legacy asset compatibility historical accepted M0 chain differs")
    for row in recovery["registry_transition"]["appended_rows"]:
        actual = receipts["by_id"].get(row["receipt_id"], {})
        if {key: actual.get(key) for key in p.TASK_RECEIPT_HEADER} != row:
            raise p.PipelineError("legacy asset compatibility rewrites historical receipt provenance")
    return historical


def _legacy_locked_ref(p: Any, root: Path, ref: dict[str, Any]) -> Path:
    if (not isinstance(ref, dict) or set(ref) != {"path", "sha256"}
        or not isinstance(ref["path"], str) or Path(ref["path"]).is_absolute()):
        raise p.PipelineError("legacy asset technical artifact lock structure differs")
    path = (root / ref["path"]).resolve()
    if (not path.is_relative_to(root) or not path.is_file()
        or _legacy_sha256(path.read_bytes()) != ref["sha256"]):
        raise p.PipelineError("legacy asset technical artifact lock differs")
    return path


def _legacy_thread_id(p: Any, job: Path) -> str:
    # Only the host's stable first event is consumed; the rest of stdout is live.
    with (job / "stdout.jsonl").open("r", encoding="utf-8") as handle:
        first = json.loads(handle.readline())
    task_id = first.get("thread_id")
    if first.get("type") != "thread.started" or not p._pipeline_governance.is_canonical_codex_task_id(task_id):
        raise p.PipelineError("legacy asset host thread.started identity differs")
    return task_id


def _validate_current_legacy_technical_proof(p: Any, root: Path, evidence: dict[str, Any]) -> None:
    """Bind the existing P handoff directly; only C authors the later C manifest."""
    technical = evidence["technical_evidence"]
    for record in technical:
        if (not isinstance(record, dict) or set(record) != {"task_id", "artifact"}
            or not p._pipeline_governance.is_canonical_codex_task_id(record["task_id"])):
            raise p.PipelineError("legacy asset technical task identity differs")
    if technical[0]["task_id"] == technical[1]["task_id"]:
        raise p.PipelineError("legacy asset technical review is not independent")
    if technical[0] != {"task_id": LEGACY_ASSET_PRODUCER_ID, "artifact": LEGACY_ASSET_PRODUCER}:
        raise p.PipelineError("legacy asset frozen producer attribution differs")
    producer_path = _legacy_locked_ref(p, root, LEGACY_ASSET_PRODUCER)
    if _legacy_thread_id(p, producer_path.parent.parent) != LEGACY_ASSET_PRODUCER_ID:
        raise p.PipelineError("legacy asset producer host identity differs")
    original = json.loads(_legacy_locked_ref(p, root, LEGACY_ASSET_CANDIDATE).read_text(encoding="utf-8"))
    subject = _legacy_canonical_sha256({k: v for k, v in evidence.items() if k not in {"technical_evidence", "notes"}})
    original_subject = _legacy_canonical_sha256({k: v for k, v in original.items() if k not in {"technical_evidence", "notes"}})
    if subject != original_subject:
        raise p.PipelineError("legacy asset subject differs from the frozen producer candidate")
    review_path = _legacy_locked_ref(p, root, technical[1]["artifact"])
    review = json.loads(review_path.read_text(encoding="utf-8"))
    required = {"schema_version", "task_id", "subject_sha256", "producer_output_sha256",
                "producer_candidate", "disposition", "readable_evidence", "reviewed_files",
                "new_literary_acceptance"}
    if (set(review) != required or review["schema_version"] != 1
        or review["task_id"] != technical[1]["task_id"]
        or review["task_id"] != _legacy_thread_id(p, review_path.parent.parent)
        or review["subject_sha256"] != subject
        or review["producer_output_sha256"] != LEGACY_ASSET_PRODUCER["sha256"]
        or review["producer_candidate"] != LEGACY_ASSET_CANDIDATE
        or review["disposition"] != "verified-technical-only"
        or review["new_literary_acceptance"] is not False):
        raise p.PipelineError("legacy asset technical review chain differs")
    readable = _legacy_locked_ref(p, root, review["readable_evidence"])
    if readable != review_path.parent.parent / "counter-review.md":
        raise p.PipelineError("legacy asset C readable report must belong to its own host job")
    expected_files = [
        {"path": row[key], "sha256": row[sha]}
        for row in evidence["file_transitions"]
        for key, sha in (("before_copy", "before_sha256"), ("candidate_copy", "after_sha256"))
    ]
    files = review["reviewed_files"]
    if (not isinstance(files, list) or len(files) != 9 or files[:6] != expected_files
        or [ref.get("path") for ref in files[6:]] != [
            (review_path.parent / name).relative_to(root).as_posix()
            for name in ("m2_recovery_successor.py", "finalize_technical_review.py", "novel_pipeline.patch")]):
        raise p.PipelineError("legacy asset C reviewed file scope differs")
    for ref in files:
        _legacy_locked_ref(p, root, ref)


def _legacy_rebuild_audit(p: Any) -> dict[str, Any]:
    config = p.load_config()
    _, _, lines, stats = p.read_and_validate_baseline(config)
    records, patch_log = p.apply_patches(lines, config)
    corpus = p.segment_corpus(records, lines, config)
    text = "\r\n".join(row.text for row in records) + "\r\n"
    return p.build_audit(stats, text.encode("utf-8"), text, corpus, patch_log)


def _legacy_m3_list_after(p: Any, root: Path, parent_path: Path, before: bytes) -> bytes:
    """One fixed three-line successor, with this review's actual P/C evidence."""
    parent = _legacy_locked_ref(p, root, {
        "path": "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json",
        "sha256": "2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7",
    })
    if parent != parent_path or _legacy_sha256(before) != "02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E":
        raise p.PipelineError("M3 list cleanup parent/before differs")
    producer_job = root / "build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02"
    reviewer_job = root / "build/cli-construction/resume-m2-two-finite-technical-counter-20261004-j/job-02"
    for job, name, digest in (
        (producer_job, "candidate/handoff.md", "BC56E5038EEE9FEA076F0BC5EDFCD7FD10547E90D2F8B9009229FDABD6BC72F0"),
        (producer_job, "candidate/milestones.diff", "CF2062D35D46D2B964A2D32FD0FD96ECD3B159F9ADE95ECBCA6FC15C98434608"),
        (reviewer_job, "technical-review.md", "C4B035EC0C73F5E55A7ACBF0C32ADF042E48A102D4D92D53EEA4BF9FB54B6C97"),
    ):
        _legacy_locked_ref(p, root, {"path": (job / name).relative_to(root).as_posix(), "sha256": digest})
    producer_id = "01a1052f-6829-7372-8b01-6fa93db337a8"
    if (_legacy_thread_id(p, producer_job) != producer_id
        or _legacy_thread_id(p, reviewer_job) != "01a10554-e400-7440-8bca-b92be55b6848"):
        raise p.PipelineError("M3 list cleanup actual P/C identities differ")
    request = p.load_json(producer_job / "request.json")
    if request.get("status") != "completed" or request.get("exit_code") != 0 or request.get("task_id") != producer_id:
        raise p.PipelineError("M3 list cleanup producer is not the completed host task")
    after = before
    for name in ("corpus-manifest.json", "candidates.tsv", "candidate-links.tsv"):
        line = ('        "data/termbase/' + name + '",\r\n').encode("utf-8")
        if after.count(line) != 1:
            raise p.PipelineError("M3 list cleanup exact line is not unique")
        after = after.replace(line, b"", 1)
    if _legacy_sha256(after) != "431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72":
        raise p.PipelineError("M3 list cleanup exact after differs")
    return after


def validate_legacy_asset_successor(p: Any, candidate_path: Path, receipts: dict[str, Any], *,
                                    audit: dict[str, Any] | None = None,
                                    verify_live: bool = False,
                                    require_technical_review: bool = True) -> dict[str, Any]:
    """Verify exact seven-edit inheritance; this grants no literary acceptance."""
    root = Path(p.ROOT).resolve()
    candidate_path = Path(candidate_path).resolve()
    if not candidate_path.is_relative_to(root):
        raise p.PipelineError("legacy asset candidate escapes repository root")
    evidence = json.loads(candidate_path.read_text(encoding="utf-8"))
    required = {"schema_version", "compatibility_id", "predecessor", "source_authority", "corrected_edits",
                "file_transitions", "previous_current_payload_sha256", "current_payload",
                "stable_projection_sha256", "new_literary_acceptance", "technical_evidence", "notes"}
    if set(evidence) != required or evidence["schema_version"] != 1 or evidence["compatibility_id"] != LEGACY_ASSET_COMPATIBILITY_ID:
        raise p.PipelineError("legacy asset compatibility candidate structure differs")
    predecessor_path = root / LEGACY_ASSET_PREDECESSOR["path"]
    predecessor_raw = predecessor_path.read_bytes()
    if (evidence["predecessor"] != LEGACY_ASSET_PREDECESSOR
        or _legacy_sha256(predecessor_raw) != LEGACY_ASSET_PREDECESSOR["sha256"]):
        raise p.PipelineError("legacy asset compatibility predecessor differs")
    predecessor = json.loads(predecessor_raw.decode("utf-8"))
    old_payload = predecessor["current_payload"]
    if predecessor.get("new_literary_acceptance") is not False:
        raise p.PipelineError("legacy asset predecessor falsely claims literary acceptance")
    if predecessor.get("predecessor") != {
        "path": "data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json",
        "sha256": "6CA0201A92993A439F05ED3D4C4A776D82BD4EC770CBE08AC0B4B6F676FEF48D",
    }:
        raise p.PipelineError("legacy asset predecessor no longer inherits the locked M0 proof")
    operational = p.ROOT / predecessor["predecessor"]["path"]
    if _legacy_sha256(operational.read_bytes()) != predecessor["predecessor"]["sha256"]:
        raise p.PipelineError("legacy asset M0 operational predecessor drifted")
    policy_ref = predecessor.get("policy_predecessor")
    expected_policy_hash = "C8CDA1AE412E330DEA90633D1596D8227765236F74C2BB85245C825A96489E8F"
    if policy_ref != {"path": f"data/editorial/history/M0-M2-EXTERNAL-COMPATIBILITY-20261003-{expected_policy_hash}.json", "sha256": expected_policy_hash}:
        raise p.PipelineError("legacy asset inherited policy predecessor differs")
    policy_prior_path = (root / policy_ref["path"]).resolve()
    if _legacy_sha256(policy_prior_path.read_bytes()) != expected_policy_hash:
        raise p.PipelineError("legacy asset inherited policy proof drifted")
    policy_prior = json.loads(policy_prior_path.read_text(encoding="utf-8"))
    _validate_legacy_technical_proof(p, root, policy_prior)
    _validate_legacy_technical_proof(p, root, predecessor)
    historical = _validate_inherited_m0_receipts(p, receipts)
    historical_subject = p.load_json(operational)["foundation"]["accepted_historical_subject_sha256"]
    if evidence["previous_current_payload_sha256"] != _legacy_canonical_sha256(old_payload):
        raise p.PipelineError("legacy asset prior foundation payload differs")

    expected_authority = []
    for rel in LEGACY_ASSET_ADJUDICATIONS:
        raw = (root / rel).read_bytes()
        expected_authority.append({"path": rel, "sha256": _legacy_sha256(raw)})
    if evidence["source_authority"] != expected_authority:
        raise p.PipelineError("legacy asset adjudication authority differs")
    expected_corrections = [{"path": rel, "sha256": sha} for rel, sha in LEGACY_ASSET_CORRECTIONS.values()]
    if evidence["corrected_edits"] != expected_corrections:
        raise p.PipelineError("legacy asset corrected-edit locks differ")

    transitions = evidence["file_transitions"]
    if (not isinstance(transitions, list) or len(transitions) != 3
        or any(not isinstance(row, dict) for row in transitions)
        or [row.get("path") for row in transitions] != list(LEGACY_ASSET_INPUTS)):
        raise p.PipelineError("legacy asset transition path boundary differs")
    actual_after: dict[str, bytes] = {}
    m3_list_after = None
    for row in transitions:
        if set(row) != {"path", "before_copy", "candidate_copy", "before_sha256", "after_sha256"}:
            raise p.PipelineError("legacy asset transition fields differ")
        path = row["path"]
        if row["before_sha256"] != LEGACY_ASSET_INPUTS[path]:
            raise p.PipelineError(f"legacy asset historical input lock differs: {path}")
        before_path = (root / row["before_copy"]).resolve()
        after_path = (root / row["candidate_copy"]).resolve()
        if not before_path.is_relative_to(root) or not after_path.is_relative_to(root):
            raise p.PipelineError("legacy asset byte witness escapes repository root")
        before = before_path.read_bytes()
        after = after_path.read_bytes()
        if _legacy_sha256(before) != row["before_sha256"] or _legacy_sha256(after) != row["after_sha256"]:
            raise p.PipelineError(f"legacy asset before/after byte witness differs: {path}")
        rebuilt = _legacy_reviewed_bytes(root, path, before)
        if rebuilt != after:
            raise p.PipelineError(f"legacy asset candidate contains an unreviewed byte change: {path}")
        if verify_live:
            live_path = (root / path).resolve()
            if not live_path.is_file():
                raise p.PipelineError(f"legacy asset live target differs from the exact reviewed successor: {path}")
            live = live_path.read_bytes()
            if path == "data/editorial/milestones.json" and live != after:
                m3_list_after = _legacy_m3_list_after(p, root, candidate_path, after)
                if live != m3_list_after:
                    raise p.PipelineError(f"legacy asset live target differs from the exact reviewed successor: {path}")
            elif not _legacy_live_target_matches(path, after, live):
                raise p.PipelineError(f"legacy asset live target differs from the exact reviewed successor: {path}")
        actual_after[path] = after

    recovery_path = Path(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    if _legacy_sha256(recovery_path.read_bytes()) != p.M2_RECOVERY_ROUTE_SUCCESSOR_SHA256:
        raise p.PipelineError("legacy asset inherited M0 recovery authority hash differs")
    transition_by_path = {row["path"]: row for row in transitions}
    for old_transition in predecessor["file_transitions"]:
        path = old_transition["path"]
        if path in transition_by_path and transition_by_path[path]["before_sha256"] != old_transition["after_sha256"]:
            raise p.PipelineError(f"legacy asset prestate does not follow the locked predecessor: {path}")
    historical_milestone = predecessor["before_milestones"]
    historical_milestone_path = (root / historical_milestone["path"]).resolve()
    if _legacy_sha256(historical_milestone_path.read_bytes()) != historical_milestone["sha256"]:
        raise p.PipelineError("legacy asset historical M0 milestone witness drifted")
    operational_evidence = p.load_json(operational)
    for ref in operational_evidence["current_files"]:
        if ref["path"] != "AGENTS.md":
            _legacy_locked_ref(p, root, ref)
    for key, expected_path in (
        ("predecessor", p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH),
        ("continuation", p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH),
        ("incident", p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH),
    ):
        if _legacy_locked_ref(p, root, operational_evidence[key]) != expected_path.resolve():
            raise p.PipelineError("legacy asset inherited historical authority path differs")
    known_operational = {row["path"]: row for row in operational_evidence["known_operational_deltas"]}
    for locked in p.load_json(recovery_path)["m0_authority"]["locked_files"]:
        if locked["path"] == "docs/editorial/codex-governance.md":
            if transition_by_path[locked["path"]]["before_sha256"] != locked["sha256"]:
                raise p.PipelineError("legacy asset inherited governance foundation lock differs")
        elif locked["path"] == "data/editorial/milestones.json":
            if historical_milestone["sha256"] != locked["sha256"]:
                raise p.PipelineError("legacy asset inherited M0 milestone lock differs")
        elif locked["path"] in known_operational:
            delta = known_operational[locked["path"]]
            if (locked["sha256"] != delta["historical_sha256"]
                or _legacy_sha256((root / locked["path"]).read_bytes()) != delta["current_sha256"]):
                raise p.PipelineError(f"legacy asset inherited operational M0 delta differs: {locked['path']}")
        elif _legacy_sha256((root / locked["path"]).read_bytes()) != locked["sha256"]:
            raise p.PipelineError(f"legacy asset inherited M0 locked file drifted: {locked['path']}")

    expected_payload = copy.deepcopy(old_payload)
    expected_payload["codex_governance_sha256"] = _legacy_sha256(actual_after["docs/editorial/codex-governance.md"])
    expected_payload["milestone_contract_sha256"] = _legacy_sha256(actual_after["data/editorial/milestones.json"])
    if evidence["current_payload"] != expected_payload:
        raise p.PipelineError("legacy asset compatibility changes a non-authorized foundation field")
    stable = {key: value for key, value in expected_payload.items() if key != "milestone_contract_sha256"}
    if evidence["stable_projection_sha256"] != _legacy_canonical_sha256(stable):
        raise p.PipelineError("legacy asset stable foundation projection differs")
    if evidence["new_literary_acceptance"] is not False:
        raise p.PipelineError("legacy asset compatibility cannot create literary acceptance")
    if any(row["path"] in {"仙逆.txt", "data/editorial/patches.json", "data/governance/task-receipts.tsv", "data/editorial/gate.json"}
           for row in transitions):
        raise p.PipelineError("legacy asset compatibility crosses a frozen source/receipt/gate boundary")
    if verify_live:
        if m3_list_after is not None:
            expected_payload = {**expected_payload, "milestone_contract_sha256": _legacy_sha256(m3_list_after)}
        live_payload = p.m0_foundation_payload(audit if audit is not None else _legacy_rebuild_audit(p))
        if live_payload != expected_payload:
            raise p.PipelineError("legacy asset live foundation differs from the exact reviewed projection")
    if not isinstance(evidence["technical_evidence"], list) or len(evidence["technical_evidence"]) != 2:
        if require_technical_review:
            raise p.PipelineError("legacy asset candidate awaits two real technical evidence records")
        return {"valid": False, "pending_technical_review": True,
                "new_literary_acceptance": False, "transitions": transitions}

    _validate_current_legacy_technical_proof(p, root, evidence)
    return {**historical, "valid": True, "binding": "exact-seven-reviewed-legacy-asset-transition" + ("-and-three-M3-list-deletions" if m3_list_after is not None else ""),
            "compatibility_path": candidate_path.relative_to(root).as_posix(),
            "compatibility_sha256": _legacy_sha256(candidate_path.read_bytes()),
            "current_subject_sha256": _legacy_canonical_sha256(expected_payload),
            "accepted_historical_subject_sha256": historical_subject,
            "new_literary_acceptance": False, "m1_re_signed": False,
            "receipt_input_rewritten": False, "transitions": transitions}




def verify_declared_milestones_inheritance(
    p: Any, expected_sha256: str, actual_sha256: str, *, audit_identity_logs: bool = False
) -> None:
    """Verify this one already adjudicated gate lock, not the live M0 foundation.

    Mutable workflow instructions are not an additional M2 prerequisite. The
    caller still verifies every declared source/project/use/alignment lock and
    the accepted current M2. These are finite subject-domain originals, not an
    old-path resolver, a new acceptance proof, or a historical-tree replay.
    The exact adjudication retains the completed host-identity checks; only an
    explicit historical identity audit reopens the original host records.
    """
    root = Path(p.ROOT).resolve(strict=True)
    before = "FD9C9CB137A8590340A192563B64119822061D1B2EB43384938D7B0F5B328E02"
    after = "431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72"
    if expected_sha256 != before or actual_sha256 != after:
        raise p.PipelineError("Declared milestone lock is not the exact accepted successor")
    watched = {}
    def read(name, digest=None, *, first_line=False):
        if not isinstance(name, str) or not name.startswith(("data/", "docs/")):
            raise p.PipelineError("Milestone inheritance requires a direct subject-domain original")
        try:
            from scripts.editorial_delta import _inside, _relative
        except ModuleNotFoundError:
            from editorial_delta import _inside, _relative
        path = _inside(root, _relative(name))
        signature = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns, value.st_ctime_ns)
        initial = signature(path.stat())
        if first_line:
            with path.open("rb") as handle:
                raw = handle.readline()
        else:
            raw = path.read_bytes()
        final = signature(path.stat())
        if initial != final or watched.setdefault(path, final) != final:
            raise p.PipelineError("Milestone inheritance evidence changed during read")
        if digest is not None and _legacy_sha256(raw) != digest:
            raise p.PipelineError("Milestone inheritance exact original changed: " + name)
        return raw
    def document(name, digest):
        return json.loads(read(name, digest))
    operational = document("data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json",
                           p.M0_OPERATIONAL_COMPATIBILITY_SHA256)
    recovery = document(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH.relative_to(p.ROOT).as_posix(),
                        p.M2_RECOVERY_ROUTE_SUCCESSOR_SHA256)
    registry_raw = read(p.TASK_RECEIPTS_PATH.relative_to(p.ROOT).as_posix())
    receipts = p._pipeline_governance.validate_selected_task_receipts(
        recovery["m0_authority"]["receipt_ids"], p.TASK_RECEIPTS_PATH, workspace_root=p.ROOT)
    if receipts.get("registry_sha256") != _legacy_sha256(registry_raw):
        raise p.PipelineError("Milestone inherited M0 receipt registry changed during read")
    _validate_inherited_m0_receipts(p, receipts)
    for receipt_id in recovery["m0_authority"]["receipt_ids"]:
        receipt = receipts["by_id"][receipt_id]
        read(receipt["output_path"], receipt["output_sha256"])
    external = document(LEGACY_ASSET_PREDECESSOR["path"], LEGACY_ASSET_PREDECESSOR["sha256"])
    if (external["predecessor"] != {"path": "data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json",
                                    "sha256": p.M0_OPERATIONAL_COMPATIBILITY_SHA256}
            or external["before_milestones"]["sha256"] != before
            or operational["foundation"]["current_payload"]["milestone_contract_sha256"] != before):
        raise p.PipelineError("Declared milestone predecessor attribution changed")
    read(external["before_milestones"]["path"], before)
    policy = document(external["policy_predecessor"]["path"], external["policy_predecessor"]["sha256"])
    def technical_pair(proof, *, producer_readable=None):
        evidence = proof["technical_evidence"]
        if len(evidence) != 2 or evidence[0]["task_id"] == evidence[1]["task_id"]:
            raise p.PipelineError("Milestone predecessor technical identities are not independent")
        subject = _legacy_canonical_sha256({key: value for key, value in proof.items()
                                            if key not in {"technical_evidence", "notes"}})
        artifacts = []
        for number, entry in enumerate(evidence):
            if not p._pipeline_governance.is_canonical_codex_task_id(entry["task_id"]):
                raise p.PipelineError("Milestone predecessor technical task identity is invalid")
            ref = entry["artifact"]
            artifact = document(ref["path"], ref["sha256"])
            if artifact["task_id"] != entry["task_id"] or artifact["subject_sha256"] != subject:
                raise p.PipelineError("Milestone predecessor technical subject/identity changed")
            readable = artifact["readable_evidence"]
            read(producer_readable if number == 0 and producer_readable else readable["path"], readable["sha256"])
            artifacts.append(artifact)
        if (artifacts[1]["producer_output_sha256"] != evidence[0]["artifact"]["sha256"]
                or artifacts[1]["disposition"] != "verified-technical-only"):
            raise p.PipelineError("Milestone predecessor technical review edge changed")
    technical_pair(policy)
    technical_pair(external, producer_readable="data/nomenclature/discovery/attempts/m2-external-project-20261004/"
                   "original-evidence/bounded-review-technical/original-results/technical-39AD07D4C99F.md")
    legacy = document("data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json",
                      "2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7")
    if (legacy["predecessor"] != LEGACY_ASSET_PREDECESSOR or legacy["new_literary_acceptance"] is not False
            or legacy["previous_current_payload_sha256"] != _legacy_canonical_sha256(external["current_payload"])):
        raise p.PipelineError("Milestone legacy-assets subject predecessor changed")
    original_area = "data/editorial/history/legacy-assets-20261004/core-compat/original-evidence/"
    read(original_area + "handoff-B023B8387A74.md", LEGACY_ASSET_PRODUCER["sha256"])
    candidate = document(original_area + "compatibility-candidate-0BC550B5FA9E.json", LEGACY_ASSET_CANDIDATE["sha256"])
    evidence = legacy["technical_evidence"]
    review = document(original_area + "technical-review-D657488B48A4.json", evidence[1]["artifact"]["sha256"])
    read(original_area + "counter-review-64E9D9F02771.md", review["readable_evidence"]["sha256"])
    subject = _legacy_canonical_sha256({key: value for key, value in legacy.items() if key not in {"technical_evidence", "notes"}})
    if (evidence[0] != {"task_id": LEGACY_ASSET_PRODUCER_ID, "artifact": LEGACY_ASSET_PRODUCER}
            or evidence[0]["task_id"] == evidence[1]["task_id"] or review["task_id"] != evidence[1]["task_id"]
            or review["subject_sha256"] != subject or review["producer_output_sha256"] != LEGACY_ASSET_PRODUCER["sha256"]
            or review["producer_candidate"] != LEGACY_ASSET_CANDIDATE or review["disposition"] != "verified-technical-only"
            or review["new_literary_acceptance"] is not False
            or _legacy_canonical_sha256({key: value for key, value in candidate.items() if key not in {"technical_evidence", "notes"}}) != subject):
        raise p.PipelineError("Milestone legacy-assets accepted technical P/C differs")
    for ref in legacy["source_authority"]:
        read(ref["path"], ref["sha256"])
    read("data/governance/incidents/legacy-assets-core-compat-20261004.adjudication.md",
         "999FB258C80B1087235B84869CD1E06B927036924CCCEF485DA36AA196949C86")
    list_area = "data/nomenclature/discovery/attempts/m2-external-project-20261004/original-evidence/"
    read(list_area + "four-retained-and-m3-list/original-results/handoff-BC56E5038EEE.md",
         "BC56E5038EEE9FEA076F0BC5EDFCD7FD10547E90D2F8B9009229FDABD6BC72F0")
    read(list_area + "four-retained-and-m3-list/code-snapshots/milestones-CF2062D35D46.diff",
         "CF2062D35D46D2B964A2D32FD0FD96ECD3B159F9ADE95ECBCA6FC15C98434608")
    read(list_area + "two-finite-technical-counter/original-results/technical-review-C4B035EC0C73.md",
         "C4B035EC0C73F5E55A7ACBF0C32ADF042E48A102D4D92D53EEA4BF9FB54B6C97")
    read(list_area + "two-finite-technical-counter/original-results/counter-review-CF7B5A719F56.md",
         "CF7B5A719F56DC6D93CD10A6A66F1166E829328C81705F1471396108FE1BCC3E")
    read("data/governance/incidents/legacy-m3-list-20261004.adjudication.md",
         "2C9543BD473AFDFA25872DAF49B8C96492BE146777282544B4950F54E274BDDD")
    # This byte-locked A names the three distinct real P/C/A tasks, confirms
    # the host checks, and accepts only this exact transition. Inheriting that
    # completed check is not a new identity claim or permission for other edits.
    if audit_identity_logs:
        for scope, task in (("resume-m2-four-retained-and-m3-list-20261004-i", "01a1052f-6829-7372-8b01-6fa93db337a8"),
                            ("resume-m2-two-finite-technical-counter-20261004-j", "01a10554-e400-7440-8bca-b92be55b6848")):
            raw_area = "data/nomenclature/discovery/attempts/" + scope + "/raw-calls/job-02/"
            event = json.loads(read(raw_area + "stdout.jsonl", first_line=True))
            if event.get("type") != "thread.started" or event.get("thread_id") != task:
                raise p.PipelineError("Milestone technical P/C actual task identity changed")
            if scope.startswith("resume-m2-four"):
                request = json.loads(read(raw_area + "request.json"))
                if request.get("status") != "completed" or request.get("exit_code") != 0 or request.get("task_id") != task:
                    raise p.PipelineError("Milestone technical producer did not complete")
    milestone = next(row for row in legacy["file_transitions"] if row["path"] == "data/editorial/milestones.json")
    if (milestone["before_sha256"] != external["current_payload"]["milestone_contract_sha256"]
            or milestone["after_sha256"] != "02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E"):
        raise p.PipelineError("Milestone adjudicated transition attribution changed")
    read("data/editorial/milestones.json", after)
    for path, signature in watched.items():
        current = path.stat()
        if signature != (current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns, current.st_ctime_ns):
            raise p.PipelineError("Milestone inheritance evidence changed before completion")


def m0_external_route_compatibility(p: Any, audit: dict[str, Any] | None,
                                   receipts: dict[str, Any]) -> dict[str, Any]:
    """Exact reviewed technical inheritance; never relabel M0 or M1 authorship."""
    successor_path = p.ROOT / "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json"
    if successor_path.is_file():
        return validate_legacy_asset_successor(p, successor_path, receipts, audit=audit, verify_live=True)
    path = p.ROOT / 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
    evidence = p.load_json(path)
    expected = {'schema_version', 'compatibility_id', 'predecessor', 'before_milestones',
                'file_transitions', 'current_payload', 'stable_projection_sha256',
                'new_literary_acceptance', 'technical_evidence', 'notes'}
    policy_prior = None
    if 'policy_predecessor' in evidence:
        expected.add('policy_predecessor')
        # One bounded policy update, with the exact former proof retained intact.
        prior_hash = 'C8CDA1AE412E330DEA90633D1596D8227765236F74C2BB85245C825A96489E8F'
        required_ref = {'path': f'data/editorial/history/M0-M2-EXTERNAL-COMPATIBILITY-20261003-{prior_hash}.json', 'sha256': prior_hash}
        if evidence['policy_predecessor'] != required_ref:
            raise p.PipelineError('M0 external compatibility policy predecessor differs')
        policy_prior = p.load_json(p._m2_locked_reference(required_ref))
        stable_keys = expected - {'policy_predecessor', 'file_transitions', 'technical_evidence', 'notes'}
        if any(evidence.get(key) != policy_prior.get(key) for key in stable_keys):
            raise p.PipelineError('M0 external compatibility policy update changes prior foundation')
        old_transitions = {row['path']: row for row in policy_prior['file_transitions']}
        for transition in evidence['file_transitions']:
            old = old_transitions.get(transition.get('path'))
            if (old is None or transition.get('before_sha256') != old['before_sha256']
                or (transition['path'] != 'AGENTS.md' and transition != old)):
                raise p.PipelineError('M0 external compatibility policy update exceeds AGENTS delta')
    if set(evidence) != expected or evidence['schema_version'] != 2 or evidence['compatibility_id'] != 'M0-M2-EXTERNAL-COMPATIBILITY-20261003' or evidence['new_literary_acceptance'] is not False:
        raise p.PipelineError('M0 external compatibility structure/identity differs')
    predecessor = p._m2_locked_reference(evidence['predecessor'])
    if predecessor.resolve() != p.M0_OPERATIONAL_COMPATIBILITY_PATH.resolve() or evidence['predecessor']['sha256'] != p.M0_OPERATIONAL_COMPATIBILITY_SHA256:
        raise p.PipelineError('M0 external compatibility predecessor differs')
    prior = p.load_json(predecessor)
    old_payload = prior['foundation']['current_payload']
    before_path = p._m2_locked_reference(evidence['before_milestones'])
    if evidence['before_milestones']['sha256'] != old_payload['milestone_contract_sha256']:
        raise p.PipelineError('M0 external compatibility before milestone witness differs')
    before = p.load_json(before_path)
    after = p.validate_milestone_contract()
    expected_after = copy.deepcopy(before)
    old_m2 = expected_after['milestones'][2]
    new_m2 = after['milestones'][2]
    if new_m2['machine_profile'] != 'zh-nomenclature-external-screening-final-v2' or new_m2['progress_profile'] != 'nomenclature-input-dispositions-v2':
        raise p.PipelineError('M0 external compatibility new M2 profile differs')
    for field in ('title_zh', 'machine_profile', 'progress_profile', 'deliverables', 'exit_criteria'):
        old_m2[field] = new_m2[field]
    if expected_after != after:
        raise p.PipelineError('M0 external compatibility changes core DAG or a non-M2 milestone')
    transitions = evidence['file_transitions']
    if not isinstance(transitions, list) or len(transitions) != 2:
        raise p.PipelineError('M0 external compatibility requires exact AGENTS and milestone transitions')
    prior_agents = next(row['sha256'] for row in prior['current_files'] if row['path'] == 'AGENTS.md')
    before_hashes = {'AGENTS.md': prior_agents, 'data/editorial/milestones.json': old_payload['milestone_contract_sha256']}
    seen = set()
    for transition in transitions:
        if set(transition) != {'path', 'before_sha256', 'after_sha256'} or transition['path'] not in before_hashes or transition['path'] in seen or transition['before_sha256'] != before_hashes[transition['path']]:
            raise p.PipelineError('M0 external compatibility transition boundary differs')
        p._m2_locked_reference({'path': transition['path'], 'sha256': transition['after_sha256']})
        seen.add(transition['path'])
    # Keep every prior fixed operational witness, except the one exact reviewed AGENTS delta.
    for ref in prior['current_files']:
        if ref['path'] != 'AGENTS.md':
            p._m2_locked_reference(ref)
    for key, actual in (('predecessor', p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH), ('continuation', p.M2_ACCIDENTAL_PREWRITE_CONTINUATION_PATH), ('incident', p.M2_ACCIDENTAL_PREWRITE_INCIDENT_PATH)):
        if p._m2_locked_reference(prior[key]).resolve() != actual.resolve():
            raise p.PipelineError('M0 external compatibility historical authority differs')
    if audit is None:
        config = p.load_config()
        _, _, lines, stats = p.read_and_validate_baseline(config)
        records, patch_log = p.apply_patches(lines, config)
        corpus = p.segment_corpus(records, lines, config)
        text = '\r\n'.join(row.text for row in records) + '\r\n'
        audit = p.build_audit(stats, text.encode('utf-8'), text, corpus, patch_log)
    current_payload = p.m0_foundation_payload(audit)
    if current_payload != evidence['current_payload']:
        raise p.PipelineError('M0 external compatibility current foundation has drifted')
    old_core = {key: value for key, value in old_payload.items() if key != 'milestone_contract_sha256'}
    new_core = {key: value for key, value in current_payload.items() if key != 'milestone_contract_sha256'}
    if old_core != new_core or p.canonical_payload_sha256(new_core) != evidence['stable_projection_sha256']:
        raise p.PipelineError('M0 external compatibility core identity/language/use/source/governance changed')
    # This is a technical inheritance check, not another M0 literary acceptance.
    # Preserve the historical M0 P/C/A below; bind the independently examined
    # exact operational delta without manufacturing replacement M0 receipts.
    # The archived technical P/C remains independently locked and attributable.
    for proof in ([policy_prior] if policy_prior is not None else []) + [evidence]:
        technical = proof['technical_evidence']
        subject = p.canonical_payload_sha256({key: value for key, value in proof.items()
                                             if key not in {'technical_evidence', 'notes'}})
        if not isinstance(technical, list) or len(technical) != 2:
            raise p.PipelineError('M0 external compatibility requires independent technical evidence')
        documents = []
        for record in technical:
            if not isinstance(record, dict) or set(record) != {'task_id', 'artifact'} or not p._pipeline_governance.is_canonical_codex_task_id(record['task_id']):
                raise p.PipelineError('M0 external compatibility technical identity differs')
            documents.append(p.load_json(p._m2_locked_reference(record['artifact'])))
        production, review = documents
        if (technical[0]['task_id'] == technical[1]['task_id']
            or production.get('task_id') != technical[0]['task_id']
            or review.get('task_id') != technical[1]['task_id']
            or production.get('subject_sha256') != subject
            or review.get('subject_sha256') != subject
            or review.get('producer_output_sha256') != technical[0]['artifact']['sha256']
            or review.get('disposition') != 'verified-technical-only'):
            raise p.PipelineError('M0 external compatibility independent technical review differs')
        for document in documents:
            p._m2_locked_reference(document['readable_evidence'])
    successor = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)
    authority = successor['m0_authority']
    for locked in authority['locked_files']:
        ref = locked
        change = next((row for row in prior['known_operational_deltas'] if row['path'] == locked['path']), None)
        if change:
            if locked['sha256'] != change['historical_sha256']:
                raise p.PipelineError('M0 external compatibility inherited historical lock differs')
            ref = {'path': locked['path'], 'sha256': change['current_sha256']}
        elif locked['path'] == 'data/editorial/milestones.json':
            if locked['sha256'] != evidence['before_milestones']['sha256']:
                raise p.PipelineError('M0 external compatibility historical milestone attribution differs')
            continue
        p._m2_locked_reference(ref)
    historical_subject = prior['foundation']['accepted_historical_subject_sha256']
    attributed = {**old_payload, 'receipt_contract_sha256': next(row['historical_sha256'] for row in prior['known_operational_deltas'] if row['path'] == 'data/governance/schema.md')}
    if p.canonical_payload_sha256(attributed) != historical_subject:
        raise p.PipelineError('M0 external compatibility historical subject attribution differs')
    historical = p.resolve_accepted_receipt_scope(receipts, stage='M0', scope_id='PROJECT', subject_sha256=historical_subject)
    if not historical['valid']:
        raise p.PipelineError('M0 external compatibility accepted historical M0 chain is missing')
    for row in successor['registry_transition']['appended_rows']:
        actual = receipts['by_id'].get(row['receipt_id'], {})
        if {key: actual.get(key) for key in p.TASK_RECEIPT_HEADER} != row:
            raise p.PipelineError('M0 external compatibility rewrites historical M0 attribution')
    return {**historical, 'binding': 'inherited-v6-with-reviewed-m2-external-technical-transition',
            'current_subject_sha256': p.canonical_payload_sha256(current_payload),
            'accepted_historical_subject_sha256': historical_subject,
            'compatibility_sha256': p.sha256_bytes(path.read_bytes()),
            'compatibility_path': path.relative_to(p.ROOT).as_posix(),
            'new_literary_acceptance': False, 'm1_re_signed': False, 'receipt_input_rewritten': False}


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
