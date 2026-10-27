"""Independent, job-local technical C evidence; no literary or acceptance writes."""
from __future__ import annotations

import contextlib
import copy
import difflib
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import sys
import time
from collections import Counter

ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
RUN = JOB / "isolated-run"
BK = ROOT / "build/cli-construction/m3-0078-reproduction-20261007-bk/job-01"
AT = ROOT / "build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01"
AZ = ROOT / "build/cli-construction/m3-resume-0078-handoff-20261007-az/job-01"
V = ROOT / "build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01"
N = ROOT / "build/cli-construction/m3-reviewed-representation-20261007-n/job-01"
A = ROOT / "data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md"
EXPECTED_BK = "FB6FBCC5ABAC82294C0ADE0DEF03B1F8E38DE8234A81C2DB8D66DF9363104E13"
EXPECTED_A = "272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501"
records: dict[str, dict] = {}


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def rel(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def lock(path, expected=None, historical_mismatch=False):
    path = Path(path)
    data = path.read_bytes()
    item = {"path": rel(path), "sha256": sha(data), "bytes": len(data)}
    records[item["path"]] = item
    result = dict(item)
    if expected:
        result.update(expected_sha256=expected, matches_expected=item["sha256"] == expected)
        assert result["matches_expected"] or historical_mismatch, result
    return result


def differences(a, b, path=""):
    if type(a) is not type(b):
        return [{"field": path, "before": a, "after": b}]
    if isinstance(a, dict):
        assert a.keys() == b.keys(), (path, a.keys() ^ b.keys())
        return [d for k in a for d in differences(a[k], b[k], f"{path}.{k}" if path else k)]
    if isinstance(a, list):
        assert len(a) == len(b), path
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in differences(x, y, f"{path}[{i}]")]
    return [] if a == b else [{"field": path, "before": a, "after": b}]


def compare_candidates(old_dir, new_dir):
    old_path = old_dir / "packages/0078/producer-candidate.json"
    new_path = new_dir / "packages/0078/producer-candidate.json"
    old, new = old_path.read_bytes(), new_path.read_bytes()
    diffs = differences(json.loads(old), json.loads(new))
    expected_fields = {f"item_records[{i}].n4_system_review.effective_use_file" for i in range(18)}
    expected_fields.add("whole_book_use_summary.full_use_file")
    old_ref = rel(old_dir / "packages/0078/effective-uses.jsonl")
    new_ref = rel(new_dir / "packages/0078/effective-uses.jsonl")
    assert {d["field"] for d in diffs} == expected_fields
    assert all(d["before"] == old_ref and d["after"] == new_ref for d in diffs)
    assert new.count(new_ref.encode()) == 19
    normalized = new.replace(new_ref.encode(), old_ref.encode())
    assert normalized == old
    target_sha = sha((ROOT / new_ref).read_bytes())
    candidate = json.loads(new)
    assert all(x["n4_system_review"]["effective_use_sha256"] == target_sha for x in candidate["item_records"])
    assert candidate["whole_book_use_summary"]["full_use_sha256"] == target_sha
    return {"old": rel(old_path), "new": rel(new_path), "old_sha256": sha(old), "new_sha256": sha(new),
            "old_bytes": len(old), "new_bytes": len(new), "differences": diffs,
            "normalized_byte_equal": normalized == old, "normalized_sha256": sha(normalized),
            "new_path_resolves_to_actual_file": True, "target_sha256": target_sha}


def main():
    assert not RUN.exists(), "Do not overwrite an earlier independent run"
    with (JOB / "stdout.jsonl").open(encoding="utf-8") as stream:
        identity_line = stream.readline()
    identity = json.loads(identity_line)
    assert identity["type"] == "thread.started"
    task_id = identity["thread_id"]
    (JOB / "identity-event.json").write_text(identity_line, encoding="utf-8")
    lock(BK / "handoff-locks.json", EXPECTED_BK)
    lock(A, EXPECTED_A)
    lock(ROOT / "AGENTS.md")
    lock(ROOT / "data/governance/schema.md")
    bk = read_json(BK / "handoff-locks.json")
    with (BK / "stdout.jsonl").open(encoding="utf-8") as stream:
        bk_identity = json.loads(stream.readline())
    assert bk_identity["type"] == "thread.started"
    assert bk_identity["thread_id"] == bk["producer_task_id"] != task_id
    (JOB / "producer-identity-event.json").write_text(json.dumps(bk_identity) + "\n", encoding="utf-8")
    checked = []
    for section in ("inputs", "outputs", "copied_job_local_inputs"):
        for entry in bk[section]:
            checked.append({"section": section, **lock(ROOT / entry["path"], entry["sha256"])})
    comparison = read_json(BK / "reproduction-comparison.json")
    for entry in comparison["locked_input_lineage"]:
        lock(ROOT / entry["path"], entry["sha256"])
    v_lock = read_json(V / "handoff-locks.json")
    support = v_lock["supporting_script"]
    helper_lock = lock(V / support["path"], support["sha256"])
    az = read_json(AZ / "handoff-locks.json")
    lock(ROOT / az["prior_job"]["original_handoff"]["path"], az["prior_job"]["original_handoff"]["sha256"])
    at_handoff = read_json(AT / "handoff-locks.json")
    legacy = []
    for section in ("inputs", "outputs"):
        for entry in at_handoff[section]:
            legacy.append({"section": section, **lock(ROOT / entry["path"], entry["sha256"], True)})
    mismatches = [e for e in legacy if not e["matches_expected"]]
    assert len(legacy) == 49 and len(mismatches) == 2
    assert {e["path"] for e in mismatches} == {rel(AT / "materialize_0078.py")}
    old_source = (AT / "materialize_0078.py").read_bytes()
    bk_source = (BK / "reproduce_0078.py").read_bytes()
    # Reverse precisely the identity-only edits, without JSON or newline normalization.
    restored = bk_source.replace(
        b'TASK_ID = "01a1158d-3271-7892-b1be-2c4c69357abb"\nTASK_ID_SOURCE = "this job\'s stdout.jsonl thread.started.thread_id"\n', b'')
    restored = restored.replace(
        b'        "producer_task_id": TASK_ID,\n        "task_identity_source": TASK_ID_SOURCE,\n        "task_identity_note": "Mechanical reproduction task identity copied from this job\'s first thread.started record; this is not a P/C/A identity.",',
        b'        "producer_task_id": None,\n        "task_identity_note": "No task ID is self-assigned; the host must associate this invocation from thread.started.",')
    assert restored == old_source, "Generator changes exceed the exact identity edits"
    (JOB / "generator-at-to-bk.diff").write_text("".join(difflib.unified_diff(
        old_source.decode().splitlines(True), bk_source.decode().splitlines(True),
        fromfile=rel(AT / "materialize_0078.py"), tofile=rel(BK / "reproduce_0078.py"))), encoding="utf-8", newline="")
    write_json(JOB / "preflight.json", {"reviewer_task_id": task_id, "producer_task_id": bk["producer_task_id"],
               "bk_lock_checks": checked, "legacy_lock_checks": legacy, "legacy_mismatches": mismatches,
               "current_AT_source_bytes": len(old_source), "BK_source_bytes": len(bk_source),
               "exact_identity_edits_reversed_byte_equal": True, "transitive_V_helper_lock": helper_lock})
    write_json(JOB / "reviewed-inputs.json", list(records.values()))
    print("Preflight passed; independent generation starts with AT/BK reads and outside-job writes denied", flush=True)

    RUN.mkdir()
    clone = RUN / "reproduce_0078.py"
    run_source = bk_source.replace(bk["producer_task_id"].encode(), task_id.encode())
    run_source = run_source.replace(b"this job's stdout.jsonl thread.started.thread_id", b"parent job's stdout.jsonl thread.started.thread_id")
    clone.write_bytes(run_source)
    (JOB / "generator-bk-to-isolated.diff").write_text("".join(difflib.unified_diff(
        bk_source.decode().splitlines(True), run_source.decode().splitlines(True),
        fromfile=rel(BK / "reproduce_0078.py"), tofile=rel(clone))), encoding="utf-8", newline="")
    active = False
    reads = Counter()
    writes = Counter()
    blocked = []

    def checked_path(value):
        if isinstance(value, (str, bytes, os.PathLike)):
            return Path(os.fsdecode(value)).resolve()
        return None

    def check_write(path, event):
        if path is None or not path.is_relative_to(RUN):
            blocked.append({"event": event, "path": str(path)})
            raise RuntimeError(f"Write outside isolated-run denied: {path}")
        writes[rel(path)] += 1

    def audit(event, args):
        if not active:
            return
        if event == "open":
            path = checked_path(args[0])
            mode, flags = args[1:3]
            writing = bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if writing:
                check_write(path, event)
            elif path is not None:
                if path.is_relative_to(AT) or path.is_relative_to(BK):
                    blocked.append({"event": event, "path": str(path)})
                    raise RuntimeError(f"Target producer output read denied during generation: {path}")
                if path.is_relative_to(ROOT):
                    reads[rel(path)] += 1
        elif event in {"os.mkdir", "os.remove", "os.rmdir", "os.chmod", "os.utime"}:
            check_write(checked_path(args[0]), event)
        elif event in {"os.rename", "os.link", "os.symlink"}:
            check_write(checked_path(args[0]), event)
            check_write(checked_path(args[1]), event)
        elif event in {"subprocess.Popen", "os.system", "socket.connect", "socket.bind", "ctypes.dlopen"}:
            blocked.append({"event": event})
            raise RuntimeError(f"External side effect denied: {event}")

    sys.addaudithook(audit)
    gate_returns = []
    function_calls = Counter()
    monitored_names = {"require_m2_external_acceptance_for_m3", "nomenclature_item_subject_sha256",
                       "m3_n2n4_batch_subject_sha256", "canonical_payload_sha256",
                       "m3_n2n4_batch_input_manifest_sha256"}

    def profile(frame, event, result):
        name = frame.f_code.co_name
        if name in monitored_names and frame.f_code.co_filename.replace("\\", "/").endswith("/scripts/novel_pipeline.py"):
            if event == "call":
                function_calls[name] += 1
            elif event == "return" and name == "require_m2_external_acceptance_for_m3":
                gate_returns.append(copy.deepcopy(result))

    capture = io.StringIO()
    saved_argv = sys.argv
    started = time.monotonic()
    try:
        active = True
        sys.argv = [str(clone)]
        sys.setprofile(profile)
        with contextlib.redirect_stdout(capture):
            runpy.run_path(str(clone), run_name="__main__")
    finally:
        active = False
        sys.setprofile(None)
        sys.argv = saved_argv
        (JOB / "isolated-execution.txt").write_text(capture.getvalue(), encoding="utf-8")
        write_json(JOB / "runtime-audit.json", {"write_scope": rel(RUN), "generation_target_read_denials": [rel(AT), rel(BK)],
                   "repo_reads": dict(sorted(reads.items())), "writes": dict(sorted(writes.items())),
                   "blocked_events": blocked, "standard_function_calls": dict(function_calls),
                   "gate_return_count": len(gate_returns), "duration_seconds": round(time.monotonic() - started, 3),
                   "limit": "Audit covers this C verification run only, not BK's historical process. -B suppresses bytecode writes."})
    assert not blocked and len(gate_returns) == 1 and isinstance(gate_returns[0], dict)
    write_json(JOB / "current-C-gate-return.json", gate_returns[0])
    # The clone's inherited true field is backed by this C return only; never backfill BK/AT evidence.
    print("Independent generation finished; comparing actual bytes", flush=True)

    comparisons = {"AT_to_BK_candidate": compare_candidates(AT, BK),
                   "BK_to_C_candidate": compare_candidates(BK, RUN), "AT_to_C_candidate": compare_candidates(AT, RUN)}
    same_files = []
    for name in ("row-diff.jsonl", "effective-uses.jsonl", "effective-use-line-diff.jsonl"):
        paths = [d / "packages/0078" / name for d in (AT, BK, RUN)]
        values = [p.read_bytes() for p in paths]
        assert values[0] == values[1] == values[2]
        same_files.append({"name": name, "all_three_byte_equal": True, "sha256": sha(values[0]),
                           "bytes": len(values[0]), "rows": len(values[0].splitlines())})
    manifests = [(d / "input-manifest-check.json").read_bytes() for d in (AT, BK, RUN)]
    assert manifests[0] == manifests[1] == manifests[2]
    original_use_lines = (N / "effective-uses.jsonl").read_bytes().splitlines(keepends=True)
    new_use_lines = (RUN / "packages/0078/effective-uses.jsonl").read_bytes().splitlines(keepends=True)
    changed = [i + 1 for i, (x, y) in enumerate(zip(original_use_lines, new_use_lines)) if x != y]
    delta = read_json(RUN / "inputs/precise-delta.json")
    assert len(original_use_lines) == len(new_use_lines) == 2041
    assert set(changed) == {x["selector"]["line_1based"] for x in delta["use_field_updates"]}
    assert len(changed) == 6
    assert all(json.loads(x)["english_surface_proposal"] == json.loads(y)["english_surface_proposal"]
               for x, y in zip(original_use_lines, new_use_lines))
    summaries = [read_json(d / "standard-function-checks.json") for d in (AT, BK, RUN)]
    assert summaries[0]["subject_values"] == summaries[1]["subject_values"] == summaries[2]["subject_values"]
    assert summaries[0]["counts"] == summaries[1]["counts"] == summaries[2]["counts"]
    input_copies = []
    for p in sorted((RUN / "inputs").iterdir()):
        assert p.read_bytes() == (BK / "inputs" / p.name).read_bytes() == (AT / "inputs" / p.name).read_bytes()
        input_copies.append({"name": p.name, "all_three_byte_equal": True, "sha256": sha(p.read_bytes())})
    n_scope = []
    n_lock = read_json(N / "handoff-locks.json")
    n_outputs = {e["path"]: e for e in n_lock["outputs"]}
    for name in ("effective-exclusion-dispositions.jsonl", "unresolved-title-references.jsonl", "chapter-title-adaptations.jsonl", "context-notes.jsonl", "source-note-correction.json"):
        p = N / name
        e = n_outputs.get(name) or n_outputs[rel(p)]
        row = lock(p, e["sha256"])
        if p.suffix == ".jsonl":
            row["rows"] = len(p.read_bytes().splitlines())
        n_scope.append(row)
    drift = []
    for item in records.values():
        actual = sha((ROOT / item["path"]).read_bytes())
        if actual != item["sha256"]:
            drift.append({**item, "post_run_sha256": actual})
    assert not drift, drift
    write_json(JOB / "independent-comparison.json", {"reviewer_task_id": task_id,
               "candidate_comparisons": comparisons, "identical_outputs": same_files,
               "input_copies": input_copies, "manifest_file_all_three_byte_equal": True,
               "manifest_file_sha256": sha(manifests[0]), "subject_values": summaries[2]["subject_values"],
               "counts": summaries[2]["counts"], "six_changed_use_lines_from_N": changed,
               "all_2041_english_surface_proposals_unchanged_from_N": True,
               "scope_sidecars": n_scope, "standard_checks_AT_to_BK_differences": differences(summaries[0], summaries[1]),
               "standard_checks_BK_to_C_differences": differences(summaries[1], summaries[2]),
               "reviewed_inputs_post_run_drift": drift, "literary_research_performed": False, "formal_acceptance": False})
    write_json(JOB / "reviewed-inputs.json", list(records.values()))
    print(json.dumps({"status": "C technical byte verification completed; metadata findings require readable review",
                      "reviewer_task_id": task_id, "candidate_path_differences": 19,
                      "all_three_other_outputs_byte_equal": True, "positive_use_rows": 2041,
                      "changed_lines_from_N": changed, "gate_calls_in_this_C_run": len(gate_returns)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
