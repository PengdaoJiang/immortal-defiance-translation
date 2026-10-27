"""Read-only evidence-contact findings for the locked BK input."""
import hashlib
import json
from pathlib import Path

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
BK = ROOT / "build/cli-construction/m3-0078-reproduction-20261007-bk/job-01"

def excerpt(name, needle):
    path = BK / name
    return {"path": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest().upper(),
            "matches": [{"line_1based": i, "text": line} for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if needle in line]}

gate = json.loads((BK / "current-m2-gate-check.json").read_text())
checks = json.loads((BK / "standard-function-checks.json").read_text())
comparison = json.loads((BK / "reproduction-comparison.json").read_text())
findings = [
    {"id": "C1", "severity": "bounded evidence-metadata correction required",
     "claim": "report_body_captured=true", "actual_contact": "Recorded selected return fields and post-call hashes; the full return object was not archived, as the producer explicitly states.",
     "gate_record_keys": list(gate), "gate_record_flag": gate["report_body_captured"],
     "standard_check_flag": checks["current_m2_gate"]["report_body_captured"],
     "producer_recording_limit": comparison["execution"]["m2_gate"]["recording_limit"],
     "producer_metadata_difference_admission": comparison["output_comparison"]["standard_check_metadata_differences"],
     "evidence": [excerpt("reproduce_0078.py", '"report_body_captured"'), excerpt("materialization.md", "原始返回正文未持久化")],
     "required_correction": "A new immutable correction record or successor evidence version must say full report not archived for BK, preserve actual observed fields, and explicitly supersede the two true claims. Do not alter the frozen BK input or backfill old gate output using this C run.",
     "literary_payload_impact": "none"},
    {"id": "C2", "severity": "documentation path correction required",
     "claim": "materialization.md identifies materialize_0078.py as the local generator",
     "claimed_local_path_exists": (BK / "materialize_0078.py").exists(),
     "actual_local_path": (BK / "reproduce_0078.py").relative_to(ROOT).as_posix(),
     "actual_local_path_exists": (BK / "reproduce_0078.py").is_file(),
     "evidence": [excerpt("materialization.md", "materialize_0078.py"), excerpt("reproduce_0078.py", "materialize_0078.py")],
     "required_correction": "Identify reproduce_0078.py in the same new correction/successor record; preserve old source history and the currently frozen materialization.md.",
     "candidate_19_path_fields_impact": "none; independently verified separately"},
]
(JOB / "evidence-findings.json").write_text(json.dumps(findings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"findings": len(findings), "ids": [x["id"] for x in findings]}))
