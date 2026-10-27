"""Run the frozen suite in this job and save its actual subprocess result."""
import json
import subprocess
import sys
import time
from pathlib import Path

job = Path(__file__).resolve().parent
cmd = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "candidate/tests", "-p", "test_*.py", "-v"]
start = time.monotonic()
result = subprocess.run(cmd, cwd=job, capture_output=True, text=True, encoding="utf-8", errors="replace")
for name, content in (("unit-tests.stdout.log", result.stdout), ("unit-tests.stderr.log", result.stderr)):
    with (job / name).open("x", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
observation = {"argv": cmd, "cwd": str(job), "exit_code": result.returncode,
    "elapsed_seconds": round(time.monotonic() - start, 3),
    "suite": "Frozen original 31 tests plus frozen 12 NAME witness tests",
    "uses_local_byte_identical_copies": True, "publicguard_or_install_run": False}
with (job / "unit-test-observation.json").open("x", encoding="utf-8", newline="\n") as handle:
    json.dump(observation, handle, indent=2)
    handle.write("\n")
print(json.dumps(observation, indent=2))
print(result.stderr[-2200:])
raise SystemExit(result.returncode)
