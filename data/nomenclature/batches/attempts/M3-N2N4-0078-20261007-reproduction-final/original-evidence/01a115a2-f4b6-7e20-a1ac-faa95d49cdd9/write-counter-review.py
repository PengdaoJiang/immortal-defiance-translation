"""Build the readable C dossier only after the independent run has completed."""
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
def read(name):
    return json.loads((JOB / name).read_text(encoding="utf-8"))

x = read("independent-comparison.json")
audit = read("runtime-audit.json")
preflight = read("preflight.json")
gate = read("current-C-gate-return.json")
assert not audit["blocked_events"] and audit["gate_return_count"] == 1
assert gate["valid"] and gate["chinese_research_complete"]
assert all(v["normalized_byte_equal"] for v in x["candidate_comparisons"].values())
assert all(v["all_three_byte_equal"] for v in x["identical_outputs"])
assert not x["reviewed_inputs_post_run_drift"]
gate_sha = hashlib.sha256((JOB / "current-C-gate-return.json").read_bytes()).hexdigest().upper()
rows = "\n".join(f'| {v["name"]} | {v["bytes"]:,} | {v["rows"]} | `{v["sha256"]}` |' for v in x["identical_outputs"])
task_id = x["reviewer_task_id"]
doc = f"""**0078 现存字节复现：独立技术 C，完成并冻结。**

本 C 的判断是：**当前生成器从锁定 AO/V/N 输入重建旧受审内容的计算性缺口，已由新源码锁、独立隔离运行和字节比较给出可负责的关闭证据；BK 受审证据包仍需两项有界说明返修，不能无条件整包通过。** 这不恢复旧运行源码，不签 A、正式收据或 M3 接受，也不重新选择任何译名。文学内容是否采用，仍依原文学 A 的确切范围。

本次真实 counter-reviewer task_id：`{task_id}`，来源为本 job 宿主日志首条 `thread.started.thread_id`；原事件单独复制在 [identity-event.json](identity-event.json)。直接机械 P 为 `01a1158d-3271-7892-b1be-2c4c69357abb`，已核 BK 本 job 的首条事件，且与本 C 不同。没有用 owner、继承环境 ID 或根任务身份署名。本轮角色按派单为独立技术 C，不冒充新文学 P/C。

直接受审文件是仓库相对目录 `build/cli-construction/m3-0078-reproduction-20261007-bk/job-01`（下称 BK）的 `handoff-locks.json`，SHA-256 `FB6FBCC5ABAC82294C0ADE0DEF03B1F8E38DE8234A81C2DB8D66DF9363104E13`。其 inputs、outputs、copied_job_local_inputs 共 {len(preflight['bk_lock_checks'])} 条引用逐条核验相符；全部确切输入、辅助证据及其当前哈希见 [reviewed-inputs.json](reviewed-inputs.json)，其读前／读后检查无漂移。重复引用按实际条数计，不能说成同样数量的独立文件。

原文学 A 为 `data/nomenclature/batches/attempts/M3-N2N4-0078-20261007-representation/adjudication.md`，SHA-256 `272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501`。本 C 已完整读该限定，以及 BK reproduction-report、comparison、standard-function-checks、实际生成器源码；沿锁核所需 AO delta、V 表、N 表示和 AT 原输出。BD P／BG C 旧稿只核其锁与身份关联，文学内容、全量阅读、外访与审裁责任依原 A 承接，没有将其转记成本 C 的重新文学核读。未宽搜日志，身份只读两个本 job 的首事件；旧源代码缺存事实沿 AZ 锁承接，不作全盘文件或历史日志的穷尽否定搜索。

**生成过程与真实路径。** AT 当前 `materialize_0078.py` 为 50,466 字节、SHA-256 `BAA8AC51E65CF7693F1C05ABF1546670162931372C5B5A0F64198A14AA8EE5F0`；BK `reproduce_0078.py` 为 50,664 字节、SHA-256 `8D65364EC074D6AD7F6A5C115ACE120858AB9E0CD24897A5AD35EB6C7E710AB2`。独立检查不是只看文本 diff：逆转身份常量与 handoff 身份字段这两处改动后，BK 源码与 AT 当前源码逐字节相同。`JOB = Path(__file__).resolve().parent` 原本就存在，所以搬到 BK 自然改变自身输出路径，没有另改算法。完整差异见 [generator-at-to-bk.diff](generator-at-to-bk.diff)。

实际生成数据从 AO 的锁定 `precise-delta.json` 与 producer 摘要、V 的 candidate／84 行原 row-diff／12 张只读投影表、N 的 effective-uses 和范围附表，以及锁定 e 模板读取；五次 ENPR 插入、七次表行更新与六行 use 字段更新均先断言旧值、选择器和哈希，再应用明列变更。生成器不读取 AT 目标输出。其使用的 V `assemble_projection.py` 也经 V handoff 的 `supporting_script` 锁核实为 `DA04E85DD6BC08DAE94350639458CCEFC1DB817BFE16CC3D1B2886C93C34543A`，所调用 read_tsv／add_row／update_row 已读；这是一项真实的传递代码依赖，没有被省略为“只有一个脚本”。

本 C 用 [verify-reproduction.py](verify-reproduction.py) 在 `isolated-run/` 运行一个只更换为本 C 真实身份和身份事件路径说明的 BK 克隆，未改文学字段、算法或输入选择。差异在 [generator-bk-to-isolated.diff](generator-bk-to-isolated.diff)。运行期 Python audit hook 禁止读取整个 AT 和 BK 目录，禁止隔离目录外写入，并禁止子进程／网络等旁路；阻断事件为 0，记录的写路径全部在隔离目录。运行从只读 AO/V/N 等锁定源重新计算，无法将 AT/BK 目标文件作为输入复制。输入副本只来自声明的七份上游输入；其与 AT/BK 副本逐字节一致。执行命令为本 job 内 `python -B .\\verify-reproduction.py`；`-B` 抑制写入外部 pycache，不把旧 .pyc 当成失存源码替身。运行审计见 [runtime-audit.json](runtime-audit.json)，原始成功摘要见 [isolated-execution.txt](isolated-execution.txt)。此运行证据只证明本 C 的实际执行，不声称事后观察过 BK 的整个历史进程。

**字节核对结论。** AT 旧 candidate SHA-256 为 `738DF06A912C091D7776A6FCD513954F4A2940F92050C812FB4324534D685F57`（79,876 字节），BK 新 candidate 为 `3B9B9304BF8DB2E126177CC4710D208BD3159C9AE9494BA22B15FBB760BEA4E8`（79,515 字节）。独立 JSON 递归差分恰为 18 个 `item_records[*].n4_system_review.effective_use_file` 和 1 个 `whole_book_use_summary.full_use_file`；新路径均真实存在，并解析到 `4A15326C…` 的 BK 完整用法文件。只把这 19 个路径的原始字节换回 AT 路径后，整文件与旧 candidate 逐字节相同，包括序列化和行尾。除这 19 处外没有其它字节变化。C 隔离候选与 BK、AT 分别也满足同样的 19 路径差分和原始字节归一相等；归一仅用于比较，没有覆写任何候选或旧锁。

以下三个文件在 AT、BK 和 C 隔离输出之间**全部逐字节相同**，不是只比较解析后的值：

| 文件 | 字节 | 行数 | SHA-256 |
|---|---:|---:|---|
{rows}

row-diff 是 V 的 84 行原字节加 12 次明列操作。effective-uses 全部 2041 行相等，18 主项占 2040 行，另 1 行为 NOM-001080 单一接口；不得当成第 19 个完整获审对象。与 N 原基底相比，变化的一基行号正好是 {', '.join(map(str, x['six_changed_use_lines_from_N']))}，共六行；六份 line-diff 也逐字节等于 AT 原受审输出。2041 个 `english_surface_proposal` 全部不变；AO delta 不再重复叠加于 AT 成品。

标准 `nomenclature_item_subject_sha256`、`m3_n2n4_batch_subject_sha256` 与 `canonical_payload_sha256` 实际执行结果维持包 subject `CE3B438A8A026714BA7939DECF68AD541F115BF5775FBD4B6C6D2998AF823EE5`、input manifest `38862CCDF4D2BBC7B54C93585B6F911133D19D554A516F188E86107E7EC6B7F2`，18 项 M2 subject 也未变。AT／BK／C 的 `input-manifest-check.json` 整文件相同。生成器没有调用会再次触发 M2 gate 的 manifest wrapper；它按该标准函数的同一 canonical payload 直接调用 canonical hash，已核源码字段和排序一致，不能说成运行过该 wrapper。subject 哈希只覆盖标准表投影，不能单靠其不变证明全文用法或路径不变；此处另以四文件完整字节比较补足。

当前源文锁仍为 B57118A8…，段落 manifest 为 4D6960D7…，M2 快照为 D82BBFAF…／中文 projection F0CA8E51…。C 这一次直接 gate 返回 `valid=true`、`chinese_research_complete=true`，返回次数为 1；完整返回对象在 [current-C-gate-return.json](current-C-gate-return.json)，SHA-256 `{gate_sha}`。这是本 C 的新观察，不是 BK 或 AT 当时的 gate 正文，也不重新裁定 M1/M2 接受状态。机器文件记录实际函数调用计数，其总量含 gate 内部调用，不冒称均属于 18 项局部计算。

所有比较详情、逐字段差分、行号、作用范围、旧锁审计及归一结果见 [independent-comparison.json](independent-comparison.json) 和 [preflight.json](preflight.json)。

**必须保留的两项返修。** [evidence-findings.json](evidence-findings.json) 给出原文件锁、字段和一基源码行号。

1. **C1：gate 正文接触层级误标。** BK `current-m2-gate-check.json.report_body_captured` 与 `standard-function-checks.json.current_m2_gate.report_body_captured` 均为 true；实际生成器只持久化 valid、complete、版本哈希等摘要，没有写出完整返回对象。BK 自己的 comparison 明说 `the full return object was not archived`，materialization 也明说“原始返回正文未持久化”。因此 true 不能解释为已保存可复核的完整 gate 正文。本 C 支持其摘要值与本次重跑相容，不认可完整旧正文归档的表述。应由负责后继交接的任务写**新的不可变更正记录或后继版本**，明确将 BK 这两个 true 声明更正为未归档／仅摘要，保留旧输入原字节与实际观察层级。若交付后继生成器，也须让它输出与实际归档一致的字段，避免重跑再次产生同一错误。不得将本 C 新正文或另一运行的正文补造成 BK／AT 当时正文。
2. **C2：脚本导航失实。** BK `materialization.md` 称本地生成器为 `materialize_0078.py`，该文件在 BK 不存在；实际为锁定的 `reproduce_0078.py`。应在同一新更正／后继记录中明确正确路径；若更新后继生成器，应同步修正模板名称。此问题不影响 candidate 的 19 个真实新路径，但仍属于可复现交接的实际修正，不能略过。不能覆写已冻结 BK 说明或旧锁来消除痕迹。

这两项是证据字段和导航问题，不要求重选译名、重开文学范围或重跑旧文学 P/C。只认定本次有限缺陷，没有新造 M1/M2 或排除池穷尽检查。`isolated-run/` 中的 materialization／handoff 是忠实运行克隆所产的诊断文件，保有被审模板文字；它们不是新的生产交接或文学提案。关于接触层级和返修，以上本 C 反审及其根 handoff 为本轮说明。本 C 没有代 P 修正冻结受审稿。

**历史限度与后继责任。** AZ handoff `1D15C43EDFCA1E6130E5FA813FD5723FC2E5CFA9DFD4CC65DCE37AD9F849E5EC` 所记 AT 原交接仍为 49 引用中 47 相符，失配两条仅是同一生成器在 inputs／outputs 中的重复引用。旧锁 `3E14DFB5FFE4806DF9B917B8828FE010906FBF031AACCCB72E89098875799AFD` 对应 50,634 字节的源码没有存档；本 C 不知道那些确切旧字节，不能证明与 50,466 字节当前源码之间只有缓存变更，也不能复原完整历史源码差异。旧成功输出锁依然有效，缺失的旧源码身份依然是历史限度。新的负责链说明“现行锁定代码能够重建这些内容”，而非“当时运行源码已经找回”。

原 BD P `01a11560-649c-7ec1-b993-429f999766a9`、BG 文学 C `01a11577-a38c-7742-9a82-6e0bf76aa62b` 和根 A `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 针对的是 AT 旧 candidate 的确切字节及其既有补充链。本 C 确认 BK 实际路径变更的技术等价，不声称旧文学 P/C/A 预签过 BK 或本 C 的新路径字节。后继若采用 BK 或迁移新正式路径，应绑定实际采用的哈希、这份等价证据和 C1/C2 更正，并由有权真实 A 明确裁定；若实质内容再变，不可借原 A 提前通过。

18 项、2041 用法、115 处置（114 排除、1 正向重分类）、8 条题名适配、4 条未决标题、14 条场景说明及 source-note-correction 的既有范围与锁均保留。四未决未新增 owner 或英语；十个 owner 对象的 be/bj 等另链仍独立，未被本次机械复现代签。原 A 的声源、条件、歧义、来源实际接触层级、局部接口及披露限度全部继续适用。本 C 没有回源通读全书、重新评价英语或外访来源，也未把 deterministic gate 读取记成文学全量阅读。

本轮交付是完成的独立技术 C：计算性重建证据成立；整包证据说明仍须有界更正后由主任务处理，不是 M3 正式接受。根源文、正式表、收据、旧输出、旧锁和接受状态均未改写。最终确切输入与本 job 输出由 [handoff-locks.json](handoff-locks.json) 和 [FREEZE.json](FREEZE.json) 冻结；冻结即停。
"""
(JOB / "counter-review.md").write_text(doc, encoding="utf-8")
print(json.dumps({"reviewer_task_id": task_id, "report_bytes": (JOB / "counter-review.md").stat().st_size,
                  "technical_evidence": "supported", "producer_package": "bounded evidence correction required"}, ensure_ascii=False))
