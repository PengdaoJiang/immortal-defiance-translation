"""Record one actual standard M2 transaction; never rerun an existing report."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

CANDIDATE = ROOT / (
    "build/native-construction/m3-final-combination-astra-20261013/"
    "cultural-transfer-correction/m5-new16-m2-final-bound-20261024/candidate-root"
)
REPORT = Path(__file__).with_suffix(".json")


def json_extra(value):
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(f"Unsupported report value type: {type(value).__name__}")


def hashes(paths):
    return {p.relative_to(ROOT).as_posix(): pipeline.sha256_bytes(p.read_bytes())
            for p in paths}


def save(report):
    pipeline.atomic_write_text(REPORT, json.dumps(
        report, ensure_ascii=False, indent=2, default=json_extra) + "\n")


def main():
    if REPORT.exists():
        raise RuntimeError("Report already exists: inspect actual state; do not rerun")
    formal_paths = pipeline._m2_successor_formal_paths()
    report = {
        "status": "running",
        "started_at": datetime.now(timezone.utc),
        "operation": "assemble_m2_repair(accepted_successor=True, dry_run=False)",
        "candidate_root": CANDIDATE.relative_to(ROOT).as_posix(),
        "pipeline_sha256": pipeline.sha256_bytes(Path(pipeline.__file__).read_bytes()),
        "before": hashes(formal_paths),
    }
    save(report)
    try:
        report["result"] = pipeline.assemble_m2_repair(
            CANDIDATE, accepted_successor=True, dry_run=False)
        report["status"] = "completed"
    except Exception as exc:
        report.update(status="failed", exception_type=type(exc).__name__,
                      exception=str(exc), traceback=traceback.format_exc())
    report["finished_at"] = datetime.now(timezone.utc)
    report["after"] = hashes(formal_paths)
    save(report)
    result = report.get("result", {})
    print(json.dumps({"status": report["status"],
        "report": REPORT.relative_to(ROOT).as_posix(),
        "valid": result.get("valid"),
        "formal_acceptance": result.get("formal_acceptance"),
        "snapshot_complete": result.get("snapshot_complete"),
        "error_count": len(result["errors"]) if "errors" in result else None,
        "warning_count": len(result["warnings"]) if "warnings" in result else None,
        "exception": report.get("exception")}, ensure_ascii=False), flush=True)
    return 0 if report["status"] == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
