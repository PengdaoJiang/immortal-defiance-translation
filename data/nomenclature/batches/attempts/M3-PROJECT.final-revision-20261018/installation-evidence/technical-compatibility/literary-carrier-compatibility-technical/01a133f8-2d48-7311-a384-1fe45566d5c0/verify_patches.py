"""Check and apply both patches in disposable directories inside this job."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def verify(job):
    records = []
    with tempfile.TemporaryDirectory(prefix="patch-check-", dir=job) as tmp:
        for base in ("baseline", "upstream"):
            target = Path(tmp) / base
            shutil.copytree(job / base, target)
            subprocess.run(["git", "init", "--quiet", str(target)], check=True, capture_output=True)
            patches = [str(job / f"{name}-from-{base}.patch") for name in ("pipeline", "termbase-policy")]
            check = subprocess.run(["git", "-c", "core.autocrlf=false", "-C", str(target), "apply", "--check", "--verbose", *patches],
                                   capture_output=True, text=True)
            record = {"baseline": base, "check_exit": check.returncode, "check_output": check.stdout + check.stderr}
            if check.returncode == 0:
                applied = subprocess.run(["git", "-c", "core.autocrlf=false", "-C", str(target), "apply", *patches], capture_output=True, text=True)
                record.update(apply_exit=applied.returncode, apply_output=applied.stdout + applied.stderr)
                record["applied_bytes_equals_candidate"] = {
                    rel: (target / rel).read_bytes() == (job / "candidate" / rel).read_bytes()
                    for rel in ("scripts/novel_pipeline.py", "docs/editorial/termbase-policy.md")}
            records.append(record)
    return records


if __name__ == "__main__":
    job = Path(__file__).resolve().parent
    records = verify(job)
    (job / "patch-check.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(records, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(r["check_exit"] == 0 and r.get("apply_exit") == 0
                             and all(r["applied_bytes_equals_candidate"].values()) for r in records) else 1)
