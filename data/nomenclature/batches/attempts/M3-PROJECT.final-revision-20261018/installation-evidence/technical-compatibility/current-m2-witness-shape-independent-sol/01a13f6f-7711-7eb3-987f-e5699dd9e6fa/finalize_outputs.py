"""Verify unchanged assigned bytes and freeze this completed job's outputs."""
import json
from pathlib import Path

from verify_inputs import JOB, REPO, PRODUCER, digest, record, write_new


def main():
    inputs = json.loads((JOB / "input-locks.json").read_text(encoding="utf-8"))
    for item in inputs["files"]:
        assert record(REPO / item["path"]) == item, item["path"]
    for folder in ("candidate", "baseline"):
        for source in (PRODUCER / folder).rglob("*"):
            if source.is_file():
                assert (JOB / source.relative_to(PRODUCER)).read_bytes() == source.read_bytes()
    assert (JOB / "patch-replay/scripts/novel_pipeline.py").read_bytes() == (PRODUCER / "candidate/scripts/novel_pipeline.py").read_bytes()
    test_obs = json.loads((JOB / "unit-test-observation.json").read_text(encoding="utf-8"))
    assert test_obs["exit_code"] == 0
    assert "Ran 43 tests" in (JOB / "unit-tests.stderr.log").read_text(encoding="utf-8")
    real_obs = json.loads((JOB / "current-binding-observation.json").read_text(encoding="utf-8"))
    assert real_obs["actual_name_rows_checked"] == 1299 and not real_obs["receipt_errors"]
    assert real_obs["full_registry_validated"] is False and real_obs["registry_rows_validated"] == 3
    write_new("final-input-observation.json", {"technical_task_id": inputs["technical_task_id"],
        "all_assigned_input_locks_still_match": True, "locked_input_files": len(inputs["files"]),
        "local_candidate_and_baseline_copies_unmodified": True, "formal_install_or_publicguard_run": False,
        "verification_conclusion": "PASS: exact E77 candidate installable by sole formal writer within existing workflow"})
    excluded = {"prompt.txt", "request.json", "stdout.jsonl", "stderr.log", "result.md", "output-locks.json"}
    outputs = [path for path in JOB.rglob("*") if path.is_file()
        and path.relative_to(JOB).parts[0] not in excluded
        and not path.name.endswith(".tmp") and "__pycache__" not in path.parts]
    write_new("output-locks.json", {"technical_task_id": inputs["technical_task_id"],
        "scope": "Independent narrow technical verification; no literary acceptance, install or publicguard",
        "self_excluded": "output-locks.json", "files": sorted((record(path) for path in outputs), key=lambda row: row["path"])})
    output_lock = json.loads((JOB / "output-locks.json").read_text(encoding="utf-8"))
    for item in output_lock["files"]:
        assert record(REPO / item["path"]) == item
    print(json.dumps({"technical_task_id": inputs["technical_task_id"], "verdict": "PASS / installable",
        "output_files": len(outputs), "report_sha256": digest((JOB / "REPORT.md").read_bytes()),
        "input_locks_sha256": digest((JOB / "input-locks.json").read_bytes()),
        "output_locks_sha256": digest((JOB / "output-locks.json").read_bytes())}, indent=2))


if __name__ == "__main__":
    main()
