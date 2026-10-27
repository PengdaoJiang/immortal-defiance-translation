"""Limited read-only source/contract checks; artifacts are emitted only in this job."""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path(r".")
P = ROOT / "build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02"
HANDOFF = "BB265BBC14F5E56ACD2F6EB494370B10A592ED2C3EFADE27AB9CD15B5CEB6659"

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def sha(path):
    return digest(path.read_bytes())

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def emit(name, data):
    assert not (JOB / "handoff-locks.json").exists(), "Frozen output must not be overwritten"
    (JOB / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def event(path):
    with path.open("rb") as stream:
        raw = next(stream)
    parsed = json.loads(raw)
    assert parsed["type"] == "thread.started"
    return parsed, raw

c_event, c_raw = event(JOB / "stdout.jsonl")
p_event, p_raw = event(P / "stdout.jsonl")
assert c_event["thread_id"] == "01a114d2-2792-7ba0-869c-1173ea13b48a"
assert p_event["thread_id"] == "01a114be-8478-7553-9a3e-18ca1d580a55"
assert c_event["thread_id"] != p_event["thread_id"]
assert sha(P / "handoff-locks.json") == HANDOFF
handoff = read_json(P / "handoff-locks.json")
locks = [{"path": (P / "handoff-locks.json").relative_to(ROOT).as_posix(), "sha256": HANDOFF,
          "use": "reviewed producer freeze manifest"}]
for item in handoff["outputs"]:
    path = P / item["path"]
    assert sha(path) == item["sha256"]
    locks.append({"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path),
                  "use": "producer locked output; reading extent is in counter-review.md"})
for item in read_json(P / "input-locks.json")["locks"]:
    assert sha(ROOT / item["path"]) == item["sha256"], item["path"]
    locks.append({**item, "use": "producer input hash recheck; not automatic literary rereading"})
locks.append({"path": "data/governance/schema.md", "sha256": sha(ROOT / "data/governance/schema.md"),
              "use": "read identity and receipt contract"})

producer_rows = {r["paragraph_id"]: r for r in
                 map(json.loads, (P / "read-context.jsonl").read_text(encoding="utf-8-sig").splitlines())}
ranges = [(125, 20, 33), (1567, 17, 33), (1849, 1, 48), (1850, 1, 4),
          (1850, 25, 29), (1850, 48, 55), (1858, 45, 54), (1859, 1, 12),
          (1859, 30, 30), (1969, 1, 27)]
extras = ["SU-000115-P0020", "SU-000119-P0027", "SU-000217-P0019", "SU-000221-P0123",
          "SU-002025-P0001", "SU-000158-P0042", "SU-000275-P0004", "SU-000630-P0012", "SU-000927-P0044"]
evidence_ids = set(extras)
for unit, first, last in ranges:
    evidence_ids.update(f"SU-{unit:06d}-P{n:04d}" for n in range(first, last + 1))
assert len(evidence_ids) == 155
incidental_ids = {"SU-000001-P0001"}
all_ids = evidence_ids | incidental_ids
current = {}
with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as stream:
    for line in stream:
        row = json.loads(line)
        if row["paragraph_id"] in all_ids:
            current[row["paragraph_id"]] = row
assert set(current) == all_ids
baseline = (ROOT / "仙逆.txt").read_text(encoding="utf-8").splitlines()
critical = (ROOT / "build/zh-critical.txt").read_text(encoding="utf-8").splitlines()
critical_lines = set(critical)
for pid, row in current.items():
    if pid in evidence_ids:
        assert row == producer_rows[pid], pid
    assert baseline[row["source_line"] - 1] == row["zh_diplomatic"], pid
    assert row["zh_critical"] in critical_lines, pid
    assert digest(row["zh_diplomatic"].encode()) == row["diplomatic_sha256"]
    assert digest(row["zh_critical"].encode()) == row["critical_sha256"]

proposal = read_json(P / "patch-proposals.json")
anchors = read_json(P / "scope-anchors.json")["anchors"]
patches = {p["patch_id"]: p for p in proposal["patches"]}
assert len(patches) == 4 and len(anchors) == 5
root_patches = read_json(ROOT / "data/editorial/patches.json")["patches"]
root_patch_ids = {p["patch_id"] for p in root_patches}
root_issue_ids = {r["issue_id"] for r in csv.DictReader((ROOT / "data/editorial/issues.tsv").open(encoding="utf-8-sig"), delimiter="\t")}
assert not root_patch_ids.intersection(patches)
assert not root_issue_ids.intersection(p["issue_id"] for p in patches.values())
results = []
for a in anchors:
    row = current[a["paragraph_id"]]
    raw = baseline[a["source_line"] - 1]
    assert a["source_line"] == row["source_line"]
    assert raw == a["baseline_full_line"] == row["zh_diplomatic"] == row["zh_critical"]
    assert digest(raw.encode()) == a["baseline_line_sha256"] == a["current_critical_sha256"]
    assert row["patch_ids"] == []
    assert not any(p.get("source_line") == a["source_line"] and p["status"] == "approved" for p in root_patches)
    checked = {"paragraph_id": a["paragraph_id"], "source_line": a["source_line"],
               "baseline_full_line": raw, "line_sha256": digest(raw.encode()),
               "critical_matches_baseline": True, "existing_paragraph_patch_ids": row["patch_ids"]}
    if a["patch_id"]:
        p = patches[a["patch_id"]]
        assert p["status"] == "proposed" and p["kind"] == "replace_text"
        assert p["source_line"] == a["source_line"]
        assert p["expected"] == a["expected"] and p["replacement"] == a["replacement"]
        assert raw.count(p["expected"]) == p["expected_occurrences"] == 1
        assert raw.index(p["expected"]) == a["start_char_0based"]
        changed = raw.replace(p["expected"], p["replacement"])
        diffs = [{"char_index_0based": n, "before": x, "after": y} for n, (x, y) in enumerate(zip(raw, changed)) if x != y]
        assert len(raw) == len(changed) and len(diffs) == 1
        assert changed == a["proposed_full_line"]
        checked.update(patch_id=p["patch_id"], expected=p["expected"], replacement=p["replacement"],
                       proposed_full_line=changed, single_character_change=diffs[0])
    else:
        assert a["replacement"] is None
        checked.update(patch_id=None, replacement=None, disposition="source retained; quantity modifier unresolved")
    results.append(checked)

sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline
original_root = novel_pipeline.ROOT
try:
    novel_pipeline.ROOT = P  # In-process read location for the locked, local candidate issues only.
    approved = novel_pipeline.validate_patch_ledger(proposal, read_json(ROOT / "project.json"))
finally:
    novel_pipeline.ROOT = original_root
assert approved == []
summary = {"producer_output_hashes_checked": 9, "producer_input_hashes_checked": 18,
           "exact_target_anchors_checked": 5, "single_character_patches_checked": 4,
           "actual_evidence_read_paragraphs": 155, "incidental_manifest_example_paragraphs": 1,
           "complete_display_unique_paragraphs": 156,
           "standard_validate_patch_ledger_approved_return_count": len(approved),
           "apply_patches_called": False, "full_rebuild_run": False,
           "standard_function": "scripts/novel_pipeline.py::validate_patch_ledger",
           "pipeline_sha256": sha(ROOT / "scripts/novel_pipeline.py"),
           "validation_scope": "Only read candidate contract with in-process ROOT=P; no code or input writes"}
if "--emit" in sys.argv:
    emit("identity.json", {"counter_reviewer_task_id": c_event["thread_id"], "producer_task_id": p_event["thread_id"],
                           "source": "this job stdout.jsonl:first thread.started", "event": c_event,
                           "event_line_bytes_sha256": digest(c_raw), "producer_event": p_event,
                           "producer_event_line_bytes_sha256": digest(p_raw)})
    emit("input-locks.json", {"path_base": str(ROOT), "access_date": "2026-10-07", "locks": locks,
                              "reading_limits": "Hash-only checking does not imply content rereading. See counter-review.md."})
    emit("scope-anchors.json", {"counter_reviewer_task_id": c_event["thread_id"], "anchors": results,
                                "actual_read_paragraph_ids": sorted(all_ids), "evidence_read_ranges": ranges,
                                "evidence_extra_ids": extras, "incidental_ids": sorted(incidental_ids)})
    emit("mechanical-checks.json", summary)
    (JOB / "reviewed-context.jsonl").write_text("".join(json.dumps(current[pid], ensure_ascii=False) + "\n" for pid in sorted(all_ids)), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
print(json.dumps([{k: a[k] for k in ("paragraph_id", "source_line", "single_character_change") if k in a} for a in results], ensure_ascii=False, indent=2))
