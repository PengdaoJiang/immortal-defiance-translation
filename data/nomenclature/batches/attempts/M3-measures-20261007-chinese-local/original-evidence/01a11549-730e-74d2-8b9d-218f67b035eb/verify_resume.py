"""Finite review checks only; no source application, project build, or external writes."""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(r".")
JOB = Path(__file__).resolve().parent
OLD = ROOT / "build/cli-construction/m3-measures-local-counters-20261007-au/job-02"
P = ROOT / "build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02"


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def sha(path):
    return digest(path.read_bytes())


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def emit(name, obj):
    assert not (JOB / "handoff-locks.json").exists(), "Frozen outputs must remain unchanged"
    (JOB / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


manifest = read(JOB / "input-locks.json")
for item in manifest["locks"]:
    target = ROOT / item["path"]
    assert sha(target) == item["sha256"], item["path"]
    assert target.stat().st_size == item["bytes"], item["path"]

identity = read(JOB / "identity.json")
for label, directory in [("current", JOB), ("producer", P), ("inherited_counter", OLD)]:
    with (directory / "stdout.jsonl").open("rb") as stream:
        raw = next(stream)
    assert json.loads(raw) == identity[label]["event"]
    assert digest(raw) == identity[label]["event_line_bytes_sha256"]
task_id = identity["counter_reviewer_task_id"]
assert task_id == "01a11549-730e-74d2-8b9d-218f67b035eb"
assert len({task_id, identity["producer_task_id"], identity["inherited_counter_task_id"]}) == 3
assert not (OLD / "handoff-locks.json").exists()

old_rows = {x["paragraph_id"]: x for x in map(json.loads, (OLD / "reviewed-context.jsonl").read_text(encoding="utf-8-sig").splitlines())}
p_rows = {x["paragraph_id"]: x for x in map(json.loads, (P / "read-context.jsonl").read_text(encoding="utf-8-sig").splitlines())}


def ids(unit, first, last):
    return {f"SU-{unit:06d}-P{n:04d}" for n in range(first, last + 1)}


batches = [
    ids(1849, 29, 33) | ids(1850, 25, 29) | ids(1850, 48, 55) | {"SU-000158-P0042"},
    ids(1969, 1, 27) | {"SU-000275-P0004", "SU-000630-P0012", "SU-000927-P0044"},
    ids(125, 26, 33) | ids(1567, 18, 33) | ids(1858, 49, 54) | ids(1859, 1, 12) | {"SU-000115-P0020", "SU-000119-P0027"},
]
selected = set.union(*batches)
assert list(map(len, batches)) == [19, 30, 44]
assert len(selected) == sum(map(len, batches)) == 93
current = {}
with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as stream:
    for raw in stream:
        row = json.loads(raw)
        if row["paragraph_id"] in selected:
            current[row["paragraph_id"]] = row
assert set(current) == selected
baseline = (ROOT / "仙逆.txt").read_text(encoding="utf-8").splitlines()
critical_lines = set((ROOT / "build/zh-critical.txt").read_text(encoding="utf-8").splitlines())
for pid, row in current.items():
    assert row == old_rows[pid] == p_rows[pid], pid
    assert baseline[row["source_line"] - 1] == row["zh_diplomatic"], pid
    assert row["zh_critical"] in critical_lines, pid
    assert digest(row["zh_diplomatic"].encode()) == row["diplomatic_sha256"]
    assert digest(row["zh_critical"].encode()) == row["critical_sha256"]

proposal = read(P / "patch-proposals.json")
assert proposal["baseline_sha256"] == sha(ROOT / "仙逆.txt")
patches = {x["patch_id"]: x for x in proposal["patches"]}
anchors = read(P / "scope-anchors.json")["anchors"]
assert len(patches) == 4 and len(anchors) == 5
formal_patches = read(ROOT / "data/editorial/patches.json")["patches"]
with (ROOT / "data/editorial/issues.tsv").open(encoding="utf-8-sig", newline="") as stream:
    formal_issue_ids = {x["issue_id"] for x in csv.DictReader(stream, delimiter="\t")}
assert not set(patches) & {x["patch_id"] for x in formal_patches}
assert not formal_issue_ids & {x["issue_id"] for x in patches.values()}
results = []
for a in anchors:
    row = current[a["paragraph_id"]]
    raw = baseline[a["source_line"] - 1]
    assert a["source_line"] == row["source_line"]
    assert raw == a["baseline_full_line"] == row["zh_diplomatic"] == row["zh_critical"]
    assert digest(raw.encode()) == a["baseline_line_sha256"] == a["current_critical_sha256"]
    assert row["patch_ids"] == []
    assert not any(x.get("source_line") == a["source_line"] and x["status"] == "approved" for x in formal_patches)
    result = {"paragraph_id": a["paragraph_id"], "source_line": a["source_line"], "baseline_full_line": raw,
              "line_sha256": digest(raw.encode()), "critical_matches_baseline": True, "patch_id": a["patch_id"]}
    if a["patch_id"]:
        patch = patches[a["patch_id"]]
        assert patch["status"] == "proposed" and patch["kind"] == "replace_text"
        assert patch["source_line"] == a["source_line"]
        assert patch["expected"] == a["expected"] and patch["replacement"] == a["replacement"]
        assert raw.count(patch["expected"]) == patch["expected_occurrences"] == 1
        assert raw.index(patch["expected"]) == a["start_char_0based"]
        changed = raw.replace(patch["expected"], patch["replacement"])
        differences = [{"char_index_0based": n, "before": x, "after": y} for n, (x, y) in enumerate(zip(raw, changed)) if x != y]
        assert len(raw) == len(changed) and len(differences) == 1
        assert changed == a["proposed_full_line"]
        result.update(expected=patch["expected"], replacement=patch["replacement"], proposed_full_line=changed,
                      single_character_change=differences[0])
    else:
        assert a["replacement"] is None
        result.update(replacement=None, disposition="保原字；数量修饰与精度未决")
    results.append(result)

sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline

saved_root = novel_pipeline.ROOT
try:
    novel_pipeline.ROOT = P  # Read locked candidate issue rows, process-local only.
    approved = novel_pipeline.validate_patch_ledger(proposal, read(ROOT / "project.json"))
finally:
    novel_pipeline.ROOT = saved_root
assert approved == []

old_events = [json.loads(x) for x in (OLD / "stdout.jsonl").read_text(encoding="utf-8-sig").splitlines()]
old_commands = {e["item"]["id"]: e["item"] for e in old_events if e.get("type") == "item.completed" and e.get("item", {}).get("type") == "command_execution"}
for name in ["item_7", "item_9", "item_11", "item_17", "item_20"]:
    assert old_commands[name]["exit_code"] == 0
boundary = [{"id": name, "exit_code": old_commands[name]["exit_code"],
             "aggregated_output_chars": len(old_commands[name]["aggregated_output"])} for name in ["item_7", "item_9", "item_11", "item_17", "item_20"]]
summary = {"counter_reviewer_task_id": task_id, "input_hash_checks": len(manifest["locks"]),
           "producer_outputs_verified": 9, "producer_inputs_verified": 18,
           "new_actual_read_paragraphs": 93, "inherited_counter_claimed_evidence_paragraphs": 155,
           "inherited_counter_incidental_paragraphs": 1, "old_handoff_exists": False,
           "old_boundary_events": boundary, "exact_target_anchors_checked": 5, "single_character_patches_checked": 4,
           "standard_validate_patch_ledger_approved_return_count": len(approved),
           "apply_patches_called": False, "full_build_run": False, "formal_writes": False,
           "pipeline_sha256": sha(ROOT / "scripts/novel_pipeline.py"),
           "source_critical_sha256": sha(ROOT / "build/zh-critical.txt"),
           "note": "Checks prove bytes and contract only; the current C's literary judgment is in counter-review.md."}
if "--emit" in sys.argv:
    emit("scope-anchors.json", {"counter_reviewer_task_id": task_id, "anchors": results,
                               "reading_batches": [{"batch": n, "paragraph_ids": sorted(s)} for n, s in enumerate(batches, 1)],
                               "new_actual_read_paragraph_ids": sorted(selected),
                               "old_evidence_scope_source": str(OLD / "scope-anchors.json")})
    emit("mechanical-checks.json", summary)
    (JOB / "reviewed-context.jsonl").write_text("".join(json.dumps(current[pid], ensure_ascii=False) + "\n" for pid in sorted(selected)), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
print(json.dumps([{k: x[k] for k in ("paragraph_id", "source_line", "single_character_change") if k in x} for x in results], ensure_ascii=False, indent=2))
