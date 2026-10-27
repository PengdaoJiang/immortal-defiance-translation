from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
JOB = Path(__file__).resolve().parent.parent
CANDIDATE = JOB / "build/candidate-root"
OUTPUT = JOB / "build/standard-check.json"
EXPECTED_CRITICAL = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as pipeline

    captured = []
    original = pipeline.validate_nomenclature

    def capture_once(*args, **kwargs):
        report = original(*args, **kwargs)
        captured.append(report)
        return report

    pipeline.validate_nomenclature = capture_once
    disposition = "returned"
    error_type = None
    error_message = None
    try:
        pipeline.assemble_m2_repair(CANDIDATE, dry_run=True)
    except Exception as exc:
        disposition = "refused"
        error_type = type(exc).__name__
        error_message = str(exc)
    finally:
        pipeline.validate_nomenclature = original

    if len(captured) != 1:
        payload = {
            "schema_version": 1,
            "calculation": "scripts.novel_pipeline.assemble_m2_repair(candidate_root, dry_run=True)",
            "validation_calls": len(captured),
            "disposition": disposition,
            "exception_type": error_type,
            "exception": error_message,
            "projection": None,
            "note": "The standard assembly exited before exactly one candidate nomenclature validation; do not infer a subject.",
        }
        OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"expected exactly one standard validation call, captured {len(captured)}")

    report = captured[0]
    critical = report.get("source_critical_sha256", EXPECTED_CRITICAL)
    if critical != EXPECTED_CRITICAL:
        raise RuntimeError(f"critical source drift: {critical}")
    project_subject = pipeline.m2_nomenclature_snapshot_subject_sha256(report, critical)
    screening = report.get("external_screening", {})
    nomenclature_errors = report.get("errors", [])
    payload = {
        "schema_version": 1,
        "calculation": {
            "api": "scripts.novel_pipeline.assemble_m2_repair",
            "candidate_root": CANDIDATE.relative_to(ROOT).as_posix(),
            "dry_run": True,
            "candidate_validation_calls": 1,
            "formal_writes": False,
            "subject_function": "scripts.novel_pipeline.m2_nomenclature_snapshot_subject_sha256",
            "subject_sha256": project_subject,
            "chinese_projection_sha256": report.get("chinese_projection_sha256"),
            "source_critical_sha256": critical,
            "screening_sha256": screening.get("screening_sha256"),
            "input_census_sha256": screening.get("input_census_sha256"),
        },
        "standard_disposition": {
            "status": disposition,
            "exception_type": error_type,
            "exception": error_message,
            "snapshot_complete": report.get("snapshot_complete"),
            "formal_acceptance": report.get("formal_acceptance"),
        },
        "nomenclature": {
            "valid": report.get("valid"),
            "chinese_research_complete": report.get("chinese_research_complete"),
            "english_naming_complete": report.get("english_naming_complete"),
            "error_count": len(nomenclature_errors),
            "errors_in_standard_refusal": nomenclature_errors[:12],
        },
        "screening": {
            "valid": screening.get("valid"),
            "complete": screening.get("complete"),
            "input_total": screening.get("input_total"),
            "disposed_inputs": screening.get("disposed_inputs"),
            "group_count": screening.get("group_count"),
            "external_required_inputs": screening.get("external_required_inputs"),
            "external_satisfied_inputs": screening.get("external_satisfied_inputs"),
            "input_census_sha256": screening.get("input_census_sha256"),
            "screening_sha256": screening.get("screening_sha256"),
            "error_count": len(screening.get("errors", [])),
        },
        "candidate_counts": {
            "item_count": report.get("item_count"),
            "active_item_count": report.get("active_item_count"),
        },
        "interpretation": "The assembly outcome is the actual standard result for the completion-state candidate. Any missing accepted P/C/A linkage is a governance-chain diagnostic; it does not reopen inherited research.",
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()