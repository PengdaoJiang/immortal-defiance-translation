"""Read-only formal M1/M2 entry check after the narrow M3 representation patch."""
from pathlib import Path
import hashlib
import json
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline


def main() -> None:
    report = pipeline.require_m2_external_acceptance_for_m3(
        pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH
    )
    result = {
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "check": "require_m2_external_acceptance_for_m3",
        "current_m1_and_m2_entry_passed": True,
        "valid": report.get("valid"),
        "chinese_research_complete": report.get("chinese_research_complete"),
        "chinese_projection_sha256": report.get("chinese_projection_sha256"),
        "errors": report.get("errors", []),
        "pipeline_sha256": hashlib.sha256(Path(pipeline.__file__).read_bytes()).hexdigest().upper(),
        "m2_snapshot_sha256": hashlib.sha256(pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH.read_bytes()).hexdigest().upper(),
        "limit": "This checks formal entry after the implementation change; it does not validate or accept any M3 candidate.",
    }
    pipeline.write_json(Path(__file__).with_name("formal-entry-verification.json"), result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
