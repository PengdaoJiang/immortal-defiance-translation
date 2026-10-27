"""Read-only historical decision events, not probability calibration or acceptance.

Only explicit frozen records are adapted. A reported acceptance is a historical
responsibility disposition, not an infallible label of literary correctness.
"""
from __future__ import annotations

from scripts.project_paths import Path

from tests.editorial_revision_cases import _Evidence as _RevisionEvidence, _encoded, _sha, FAMILY_BASE


COUNTER = "build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/"
ADJUDICATOR = "build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/"
P_ID = "/root/m3_final_combination_astra"
C_ID = "/root/m4_bilingual_counter_astra"
A_ID = "/root/m3_final_places_wanglin_a_20261018"


class _Evidence(_RevisionEvidence):
    """Bind byte counts to the same exact in-memory bytes as the SHA lock."""

    def ref(self, relative):
        ref = super().ref(relative)
        ref["bytes"] = len(self.read(relative))
        self.refs[relative] = dict(ref)
        return ref


def _locked_report(reader, report, lock):
    document = reader.document(lock)
    entries = document.get("files", document.get("outputs", []))
    entry = next((row for row in entries if row["path"] == report), None)
    if entry is None:
        raise ValueError("report is absent from its declared output lock: " + report)
    ref = reader.ref(report)
    if ref["sha256"] != entry["sha256"]:
        raise ValueError("locked decision report has changed: " + report)
    raw = reader.read(report)
    if "bytes" in entry and len(raw) != entry["bytes"]:
        raise ValueError("locked decision report byte length differs: " + report)
    return ref, document


def _event(reader, identity, role, version, report, lock, finding, *, issue=None,
           required_text=(), source_paragraphs=(), decision_utc=None):
    ref, metadata = _locked_report(reader, report, lock)
    text = reader.read(report).decode("utf-8-sig")
    if identity not in text and identity not in metadata.values():
        raise ValueError("event identity is not declared by the exact report or its lock")
    for phrase in required_text:
        if phrase not in text:
            raise ValueError("recorded event marker missing from exact report: " + phrase)
    if decision_utc is not None and decision_utc not in text:
        raise ValueError("decision timestamp is not present in the source report")
    return {"role": role, "identity": identity, "candidate_version": version,
            "reported_finding": finding, "issue": issue,
            "decision_utc": decision_utc,
            "freeze_utc": metadata.get("frozen_at_utc", metadata.get("frozen_at")),
            "duration_seconds": None, "duration_status": "unknown; freeze intervals are not action runtimes",
            "source_paragraphs": list(source_paragraphs),
            "evidence": [ref, reader.ref(lock)], "identity_evidence": [ref, reader.ref(lock)],
            "historical_disposition_not_correctness_truth": True}


def _pointer(value, pointer):
    for token in pointer.lstrip("/").split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def _assert_repair(reader, prefix, document):
    """Compare real before/after values independently of a repair's own claims."""
    verified = []
    for row in document["changes"]:
        before_path, after_path = prefix + row["file"], prefix + "v2/" + row["file"]
        if "pointer" in row:
            before = _pointer(reader.document(before_path), row["pointer"])
            after = _pointer(reader.document(after_path), row["pointer"])
            if (before, after) != (row["before"], row["after"]):
                raise ValueError("historical repair does not match actual before/after fields")
        else:
            before = reader.read(before_path).decode("utf-8-sig")
            after = reader.read(after_path).decode("utf-8-sig")
            if before.count(row["before"]) != 1 or after.count(row["after"]) != 1:
                raise ValueError("historical prose repair lacks unique actual before/after")
        verified.append({**row, "before_evidence": reader.ref(before_path), "after_evidence": reader.ref(after_path)})
    return verified


def _record(case_id, item_ids, error_kind, events, revisions, source_group):
    for index, event in enumerate(events):
        event["ordinal"] = index
        event["id"] = f"{case_id}:event:{index}"
        event["source_group"] = source_group
    return {"id": case_id, "item_ids": item_ids, "error_kind_reported_by_original_review": error_kind,
            "events": events, "revisions": revisions,
            "source_group": source_group,
            "order_basis": "Explicit locked P/C/A references and revision succession, not filesystem mtime",
            "probability_estimates": None, "runtime_estimates": None,
            "limits": ["Finite selected historical cases are not a population error-rate or independence calibration.",
                       "Repeated use of the same source, candidate and prior reports is correlated evidence, not independent votes.",
                       "No historical disposition authorizes a new candidate, current applicability, installation or production resumption."]}


def _wing_event_record(reader):
    family = "void-nirvana-interfaces/"
    p, c, a = FAMILY_BASE + family, COUNTER + family, ADJUDICATOR + family
    source = [f"SU-000919-P{i:04d}" for i in range(30, 37)]
    events = [
        _event(reader, P_ID, "P", "v1", p + "producer.md", p + "output-locks.json", "candidate-frozen"),
        _event(reader, C_ID, "C", "v1", c + "counter-review.md", c + "counter-output-locks.json",
               "supported-without-mandatory-repair", required_text=("无",)),
        _event(reader, A_ID, "A", "v1", a + "adjudication.md", a + "output-locks.json", "rework-required",
               issue="two wingbeats is not two wings detaching; earlier C missed the action error",
               required_text=("原文不是两次振翅", "驳回"), source_paragraphs=source,
               decision_utc="2026-10-18T11:18:58.8586683Z"),
        _event(reader, P_ID, "P", "v2", p + "v2/revision.md", p + "v2/output-locks.json", "local-repair-frozen",
               required_text=("原 two wingbeats", "6载体"), source_paragraphs=source),
        _event(reader, C_ID, "C", "v2", c + "v2/counter-review.md", c + "v2/counter-output-locks.json", "repair-supported",
               required_text=("我的原C漏检", "唯一动作错误已解决"), source_paragraphs=source),
        _event(reader, A_ID, "A", "v2", a + "v2/adjudication.md", a + "v2/output-locks.json", "accepted-historically",
               required_text=("**accepted**", "六处"), source_paragraphs=source,
               decision_utc="2026-10-18T11:44:53.7054545Z"),
    ]
    repair = reader.document(p + "v2/exact-repair-deltas.json")
    result = _record("wing-2445", ["NOM-002445"], "action-and-patient-misdescription",
                     events, _assert_repair(reader, p, repair), "same-919-30-36-and-locked-candidate")
    result["discovery_role"] = "A"
    result["prior_C_missed_issue"] = True
    result["unresolved_final_responsibility"] = False
    return result


def _location_event_record(reader):
    family = "bounded-final-thirteen/"
    p, c = FAMILY_BASE + family, COUNTER + family
    source = [f"SU-001718-P{i:04d}" for i in range(49, 56)]
    events = [
        _event(reader, P_ID, "P", "v1", p + "producer.md", p + "output-locks.json", "candidate-frozen"),
        _event(reader, C_ID, "C", "v1", c + "m3-counter-review.md", c + "m3-counter-output-locks.json", "rework-required",
               issue="an uncertain location proposition was changed to an uncertain agent attribution",
               required_text=("C-F13-01", "位置推测写成行为归因"), source_paragraphs=source),
        _event(reader, P_ID, "P", "v2", p + "v2/revision.md", p + "v2/output-locks.json", "local-repair-frozen",
               required_text=("七个既有新载荷",)),
        _event(reader, C_ID, "C", "v2", c + "v2/m3-counter-review.md", c + "v2/m3-counter-output-locks.json", "repair-supported-A-pending",
               required_text=("C-F13-01 已解决", "交真正 A"), source_paragraphs=source[1:5],
               decision_utc="2026-10-18T12:31:15.5858770Z"),
    ]
    repair = reader.document(p + "v2/exact-repair-deltas.json")
    verified = []
    for location in repair["locations"]:
        filename = location[0]
        before_path, after_path = p + filename, p + "v2/" + filename
        if len(location) == 3:
            before = _pointer(reader.rows(before_path)[location[1] - 1], location[2])
            after = _pointer(reader.rows(after_path)[location[1] - 1], location[2])
        elif filename.endswith(".json"):
            before = _pointer(reader.document(before_path), location[1])
            after = _pointer(reader.document(after_path), location[1])
        else:
            before, after = reader.read(before_path).decode("utf-8-sig"), reader.read(after_path).decode("utf-8-sig")
        if before.count(repair["before_subclause"]) != 1 or after.count(repair["after_subclause"]) != 1:
            raise ValueError("location repair is absent or nonunique in actual fields")
        verified.append({"location": location, "before_subclause": repair["before_subclause"], "after_subclause": repair["after_subclause"],
                         "before_evidence": reader.ref(before_path), "after_evidence": reader.ref(after_path)})
    result = _record("location-2750", ["NOM-002750"], "uncertainty-proposition-location-to-agent", events, verified,
                     "same-1718-49-55-and-locked-candidate")
    result["discovery_role"] = "C"
    result["unresolved_final_responsibility"] = True
    result["missing_event"] = "Real v2 C explicitly hands to A; no v2 A event supplied in this bounded record."
    return result


def _mirror_event_record(reader):
    family = "dao-void-six/"
    p, c, a = FAMILY_BASE + family, COUNTER + family, ADJUDICATOR + family
    events = [
        _event(reader, P_ID, "P", "v1", p + "producer.md", p + "output-locks.json", "candidate-frozen"),
        _event(reader, C_ID, "C", "v1", c + "counter-review.md", c + "counter-output-locks.json", "rework-required",
               issue="approved-direction table risk replacement omitted its current producer mirror",
               required_text=("C-DV-01", "却没有给这个当前P镜像操作")),
        _event(reader, P_ID, "P", "v2", p + "v2/revision.md", p + "v2/output-locks.json", "one-exact-mirror-added",
               required_text=("不是新文学选择", "15＋1")),
        _event(reader, C_ID, "C", "v2", c + "v2/counter-review.md", c + "v2/counter-output-locks.json", "repair-supported",
               required_text=("C-DV-01 已由准确 v2 解决", "新读中文段数0")),
        _event(reader, A_ID, "A", "v2", a + "v2/adjudication.md", a + "v2/output-locks.json", "accepted-historically",
               required_text=("**accepted**", "15＋1"), decision_utc="2026-10-18T12:02:13.5461315Z"),
    ]
    mirror = reader.document(p + "v2/exact-mirror-delta.json")
    old_table_change = reader.document(p + "exact-field-deltas.json")["field_changes"][14]
    if old_table_change["after"] != mirror["after"]:
        raise ValueError("mirror after does not equal the already proposed table after")
    if reader.ref(mirror["document"])["sha256"] != mirror["document_sha256"]:
        raise ValueError("locked historical current mirror source has changed")
    if _pointer(reader.document(mirror["document"]), mirror["pointer"]) != mirror["before"]:
        raise ValueError("actual mirror before differs from exact repair")
    result = _record("mirror-214", ["NOM-000214"], "current-projection-omission", events,
                     [{**mirror, "table_after_evidence": reader.ref(p + "exact-field-deltas.json"),
                       "repair_evidence": reader.ref(p + "v2/exact-mirror-delta.json")}], "same-ENPR-000277-and-current-CULTURE-projection")
    result["discovery_role"] = "C"
    result["semantic_judgment_changed_by_repair"] = False
    result["unresolved_final_responsibility"] = False
    return result


def load_real_event_records(root):
    """Lightweight events and exact field checks; no source rereading or API."""
    reader = _Evidence(root)
    records = [build(reader) for build in (_wing_event_record, _location_event_record, _mirror_event_record)]
    for relative, raw in reader.raw.items():
        if (Path(root) / relative).read_bytes() != raw:
            raise ValueError("decision evidence changed while reading: " + relative)
    return {"records": {record["id"]: record for record in records}, "evidence": list(reader.refs.values()),
            "validation": {"cases": len(records), "new_model_calls": 0, "formal_writes": 0,
                           "historical_acceptance_not_truth": True}}


def _binding(candidate):
    return {key: candidate[key] for key in ("scope", "source_version", "condition_version")} | {"candidate_id": candidate["id"]}


def _candidate(identity, scope, source_version, exact_value, features, evidence_refs=()):
    return {"id": identity, "scope": "exact-scope:" + _sha(_encoded(scope)), "scope_details": scope, "source_version": source_version,
            "condition_version": _sha(_encoded(exact_value)), "features": features,
            "evidence_refs": list(evidence_refs),
            "input_view_limit": "Explicit coordination/readback entrances; not a claim of a complete sufficient literary review packet."}


def _evidence(identity, candidate, group, kind, worlds, refs, **metadata):
    return {"id": identity, **_binding(candidate), "source_group": group,
            "claim_id": identity, "kind": kind, "possible_worlds": list(worlds),
            "evidence_refs": refs, **metadata}


def _action(identity, kind, candidate_id, requires, outcomes, refs, cost=1):
    return {"id": identity, "kind": kind, "candidate_id": candidate_id, "requires": list(requires),
            "outcomes": outcomes, "cost": cost, "duration": {"kind": "unknown"}, "evidence_refs": refs,
            "cost_basis": "Explicit archived-report handling or exact field/consumer operations; not seconds, tokens, credits or a severity score."}


def _base_case(identity, candidates, worlds, defects, initial, consumers):
    return {"schema_version": 1, "id": identity, "case_id": identity,
            "candidates": candidates, "worlds": worlds, "defects": defects,
            "evidence": [], "actions": [], "initial": {"candidate_id": initial, "evidence_ids": [], "consumer_versions": consumers},
            "targets": {"max_loss": 0, "require_current_consumers": True, "require_approval": True},
            "limits": {"max_depth": 6, "max_states": 5000},
            "formal_acceptance_granted": False,
            "case_mode": "history-reconstruction with explicitly labelled unresolved forward boundary",
            "interpretation": "Finite archive-disposition worlds, not calibrated probabilities or a complete model of literary truth. Zero loss means only the explicitly listed historical mandatory revision is no longer open.",
            "future_model_runtime_and_quality": "unknown; this archive replay cannot predict future model success"}


def _complete_response_boundaries(case):
    """Keep all possible worlds, including an unavailable/inapplicable record.

    The historical observation remains separate. These extra no-information
    envelopes are not measured failure rates or a full future response model.
    """
    worlds = {row["id"] for row in case["worlds"]}
    for action in case["actions"]:
        covered = set().union(*(set(outcome["possible_worlds"]) for outcome in action["outcomes"]))
        if covered != worlds:
            action["outcomes"].append({"id": "record-unavailable-or-not-applicable", "possible_worlds": sorted(worlds),
                                        "add_evidence": [], "no_information": True})
            action["unobserved_branch_note"] = "Conservative unidentified applicability/failure boundary; not an observed probability."


def _compile_repair_case(reader, record):
    identity = record["id"]
    scope = {"item_ids": record["item_ids"], "revision_locations": len(record["revisions"])}
    if identity == "wing-2445":
        source_ref = reader.ref(FAMILY_BASE + "void-nirvana-interfaces/source-bound-constructions.json")
        before, after = record["revisions"][0]["before"], record["revisions"][0]["after"]
        changes = {"main_name_changed": False, "action_and_patient_conditions_changed": True,
                   "exact_repaired_locations": 6, "first_discoverer": "A", "prior_C_missed_error": True}
    elif identity == "location-2750":
        source_ref = reader.ref(FAMILY_BASE + "bounded-final-thirteen/source-window.json")
        before, after = record["revisions"][0]["before_subclause"], record["revisions"][0]["after_subclause"]
        changes = {"main_name_changed": False, "uncertainty_marker_preserved": "推测" in before and "推测" in after,
                   "uncertain_proposition_changed": True, "exact_repaired_locations": 7, "first_discoverer": "C"}
    else:
        source_ref = reader.ref(record["revisions"][0]["document"])
        before, after = record["revisions"][0]["before"], record["revisions"][0]["after"]
        changes = {"new_semantic_choice": False, "exact_same_as_original_table_after": True,
                   "current_mirror_changed": True, "exact_repaired_locations": 1, "first_discoverer": "C"}
    before_refs = [record["events"][0]["evidence"][0], source_ref]
    new_p_event = next(event for event in record["events"] if event["role"] == "P" and event["candidate_version"] == "v2")
    after_refs = [new_p_event["evidence"][0], source_ref]
    for revision in record["revisions"]:
        if revision.get("before_evidence") and revision["before_evidence"] not in before_refs:
            before_refs.append(revision["before_evidence"])
        if revision.get("after_evidence") and revision["after_evidence"] not in after_refs:
            after_refs.append(revision["after_evidence"])
        if revision.get("repair_evidence") and revision["repair_evidence"] not in after_refs:
            after_refs.append(revision["repair_evidence"])
    if identity == "mirror-214":
        # The narrow successor is the unchanged full P plus this one added
        # mirror operation, not a standalone new literary proposal.
        after_refs.append(record["events"][0]["evidence"][0])
        before_refs.append(record["revisions"][0]["table_after_evidence"])
        after_refs.append(record["revisions"][0]["table_after_evidence"])
    old = _candidate(identity + ":v1", scope, source_ref["sha256"], before, {"value": before, "version": "v1"}, before_refs)
    candidate_changes = {key: value for key, value in changes.items() if key not in {"first_discoverer", "prior_C_missed_error"}}
    new = _candidate(identity + ":v2", scope, source_ref["sha256"], after, {"value": after, "version": "v2", **candidate_changes}, after_refs)
    defect_id = identity + ":recorded-mandatory-revision"
    worlds = [
        {"id": "no-recorded-defect", "defects": {old["id"]: [], new["id"]: []}},
        {"id": "old-defect-fixed", "defects": {old["id"]: [defect_id], new["id"]: []}},
        {"id": "old-defect-persists", "defects": {old["id"]: [defect_id], new["id"]: [defect_id]}},
    ]
    all_worlds = [world["id"] for world in worlds]
    defect_event = next(event for event in record["events"] if event["reported_finding"] == "rework-required")
    consumers = {identity + ":consumer:" + str(index): old["id"] for index in range(len(record["revisions"]))}
    case = _base_case(identity, [old, new], worlds,
                      [{"id": defect_id, "loss": 1, "evidence_refs": defect_event["evidence"],
                        "loss_basis": "One historically recorded mandatory revision, not a subjective literary severity or a probability."}],
                      old["id"], consumers)
    replays, predecessor, last_approval = [], [], None
    # The frozen initial P is the starting candidate, not an extra model call.
    for event in record["events"][1:]:
        current = old if event["candidate_version"] == "v1" else new
        event_id = event["id"]
        finding = event["reported_finding"]
        if event["role"] == "P":
            evidence = _evidence(event_id, new, record["source_group"], "report", all_worlds, event["evidence"],
                                 reported_finding=finding)
            action = _action("correct-local", "correct", old["id"], predecessor,
                             [{"id": "frozen-successor", "possible_worlds": all_worlds, "candidate_id": new["id"],
                               "add_evidence": [event_id], "revoke_evidence": list(predecessor)}],
                             event["evidence"], len(record["revisions"]))
            outcome_id = "frozen-successor"
        else:
            possible = ["old-defect-fixed", "old-defect-persists"] if finding == "rework-required" else all_worlds
            if finding in {"repair-supported", "repair-supported-A-pending"}:
                # This records the explicit closure of the named historical
                # mandatory issue. It is not general C infallibility or proof
                # that the successor has no other literary defects.
                possible = ["old-defect-fixed"]
            kind = "report"
            metadata = {"reported_finding": finding, "historical_disposition_not_correctness_truth": True}
            if finding == "accepted-historically":
                possible, kind = all_worlds, "approval"
                metadata.update(record_status="accepted", task_id=event["identity"])
                last_approval = event_id
            evidence = _evidence(event_id, current, record["source_group"], kind, possible, event["evidence"], **metadata)
            action = _action("read-" + event_id, "read", current["id"], predecessor,
                             [{"id": "archived-report", "possible_worlds": possible, "add_evidence": [event_id]}], event["evidence"])
            action["archive_only"] = True
            action["not_a_future_model_prediction"] = True
            outcome_id = "archived-report"
        case["evidence"].append(evidence)
        case["actions"].append(action)
        replays.append({"action_id": action["id"], "outcome_id": outcome_id})
        predecessor = [event_id]
    if last_approval is not None:
        publication = _action("propagate-exact-successor", "propagate", new["id"], [last_approval],
                              [{"id": "all-declared-locations-current", "possible_worlds": all_worlds,
                                "add_evidence": [], "propagate_to": list(consumers)}],
                              record["revisions"][0].get("after_evidence", record["revisions"][0].get("repair_evidence")) and
                              [record["revisions"][0].get("after_evidence", record["revisions"][0].get("repair_evidence"))], len(consumers))
        publication["validation_only"] = "In-memory propagation of the historical successor; formal/current project consumers are not written."
        case["actions"].append(publication)
        replays.append({"action_id": publication["id"], "outcome_id": "all-declared-locations-current"})
    else:
        case["actions"].append(_action("wait-for-real-A", "wait", new["id"], predecessor,
            [{"id": "no-new-information", "possible_worlds": all_worlds, "add_evidence": [], "no_information": True},
             {"id": "unavailable-or-failed", "possible_worlds": all_worlds, "add_evidence": [], "no_information": True}], record["events"][-1]["evidence"]))
        case["actions"][-1]["case_mode"] = "forward-planning; no real A response is available"
        case["actions"][-1]["forward_effect"] = "entirely unidentified; no-information/failure branches are boundaries, not an exhaustive prediction that future review can never help"
    case["validation"] = {"expected_final": {"candidate_id": new["id"], "stop_allowed": last_approval is not None,
                                               "missing_approval": last_approval is None},
                          "feature_changes": changes, "event_record": record,
                          "archive_order_not_action_durations": True}
    return case, replays


def _names_reuse_case(reader):
    prefix = FAMILY_BASE + "cultural-personal-names-six/"
    reader.frozen(prefix)
    scope_rows = [row for row in reader.rows(prefix + "actual-use-successors.jsonl") if row["item_id"] == "NOM-001122"]
    if len(scope_rows) != 95 or len({row["local_use_key"] for row in scope_rows}) != 95:
        raise ValueError("exact historical 1122 use scope differs")
    approval_ref, approval_meta = _locked_report(reader, ADJUDICATOR + "cultural-personal-names-six/adjudication.md",
                                                ADJUDICATOR + "cultural-personal-names-six/output-locks.json")
    report = reader.read(approval_ref["path"]).decode("utf-8-sig")
    if "95消费单元" not in report or "disposition: accepted" not in report:
        raise ValueError("historical 1122 acceptance scope marker differs")
    if A_ID not in report:
        raise ValueError("1122 approval identity is not declared by the exact source report")
    if reader.ref(prefix + "output-locks.json")["sha256"] not in report:
        raise ValueError("1122 A does not bind the exact producer output lock")
    source_ref = reader.ref(prefix + "source-read-locks.json")
    use_ref = reader.ref(prefix + "actual-use-successors.jsonl")
    candidate_refs = [reader.ref(prefix + "producer.md"), reader.ref(prefix + "proposal.json"), use_ref, source_ref]
    scope = {"item_ids": ["NOM-001122"], "local_use_keys": [row["local_use_key"] for row in scope_rows]}
    current = _candidate("names-1122:exact-historical", scope, source_ref["sha256"], scope_rows,
                         {"use_count": 95, "paragraph_count": len({row["source_paragraph_id"] for row in scope_rows}),
                          "reuse_requires_exact_source_conditions_and_responsibility": True}, candidate_refs)
    before_values = [{"local_use_key": row["local_use_key"], "before_licensed_expression": row["before_licensed_expression"],
                      "before_limit": row["before_limit"], "voice_and_conditions": row["voice_and_conditions"]} for row in scope_rows]
    old = _candidate("names-1122:old-carrier", scope, source_ref["sha256"], before_values, {"historical_old_projection": True}, [use_ref, source_ref])
    worlds = [{"id": "exact-recorded-scope", "defects": {old["id"]: [], current["id"]: []}}]
    possible = ["exact-recorded-scope"]
    consumers = {row["local_use_key"]: old["id"] for row in scope_rows}
    case = _base_case("names-1122", [old, current], worlds, [], current["id"], consumers)
    checked = _evidence("exact-locked-scope-checked", current, "same-1122-95-use-records", "source", possible, [source_ref, use_ref])
    approval = _evidence("prior-A-exact-scope", current, "same-1122-PCA", "approval", possible, [approval_ref],
                         record_status="accepted", task_id=A_ID)
    case["evidence"] = [checked, approval]
    case["actions"] = [
        _action("check-exact-scope", "read", current["id"], [],
                [{"id": "same-locked-values", "possible_worlds": possible, "add_evidence": [checked["id"]]}], [source_ref, use_ref], 95),
        _action("read-prior-A", "read", current["id"], [checked["id"]],
                [{"id": "exact-historical-approval", "possible_worlds": possible, "add_evidence": [approval["id"]]}], [approval_ref]),
        _action("propagate-exact-95", "propagate", current["id"], [approval["id"], checked["id"]],
                [{"id": "all-95-current", "possible_worlds": possible, "add_evidence": [], "propagate_to": list(consumers)}], [use_ref], 95),
    ]
    case["validation"] = {"expected_final": {"candidate_id": current["id"], "stop_allowed": True, "missing_approval": False},
                          "feature_changes": {"exact_historical_conditions_unchanged": True},
                          "not_current_project_applicability_check": True,
                          "recorded_A_disposition": approval_meta.get("disposition")}
    return case, [{"action_id": action["id"], "outcome_id": action["outcomes"][0]["id"]} for action in case["actions"]]


def _emptiness_pending_case(reader):
    prefix = FAMILY_BASE + "emptiness-family/"
    reader.frozen(prefix)
    proposal = reader.document(prefix + "proposal.json")
    producer_ref, metadata = _locked_report(reader, prefix + "producer.md", prefix + "output-locks.json")
    if "no formal acceptance" not in metadata["status"]:
        raise ValueError("Emptiness frozen status no longer matches this pending historical case")
    source_ref = reader.ref(prefix + "source-bound-constructions.json")
    scope = {"item_ids": sorted(row["item_id"] for row in proposal["items"])}
    candidate = _candidate("emptiness:unreviewed-frozen-P", scope, source_ref["sha256"], proposal,
                           {"frozen_P": True, "independent_C_and_A_unobserved": True},
                           [producer_ref, reader.ref(prefix + "proposal.json"), source_ref,
                            reader.ref(prefix + "source-window.json"), reader.ref(prefix + "professional-sources.json"),
                            reader.ref(prefix + "current-use-deltas.jsonl")])
    possible = ["no-specific-defect-yet-recorded", "unassessed-change-risk"]
    unknown_defect = "emptiness:unassessed-change"
    case = _base_case("emptiness-pending", [candidate],
                      [{"id": possible[0], "defects": {candidate["id"]: []}},
                       {"id": possible[1], "defects": {candidate["id"]: [unknown_defect]}}],
                      [{"id": unknown_defect, "loss": None, "evidence_refs": [producer_ref],
                        "meaning": "Unreviewed semantic change; severity/probability are unidentified, not an asserted discovered mandatory error."}],
                      candidate["id"], {})
    producer = _evidence("read-existing-P", candidate, "same-emptiness-frozen-P", "report", possible, [producer_ref],
                         reported_status=metadata["status"])
    case["evidence"] = [producer]
    case["actions"] = [
        _action("read-frozen-P", "read", candidate["id"], [],
                [{"id": "frozen-not-approved", "possible_worlds": possible, "add_evidence": [producer["id"]]}], [producer_ref]),
        _action("request-unobserved-independent-review", "check", candidate["id"], [producer["id"]],
                [{"id": "no-information", "possible_worlds": possible, "add_evidence": [], "no_information": True},
                 {"id": "failure-or-unavailable", "possible_worlds": possible, "add_evidence": [], "no_information": True}], [producer_ref]),
    ]
    case["actions"][-1]["future_unobserved_action"] = True
    case["actions"][-1]["case_mode"] = "forward-planning"
    case["actions"][-1]["unknown_response_boundary"] = "No favorable future report, reviewer identity, approval or success probability is invented."
    case["actions"][-1]["forward_effect"] = "entirely unidentified; no-information/failure branches are boundaries, not an exhaustive future outcome model"
    case["validation"] = {"expected_final": {"candidate_id": candidate["id"], "stop_allowed": False, "missing_approval": True},
                          "feature_changes": {"source_scope_count": len(scope["item_ids"]), "no_new_C_A": True},
                          "no_recorded_mandatory_defect_does_not_mean_proven_quality": True}
    return case, [{"action_id": "read-frozen-P", "outcome_id": "frozen-not-approved"}]


def build_real_decision_cases(root):
    """Bounded dynamic cases; solver gets no chronological replay oracle."""
    reader = _Evidence(root)
    records = [build(reader) for build in (_wing_event_record, _location_event_record, _mirror_event_record)]
    cases, replays = {}, {}
    for record in records:
        case, replay = _compile_repair_case(reader, record)
        cases[case["id"]], replays[case["id"]] = case, replay
    for builder in (_names_reuse_case, _emptiness_pending_case):
        case, replay = builder(reader)
        cases[case["id"]], replays[case["id"]] = case, replay
    for case in cases.values():
        _complete_response_boundaries(case)
    for relative, raw in reader.raw.items():
        if (Path(root) / relative).read_bytes() != raw:
            raise ValueError("decision evidence changed while reading: " + relative)
    validation = {identity: case.pop("validation") for identity, case in cases.items()}
    return {"cases": cases, "evidence": list(reader.refs.values()), "replays": replays, "validation": validation}
