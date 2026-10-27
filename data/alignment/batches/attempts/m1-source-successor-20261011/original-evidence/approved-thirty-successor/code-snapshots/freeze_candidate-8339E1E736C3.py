"""最后一次有限核对和冻结；没有C/A、安装或签未来字节。"""
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
REPO = Path(r".")
assert JOB == (REPO / "build/cli-construction/m1-approved-thirty-successor-20261011-dx/job-01").resolve()
BASE = "data/alignment/carryover/m3-thirty-20261011"
TASK = "01a129a8-9256-7811-967e-c3102c924add"
HOST = {"prompt.txt", "request.json", "request.json.tmp", "stdout.jsonl", "stderr.log", "result.md"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def readj(path):
    return json.loads(path.read_text(encoding="utf-8"))


def tsv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def writej(rel, obj):
    assert not (JOB / "handoff-locks.json").exists()
    out = (JOB / rel).resolve()
    out.relative_to(JOB)
    assert out.name not in HOST and out.parent.resolve().is_relative_to(JOB)
    out.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def main():
    assert not (JOB / "handoff-locks.json").exists()
    with (JOB / "stdout.jsonl").open(encoding="utf-8") as f:
        event = json.loads(f.readline())
    assert event == {"type": "thread.started", "thread_id": TASK}
    qa = readj(JOB / "build/pipeline-trial.json")
    assert qa["errors"] == [] and qa["candidate_accepted"] is False
    assert qa["changed_scope_count"] == 29 and qa["changed_paragraph_count"] == 30
    assert qa["producer_only_receipt_validation"] == {"valid": True, "receipt_count": 182, "accepted_chains": 0}
    assert all(row["applied_occurrences"] == 1 and row["output_records"] == 1 for row in qa["new_patch_results"])
    inputs = readj(JOB / BASE / "input-locks.json")["files"]
    for ref in inputs:
        f = (REPO / ref["path"]).resolve()
        f.relative_to(REPO)
        assert sha(f) == ref["sha256"] and f.stat().st_size == ref["bytes"], ref["path"]
    registry = {row["receipt_id"]: row for row in tsv(REPO / "data/governance/task-receipts.tsv")}
    oldrows = tsv(JOB / BASE / "accepted-receipts.inherited.tsv")
    assert len(oldrows) == 546 and all(row == registry[row["receipt_id"]] for row in oldrows)
    suggestion_rows = readj(JOB / BASE / "future-superseded-suggestions.json")["suggestions"]
    assert len(suggestion_rows) == 546
    assert {x["original_receipt"]["receipt_id"] for x in suggestion_rows} == {r["receipt_id"] for r in oldrows}
    assert all(x["original_receipt"]["stage"] == "M1" and x["original_receipt"] == registry[x["original_receipt"]["receipt_id"]] for x in suggestion_rows)
    ps = tsv(JOB / BASE / "producer-receipts.candidate.tsv")
    index = readj(JOB / BASE / "batch-index.json")["batches"]
    assert len(ps) == len(index) == 182
    assert len(list((JOB / "data/alignment/batches").glob("*.json"))) == 182
    scope_counts = Counter()
    for i, (receipt, item) in enumerate(zip(ps, index), 1):
        assert receipt["receipt_id"] == f"RCP-20261011-{1000+i:04d}" == item["producer_receipt_id"]
        assert receipt["task_id"] == TASK and receipt["stage"] == "M1"
        assert receipt["role"] == "producer" and receipt["status"] == "completed" and receipt["review_of_receipt_id"] == ""
        assert receipt["receipt_id"] not in registry
        assert receipt["output_path"] == item["producer_path"]
        assert receipt["output_sha256"] == sha(JOB / item["producer_path"]) == item["producer_sha256"]
        assert receipt["input_sha256"] == sha(JOB / item["manifest_path"]) == item["manifest_sha256"]
        doc = readj(JOB / item["producer_path"])
        assert doc["subject_sha256"] == sha(JOB / item["subject_path"]) == item["subject_sha256"]
        assert sha(JOB / item["inheritance_path"]) == item["inheritance_sha256"] == doc["inheritance"]["mapping_sha256"]
        common = doc["inheritance"]["common_reasoning"]
        assert sha(JOB / common["path"]) == common["sha256"]
        scope_counts.update(row["review_status"] for row in doc["scope_records"])
    assert scope_counts == {"approved": 2036, "unresolvable": 57}
    for rel in ["data/editorial/issues.tsv", "data/editorial/issue-scopes.tsv"]:
        assert (JOB / rel).read_bytes().startswith((REPO / rel).read_bytes())
        assert len(tsv(JOB / rel)) - len(tsv(REPO / rel)) == 30
    issues = tsv(JOB / "data/editorial/issues.tsv")
    links = tsv(JOB / "data/editorial/issue-scopes.tsv")
    assert len({r["issue_id"] for r in issues}) == len(issues)
    assert len({(r["issue_id"], r["scope_id"], r["relation"]) for r in links}) == len(links)
    assert sha(JOB / "data/editorial/typo-candidates.tsv") == sha(REPO / "data/editorial/typo-candidates.tsv")
    writej("build/final-byte-check.json", {
        "task_id": TASK, "candidate_accepted": False, "input_files_rechecked": len(inputs),
        "all_input_locks_unchanged": True, "old_receipts_exactly_inherited": 546,
        "producer_receipts_only": 182, "future_CA_receipts_created": 0,
        "final_scope_statuses": dict(scope_counts), "thirty_new_patches_each_apply_once": True,
        "new_issue_rows": 30, "new_issue_scope_rows": 30, "old_issue_rows_and_relations_preserved": True,
        "duplicate_issue_ids_or_links": 0, "production_manifest_subject_mapping_hashes_match": True,
        "full_M1_acceptance_checked": False, "m2_m3_acceptance_created": False, "errors": []})
    own_files = []
    for f in sorted(JOB.rglob("*")):
        if f.is_file() and f.name not in HOST and f.name != "handoff-locks.json":
            assert f.resolve().is_relative_to(JOB)
            own_files.append({"path": f.relative_to(JOB).as_posix(), "sha256": sha(f), "bytes": f.stat().st_size})
    assert any(r["path"] == "producer.md" for r in own_files)
    handoff = {
        "schema_version": 1, "task_id": TASK, "identity_source": "本job首条thread.started.thread_id",
        "role": "producer", "stage": "M1", "context_policy": "full-context",
        "status": "本次P完成并冻结，待独立C及适格A", "accepted": False, "formal_installation": False,
        "formal_receipt_created": False, "main_task_retains_formal_merge": True,
        "frozen_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "input_path_base": str(REPO), "output_path_base": str(JOB),
        "archive_relative_paths_preserved": ["data/alignment/batches/<batch>.m3-thirty-20261011.production.json", BASE, "data/editorial/"],
        "producer_receipt_ids": {"first": "RCP-20261011-1001", "last": "RCP-20261011-1182", "count": 182},
        "future_CA": "2001—2182、3001—3182仅宿主预留；本job未生成其身份、工件或收据",
        "counts": {"batches": 182, "scopes": 2093, "changed_paragraphs": 30, "changed_source_units": 29,
            "unchanged_governed_scopes": 2064, "neighbor_only_scopes": qa["neighbor_only_scope_count"],
            "changed_batch_subjects": qa["changed_batch_subject_count"], "approved_scopes": 2036,
            "unresolvable_scopes": 57, "old_unresolved_relations": 59},
        "candidate_patches_sha256": sha(JOB / "data/editorial/patches.json"),
        "candidate_critical_sha256": sha(JOB / "build/zh-critical.txt"),
        "readable_producer": {"path": "producer.md", "sha256": sha(JOB / "producer.md")},
        "archive_readable_producer": {"path": BASE + "/producer.md", "sha256": sha(JOB / BASE / "producer.md")},
        "known_representation_observations": [
            "旧源单元清单169/289/298的hash差异保史，已与标准B571及旧三字链衔接，不计新增patch",
            "670 DO reason引号与A逐字勘误的差异已公开，指定EDEE候选未改",
            "DO impact的source_lines_total为生成记录126984，底本物理行126983；本次QA分别记录",
            "DR在途结果未消费；本次C/A尚未发生，未宣称完整接受QA"
        ],
        "input_locks": inputs, "output_locks": own_files,
        "handoff_self_lock": "不含自身；最终hash由宿主日志及交接摘要报告",
        "stop_boundary": "冻结即停；不安装、不生成M2/M3新接受、不进入M4/TP5或翻译"
    }
    writej("handoff-locks.json", handoff)
    print(json.dumps({"handoff_sha256": sha(JOB / "handoff-locks.json"), "output_count": len(own_files),
        "input_count": len(inputs), "accepted": False, "frozen": True}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
