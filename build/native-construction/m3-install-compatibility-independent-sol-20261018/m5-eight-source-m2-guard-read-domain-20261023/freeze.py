"""Freeze only after the actual nested guard and bounded checks have ended."""
from pathlib import Path
import hashlib
import json
from candidate_loader import ROOT, HERE, BASE_RAW, source

def ref(path):
    raw = path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(raw).hexdigest().upper(), bytes=len(raw))

def write(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

result = json.loads((HERE / "results.json").read_bytes())
assert result.get("all_negatives_rejected") and result.get("actual_24_formal_inputs_unchanged")
assert result["actual_nested_guard"]["valid"] and result["guard_readset"]["both_old_physical_and_current_formal_monitored"]
before, candidate = source()
code = dict(base_raw_sha256=BASE_RAW, base_LF_sha256=hashlib.sha256(before.encode()).hexdigest().upper(),
    candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),
    patch=ref(HERE / "candidate.patch"), changed_function="_m2_source_predecessor_reads",
    observer=ref(ROOT / "scripts/m3_m2_validation_reuse.py"))
write("code-lock.json", code)
direct = {}
for filename in (HERE / "direct-inputs.json", HERE.parent / "m5-eight-source-m2-predecessor-guard-diagnostic-20261023/combined-input-locks.json"):
    for row in json.loads(filename.read_bytes())["files"]:
        assert ref(ROOT / row["path"]) == row
        assert row["path"] not in direct or direct[row["path"]] == row
        direct[row["path"]] = row
for path in (
    HERE.parent / "m5-eight-source-m2-predecessor-guard-diagnostic-20261023/REPORT.md",
    HERE.parent / "m5-eight-source-m2-predecessor-guard-diagnostic-20261023/output-locks.json",
    HERE.parent / "m5-eight-source-m2-generated-evidence-20261023/REPORT.md",
    HERE.parent / "m5-eight-source-m2-generated-evidence-20261023/input-locks.json",
    HERE.parent / "m5-eight-source-m2-generated-evidence-20261023/output-locks.json",
):
    value = ref(path)
    direct[value["path"]] = value
write("input-locks.json", dict(schema_version=1,
    scope="direct actual narrow-guard and signed immutable witnesses; prior unchanged proofs referenced once, no recursive evidence copy",
    files=sorted(direct.values(), key=lambda row: row["path"])))
report = f"""# 历史生成源读域与现行 guard observer：最小私有候选

执行者 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。仅技术候选，正式代码/表/控制/收据/文学原件未写；不是 M2 事务成功回执。

## 真实故障及准确变更

第三次真实 M2 事务在写前失败，原记录与六个真实子部件正结果均保留于 `../m5-eight-source-m2-predecessor-guard-diagnostic-20261023/`。旧态 gate 八组、M0、M1、Chinese-only report、同一 report 的 M2 snapshot 均真实通过；F757 projection 及233F subject与旧2698精确相同。原通用错误不代表新研究欠账。

有限复现发现：原观察器 `M3M2GuardReadSet` 比较当前 logical formal path 的 stat 与准确旧 metadata 物理句柄的 fstat，EBE/EA50 与 BFB1/8E0A 因真实物理身份不同而被误报 `dependency changed while opening`。原8个 BytesIO/StringIO 绑定没有该外来描述符问题。

基底 raw `{code['base_raw_sha256']}` / LF `{code['base_LF_sha256']}`；候选 LF `{code['candidate_LF_sha256']}`。`candidate.patch` 只改 `_m2_source_predecessor_reads` 一个分支：Path 原件经其自身严格读取为 bytes，再走既有只读内存句柄。无新函数/配置/开关/别名系统，observer、validators、源/M1真实前检、24前态、十绑定、watched旧/当前hash与finally均不改。

旧物理 `raw.read_bytes()` 在现行 observer 内再次经过 Path.open，其 path-stat 与实际 fstat严格一致；外层 logical 只读内存句柄沿原8绑定行为。两端路径均被当前同次readset监测，不是取消descriptor检查或略过旧hash。

## 实际验证

- 按真实7631/32/33及其签定24+source引用，实际执行完整源/M1前检，然后在准确D9十文件旧读域内执行 **一次真正的 `require_m2_external_acceptance_for_m3` 与原 `M3M2GuardReadSet` 嵌套组合**；不是返回预存report或替换validator。guard valid/chinese_research_complete、零errors，projection仍F757。readset freeze成功，共 {result['guard_readset']['dependency_count']} 个实际依赖，明确同时包含两个旧物理metadata与两个当前formal路径。
- {result['negatives_count']} 个有限拒绝全部成立：旧/当前四个metadata路径各自漂移被同次真实readset拒绝；两文件w/wb/a/r+均拒绝；两错误签定hash均拒绝。真实文件未被改写，漂移测试只对stat查询作临时反例。
- 故意异常经原finally退出后，Path.open恢复、当前B180/BFB1/8E0A读回原件；全部24正式前态仍字节相同。AST只改上述读上下文；observer及所有文学validator原样。

精确结果、两端stat监测及反例错误保存在 `results.json`。先前1251引用/三生成类别/27负例及其独立通过直接引用原锁，未重复整套，也不扩大其既有范围。

## 代价与边界

每次打开被绑定的旧paragraphs会暂时物化80,836,323 bytes（约77.1 MiB），units为1,370,066 bytes（约1.31 MiB）；IO层可能另有同量临时副本，未测进程RSS。没有持久cache、没有context常驻metadata副本或新证据树；相较原流式别名，内存/拷贝成本确有增加。现有完整源/M1前检与退出watched旧/当前hash均保留。

仅此必要同次guard组合及局部反例；没有运行外层M3、完整全书QA、旧1251/27套件、assembler、安装或Git。真实第四次标准事务尚未执行，本候选须另一个真实技术身份独立核验后由根唯一正式写入。所有原M4及其它文学接受范围、状态和未决原件保持；此前M4只读准备已停，未作新文学适用批准。
"""
(HERE / "REPORT.md").write_text(report, encoding="utf-8", newline="\n")
files = [ref(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name != "output-locks.json"]
write("output-locks.json", dict(schema_version=1,
    scope="one existing historical-reader branch, actual nested guard and bounded readset tests; no formal installation",
    files=files))
for name in ("REPORT.md", "input-locks.json", "output-locks.json", "candidate.patch", "code-lock.json", "results.json"):
    print(json.dumps(ref(HERE / name)))
print(json.dumps(dict(input_count=len(direct), output_count=len(files))))
