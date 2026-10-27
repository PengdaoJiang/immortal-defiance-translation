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




def m0_external_route_compatibility(p: Any, audit: dict[str, Any] | None,
                                   receipts: dict[str, Any]) -> dict[str, Any]:
    """Exact reviewed technical inheritance; never relabel M0 or M1 authorship."""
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
