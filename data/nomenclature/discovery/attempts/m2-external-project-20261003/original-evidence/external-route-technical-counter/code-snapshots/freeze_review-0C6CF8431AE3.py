"""Write-once freeze of the C failure report and preserved evidence; or verify it."""
import hashlib
import json
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent
LOCK = JOB / "review-freeze.json"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def verify(lock):
    for record in lock["files"]:
        path = JOB / record["path"]
        assert path.is_relative_to(JOB) and path.is_file()
        assert sha(path) == record["sha256"], f"Hash mismatch: {path}"
    print(f"Verified {len(lock['files'])} frozen report/evidence files; independent review remains incomplete")

if "--verify" in sys.argv:
    verify(json.loads(LOCK.read_text(encoding="utf-8")))
else:
    assert not LOCK.exists(), "Freeze already exists; do not overwrite"
    preserved = json.loads((JOB / "preservation-manifest.json").read_text(encoding="utf-8"))
    assert not preserved["producer_md_present"] and not preserved["freeze_named_files"]
    assert not preserved["independent_review_started"]
    files = [JOB / name for name in ("technical-review.md", "preservation-manifest.json",
                                   "preserve_failed_producer.py", "freeze_review.py")]
    files += [p for p in (JOB / "preserved-producer-failure").rglob("*") if p.is_file()]
    lock = {
        "status": "C-report-frozen-independent-review-incomplete-P-failed",
        "producer_task_id": "01a1025c-a70c-7f31-aa60-c53501b5691a",
        "producer_original_freeze": None,
        "candidate_adoption_authorized_by_this_report": False,
        "counter_task_identity_binding": "Host must use this invocation's thread.started; no delegated signature",
        "files": [{"path": p.relative_to(JOB).as_posix(), "sha256": sha(p)} for p in sorted(files)],
    }
    verify(lock)
    LOCK.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Review freeze SHA256 {sha(LOCK)}")
