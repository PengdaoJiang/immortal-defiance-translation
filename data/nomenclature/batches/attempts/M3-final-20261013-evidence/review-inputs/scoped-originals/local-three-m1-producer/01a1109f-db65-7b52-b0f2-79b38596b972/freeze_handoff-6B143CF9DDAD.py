"""核对本次完整生成物与根保护锁，冻结交独立C；不生成C/A或安装文件。"""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parents[1]
REPO = Path(r".")
BASE = "data/alignment/carryover/m3-local-three-20261006"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def js(path):
    return json.loads(path.read_text(encoding="utf-8"))


def out(rel, obj):
    path = (JOB / rel).resolve()
    path.relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def lock(path, root=JOB):
    return {"path": path.relative_to(root).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size}


assert not (JOB / "handoff-locks.json").exists(), "冻结交稿不能改写"
identity = js(JOB / BASE / "identity.json")
task = identity["task_id"]
assert json.loads((JOB / "stdout.jsonl").open(encoding="utf-8").readline()) == identity["event"]
index = js(JOB / BASE / "batch-index.json")["batches"]
assert len(index) == 182
for b in index:
    for pkey, hkey in (("producer_path", "producer_sha256"), ("manifest_path", "manifest_sha256"), ("inheritance_path", "inheritance_sha256")):
        assert sha(JOB / b[pkey]) == b[hkey], (b["batch_id"], pkey)
    producer = js(JOB / b["producer_path"])
    assert producer["producer_task_id"] == task
    assert producer["subject_sha256"] == b["subject_sha256"]
    common = producer["inheritance"]["common_reasoning"]
    assert sha(JOB / common["path"]) == common["sha256"]
for rel in ("data/editorial/issues.tsv", "data/editorial/issue-scopes.tsv"):
    old, new = (REPO / rel).read_bytes(), (JOB / rel).read_bytes()
    assert new.startswith(old)
    assert len(new[len(old):].splitlines()) == 3
oldp, newp = js(REPO / "data/editorial/patches.json"), js(JOB / "data/editorial/patches.json")
assert newp["patches"][:len(oldp["patches"])] == oldp["patches"]
assert len(newp["patches"]) - len(oldp["patches"]) == 3
assert sha(JOB / "data/editorial/typo-candidates.tsv") == sha(REPO / "data/editorial/typo-candidates.tsv")
with (JOB / BASE / "producer-receipts.candidate.tsv").open(encoding="utf-8", newline="") as f:
    receipts = list(csv.DictReader(f, delimiter="\t"))
assert len(receipts) == 182
for i, r in enumerate(receipts, 1):
    assert r["task_id"] == task and r["role"] == "producer" and r["status"] == "completed"
    assert r["receipt_id"] == f"RCP-20261006-{1000+i:04d}"
    assert r["review_of_receipt_id"] == ""
    assert sha(JOB / r["output_path"]) == r["output_sha256"]
    assert r["input_sha256"] == index[i-1]["manifest_sha256"]

with (REPO / "data/alignment/zh-review.tsv").open(encoding="utf-8", newline="") as f:
    oldrows = {r["scope_id"]: r for r in csv.DictReader(f, delimiter="\t")}
newrows = {r["scope_id"]: r for r in map(json.loads, (JOB / BASE / "governed-scope-payloads.jsonl").read_text(encoding="utf-8").splitlines())}
changes = js(JOB / BASE / "exact-diff.json")["scope_payload_deltas"]
out(f"{BASE}/changed-scope-payloads.json", [{"scope_id": x["scope_id"], "before_accepted_ledger_row": oldrows[x["scope_id"]], "candidate_governed_payload": newrows[x["scope_id"]], "before_subject_sha256": x["before_scope_subject_sha256"], "candidate_subject_sha256": x["after_scope_subject_sha256"]} for x in changes])
(JOB / BASE / "producer.md").write_bytes((JOB / "producer.md").read_bytes())
protected = js(JOB / "build/protected-before.json")["files"]
for r in protected:
    assert sha(REPO / r["path"]) == r["sha256"], ("根保护文件漂移", r["path"])
inputs = js(JOB / BASE / "input-locks.json")
for r in inputs["files"]:
    assert sha(REPO / r["path"]) == r["sha256"], ("直接输入漂移", r["path"])
out("build/final-lock-check.json", {"checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "scope": "冻结前只核字节、P收据与索引绑定，不重跑未变全库入口", "protected_files": len(protected), "protected_files_unchanged": True, "input_locks_checked": len(inputs["files"]), "producer_outputs_checked": 182, "manifest_locks_checked": 182, "mapping_locks_checked": 182, "candidate_receipts_checked": 182, "new_counter_or_adjudicator_receipts": 0, "candidate_accepted": False, "errors": []})

prior_global = {r["path"]: r["sha256"] for r in js(JOB / BASE / "exact-diff.json")["global_inputs_before"]}
merge = []
for path in sorted((JOB / "data").rglob("*")):
    if not path.is_file():
        continue
    rel = path.relative_to(JOB).as_posix()
    if rel in prior_global:
        assert sha(REPO / rel) == prior_global[rel]
        action = "相同参照字节，无须替换" if sha(path) == prior_global[rel] else "待真实C/A后由根受控替换"
    else:
        assert not (REPO / rel).exists(), ("拟新增归档路径已存在", rel)
        action = "待根按原字节归档新增"
    merge.append({**lock(path), "target_path": rel, "action": action, "before_sha256": prior_global.get(rel)})
out("build/merge-file-set.candidate.json", {"installed": False, "candidate_root": str(JOB), "files": merge, "receipt_handling": "producer-receipts.candidate.tsv只是独立P增量；不替换正式registry。真实C/A另行产生；旧链只按根的既有生命周期处置。", "formal_zh_review": "未创建；待真实C/A后由标准m1-assemble产生", "generated_critical": lock(JOB / "build/zh-critical.candidate.txt"), "m2_dependency_only": "两forms及后继版本挂接沿指定机械前件，不在本文件集中。"})

host = {"prompt.txt", "request.json", "request.json.tmp", "stdout.jsonl", "stderr.log", "result.md", "handoff-locks.json"}
outputs = [lock(f) for f in sorted(JOB.rglob("*")) if f.is_file() and f.relative_to(JOB).as_posix() not in host]
out("handoff-locks.json", {"artifact_type": "m1-local-three-producer-handoff", "schema_version": 1, "status": "冻结生产候选，待独立C/A；未接受未安装", "producer_task_id": task, "identity_source": identity["source"], "input_path_base": str(REPO), "output_path_base": str(JOB), "input_locks": inputs["files"], "output_locks": outputs, "protected_root_check": lock(JOB / "build/final-lock-check.json"), "receipt_candidate_path": f"{BASE}/producer-receipts.candidate.tsv", "receipt_role": "producer", "receipt_status": "completed", "receipt_count": 182, "receipt_range": ["RCP-20261006-1001", "RCP-20261006-1182"], "candidate_manifest_count": 182, "candidate_scope_count": 2093, "new_local_scope_count": 3, "unchanged_scope_count": 2090, "candidate_critical_sha256": sha(JOB / "build/zh-critical.candidate.txt"), "self_exclusion": "handoff本身不进入output_locks，实际摘要由宿主取；宿主运行日志不锁不改", "stopping_boundary": "本P冻结即停止；无本轮C/A、正式安装、阶段重开或M2/M3接受"})
print(json.dumps({"handoff_sha256": sha(JOB / "handoff-locks.json"), "producer_sha256": sha(JOB / "producer.md"), "batch_index_sha256": sha(JOB / BASE / "batch-index.json"), "receipt_candidate_sha256": sha(JOB / BASE / "producer-receipts.candidate.tsv"), "input_count": len(inputs["files"]), "output_count": len(outputs), "merge_candidate_files": len(merge)}, ensure_ascii=False), flush=True)
