"""Generate byte-accurate diff and artifact locks for this technical delivery.

Run after all authored files are final. This script refuses to overwrite any
delivery lock; it never writes outside its own job or changes acceptance.
"""
import ast
import difflib
import json
import subprocess
import tempfile
from pathlib import Path

JOB = Path(__file__).resolve().parent
REPO = JOB.parents[3]
BASE = REPO / "build/native-construction/root-m3-technical-combined-review-20261013"


def digest(data):
    import hashlib
    return hashlib.sha256(data).hexdigest().upper()


def write_new(relative, data):
    path = JOB / relative
    with path.open("xb") as handle:
        handle.write(data)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def record(path):
    data = path.read_bytes()
    return {"path": path.relative_to(REPO).as_posix(), "sha256": digest(data), "bytes": len(data)}


def main():
    # Genuine technical identity comes only from this job's host first event.
    first = (JOB / "stdout.jsonl").open("rb").readline().rstrip(b"\r\n")
    identity = json.loads(first)
    assert identity["type"] == "thread.started"
    assert identity["thread_id"] == "01a13f5f-4f2a-7cb3-87bf-1484670805b7"
    source = BASE / "candidate/scripts/novel_pipeline.py"
    target = JOB / "candidate/scripts/novel_pipeline.py"
    old, new = source.read_bytes(), target.read_bytes()
    assert digest(old) == "FBE3535141AE557552AADF17C9D4E7BC17F78C99222E544ABED2C1D36053B59C"
    start = b"def _m2_external_accepted_name_view("
    end = b"def _m2_external_inherited_member_projection("
    old_prefix, old_tail = old.split(start, 1)
    new_prefix, new_tail = new.split(start, 1)
    old_suffix = old_tail.split(end, 1)[1]
    new_suffix = new_tail.split(end, 1)[1]
    assert old_prefix == new_prefix and old_suffix == new_suffix
    patch = b"".join(difflib.diff_bytes(difflib.unified_diff,
        old.splitlines(keepends=True), new.splitlines(keepends=True),
        fromfile=b"a/scripts/novel_pipeline.py", tofile=b"b/scripts/novel_pipeline.py"))
    write_new("novel_pipeline.patch", patch)
    with tempfile.TemporaryDirectory(prefix="patch-replay-", dir=JOB) as temp:
        root = Path(temp)
        (root / "scripts").mkdir()
        (root / "scripts/novel_pipeline.py").write_bytes(old)
        for args in (("--check",), ()):
            result = subprocess.run(["git", "apply", *args, str(JOB / "novel_pipeline.patch")],
                cwd=root, capture_output=True, text=True)
            assert result.returncode == 0, result.stderr
        assert (root / "scripts/novel_pipeline.py").read_bytes() == new
    ast.parse(new.decode("utf-8"))
    copied = json.loads((JOB / "copied-input-locks.json").read_text(encoding="utf-8"))["files"]
    narrow = json.loads((JOB / "real-locked-shape-observation.json").read_text(encoding="utf-8"))["inputs"]
    extra = [REPO / "AGENTS.md", BASE / "candidate/docs/editorial/termbase-policy.md",
        REPO / "data/nomenclature/discovery/m2-d9a4-completion-state-20261011.producer.json",
        REPO / "build/native-construction/m3-final-delivery-verification-sol-20261013/end-to-end-delivery-20261013/technical-combined-v1/REPORT.md"]
    inputs = {entry["path"]: entry for entry in copied + narrow + [record(path) for path in extra]}
    for entry in inputs.values():
        assert record(REPO / entry["path"]) == entry
    assert record(BASE / "candidate/docs/editorial/termbase-policy.md")["sha256"] == "F2E9A3EC063E05115CC3E61C4B4213A27778AE1E868575AFFE47FD73080E7CC9"
    input_lock = {"technical_task_id": identity["thread_id"],
        "identity_source": {"path": (JOB / "stdout.jsonl").relative_to(REPO).as_posix(),
            "event": "first thread.started", "first_event_sha256_without_line_ending": digest(first),
            "mutable_whole_stdout_not_locked": True},
        "scope": "Exact effective technical inputs only; no literary acceptance is issued.",
        "files": sorted(inputs.values(), key=lambda entry: entry["path"])}
    write_new("input-locks.json", json_bytes(input_lock))
    change = {"technical_task_id": identity["thread_id"],
        "source_pipeline_sha256": digest(old), "candidate_pipeline_sha256": digest(new),
        "only_changed_function": "_m2_external_accepted_name_view",
        "bytes_outside_function_unchanged": True, "git_apply_check_passed": True,
        "git_apply_reproduces_candidate_exactly": True,
        "policy_changed": False, "formal_install_performed": False,
        "new_governance_format_or_gate": False}
    write_new("change-observation.json", json_bytes(change))
    excluded = {"prompt.txt", "request.json", "stdout.jsonl", "stderr.log", "result.md", "output-locks.json"}
    files = [path for path in JOB.rglob("*") if path.is_file()
        and path.relative_to(JOB).parts[0] not in excluded
        and "__pycache__" not in path.parts and not path.name.endswith(".tmp")]
    # A lock contains only actual files already present, never a future output.
    output_lock = {"technical_task_id": identity["thread_id"],
        "scope": "Frozen technical candidate and delivery only; pending independent verification and sole formal writer.",
        "self_excluded": "output-locks.json",
        "files": sorted((record(path) for path in files), key=lambda entry: entry["path"])}
    write_new("output-locks.json", json_bytes(output_lock))
    print(json.dumps({**change, "input_files": len(inputs), "output_files": len(files),
        "output_locks_sha256": digest((JOB / "output-locks.json").read_bytes())}, indent=2))


if __name__ == "__main__":
    main()
