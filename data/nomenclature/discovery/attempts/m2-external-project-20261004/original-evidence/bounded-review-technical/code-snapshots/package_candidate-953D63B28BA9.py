"""Package this job's own drafts; never writes the formal repository."""
from pathlib import Path
import hashlib
import json
import difflib

job = Path(__file__).resolve().parent
root = Path('.')
candidate = job/'candidate'
task = '01a102c7-f463-72f3-88fc-018d058ffd45'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
code_files = ['scripts/novel_pipeline.py','scripts/m2_recovery_successor.py','data/nomenclature/schema.md',
              'tests/test_m2_external_route.py','tests/test_m2_bounded_review.py']
locks = [{'path':rel,'sha256':sha(candidate/rel)} for rel in code_files]
table = '\n'.join('| '+row['path']+' | '+row['sha256']+' |' for row in locks)
proof_rel = 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
producer_rel = 'data/governance/incidents/m2-bounded-review-20261004.producer.json'
proof = json.loads((candidate/proof_rel).read_text(encoding='utf-8'))
subject_payload = {key:value for key,value in proof.items() if key not in {'technical_evidence','notes'}}
# Must match novel_pipeline.canonical_payload_sha256 (checked below).
import sys
sys.dont_write_bytecode = True
sys.path.insert(0,str(candidate))
from scripts import novel_pipeline as p
subject = p.canonical_payload_sha256(subject_payload)
technical = f'''# 新 M2 有限审核政策：技术生产候选

2026-10-04。真实生产 task_id：`{task}`，只取本 job `stdout.jsonl` 的 `thread.started.thread_id`；未使用 owner 或继承环境 ID。状态：生产完成、待独立技术 C，非 adopted/accepted。无派生任务；所有写入限本 job。已读根 AGENTS 与现行 nomenclature schema；未重读 continuation 历史。此交付没有文学生产、反审或阶段批准。

## 精确行为

`validate_m2_external_screening` 仍验证锁定输入全集、输入唯一性、当前锚点、证据哈希与挂接；PROJECT P 仍绑定完整 screening 及 snapshot subject。PROJECT C 必须完整覆盖每个 reuse/new-research 组，包括既有 N1 已审、无正向 claim 的有限结案。负向 no-additional-external/historical-exit 仅列实际检查，未查组可同时从 C/A 数组省略；A 必须与 C 的组集合及实查输入集合一致，不能替未查负向制造 accepted 行。

极小结构增补写在候选 schema：负向 group judgment 可提供 `checked_input_ids`；非空、唯一、组内子集，未提供表示检查全组。正向/身份组不能只交子集。新增可选 group `identity_change: true`，供生产者申明程序看不见的实质同名改义；不设新的任务或审批阶段。程序另外从两个原有冻结 item witness 推导必须反审的结构性改变：输入到目标重定向、退出到条目、zh_form/kind 改变、原活跃身份被移除或 deprecated。false 不豁免可检测变化。共享背景且各身份保留不算并项；M1 锚点迁移、研究状态提升、M3 owner 晋升不单独触发。语义改义仍由锁稿及真实任务负责，程序不能从同一字面证明身份不变。

实际风险选择、有限检查范围、剩余盲区和批次明确裁定由锁定可读 C/A 写明；未新增固定非空 prose 槽、抽查配额或评分。JSON 校验保证报告范围一致，不能判定风险选择的文学充分性。受审组的未知、重复、缺失、变 hash、未接受状态照旧阻断。原 PROJECT 三真实身份、N1 独立链、M1/M2 分别正式通过后方可 M3 的门槛未删除。

## 兼容证明、原件保留与可逆采用

原证明 SHA-256 为 `C8CDA1AE412E330DEA90633D1596D8227765236F74C2BB85245C825A96489E8F`，候选在已有目录体系 `data/editorial/history/` 以该哈希命名原字节副本。新证明仅通过可选 `policy_predecessor` 指向这一明确前序；代码固定此锁，不建立迁移框架。旧技术 P `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 与 C `01a1029d-848b-7b31-a4a1-69e414e894aa` 的 JSON、readable 锁留在原路径原字节，兼容函数同时验证旧及新两对技术证据。旧对只证明旧组合，不冒充本次 C。

保留从原 M0 操作基点起算的累计 transitions；唯一更新值是 AGENTS after，从 `D733B891C24D004BCE02600A248AFF56BAB36B04828B67DC290FBA662F095916` 到 `628ABD831B83B236DC84E54F94244D55B75E656C85B1A5C4D3C3910DE49CBA48`。新分支约束原 payload、稳定投影、milestones 及其他承接内容不变，原 AGENTS after 仍在历史证明中。没有重签 M0/M1、改写文学收据 input 或制造新 M0 P/C/A。

新证明 subject：`{subject}`。候选 technical_evidence **只含本任务 P**，没有 C 占位 UUID。独立技术 C 应读本冻结组合、复验、另交同 subject 的真实 C 记录，`producer_output_sha256` 指向候选新 P 的确切 hash，结论须为 verified-technical-only。主任务之后才将该真实 C 追加为第二条并受控采用；该追加不改变 subject。P 的 readable_evidence 锁本 job technical.md，不要求回写或迁改已冻结 P；需要另行正式归档时可原字节保留本路径同时复制。此次候选本身应因缺 C 阻断。

采用顺序：主任务先核 input-locks 与当前正式输入一致；先保留 history 副本及既有技术证据；待独立技术 C 后装配新证明，再同批采用列明代码/schema/测试。采用范围以 change-manifest.json 的 changed/new 文件为准，candidate 内 AGENTS、milestones、两依赖模块、原 foundation 测试只是原字节测试支撑，不是覆盖指令。若采用过程中失败，按 original/ 恢复原有文件，不回写新政策 AGENTS；这会恢复原来的 AGENTS 漂移阻断，不能伪报恢复成已通过。新增证据可留存为未采用历史，不删除原件。禁止修改底本、patches、收据 registry、gate、items、forms；本 job 没有这类正式写入。

## 缓存与准确差异

原指纹已有代码、AGENTS、schema、manifest、registry 及收据输出，但遗漏 v2 screening JSON 的外部锁证据，以及兼容证明/其技术链/前序 readable 文件。仅从 nomenclature manifest 和该兼容证明两个根遍历已有 path+sha256 引用，将依赖的实际字节/缺失标记纳入指纹；不访问网络，限制在 ROOT 内并去重防环。变 hash、改 readable 或删除依赖都会失去缓存新鲜性，随后由原校验报错。这是指纹补依赖，不是新迁移或协调系统。

原/新 SHA-256、逐文件性质与精确文本 diff 见 `input-locks.json`、`change-manifest.json`、`changes.diff`；原始字节保存在 original/，最终包由 freeze-manifest.json 锁定。关键候选锁如下：

| 文件 | 新 SHA-256 |
| --- | --- |
{table}

## 已执行验证与边界

隔离工作目录 candidate/，命令 `python -m unittest discover -s tests -p 'test_m2_*.py' -v`，环境 `PYTHONDONTWRITEBYTECODE=1`。最终 `test-final-v2.log`：**48 项通过**，4.769 秒，包含既有 36 项和新增 12 项。原 tests/test_m2_external_foundation.py 原字节不变；原 route 测试仅改 TEST_AREA 为其所在工作树下 build/，防止隔离测试写入正式 build。保留原有全部断言及 v1 精确报告比较。

新增验证覆盖：未查负向和未变身份的历史退出可省略、负向组内部分抽查、reuse/new-research 不得漏组或只查部分输入、抽查 C 必有同范围 A、声明/结构性身份变化及历史并项不能豁免、组与输入重复/未知/空/变哈希阻断、正负混合池、依赖字节与缺失导致指纹变化、历史证明及旧技术 C 漂移阻断、新技术 C 缺失阻断。已有测试继续检查独立身份、N1 有限结案、AF047 正确迁移、旧源错误、标准装配/preflight、M0/M1 不变及 M3 正式接受门槛。

首次执行 test-initial.log 中新增测试因类属性遮蔽导入模块报错（37 项中 1 个导入错误，原 36 项通过），修正导入命名后 47 项通过；再补历史退出用例到最终 48 项。失败记录及中间通过日志均保留，不把首次失败说成成功。

`probe_current_inputs.py` 使用候选代码、只读当前正式输入与候选证明 overlay：实际 registry 校验 valid，2283 条；旧证明准确报 AGENTS.md missing/drifted；候选通过当前底本/核心 payload 和前序证明/旧技术 P/C 的检查，停在 **requires independent technical evidence**。没有假 C，也没有用缓存审计冒称实际重验；该只读探针不是正式采用或全流程成功。当前 root 的十个声明输入已逐一复核 hash 未变。

未验证：尚无本次真实独立技术 C；未进行正式写入或整库 QA；未构造全池文学 PROJECT、未完成真实文学挂接、未验收 M2、未开启 M3。新增身份结构检查在实际全池的触发数量未统计，语义是否实质改变由后继锁稿审裁承担。兼容函数在缺 C 处故意停止，真实当前组合的最终历史 M0 收据段须由 C/采用复验继续；合成用例已覆盖该段保持原身份。小盲区政策不等于零遗漏，测试绿不表示 M2 通过。
'''
(job/'technical.md').write_text(technical,encoding='utf-8')
producer = {'task_id':task,'subject_sha256':subject,
            'readable_evidence':{'path':(job/'technical.md').relative_to(root).as_posix(),'sha256':sha(job/'technical.md')},
            'candidate_code_and_contract_locks':locks,
            'status':'producer-candidate-awaiting-independent-technical-review'}
write(candidate/producer_rel,producer)
proof['technical_evidence'] = [{'task_id':task,'artifact':{'path':producer_rel,'sha256':sha(candidate/producer_rel)}}]
write(candidate/proof_rel,proof)
changes = []
diffs = []
for rel in code_files+[proof_rel, proof['policy_predecessor']['path'],producer_rel]:
    new = candidate/rel
    old = job/'original'/rel
    changes.append({'path':rel,'change':'modified' if old.exists() else 'new',
                    'before_sha256':sha(old) if old.exists() else None,'after_sha256':sha(new),
                    'candidate_path':new.relative_to(job).as_posix()})
    diffs.extend(difflib.unified_diff(old.read_text(encoding='utf-8').splitlines(keepends=True) if old.exists() else [],
                                    new.read_text(encoding='utf-8').splitlines(keepends=True),
                                    fromfile='a/'+rel if old.exists() else '/dev/null',tofile='b/'+rel))
write(job/'change-manifest.json',{'producer_task_id':task,'status':'candidate-only','files':changes})
(job/'changes.diff').write_text(''.join(diffs),encoding='utf-8')
verification=[]
for row in json.loads((job/'input-locks.json').read_text(encoding='utf-8')):
    actual=sha(root/row['path'])
    verification.append({'path':row['path'],'original_sha256':row['sha256'],'current_sha256':actual,'unchanged':actual==row['sha256']})
assert all(row['unchanged'] for row in verification),verification
write(job/'formal-inputs-unchanged.json',verification)
assert sha(candidate/proof['policy_predecessor']['path']) == proof['policy_predecessor']['sha256']
print(json.dumps({'files':len(changes),'producer_task_id':task,'compatibility_subject':subject,'technical_review_pending':True},indent=2))
