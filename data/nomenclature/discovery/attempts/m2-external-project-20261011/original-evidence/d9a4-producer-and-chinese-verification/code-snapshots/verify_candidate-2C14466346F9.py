from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from scripts import novel_pipeline as pipeline
from scripts import pipeline_governance as governance


CANDIDATE = JOB / "build/candidate-root"
PRIOR = ROOT / "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json"
EXPECTED_CRITICAL = "D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A"


def clean(value):
    if isinstance(value, set):
        return sorted(value)
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, Path):
        return str(value)
    return value


def main() -> None:
    _config, _source_text, _lines, _records, corpus, critical_sha = pipeline._current_corpus_for_assembly()
    if critical_sha != EXPECTED_CRITICAL:
        raise RuntimeError(f"pipeline resolved unexpected current critical source: {critical_sha}")
    report = pipeline.validate_nomenclature(
        corpus,
        critical_sha,
        nomenclature_dir=CANDIDATE / "nomenclature",
        manifest_path=CANDIDATE / "nomenclature/manifest.json",
        research_sources_path=CANDIDATE / "research/sources.tsv",
        receipt_path=CANDIDATE / "task-receipts.tsv",
        coverage_path=CANDIDATE / "nomenclature/n0-inventory-coverage.tsv",
        m2_seed_path=CANDIDATE / "nomenclature/m2-seed-obligations.tsv",
        m2_snapshot_path=PRIOR,
        _chinese_only=True,
    )
    project_subject = pipeline.m2_nomenclature_snapshot_subject_sha256(report, critical_sha)
    screening = report.get("external_screening") or {}
    receipt_report = governance.validate_task_receipts(
        CANDIDATE / "task-receipts.tsv", workspace_root=ROOT
    )
    result = {
        "checked_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "validator": "scripts.novel_pipeline.validate_nomenclature(_chinese_only=True); direct current corpus from _current_corpus_for_assembly",
        "source_critical_sha256": critical_sha,
        "prior_snapshot": {
            "path": "data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json",
            "sha256": "BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC",
            "status": json.loads(PRIOR.read_text(encoding="utf-8-sig"))["status"],
            "used_as": "stale predecessor witness only; no current snapshot capture",
        },
        "project_subject_sha256": project_subject,
        "nomenclature": {
            "valid": report.get("valid"),
            "chinese_research_complete": report.get("chinese_research_complete"),
            "acceptance_profile": report.get("acceptance_profile"),
            "item_count": report.get("item_count"),
            "active_item_count": report.get("active_item_count"),
            "chinese_projection_sha256": report.get("chinese_projection_sha256"),
            "supported_chinese_origin_claims": report.get("supported_chinese_origin_claims"),
            "supported_novel_usage_claims": report.get("supported_novel_usage_claims"),
            "supported_upstream_origin_claims": report.get("supported_upstream_origin_claims"),
            "accepted_m2_dossiers": report.get("accepted_m2_dossiers"),
            "reviewed_name_analyses": report.get("reviewed_name_analyses"),
            "error_count": len(report.get("errors", [])),
            "errors": report.get("errors", []),
            "warning_count": len(report.get("warnings", [])),
            "warnings": report.get("warnings", []),
        },
        "screening": {
            "valid": screening.get("valid"),
            "complete": screening.get("complete"),
            "input_total": screening.get("input_total"),
            "disposed_inputs": screening.get("disposed_inputs"),
            "group_count": len(screening.get("groups", [])),
            "external_required_inputs": screening.get("external_required_inputs"),
            "external_satisfied_inputs": screening.get("external_satisfied_inputs"),
            "identity_review_group_count": len(screening.get("identity_review_group_ids", [])),
            "identity_review_group_ids": screening.get("identity_review_group_ids", []),
            "inherited_item_count": len(screening.get("inherited_item_ids", [])),
            "inherited_group_count": len(screening.get("inherited_group_ids", [])),
            "input_census_sha256": screening.get("input_census_sha256"),
            "screening_sha256": screening.get("screening_sha256"),
            "error_count": len(screening.get("errors", [])),
            "errors": screening.get("errors", []),
        },
        "local_receipts": {
            "valid": receipt_report.get("valid"),
            "receipt_count": receipt_report.get("receipt_count"),
            "accepted_chains": receipt_report.get("accepted_chains"),
            "error_count": len(receipt_report.get("errors", [])),
            "errors": receipt_report.get("errors", []),
        },
        "acceptance": {
            "current_project_p_receipt_reserved_only": "RCP-20261011-5001",
            "current_project_c_or_a_created": False,
            "formal_m2_accepted": False,
            "formal_m2_assembly_run": False,
            "expected_next": "independent real C reviews this locked P subject, then distinct eligible A adjudicates the complete locked P/C chain; main task performs controlled formal write and standard final checks",
        },
    }
    out = JOB / "build/standard-check.json"
    out.write_text(json.dumps(clean(result), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({
        "subject_sha256": project_subject,
        "chinese_projection_sha256": report.get("chinese_projection_sha256"),
        "nomenclature_valid": report.get("valid"),
        "chinese_research_complete": report.get("chinese_research_complete"),
        "nomenclature_errors": len(report.get("errors", [])),
        "screening_valid": screening.get("valid"),
        "screening_complete": screening.get("complete"),
        "screening_inputs": screening.get("input_total"),
        "screening_groups": len(screening.get("groups", [])),
        "screening_errors": len(screening.get("errors", [])),
        "receipt_valid": receipt_report.get("valid"),
        "receipt_errors": len(receipt_report.get("errors", [])),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
