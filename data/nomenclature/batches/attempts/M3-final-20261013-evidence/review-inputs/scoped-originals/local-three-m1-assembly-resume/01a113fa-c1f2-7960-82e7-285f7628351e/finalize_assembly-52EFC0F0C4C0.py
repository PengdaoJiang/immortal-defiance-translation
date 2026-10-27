from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
from pathlib import Path


REPO = Path(r".")
JOB = Path(__file__).resolve().parents[1]
BUILD = JOB / "build"
OLD_SCRIPT = REPO / "build/cli-construction/m3-local-three-m1-candidate-assembly-20261006-al/job-01/build/assemble_candidate.py"
EXPECTED_OLD_SCRIPT = "6FB1BABFAA300263337D9D1A145E12B962E9C665108AEBF44375352D5D020DCE"
EXPECTED_RECEIPTS = "F97295CDFA338F14576458D37C341806344461F3DC937C74D74773EB8358B6F7"


def load_helper():
    spec = importlib.util.spec_from_file_location("locked_candidate_assembly_finalizer", OLD_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load the locked assembly helper for candidate finalization")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if module.sha_file(OLD_SCRIPT) != EXPECTED_OLD_SCRIPT:
        raise RuntimeError("The previously locked assembly helper changed")
    module.JOB = JOB
    module.OUT = BUILD
    module.CANDIDATE = BUILD / "candidate-root"
    return module


def main() -> None:
    helper = load_helper()
    qa_path = BUILD / "standard-validation-results.json"
    registry_summary_path = BUILD / "candidate-registry-summary.json"
    copy_manifest_path = BUILD / "candidate-copy-manifest.tsv"
    candidate = helper.CANDIDATE
    qa = helper.load_json(qa_path)
    registry_summary = helper.load_json(registry_summary_path)
    if qa["pipeline_sha256"] != "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A":
        raise RuntimeError("Persisted QA report does not bind the authorized pipeline")
    receipt = qa["receipt_registry_validation"]
    final = qa["final_validate_chinese_alignment"]
    counts = qa["counts"]
    if not receipt["valid"] or receipt["errors"] or receipt["receipt_count"] != 2835:
        raise RuntimeError("Persisted standard receipt validation is not a complete pass")
    if not final["valid"] or not final["complete_for_translation"] or final["errors"]:
        raise RuntimeError("Persisted standard Chinese alignment validation is not a complete pass")
    if counts != {
        "batches": 182,
        "scope_rows": 2093,
        "final_scopes": 2093,
        "approved": 2036,
        "unresolvable": 57,
        "unresolved_source_condition_relations": 59,
        "patch_log_records": 391,
    }:
        raise RuntimeError(f"Persisted QA counts differ from the accepted adjudication: {counts}")
    assembly = qa["assembly"]
    if (
        assembly["batch_artifact_validator_calls_in_assemble_and_its_internal_validation"] != 364
        or assembly["batch_artifact_validator_calls_in_explicit_final_validation"] != 182
        or assembly["batch_artifact_validator_errors"]
    ):
        raise RuntimeError("Persisted M1 artifact validation call coverage is incomplete")
    if registry_summary["formal_prestate_rows"] != 2289 or registry_summary["superseded_old_m1_rows"] != 546 or registry_summary["appended_real_p_rows"] != 182 or registry_summary["appended_real_c_rows"] != 182 or registry_summary["appended_real_a_rows"] != 182 or registry_summary["candidate_rows"] != 2835:
        raise RuntimeError("Persisted registry assembly summary differs from the authorized row contract")

    old_gate = helper.load_json(REPO / "data/editorial/gate.json")
    new_gate = helper.load_json(candidate / "data/editorial/gate.json")
    m1_paths = {
        "data/alignment/zh-review.tsv",
        "data/editorial/issues.tsv",
        "data/editorial/issue-scopes.tsv",
        "data/editorial/patches.json",
        "data/editorial/typo-candidates.tsv",
    }
    old_entries = {row["path"]: row for row in old_gate["artifact_locks"]["full_text_alignment_completed"]}
    new_entries = {row["path"]: row for row in new_gate["artifact_locks"]["full_text_alignment_completed"]}
    if set(old_entries) != m1_paths or set(new_entries) != m1_paths:
        raise RuntimeError("The gate does not contain the exact five M1 artifact locks")
    changes = []
    for relative in sorted(m1_paths):
        if {key: value for key, value in old_entries[relative].items() if key != "sha256"} != {key: value for key, value in new_entries[relative].items() if key != "sha256"}:
            raise RuntimeError(f"A non-hash field changed in M1 gate lock {relative}")
        expected = helper.sha_file(candidate / relative)
        if new_entries[relative]["sha256"] != expected:
            raise RuntimeError(f"Candidate gate lock does not match candidate file {relative}")
        changes.append({"path": relative, "old_sha256": old_entries[relative]["sha256"], "candidate_sha256": new_entries[relative]["sha256"]})
    for group, entries in old_gate["artifact_locks"].items():
        if group != "full_text_alignment_completed" and new_gate["artifact_locks"][group] != entries:
            raise RuntimeError(f"A non-M1 gate lock group changed: {group}")
    for key in old_gate:
        if key != "artifact_locks" and new_gate[key] != old_gate[key]:
            raise RuntimeError(f"A non-lock gate field changed: {key}")
    helper.write_json(BUILD / "gate-m1-lock-diff.json", {
        "only_m1_five_artifact_hashes_changed": True,
        "changes": changes,
        "all_other_gate_content_unchanged": True,
        "comparison_rule": "compare all lock fields except sha256; each new sha256 equals its exact candidate artifact",
    })

    with copy_manifest_path.open("r", encoding="utf-8", newline="") as handle:
        copy_rows = list(csv.DictReader(handle, delimiter="\t"))
    copies = {row["candidate_path"]: row for row in copy_rows}
    protection, install_plan = helper.make_protection_and_install_files(registry_summary, copies)
    if install_plan["status"] != "candidate only; no formal root write performed":
        raise RuntimeError("Install plan claims a formal root write")
    if len(install_plan["exact_root_write_set"]) != 8:
        raise RuntimeError("The exact controlled install set does not contain the eight authorized targets")
    helper.write_copy_manifest(copies)

    install_by_path = {row["path"]: row for row in install_plan["exact_root_write_set"]}
    generated_targets = {
        "data/alignment/zh-review.tsv",
        "data/editorial/gate.json",
        "data/governance/task-receipts.tsv",
    }
    copied_unchanged = 0
    generated_replacements = []
    for row in copy_rows:
        source = Path(row["source"])
        target = candidate / row["candidate_path"]
        if not source.is_file() or not target.is_file():
            raise RuntimeError(f"A locked copy-manifest path is missing: {row['candidate_path']}")
        source_hash = helper.sha_file(source)
        candidate_hash = helper.sha_file(target)
        if source.stat().st_size != int(row["bytes"]) or source_hash != row["sha256"].upper():
            raise RuntimeError(f"A copy-manifest source no longer matches its original lock: {row['source']}")
        if row["candidate_path"] in generated_targets:
            expected_candidate_hash = install_by_path[row["candidate_path"]]["candidate_sha256"]
            if candidate_hash != expected_candidate_hash:
                raise RuntimeError(f"A generated candidate differs from the exact install plan: {row['candidate_path']}")
            generated_replacements.append({
                "path": row["candidate_path"],
                "copied_input_sha256": row["sha256"],
                "candidate_sha256": candidate_hash,
            })
        else:
            if target.stat().st_size != int(row["bytes"]) or candidate_hash != row["sha256"].upper():
                raise RuntimeError(f"A read-only candidate dependency changed after copying: {row['candidate_path']}")
            copied_unchanged += 1
    if copied_unchanged != 2854 or len(generated_replacements) != 3 or len(copy_rows) != 2857:
        raise RuntimeError(f"Copy-manifest disposition counts differ: unchanged={copied_unchanged}, generated={len(generated_replacements)}, total={len(copy_rows)}")

    presence = helper.load_json(BUILD / "candidate-output-root-presence.json")
    if presence["candidate_output_count"] != 546 or not presence["all_root_present_exact"]:
        raise RuntimeError("The 546 locked P/C/A outputs are not all recorded at their exact root paths")
    output_root = []
    for item in presence["outputs"]:
        root_path = REPO / item["path"]
        actual = helper.sha_file(root_path) if root_path.is_file() else None
        if actual != item["sha256"].upper():
            raise RuntimeError(f"A locked P/C/A output is absent or changed at its root path: {item['path']}")
        output_root.append(item["path"])
    integrity = {
        "candidate_copy_manifest_rows": len(copy_rows),
        "unchanged_read_only_dependency_copies": copied_unchanged,
        "expected_generated_candidate_replacements": generated_replacements,
        "locked_p_c_a_outputs_present_at_exact_root_paths": len(output_root),
        "all_copy_sources_match_their_original_hashes": True,
        "all_other_candidate_copies_match_their_original_hashes": True,
        "all_p_c_a_outputs_match_their_receipt_hashes": True,
    }
    helper.write_json(BUILD / "final-integrity-audit.json", integrity)

    if helper.sha_file(REPO / "data/governance/task-receipts.tsv") != EXPECTED_RECEIPTS:
        raise RuntimeError("The formal root receipt registry changed during isolated assembly")
    if helper.sha_file(REPO / "data/editorial/typo-candidates.tsv") != protection["typo_candidates_retained_sha256"]:
        raise RuntimeError("The protected root typo-candidate table changed during isolated assembly")
    for item in protection["protected_root_hashes"]:
        if item["path"].endswith("(prestate)"):
            continue
        if helper.sha_file(REPO / item["path"]) != item["sha256"]:
            raise RuntimeError(f"A protected root file changed during isolated assembly: {item['path']}")

    summary = {
        "candidate_root": str(candidate),
        "root_writes_performed": False,
        "candidate_registry_sha256": registry_summary["candidate_sha256"],
        "candidate_zh_review_sha256": helper.sha_file(candidate / "data/alignment/zh-review.tsv"),
        "candidate_gate_sha256": helper.sha_file(candidate / "data/editorial/gate.json"),
        "candidate_critical_sha256": helper.sha_file(candidate / "build/zh-critical.txt"),
        "patches_sha256": helper.sha_file(candidate / "data/editorial/patches.json"),
        "issues_sha256": helper.sha_file(candidate / "data/editorial/issues.tsv"),
        "issue_scopes_sha256": helper.sha_file(candidate / "data/editorial/issue-scopes.tsv"),
        "typo_candidates_sha256": helper.sha_file(candidate / "data/editorial/typo-candidates.tsv"),
        "copy_manifest_sha256": helper.sha_file(copy_manifest_path),
        "root_install_plan_sha256": helper.sha_file(BUILD / "root-install-plan.json"),
        "protected_hashes_sha256": helper.sha_file(BUILD / "root-protection-hashes.json"),
        "validation_results_sha256": helper.sha_file(qa_path),
        "final_integrity_audit_sha256": helper.sha_file(BUILD / "final-integrity-audit.json"),
        "candidate_copy_count": len(copies),
        "candidate_counts": counts,
        "status": "candidate QA passed; no formal installation or acceptance",
    }
    helper.write_json(BUILD / "assembly-summary.json", summary)
    print(json.dumps({"status": "candidate_finalized", "candidate_rows": registry_summary["candidate_rows"], "root_writes_performed": False, "install_targets": len(install_plan["exact_root_write_set"]), "qa_sha256": helper.sha_file(qa_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
