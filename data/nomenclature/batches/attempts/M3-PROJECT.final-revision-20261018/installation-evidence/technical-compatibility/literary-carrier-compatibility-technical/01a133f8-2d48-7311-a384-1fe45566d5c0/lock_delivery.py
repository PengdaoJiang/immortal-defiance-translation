"""Freeze this technical job once; never create governance receipts."""
import hashlib
import json
from pathlib import Path


if __name__ == "__main__":
    job = Path(__file__).resolve().parent
    root = job.parents[3]
    target = job / "output-locks.json"
    if target.exists():
        raise SystemExit("Already frozen; do not overwrite output-locks.json")
    event = json.loads((job / "stdout.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert event["type"] == "thread.started"
    task_id = event["thread_id"]
    inputs = json.loads((job / "input-locks.json").read_text(encoding="utf-8"))
    assert inputs["task_id"] == task_id
    for row in inputs["files"]:
        assert hashlib.sha256((root / row["path"]).read_bytes()).hexdigest().upper() == row["sha256"], row["path"]
    qa = json.loads((job / "qa.json").read_text(encoding="utf-8"))
    assert qa["tests"] == {"run": 31, "failures": 0, "errors": 0}
    assert qa["existing_regressions"] == {"run": 4, "failures": 0, "errors": 0}
    assert not any(row["errors"] for row in qa["real_47_interface_checks"] + qa["real_273_source_application_checks"])
    checks = json.loads((job / "patch-check.json").read_text(encoding="utf-8"))
    assert all(row["check_exit"] == 0 and row["apply_exit"] == 0
               and all(row["applied_bytes_equals_candidate"].values()) for row in checks)
    excluded = {"prompt.txt", "request.json", "request.json.tmp", "stdout.jsonl", "stderr.log", "result.md", "output-locks.json"}
    files = []
    for path in sorted(job.rglob("*")):
        if not path.is_file() or path.name in excluded or "__pycache__" in path.parts:
            continue
        raw = path.read_bytes()
        files.append({"path": path.relative_to(job).as_posix(), "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest().upper()})
    target.write_text(json.dumps({"task_id": task_id, "identity_source": "own stdout.jsonl first thread.started.thread_id",
        "status": "frozen isolated technical candidate; not installed or accepted; not literary P/C/A",
        "files": files}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"task_id": task_id, "files": len(files),
                      "output_lock_sha256": hashlib.sha256(target.read_bytes()).hexdigest().upper()}))
