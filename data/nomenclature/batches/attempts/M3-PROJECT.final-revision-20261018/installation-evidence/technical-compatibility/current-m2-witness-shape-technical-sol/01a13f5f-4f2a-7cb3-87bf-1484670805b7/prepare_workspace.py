"""Copy the exact accepted technical inputs into this job; never edit sources."""
import hashlib
import json
import shutil
from pathlib import Path

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
BASE = REPO / "build/native-construction/root-m3-technical-combined-review-20261013"
EXPECTED = "FBE3535141AE557552AADF17C9D4E7BC17F78C99222E544ABED2C1D36053B59C"
assert hashlib.sha256((BASE / "candidate/scripts/novel_pipeline.py").read_bytes()).hexdigest().upper() == EXPECTED
files = [BASE / "candidate/scripts" / name for name in (
    "novel_pipeline.py", "pipeline_governance.py", "m2_recall_projection.py",
    "m3_m2_validation_reuse.py", "m2_recovery_successor.py")]
files += list((BASE / "candidate/tests").glob("test_*.py"))
files += list((BASE / "baseline/scripts").glob("*.py"))
records = []
for source in files:
    target = JOB / source.relative_to(BASE)
    if target.exists():
        raise RuntimeError(f"Refuse to overwrite: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    data = source.read_bytes()
    records.append({"path": source.relative_to(REPO).as_posix(),
                    "sha256": hashlib.sha256(data).hexdigest().upper(), "bytes": len(data)})
(JOB / "copied-input-locks.json").write_text(json.dumps({"files": records}, indent=2) + "\n", encoding="utf-8")
print(f"Copied {len(records)} exact input files into this job.")
