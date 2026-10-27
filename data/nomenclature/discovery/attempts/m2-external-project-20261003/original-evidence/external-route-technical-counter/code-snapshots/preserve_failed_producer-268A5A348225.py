"""Preserve a failed, unfinished P without promoting it to reviewed delivery.

Reads only the named producer directory. Writes only below this script's job.
Does not execute candidate code or issue receipts. Run once; refuses overwrite.
"""
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
P = Path(r".\build\cli-construction\resume-m2-external-route-and-tp-screening-20261003-a\job-01")
OUT = JOB / "preserved-producer-failure"
MANIFEST = JOB / "preservation-manifest.json"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def main():
    request = json.loads((P / "request.json").read_text(encoding="utf-8-sig"))
    assert request["status"] == "failed" and request["exit_code"] == 1
    assert request["task_id"] == "01a1025c-a70c-7f31-aa60-c53501b5691a"
    first = json.loads((P / "stdout.jsonl").open(encoding="utf-8").readline())
    assert first == {"type": "thread.started", "thread_id": request["task_id"]}
    assert not OUT.exists() and not MANIFEST.exists(), "Evidence is write-once"
    OUT.mkdir()
    records = []
    for source in sorted(P.rglob("*")):
        if not source.is_file():
            continue
        assert not source.is_symlink(), "Do not follow producer symlinks"
        relative = source.relative_to(P)
        dest = OUT / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        original_hash = sha(source)
        shutil.copy2(source, dest)
        assert sha(dest) == original_hash == sha(source), f"Drift: {relative}"
        records.append({"original": str(source), "preserved": dest.relative_to(JOB).as_posix(),
                        "sha256": original_hash, "size_bytes": source.stat().st_size})
    assert sha(P / "request.json") == sha(OUT / "request.json")
    manifest = {
        "status": "failed-producer-evidence-only-not-frozen-delivery",
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "producer_task_id": request["task_id"],
        "producer_runtime_identity": "stdout.jsonl first thread.started record",
        "producer_status": request["status"], "producer_exit_code": request["exit_code"],
        "producer_finished_at": request["finished_at"],
        "producer_md_present": (P / "producer.md").is_file(),
        "freeze_named_files": [r["preserved"] for r in records
                               if any(s in Path(r["original"]).name.lower()
                                      for s in ("frozen", "freeze", "冻结"))],
        "independent_review_started": False,
        "independent_candidate_tests_run": False,
        "files": records,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in manifest.items() if k != "files"}, ensure_ascii=False))
    print(f"Preserved and verified {len(records)} files; manifest SHA256 {sha(MANIFEST)}")

if __name__ == "__main__":
    main()
