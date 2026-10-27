"""Freeze this technical C bundle once; never edit the producer or official files."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts.novel_pipeline import canonical_payload_sha256

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

assert not (JOB / "FREEZE.json").exists()
assert not (JOB / "handoff-locks.json").exists()
identity = json.loads((JOB / "identity-event.json").read_text())
inputs = json.loads((JOB / "reviewed-inputs.json").read_text())
for entry in inputs:
    assert sha(ROOT / entry["path"]) == entry["sha256"], entry
comparison = json.loads((JOB / "independent-comparison.json").read_text())
audit = json.loads((JOB / "runtime-audit.json").read_text())
assert comparison["reviewer_task_id"] == identity["thread_id"]
assert not audit["blocked_events"] and audit["gate_return_count"] == 1
assert all(x["all_three_byte_equal"] for x in comparison["identical_outputs"])
assert all(x["normalized_byte_equal"] for x in comparison["candidate_comparisons"].values())
assert comparison["manifest_file_all_three_byte_equal"]
assert not comparison["reviewed_inputs_post_run_drift"]
review = JOB / "counter-review.md"
assert review.is_file() and review.stat().st_size > 0
assert "DRAFT" not in review.read_text(encoding="utf-8")
assert (JOB / "current-C-gate-return.json").is_file()
assert json.loads((JOB / "current-C-gate-return.json").read_text())["valid"] is True
prohibited_names = {"prompt.txt", "request.json", "request.json.tmp", "stdout.jsonl", "stderr.log", "result.md"}
outputs = []
for path in sorted(JOB.rglob("*")):
    if not path.is_file() or path.name in prohibited_names or path.name.endswith(".pyc"):
        continue
    outputs.append({"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size})
handoff = {
    "schema_version": 1,
    "artifact": "M3-0078 independent technical reproduction counter-review",
    "status": "completed; frozen independent technical C; not adjudication or acceptance",
    "counter_reviewer_task_id": identity["thread_id"],
    "identity_source": "this job stdout.jsonl first thread.started.thread_id; immutable first-event copy in identity-event.json",
    "producer_task_id": "01a1158d-3271-7892-b1be-2c4c69357abb",
    "direct_reviewed_handoff": {
        "path": "build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/handoff-locks.json",
        "sha256": "FB6FBCC5ABAC82294C0ADE0DEF03B1F8E38DE8234A81C2DB8D66DF9363104E13"
    },
    "literary_A_scope_anchor": {
        "path": "data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md",
        "sha256": "272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501"
    },
    "review_input_manifest_sha256": canonical_payload_sha256(inputs),
    "reviewed_inputs": inputs,
    "subject_sha256": comparison["subject_values"]["new_subject_sha256"],
    "input_manifest_sha256": comparison["subject_values"]["input_manifest_sha256"],
    "technical_recommendation": {
        "fresh_reproduction": "supported by independent guarded run and exact-byte comparisons",
        "computation_gap": "closed by new reproducible source/input/output evidence; no retroactive identity claim for the lost historical source",
        "producer_evidence_package": "bounded correction required before unqualified technical closeout",
        "findings": ["C1: full gate return not archived by BK despite report_body_captured=true", "C2: materialization.md points to absent materialize_0078.py instead of reproduce_0078.py"],
        "required_action": "New immutable producer/authorized correction record or successor version addressing C1/C2; preserve frozen originals; no literary re-selection requested"
    },
    "review_path": review.relative_to(ROOT).as_posix(),
    "review_sha256": sha(review),
    "outputs": outputs,
    "boundaries": [
        "Old AT candidate and BK candidate differ in 19 genuine file references; no automatic transfer of exact-byte P/C/A signature.",
        "This C's isolated-run artifacts are verification output, not a replacement literary proposal or an acceptance handoff.",
        "Ten owner objects retain their separate chains; four title references remain unresolved; original literary A limitations persist.",
        "The 50,634-byte historical generator is still unarchived; current source identity and newly observed gate body do not backfill it.",
        "No official source, old lock, formal table, governance receipt, or acceptance state was written. M3 not formally accepted."
    ],
    "self_hash_policy": "handoff-locks.json is excluded from its own hash list; FREEZE.json anchors this handoff and the review."
}
write_json(JOB / "handoff-locks.json", handoff)
freeze = {"status": "frozen; stop", "counter_reviewer_task_id": identity["thread_id"],
          "handoff_sha256": sha(JOB / "handoff-locks.json"), "review_sha256": sha(review),
          "outputs_locked": len(outputs), "formal_acceptance": False}
write_json(JOB / "FREEZE.json", freeze)
print(json.dumps(freeze, ensure_ascii=False))
