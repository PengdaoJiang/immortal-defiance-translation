from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path


REPO = Path(r".")
JOB = Path(__file__).resolve().parents[1]
BUILD = JOB / "build"
OLD_JOB = REPO / "build/cli-construction/m3-local-three-m1-candidate-assembly-20261006-al/job-01"
OLD_SCRIPT = OLD_JOB / "build/assemble_candidate.py"
OLD_STDOUT = OLD_JOB / "stdout.jsonl"
EXPECTED_OLD_SCRIPT = "6FB1BABFAA300263337D9D1A145E12B962E9C665108AEBF44375352D5D020DCE"
EXPECTED_PIPELINE = "B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A"
EXPECTED_P = "C6C24DC8BB5CD0D87990FBB14CCDC2639D200B096F82F31CB8EC6E1C52F22330"
EXPECTED_C = "F84D45556B8E15A735946156C94F3C46B0286E4FBDF750CF9E239A36E0B8879B"
EXPECTED_ADJUDICATION = "53779B70C90B8DECAA4A77AF088DE151C43D52DEEF321010EAB7F5EB93E79451"
OLD_AGENTS = "8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5"
CURRENT_AGENTS = "6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load_helper():
    spec = importlib.util.spec_from_file_location("locked_candidate_assembly", OLD_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load the previously locked finite assembly helper")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lock_audit(helper, job: Path, expected_handoff: str, label: str) -> dict:
    result = helper.check_lockset(job, expected_handoff, label)
    mismatches = result["mismatches"]
    allowed = []
    if mismatches:
        if len(mismatches) != 1:
            raise RuntimeError(f"Unexpected {label} lock differences: {mismatches}")
        item = mismatches[0]
        if (
            item.get("kind") != "input_locks"
            or item.get("path") != "AGENTS.md"
            or item.get("expected", "").upper() != OLD_AGENTS
            or item.get("actual", "").upper() != CURRENT_AGENTS
        ):
            raise RuntimeError(f"Unexpected {label} lock difference: {item}")
        allowed.append(
            {
                "path": "AGENTS.md",
                "historical_locked_sha256": OLD_AGENTS,
                "current_sha256": CURRENT_AGENTS,
                "disposition": "retain the historical lock; accept only the task-authorized 2026-10-07 helper-limit policy update",
            }
        )
        result["valid"] = True
    result["known_policy_delta"] = allowed
    return {key: value for key, value in result.items() if key != "document"}


def preflight(helper) -> dict:
    p_job = REPO / "build/cli-construction/m3-local-three-m1-producer-20261006-ad/job-01"
    c_job = REPO / "build/cli-construction/m3-local-three-m1-counter-20261006-ag/job-01"
    carry = REPO / "data/alignment/carryover/m3-local-three-20261006"
    pipeline_path = REPO / "scripts/novel_pipeline.py"
    if sha(OLD_SCRIPT) != EXPECTED_OLD_SCRIPT:
        raise RuntimeError("The prior finite assembly helper changed after the observed partial run")
    if sha(pipeline_path) != EXPECTED_PIPELINE:
        raise RuntimeError("The standard pipeline differs from the authorized locked version")

    common_locks = {
        "adjudication.md": EXPECTED_ADJUDICATION,
        "inheritance.md": "B4E46EBB122486367F2AED54494B2C43FE523909437D0EC8A44C1C572EF22B91",
        "counter-review.md": "57E8B97D6C83540B0E1F4EFAB192524F38C8587FAECD3CFAAEA2F6220A11DA1A",
        "producer.md": "9095F59737425DBFDB915241232D2712BCBB2C9731035267F09BE3871001ED2D",
    }
    common_actual = {name: sha(carry / name) for name in common_locks}
    if common_actual != common_locks:
        raise RuntimeError(f"The locked shared P/C/A text differs: {common_actual}")

    index_names = ["batch-index.json", "counter-review-index.json", "adjudication-index.json"]
    indexes = {name: helper.load_json(carry / name) for name in index_names}
    batches = [indexes[name]["batches"] for name in index_names]
    if [len(rows) for rows in batches] != [182, 182, 182]:
        raise RuntimeError("The three locked indexes do not each contain 182 batches")
    batch_ids = [[row["batch_id"] for row in rows] for rows in batches]
    if not (batch_ids[0] == batch_ids[1] == batch_ids[2]):
        raise RuntimeError("The three locked indexes have different batch ordering")
    scope_count = sum(row["scope_count"] for row in batches[0])
    if scope_count != 2093:
        raise RuntimeError(f"The locked P index covers {scope_count} scopes, expected 2093")
    if indexes["adjudication-index.json"]["adjudicator_task_id"] != "01a0b8cd-4168-7bb2-a7fd-afa33b150d85":
        raise RuntimeError("The A index does not name the declared real adjudicator task")
    if indexes["adjudication-index.json"]["common_adjudication_sha256"] != EXPECTED_ADJUDICATION:
        raise RuntimeError("The A index does not bind the locked common adjudication")

    p_audit = lock_audit(helper, p_job, EXPECTED_P, "P")
    c_audit = lock_audit(helper, c_job, EXPECTED_C, "C")
    root_registry = REPO / "data/governance/task-receipts.tsv"
    if sha(root_registry) != helper.EXPECTED_RECEIPTS:
        raise RuntimeError("The formal root receipt registry no longer matches the declared prestate")

    old_candidate = OLD_JOB / "build/candidate-root"
    old_candidate_registry = old_candidate / "data/governance/task-receipts.tsv"
    old_critical = old_candidate / "build/zh-critical.txt"
    old_validation = OLD_JOB / "build/standard-validation-results.json"
    stdout_lines = OLD_STDOUT.read_text(encoding="utf-8").splitlines()
    last_event = json.loads(stdout_lines[-1]) if stdout_lines else None
    existing_state = {
        "candidate_root_exists": old_candidate.is_dir(),
        "candidate_receipt_registry_sha256": sha(old_candidate_registry) if old_candidate_registry.is_file() else None,
        "candidate_receipt_registry_is_formal_prestate": old_candidate_registry.is_file() and sha(old_candidate_registry) == helper.EXPECTED_RECEIPTS,
        "candidate_generated_critical_exists": old_critical.is_file(),
        "standard_validation_results_exists": old_validation.is_file(),
        "stdout_last_event": last_event,
        "stdout_end_is_completed_command": bool(last_event and last_event.get("type") == "item.completed" and last_event.get("item", {}).get("type") == "command_execution"),
        "disposition": "partial candidate only; reconstruct in this job from locked inputs and do not treat it as QA-complete",
    }
    return {
        "status": "preflight_passed; candidate QA not yet run",
        "old_helper": {"path": str(OLD_SCRIPT), "sha256": sha(OLD_SCRIPT), "observed_partial_run": existing_state},
        "standard_pipeline": {"path": str(pipeline_path), "sha256": sha(pipeline_path), "expected_sha256": EXPECTED_PIPELINE},
        "P": p_audit,
        "C": c_audit,
        "common_text_sha256": common_actual,
        "indexes": {
            name: {"sha256": sha(carry / name), "batch_count": len(indexes[name]["batches"]), "first_batch": indexes[name]["batches"][0]["batch_id"], "last_batch": indexes[name]["batches"][-1]["batch_id"]}
            for name in index_names
        },
        "shared_index_checks": {"batch_order_identical": True, "scope_count": scope_count, "adjudicator_task_id": indexes["adjudication-index.json"]["adjudicator_task_id"], "common_adjudication_sha256": indexes["adjudication-index.json"]["common_adjudication_sha256"]},
        "formal_receipt_registry_prestate_sha256": sha(root_registry),
    }


def main() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    helper = load_helper()
    result = preflight(helper)
    result["summary_representation_recovery"] = {
        "reason": "The prior helper indexes final_report.scopes[].review_status, while the standard validator returns statuses in final_report.status_counts and scopes are structural scope records.",
        "adaptation": "For the helper's existing per-scope count only, attach review_status from the already assembled candidate zh-review.tsv to each structural scope by exact scope_id.",
        "validator_changed": False,
        "candidate_content_changed_by_adapter": False,
    }
    preflight_path = BUILD / "resume-preflight.json"
    preflight_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    helper.JOB = JOB
    helper.OUT = BUILD
    helper.CANDIDATE = BUILD / "candidate-root"
    original_check_lockset = helper.check_lockset

    def authorized_lock_check(job: Path, expected_handoff: str, label: str) -> dict:
        result = original_check_lockset(job, expected_handoff, label)
        mismatches = result["mismatches"]
        if mismatches:
            if len(mismatches) != 1:
                raise RuntimeError(f"Unexpected {label} lock differences: {mismatches}")
            item = mismatches[0]
            if (
                item.get("kind") != "input_locks"
                or item.get("path") != "AGENTS.md"
                or item.get("expected", "").upper() != OLD_AGENTS
                or item.get("actual", "").upper() != CURRENT_AGENTS
            ):
                raise RuntimeError(f"Unexpected {label} lock difference: {item}")
            result["valid"] = True
        return result

    helper.check_lockset = authorized_lock_check

    sys.path.insert(0, str(REPO))
    import scripts.novel_pipeline as pipeline

    original_validate_chinese_alignment = pipeline.validate_chinese_alignment

    def report_with_candidate_statuses(corpus, *, status_path=None):
        if status_path is None:
            report = original_validate_chinese_alignment(corpus)
            ledger_path = pipeline.CHINESE_REVIEW_STATUS_PATH
        else:
            report = original_validate_chinese_alignment(corpus, status_path=status_path)
            ledger_path = status_path
        if report.get("scopes") and "review_status" not in report["scopes"][0]:
            import csv

            with ledger_path.open("r", encoding="utf-8", newline="") as handle:
                statuses = {row["scope_id"]: row["review_status"] for row in csv.DictReader(handle, delimiter="\t")}
            enriched = []
            for scope in report["scopes"]:
                row = dict(scope)
                row["review_status"] = statuses.get(scope["scope_id"], "unreviewed")
                enriched.append(row)
            report = dict(report)
            report["scopes"] = enriched
        return report

    pipeline.validate_chinese_alignment = report_with_candidate_statuses
    helper.main()
    print(json.dumps({"status": "assembly_and_standard_QA_completed", "job": str(JOB), "preflight": str(preflight_path), "candidate_root": str(helper.CANDIDATE), "summary": str(BUILD / "assembly-summary.json")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
