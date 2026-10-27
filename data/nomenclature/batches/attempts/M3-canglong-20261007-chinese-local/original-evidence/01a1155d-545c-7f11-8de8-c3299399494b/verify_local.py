"""Read-only, one-item checks. --write-report writes only this unfrozen job's QA.

No table mutation, full assembly, screening validation or future subject hash.
"""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def table(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def one(rows, selector):
    matches = [row for row in rows if all(row.get(k) == v for k, v in selector.items())]
    assert len(matches) == 1, selector
    return matches[0]


locks = read_json(JOB / "input-locks.json")
for lock in locks["files"]:
    assert digest(ROOT / lock["path"]) == lock["sha256"], lock["path"]
locked_paths = {row["path"] for row in locks["files"]}
inherited_refs_checked = []
for rel in [
    "build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/handoff-locks.json",
    "build/cli-construction/m3-resume-review-rework-20261007-ax/job-01/handoff-locks.json",
]:
    manifest_path = ROOT / rel
    def check_refs(value):
        if isinstance(value, dict):
            if "path" in value and "sha256" in value:
                path = Path(value["path"])
                path = path if path.is_absolute() else (ROOT / path if (ROOT / path).exists() else manifest_path.parent / path)
                key = path.resolve().relative_to(ROOT).as_posix()
                if key in locked_paths:
                    assert digest(path) == value["sha256"], key
                    inherited_refs_checked.append(key)
            for child in value.values():
                check_refs(child)
        elif isinstance(value, list):
            for child in value:
                check_refs(child)
    check_refs(read_json(manifest_path))
identity = json.loads((JOB / "stdout.jsonl").read_text(encoding="utf-8").splitlines()[0])
assert identity == {"type": "thread.started", "thread_id": locks["task_id"]}
current = read_json(JOB / "current-records.json")
proposal = read_json(JOB / "chinese-delta.json")
screening = read_json(ROOT / current["screening_path"])
group = one(screening["dispositions"], {"group_id": "M2-SCREEN-M391-0080"})
assert current["group"] == group
assert group["input_ids"] == ["item:NOM-002146"]
assert group["required_claim_ids"] == ["ZHOR-009328"]
assert len(group["inherited_chain"]["members"]) == 1
for ref in group["evidence"]:
    assert digest(ROOT / ref["path"]) == ref["sha256"]
items = table("data/nomenclature/items.tsv")
origins = table("data/nomenclature/chinese-origins.tsv")
forms = table("data/nomenclature/forms.tsv")
names = table("data/nomenclature/name-analysis.tsv")
sources = table("data/research/sources.tsv")
assert current["item"] == one(items, {"item_id": "NOM-002146"})
assert current["origins"] == [r for r in origins if r["item_id"] == "NOM-002146"]
assert current["source"] == one(sources, {"source_id": "SRC-M2-M391-071"})
assert current["local_source"] == one(sources, {"source_id": "SRC-LOCAL-CRITICAL"})
assert current["local_source"]["tier"] == "project-authority"
assert current["local_source"]["source_kind"] == "local-corpus"
assert all(row["status"] == "supported" for row in current["origins"])
assert current["forms"] == [r for r in forms if r["item_id"] == "NOM-002146"] == []
assert current["name_analysis"] == [r for r in names if r["item_id"] == "NOM-002146"] == []
evidence = [json.loads(line) for line in (JOB / "evidence.jsonl").read_text(encoding="utf-8").splitlines()]
by_anchor = {row["anchor"]: row for row in evidence}
assert len(evidence) == len(by_anchor) == 85
seen = set()
with (ROOT / "build/manifests/paragraphs.jsonl").open(encoding="utf-8") as stream:
    for line in stream:
        row = json.loads(line)
        if row["paragraph_id"] in by_anchor:
            saved = by_anchor[row["paragraph_id"]]
            assert saved["text"] == row["zh_critical"]
            assert saved["sha256"] == row["critical_sha256"]
            assert hashlib.sha256(saved["text"].encode()).hexdigest().upper() == saved["sha256"]
            seen.add(saved["anchor"])
assert seen == set(by_anchor)
assert len(proposal["changes"]) == 8
for change in proposal["changes"]:
    assert digest(ROOT / change["input_path"]) == change["input_sha256"]
    selector = change["selector"]
    if change["input_path"].endswith("items.tsv"):
        selected = one(items, selector)
    elif change["input_path"].endswith("chinese-origins.tsv"):
        selected = one(origins, selector)
        assert selected["claim_id"] == "ZHOR-009328"
    else:
        assert change["input_path"] == current["screening_path"]
        selected = group
        if "inherited_chain.members.item_id" in selector:
            selected = one(group["inherited_chain"]["members"], {"item_id": selector["inherited_chain.members.item_id"]})
    assert selected[change["field"]] == change["old_value"]
    assert change["new_value"] != change["old_value"]
    assert set(change["evidence_anchors"]) <= set(by_anchor)
    if change["field"] == "local_anchors":
        for ref in change["new_value"]:
            assert by_anchor[ref["anchor"]]["sha256"] == ref["sha256"]

# Only two current-state, one-item standard functions are called.
spec = importlib.util.spec_from_file_location("novel_pipeline", ROOT / "scripts/novel_pipeline.py")
pipeline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pipeline
sys.path.insert(0, str(ROOT / "scripts"))
spec.loader.exec_module(pipeline)
tables = {"forms": forms, "chinese-origins": origins, "name-analysis": names}
member = group["inherited_chain"]["members"][0]
payload = pipeline._m2_external_inherited_member_projection(
    group, member, tables=tables, source_metadata={r["source_id"]: r for r in sources}
)
member_hash = pipeline.canonical_payload_sha256(payload)
assert member_hash == member["projection_sha256"]
item_hash = pipeline.nomenclature_item_subject_sha256(
    "NOM-002146", "M2", item_owners={"NOM-002146": current["item"]}, tables=tables
)
snapshot = read_json(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json")
assert snapshot["chinese_projection_sha256"] == "F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C"
report = {
    "task_id": locks["task_id"], "result": "passed",
    "meaning": "仅版本、选择器、原文和当前局部函数核验；不是文学接受或整阶段QA",
    "input_files_unchanged": len(locks["files"]),
    "original_PC_manifest_references_checked": len(inherited_refs_checked),
    "old_chinese_PCA_evidence_locks_checked": len(group["evidence"]),
    "critical_sha256": digest(ROOT / "build/zh-critical.txt"),
    "snapshot_sha256": digest(ROOT / "data/editorial/m2-chinese-nomenclature-snapshot.json"),
    "current_chinese_projection_binding": snapshot["chinese_projection_sha256"],
    "current_member_projection_sha256": member_hash,
    "current_item_M2_subject_sha256": item_hash,
    "current_group_member_count": 1, "selected_claims": ["ZHOR-009328"],
    "nonselected_historical_claims": ["ZHOR-004018", "ZHOR-004019"],
    "legacy_supported_record_counts": {"all_three_origins": 3, "local_novel_usage_004018": 1},
    "exact_old_value_selectors_verified": len(proposal["changes"]),
    "evidence_paragraphs_verified": len(evidence),
    "new_anchor_refs_each_level": 24,
    "candidate_subjects_computed": False,
    "full_screening_or_PROJECT_validation_run": False,
    "root_files_written": False,
}
if "--write-report" in sys.argv:
    assert not (JOB / "handoff-locks.json").exists(), "frozen: do not overwrite QA"
    (JOB / "qa-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
