from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent.parent
ROOT = JOB.parents[3]
BUILD = JOB / "build"
TASK_ID_EXPECTED = "01a12b60-b16a-7931-a499-cb6aa888d2a4"
P_JSON = JOB / "data/nomenclature/discovery/m2-d9a4-completion-state-20261011.producer.json"
P_MD = JOB / "data/nomenclature/discovery/m2-d9a4-completion-state-20261011.producer.md"
RECEIPT_CANDIDATE = BUILD / "receipt-candidate.json"
SUBJECT = "3DCADEFA0372AD184C7FA153ABAE3DFEE19A4CD87DE363017E6453E6D1450168"
SCREENING = "F7ADD9219D9F1FABBC271EE8AF5FF5C7C93BA0596430DEEF1A1596BF76F983A6"
SOURCE = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"
CENSUS = "6391A8DD1B087F304B53799E20D975EABDFBD5E6719973BF14DAEA9E4D9E9B63"
PROJECTION = "9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC"
PRIOR_SUBJECT = "291E221095F8F04350F65CE67F67350CB7B6232887DA11BF87A0D942ADB312B8"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    first = (JOB / "stdout.jsonl").read_bytes().splitlines()[0]
    event = json.loads(first.decode("utf-8"))
    if event.get("type") != "thread.started" or event.get("thread_id") != TASK_ID_EXPECTED:
        raise RuntimeError("current task identity does not match the first thread.started event")
    task_id = event["thread_id"]
    event_hash = sha_bytes(first)

    input_lock_path = BUILD / "input-locks.json"
    output_lock_path = BUILD / "output-locks.json"
    standard_path = BUILD / "standard-check.json"
    prep_path = BUILD / "preparation-check.json"
    manifest_path = BUILD / "candidate-root/nomenclature/manifest.json"
    receipt_table_path = BUILD / "candidate-root/task-receipts.tsv"
    input_lock = read_json(input_lock_path)
    output_lock = read_json(output_lock_path)
    standard = read_json(standard_path)
    prep = read_json(prep_path)
    manifest = read_json(manifest_path)

    if input_lock["task_id"] != task_id or output_lock["task_id"] != task_id:
        raise RuntimeError("input/output locks use the wrong task identity")
    if output_lock["subject_sha256"] != SUBJECT or output_lock["candidate_file_count"] != 68:
        raise RuntimeError("candidate output lock subject/count mismatch")
    if standard["calculation"]["subject_sha256"] != SUBJECT:
        raise RuntimeError("standard calculation subject mismatch")
    if standard["calculation"]["chinese_projection_sha256"] != PROJECTION:
        raise RuntimeError("standard calculation projection mismatch")
    if manifest["chinese_research_complete"] is not True or manifest["english_naming_complete"] is not False:
        raise RuntimeError("candidate manifest completion flags mismatch")
    if prep["governance_119"]["total_rows"] != 119 or not prep["governance_119"]["exact_row_values_matched"]:
        raise RuntimeError("119-row zero-difference verification missing")
    if standard["standard_disposition"]["status"] != "refused" or standard["nomenclature"]["error_count"] != 120:
        raise RuntimeError("standard dry-run does not contain the expected actual refusal")
    if sha_file(receipt_table_path) != output_lock["files"][[r["path"] for r in output_lock["files"]].index("task-receipts.tsv")]["sha256"]:
        raise RuntimeError("candidate task-receipts.tsv drifted after its output lock")

    created = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    text = P_MD.read_text(encoding="utf-8")
    text, count = re.subn(r"(?m)^created_at: .*?$", f"created_at: {created}", text, count=1)
    if count != 1:
        raise RuntimeError("producer markdown created_at line is missing or duplicated")
    P_MD.write_text(text, encoding="utf-8")
    md_hash = sha_file(P_MD)

    p_rel = "data/nomenclature/discovery/m2-d9a4-completion-state-20261011.producer.json"
    c_rel = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.counter-review.json"
    a_rel = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.adjudication.json"
    fi_governance = "build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01/build/governance-119-adjudication.json"
    fh_receipt = "build/cli-construction/m2-d9a4-three-sentences-counter-20261011-fh/job-01/build/receipt-candidate.json"
    fi_receipt = "build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01/build/receipt-candidate.json"
    p_md_rel = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.producer.md"
    c_md_rel = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.counter-review.md"
    a_md_rel = "data/nomenclature/discovery/m2-d9a4-three-sentences-20261011.adjudication.md"

    record = {
        "schema_version": 2,
        "stage": "M2",
        "scope_id": "PROJECT",
        "task_id": task_id,
        "title": "D9A4 M2 PROJECT completion-state successor",
        "status": "completed-producer-candidate; not accepted",
        "created_at": created,
        "producer_receipt_id": "RCP-20261011-5010",
        "subject_sha256": SUBJECT,
        "screening_sha256": SCREENING,
        "source_critical_sha256": SOURCE,
        "chinese_projection_sha256": PROJECTION,
        "input_census_sha256": CENSUS,
        "identity_source": {
            "path": rel(JOB / "stdout.jsonl"),
            "event": event,
            "first_event_sha256": event_hash,
            "hash_scope": "first event bytes excluding line terminator",
            "host_owned_read_only": True,
        },
        "input_manifest": {
            "path": rel(input_lock_path),
            "sha256": sha_file(input_lock_path),
            "locked_input_count": len(input_lock["locked_inputs"]),
        },
        "candidate_root": {
            "path": rel(BUILD / "candidate-root"),
            "candidate_file_count": output_lock["candidate_file_count"],
            "candidate_tree_sha256": output_lock["candidate_tree_sha256"],
        },
        "candidate_output_locks": {
            "path": rel(output_lock_path),
            "sha256": sha_file(output_lock_path),
            "candidate_file_count": output_lock["candidate_file_count"],
            "base_candidate_tree_sha256": output_lock["base_candidate"]["candidate_tree_sha256"],
        },
        "readable_producer": {"path": p_md_rel, "sha256": md_hash},
        "generator": {
            "candidate_preparation": {
                "path": rel(BUILD / "prepare_candidate.py"),
                "sha256": sha_file(BUILD / "prepare_candidate.py"),
            },
            "standard_check_driver": {
                "path": rel(BUILD / "run_standard_check.py"),
                "sha256": sha_file(BUILD / "run_standard_check.py"),
            },
            "dossier_serializer": {
                "path": rel(Path(__file__)),
                "sha256": sha_file(Path(__file__)),
            },
        },
        "locked_predecessor_chain": {
            "prior_accepted_subject_sha256": PRIOR_SUBJECT,
            "producer": {
                "task_id": "01a12b28-ee61-7bd1-b763-1275131576a8",
                "receipt_id": "RCP-20261011-5007",
                "json": {"path": p_rel, "sha256": "6749D2CDAE9FD06694686EDEEB1570C83A7C2B90330414800F21DED1FE8193F6"},
                "readable": {"path": p_md_rel, "sha256": "9232D16DA5B1A2EB95DC58BD5A2165AAE37C39F8869D92F929D4847647B347A4"},
            },
            "counter_review": {
                "task_id": "01a12b3a-b2d6-7e10-91f2-55a6de61c42d",
                "receipt_id": "RCP-20261011-5008",
                "json": {"path": c_rel, "sha256": "C6F197FAE235483018103286FC0D739B500FF5CA03003BAC2DE41114DF573BF3"},
                "readable": {"path": c_md_rel, "sha256": "C647563E68F71923B2C378BD5A2165AAE37C39F8869D92F929D4847647B347A4"},
                "disposition": "pass bounded to actual review and inherited scope",
            },
            "adjudication": {
                "task_id": "01a12b4b-7fda-7302-bc03-4777d7f18e3b",
                "receipt_id": "RCP-20261011-5009",
                "json": {"path": a_rel, "sha256": "F790EF7FA7852DDCB1A8B33708119A1D2B3D9C76DA5076D0B58E4FA3C957AABE"},
                "readable": {"path": a_md_rel, "sha256": "7DF717B5FE99B268BFAAC982D2C75FB2D121F490C55AAA798EB10CF3FDC00D80"},
                "disposition": "accepted",
                "literary_adjudication_complete": True,
                "stage_accepted": False,
                "formal_acceptance": False,
            },
            "lifecycle_in_successor_registry": {
                "receipts": ["RCP-20261011-5007", "RCP-20261011-5008", "RCP-20261011-5009"],
                "status": "superseded",
                "literary_acceptance_revoked": False,
                "reason": "completion-state successor binds the new subject",
            },
        },
        "completion_state": {
            "candidate_manifest_path": rel(manifest_path),
            "changed_field": "chinese_research_complete",
            "before": False,
            "after": True,
            "manifest_sha256_before": "FBB5114D8518B76C76680B382C420308D0B83D269AF9D803E1B3B144293374B2",
            "manifest_sha256_after": sha_file(manifest_path),
            "english_naming_complete": False,
            "old_subject_sha256": PRIOR_SUBJECT,
            "new_subject_sha256": SUBJECT,
            "chinese_projection_sha256": PROJECTION,
            "meaning": "candidate final completion state conditional on the new accepted chain; it is not formal M2 acceptance",
        },
        "candidate_delta": {
            "base_candidate": {
                "path": "build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01/build/candidate-root",
                "output_locks_sha256": "48806486DC6EA6A24C002BE4AB2A39F0EAB1A3ADA95F1CEF78170303A6195256",
                "file_count": 68,
                "tree_sha256": "2129F95C13D2BE549D1A0E0C21367D85F532B51B4B0E3E4BF6B1F0EFFFB19AEE",
            },
            "candidate_file_count": 68,
            "candidate_tree_sha256": output_lock["candidate_tree_sha256"],
            "changed_paths": ["nomenclature/manifest.json", "task-receipts.tsv"],
            "only_non_receipt_change": {
                "path": "nomenclature/manifest.json",
                "field": "chinese_research_complete",
                "before": False,
                "after": True,
            },
            "candidate_registry": {
                "path": rel(receipt_table_path),
                "sha256": sha_file(receipt_table_path),
                "appended_real_rows": ["RCP-20261011-5008", "RCP-20261011-5009"],
                "lifecycle_closed": ["RCP-20261011-5007", "RCP-20261011-5008", "RCP-20261011-5009"],
                "lifecycle_note": "FI文学接受继续有效；完成态后继另锁subject。",
                "P5010_row_created": False,
                "C5011_A5012_rows_created": False,
            },
            "other_66_files": "byte-identical to FF, including Chinese source, screening, items, sources, origin/NAME values and all locked attachments",
        },
        "governance_119": {
            "status": "inherit FI-accepted exact values and bounded responsibility; pointer changes not applied",
            "adjudication_attachment": {
                "path": fi_governance,
                "sha256": "521132B28691118E23ABC816E1E463E465E0C99352168516C5D7537B26CA20FD",
            },
            "total_rows": 119,
            "supported_origins": {
                "count": 13,
                "ids": "ZHOR-019252—019263; ZHOR-019266",
                "line_range": "chinese-origins.tsv:8877—8889",
                "current_pointer": "RCP-20261007-4001",
            },
            "reviewed_names": {
                "count": 106,
                "exact_values_and_limits": "locked FI governance-119-adjudication.json rows",
                "current_pointer": "RCP-20261007-4002",
            },
            "mechanical_comparison": {
                "all_119_current_exact_rows_match": True,
                "zero_differences": True,
                "current_evidence_and_review_pointers_unchanged": True,
            },
            "future_pointer_rule": "After independent C5011 confirms, the root may link the 13 origin fields to actual P5010 and 106 NAME fields to actual C5011; formal installation still requires actual accepted A5012 and final standard QA.",
            "limitations": "No claim of revisiting every external source or rereading all NAME windows; original authorship, evidence, dates, status and historical signatures remain unchanged.",
        },
        "inherited_valid_decisions": {
            "status": "inherit A5009 accepted conclusions and exact checked range; no new literary adjudication",
            "control_group_count": 1566,
            "composition": {
                "prior_valid_adjudications": 1533,
                "FE_bounded_support": 30,
                "three_direct_repairs": 3,
            },
            "actual_checked_scope": {
                "positive_or_identity_groups": 1549,
                "other_checked_groups": 17,
                "negative_review": "only FI-listed finite checks; no exhaustive re-review",
                "full_text_segments_directly_read_by_FI": 42,
                "group_review_repeated_here": False,
            },
            "substantive_limits": [
                "Three accepted first-name anchors retain their later uses, exact scope, disclosure timing and unresolved distinctions as recorded in the locked FI adjudication.",
                "Gongsun-family same-reference status remains unproven; do not assert identity or difference.",
                "The 26 notes, 8 proposed claims and local adoption priority remain as FI decided; Huoling-cao 058 and dry-wind N02 do not expand to their groups.",
                "DOS-008004 remains successor-03; FORM-000241 remains successor-04; preserve component-of and whole-boundary distinctions.",
                "ZHOR-020262 retains SU-001603-P0071 and 2026-10-11; old 006049 and 2026-08-28 remain unchanged.",
                "Five dictionary sources support limited name components and parallel imagery only; no forced ancient origin, first attestation, direct borrowing, clan history or fictional proof.",
                "X001, X002/X003, the original 27-item set, tea-realm item, B571 titles and unresolved R004/R021/R036/R037/R042/R043/R044 retain actual checked limits and blind spots.",
            ],
            "external_source_revisits": 0,
            "negative_pool_expanded": False,
            "reference_discovery_blind_spot_retained": True,
            "authoritative_readable_and_structured_adjudication": {
                "readable": {"path": a_md_rel, "sha256": "7DF717B5FE99B268BFAAC982D2C75FB2D121F490C55AAA798EB10CF3FDC00D80"},
                "structured": {"path": a_rel, "sha256": "F790EF7FA7852DDCB1A8B33708119A1D2B3D9C76DA5076D0B58E4FA3C957AABE"},
            },
        },
        "standard_calculation": {
            "path": rel(standard_path),
            "sha256": sha_file(standard_path),
            "performed_once": True,
            "api": "scripts.novel_pipeline.assemble_m2_repair(candidate_root, dry_run=True)",
            "candidate_validation_calls": 1,
            "subject_function": "scripts.novel_pipeline.m2_nomenclature_snapshot_subject_sha256",
            "candidate_manifest_chinese_research_complete": True,
            "candidate_manifest_english_naming_complete": False,
            "calculated_valid": standard["nomenclature"]["valid"],
            "calculated_chinese_research_complete": standard["nomenclature"]["chinese_research_complete"],
            "calculated_english_naming_complete": standard["nomenclature"]["english_naming_complete"],
            "error_count": standard["nomenclature"]["error_count"],
            "actual_pipeline_refusal": standard["standard_disposition"]["exception"],
            "displayed_actual_errors": standard["nomenclature"]["errors_in_standard_refusal"],
            "subject_sha256": SUBJECT,
            "chinese_projection_sha256": PROJECTION,
            "source_critical_sha256": SOURCE,
            "screening_sha256": SCREENING,
            "input_census_sha256": CENSUS,
            "screening": {
                "valid": True,
                "complete": True,
                "inputs": 3802,
                "groups": 2156,
                "groups_basis": "same screening and census hashes as locked prior standard calculation; not re-researched",
                "external_required": 1457,
                "external_satisfied": 1457,
            },
            "candidate_items": {"total": 3375, "active": 3355},
            "formal_writes": False,
            "interpretation": "The actual refusal is due to known stale 119 pointers and the missing accepted P/C/A linkage for the new subject, not a new research defect.",
        },
        "receipt_registry_disposition": {
            "closed_attempts_preserved": [
                "RCP-20261011-5001", "RCP-20261011-5002", "RCP-20261011-5003",
                "RCP-20261011-5004", "RCP-20261011-5005", "RCP-20261011-5006",
            ],
            "stale_4001_to_4003_preserved": True,
            "FH_FI_rows_appended_from_actual_receipt_candidates": [fh_receipt, fi_receipt],
            "5007_to_5009_status": "superseded",
            "new_P5010_registry_row": False,
            "future_C5011_A5012_rows_or_identities_or_outputs": False,
        },
        "receipt_candidate": {
            "path": rel(RECEIPT_CANDIDATE),
            "formal_registry_written": False,
            "receipt_id": "RCP-20261011-5010",
        },
        "review_chain": {
            "producer_receipt_id": "RCP-20261011-5010",
            "counter_review_receipt_id_reserved_only": "RCP-20261011-5011",
            "adjudication_receipt_id_reserved_only": "RCP-20261011-5012",
            "future_task_ids_or_outputs_created": False,
            "next_step": "A distinct actual C reviews this locked P; a third distinct actual A reads the complete locked P/C chain and explicitly disposes of it.",
        },
        "formal_acceptance": False,
        "english_work_started": False,
        "english_work_authorized": False,
        "formal_assembly_run": False,
        "production_conclusion": "P5010 freezes the exact completion-state successor while inheriting FI's accepted literary values. New C/A must examine this new subject. P does not formally accept M2.",
    }

    write_json(P_JSON, record)
    output_hash = sha_file(P_JSON)
    receipt = {
        "schema_version": 1,
        "formal_registry_written": False,
        "row": {
            "receipt_id": "RCP-20261011-5010",
            "task_id": task_id,
            "role": "producer",
            "stage": "M2",
            "scope_id": "PROJECT",
            "input_sha256": sha_file(input_lock_path),
            "output_path": "data/nomenclature/discovery/m2-d9a4-completion-state-20261011.producer.json",
            "output_sha256": output_hash,
            "review_of_receipt_id": "",
            "context_policy": "full-context",
            "status": "completed",
            "created_at": created,
            "notes": "完成态后继候选；继承FI已接受文学值，待独立新C/A和根正式装配；本收据尚未写入正式registry。",
        },
        "identity_source": {
            "path": rel(JOB / "stdout.jsonl"),
            "event_type": "thread.started",
            "thread_id": task_id,
            "first_event_sha256": event_hash,
            "hash_scope": "first event bytes excluding line terminator",
            "host_owned_read_only": True,
        },
    }
    write_json(RECEIPT_CANDIDATE, receipt)
    print(json.dumps({
        "created_at": created,
        "task_id": task_id,
        "producer_json": rel(P_JSON),
        "producer_json_sha256": output_hash,
        "producer_md_sha256": md_hash,
        "input_locks_sha256": sha_file(input_lock_path),
        "output_locks_sha256": sha_file(output_lock_path),
        "receipt_candidate_sha256": sha_file(RECEIPT_CANDIDATE),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()