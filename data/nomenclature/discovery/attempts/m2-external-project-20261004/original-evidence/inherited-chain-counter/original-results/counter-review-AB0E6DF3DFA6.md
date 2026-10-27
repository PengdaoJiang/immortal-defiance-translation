# M2 可读链继承技术反审及最小纠正稿

2026-10-04。本 C 为 `01a10448-30d4-7582-a605-89288f0178fd`，身份实读本 job `stdout.jsonl` 首条 `thread.started.thread_id`；未用 owner 或继承环境代签。本稿含独立技术反审与明确缺口的纠正，不是文学新研究，不自签 accepted。建议主任务第三裁采用下述纠正后的候选；原 P 草稿不得原样采用。

## 原任务、输入锁及真实状态

已完整读取根 `AGENTS.md`、短职责 `data/cli-construction/m2-20261004-inherited-chain-decouple.txt` 和原 job `request.json`；执行入口用宿主摘文，未通读 continuation 历史或长日志。读取了职责引用的 assembly-findings 诊断、现行名物 v2 契约、治理契约及必要现行调用。诊断是问题线索，不替代代码判断。

P 真实任务 `01a10410-0a83-7412-90a0-26e1af78ae77`。request 的真实终态为 **failed**，`error=timeout after 3600 seconds; no automatic retry`，结束 `2026-10-04T00:18:42.864414+00:00`（上海 08:18:42）。此次使用的是未接受草稿；未重试 P、未把其状态改为 completed、未改任何 P 字节。

| 受审输入 | 实核 SHA256 |
|---|---|
| 开始时主线 novel_pipeline.py | `3DB91D5A904DC1CF00655EF8EC4A12D74A75C9B1FDF2D529A1626EB6DC8B0E71` |
| P candidate/scripts/novel_pipeline.py | `BCD034C00AF3D4560835CF43679DECAB908FF30ACAE1E899923338AE02834C39` |
| P candidate/tests/test_m2_inherited_chain.py | `C4CEE8ACF7BE28F6EEFDD043EE554DE9D75585C9D833A823644C89A9ED9198A0` |
| P candidate/tests/run_targeted.py | `90BB0610380711F9B5C4B5C5A497E4C987B92CBB940A8C72B755A00B16EA4992` |

派工中 runner 未给完整层级；实际位于 P 的 `candidate/tests/`，不是 job 根。定位后哈希吻合。先复制确切 P 到本 job，再用 apply_patch 改本人未交审草稿。原 P 全文 diff 已审核；收尾再次验证上述 P 三锁无变。

## 逐差分反审及处理

| P 差分／问题 | C 判断与最终处置 |
|---|---|
| 新增成员投影哈希 | 保留。扩为精确 input 集，兼容 NOM claim 与 TP 外源主张；仍包含现行 claim、源 registry 全字段、当前在用 name-analysis、实锚、原范围、解释、限制、后续表达指导。漂移拒绝；重算新哈希仍使旧 PROJECT 签名失效。 |
| 新增可读 P/C/A 继承 | 保留原稿 hash、三不同真实 ID、C 锁 P、A 锁 C、明确 A 处置及 evidence 归属。纠正不必要的 A 再锁 P 正文要求：P 已由 C 锁住，A 必须锁 C，不要求摘要 A 重抄完整链内容。既有 registry 若已登记失败/过期/错身份/错前驱，不可用空新 receipt 回避。 |
| 要求 claim_text 全文在 A 摘句中、每成员在三正文、锚在 A 中 | 拒绝这些不当限制。改为原 P/C 或其确已锁附件的成员行段、完整 ID token、范围哈希及原链归属；A 摘句可采用完整 C 并列差分。代码不猜文学同义，不从随机子串认领成员。当前 PROJECT 负责核完整 C 与 A 优先差分的准确投影。 |
| 仅支持 item:NOM、强制 targets/required_claim_ids | 纠正。仅 TP 的正向主张可直接保存在继承 member 的 external_claims；保来源资格、中文语言/日期、实锚、输入全集、原链、限制/用途和 PROJECT。没有 NOM/ZHOR 的 TP 正向计入 required/satisfied inputs，不计作 N1 名物 dossier，不伪装 no-extra。普通无继承组不获此例外。 |
| PROJECT 只要求 identity 组 | **实质回归，拒绝。** 原候选把普通正向一并豁免，实跑复现现有测试四次断言失败。最终普通正向、继承正向和身份组均由现有 PROJECT 完整绑定 checked_input_ids 和 record hash。对继承组，此项核当前投影和原链适用，不重新调查原著/来源，也不增加第四文学研究层。负向有限抽查不变。 |
| 移除无关旧 active N1 对完成的阻断 | 方向保留，收紧引用边界。只校本次选中且尚未继承的普通 N1，或 evidence 显式引用的旧包；共享包保其完整成员。未采用旧 dossier 的 ID/状态/路径列在历史报告，原行不改。引用 unresolved 旧包不能因当前组是 negative 就放行。 |
| 原 claim 收据与新表关系 | 保留继承 claim 不造未来 N1 JSON/receipt 的做法。当前选中 claim 继续走有效普通包或确切继承链。未用于本次外源采用的旧 claim 收据不强改成新的 PROJECT 签字，报告逐 ID 标出未重验；其历史表行及现行数据投影仍保留，不宣称旧文学义务已完成。结构及当前选中来源检查未取消。 |
| name-analysis 路由 | 保留真正继承 member 的当前中文分析及实际 counter-review 身份绑定；superseded 历史姓名行不加入当前在用集合。普通链仍保持现行包关联，未把无关旧姓名收据全面恢复当新前置。此处不引入英文候选或动 M3 审查。 |
| 来源 locator 检查 | 保留元数据 hash 和原稿可定位性；增加真实 registry 总入口兼容，例如 SRC-MOE-REVISED 的斜杠结尾辞典入口可在原链具体词页 URL 下定位。它只核来源集合位置，不认证任意同站词义；具体 claim locator、来源资格及采用/撤挂须由 PROJECT 对原完整 C/A 核准。 |
| 装配、门禁及阶段顺序 | P/C 均未改正式装配或 M0/M1/M3门禁。AST 自查确认九个关键入口与锁 P 逐函数一致，见 self-check.json。未改 m2_recovery_successor.py，未吸收另一 E 的旧 N0 活稿。 |

嵌套继承格式由 P 未接受的 schema 1 改为 schema 2，以区分新增的精确成员范围/TP 载荷要求；不是改变正式 manifest 的旧 v1 契约。既有 v1 全报告与锁定旧实现的对照测试仍通过。

## 真实链核对与实际消费

完整核读本案 five-local-gaps 的 P/C/A，机械测试只消费授权的 698 和 1109，不重新审文学。P `FCC9E63C0794BDA09682F4EC2E8214714CE37C885178317B518BC25696413B53`；C `23E742B588E97755223A78E6AFA860FAAC738984A7E288490983B3024CCDF73B`；A `13FA8C51A8E5C956C5C9610DFF4B9888E58EF8AB7CABE5C59640B0A909FFC6E4`。P/C/A 的三实际 ID 分别为 `01a10323-a062-7ff0-8738-6b262906a341`、`01a1033a-17f6-7e72-88e6-12cf5813cd46`、`01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。A 明确采用完整 C，698 的长采用句无需在 A 摘句复写；1109 的标题/术名界限不得因文化复用消失。测试锚为当前 `SU-000698-P0001`、`SU-001340#heading`，仅从现有 manifest 读其文本/哈希，不展开原著。

完整核读 TP 社会天地 P/C/A：P `CF822276211CED080671B6D216451417974DD18EF36BE519F49946CAB092C34C`；C `1064D0692B65FBCA3373D76D25CE1724DF4E403870BFEBA09B781C3F640403EF`；A `CF469A8010EB08D42DDB630BCD49D22A078E5AE79D9361B8EAA2535DC936A36F`。三 ID 为 `01a10380-aff4-7761-b1e1-8b72c796a1d6`、`01a103a6-9aba-7d92-8b2e-e86fdb8d3927`、同前真实 A。消费规则明确 A 优先、C 全部30行及来源差分、P 未冲突部分。测试 TP-104 的完整 C 行和《周礼正义》URL，使用当前 `SU-000566-P0034`，证明无 NOM 也能保正向外源。此测试不把六鼓解释成六击，不把 C 其余已撤来源恢复；也未声称其余29项已经正式投影。

另用合成锁表测试 C 锁原成员附件的合法路径，并验证未锁附件、错误范围、ID 前缀假匹配均拒绝。测试合成 ID/receipt 只在本 job 夹具，未创建正式 ID 或现实接受记录。两条真实链的语义保持原裁稿；测试投影仅技术示例，不能当正式文学验收。

## 实跑结果及自查

全部使用 `[historical staging]/nlp-py313/Scripts/python.exe -B -X utf8`。runner 将本 job 候选源码显式 compile/exec 为 `scripts.novel_pipeline`，输出实际路径和候选哈希；`__file__` 保仓库根解析以读取必要现行依赖，不意味着导入主线 pipeline。原57项测试源码未改，锁见 self-check.json。

| 实际运行记录 | 结果与处置 |
|---|---|
| p-reproduction.log | 原 P 的70测试；4个失败 subtests，全部为 test_every_positive_group_and_input_needs_review 的 reuse/new-research × 未列/部分列。P 的13项其余通过。 |
| c-tests-01.log | 83测试；2失败是新增真实样例夹具误读 manifest 文本字段；纠正为 zh_critical。原57/P13及其他C反例通过。 |
| c-tests-02.log | 88测试；1失败暴露 negative 显式引用 unresolved 旧包仍能通过；纠正为被引用旧链必须 accepted。 |
| c-tests-03.log | 88通过，0失败。随后按实际来源 registry 加总入口兼容和源 metadata 真实样例，非无由重复测试。 |
| c-tests-final.log | 最终 **88通过，0失败/错误**；57现有 + 13 P适配 + 18 C，7.363秒。含 v1报告对照、M0/M1、原子装配、TP427锚与迁移、PROJECT正向/身份、有限负向、失败链、摘要A、无NOM正向、源/claim/锚/限制漂移等。 |

P13 在新成员契约下适配；其中原“继承 positive 可省空 PROJECT group_reviews”断言被纠正为“必须核完整当前映射，但不重做文学研究”。这修正 P 的错误预期，没有删除/降低现有57的标准。其余旧P反例仍实跑，claim改义现在通过投影漂移拦截而非 A全文匹配。

自查确认相对 P 只改五个函数：两个 inherited helper、external screening、PROJECT artifact validator 和 validate_nomenclature；没有新增调度或服务。九个未改入口包括 `_assemble_m2_external_repair`、`assemble_m2_external_ledgers`、`validate_m2_nomenclature_snapshot`、`_atomic_replace_file_set`、`assemble_m2_repair`、`_preflight_m2_external_receipts`、`assemble_m3_naming_system`、`_m2_external_english_permission`、`m2_nomenclature_snapshot_document`。最终 job tmp 为空。

执行边界事实：首次原 runner 复现沿用了既有测试的仓库 `build/test-m2-external-route` 临时夹具目录，夹具自行清理；这一步未完全遵守“写入仅本 job”。发现后仅在本 job runner 重定向该测试临时目录，后续全部夹具在本 job，无遗留目录。没有改正式表/receipt/gate、底本/patch、P/他人稿或宿主管理文件；没有派辅助、外查、正式 assembly/build、发布或推送。

## 最终锁、合并边界与剩余

| 本 job 冻结候选/记录 | SHA256 |
|---|---|
| candidate/scripts/novel_pipeline.py | `F6C4D9CAA402B1E7BE6A605BB881D36FBBB29F20B7B07E27CADED4E868B8DE37` |
| candidate/tests/test_m2_inherited_chain.py | `0CEBAD236D55EC51E6CBF60F8A9F5A6A5CCB9FC5B1BDDD028173807B849CA6BC` |
| candidate/tests/test_m2_inherited_counter.py | `62653FD5E1F22A89690F42B0DB450FAC4237BCE0D207A222EBC3EEA692F3E59C` |
| candidate/tests/run_targeted.py | `3690C7C692B493C9ED803EB3C1F60FCEAA5506894D2D7F92932B9CE0F217DBF8` |
| p-reproduction.log | `E1A9DBD5E89065DE109F04ECA3F3EA4F83ED9EF80A6D247BF38E45E93410549F` |
| c-tests-final.log | `63E19A814D6F0CBBD294939A5134BA8B4AFF53FB9BCA70F3FE88684DE4E0FF03` |

供审差分为 p-to-c.pipeline.diff、p-to-c.tests.diff；完整最终候选另在 candidate。职责/原P差分与本C五函数差分须合并评价，不能只读新增测试。

收尾时主线已由并行任务变成 `E2B331DC97B0E7DE24F71423D4031BFF76408B2E2EE81A61AB1A672215A07912`。比对显示与此处基线的另一差异为 E 的旧N0调用、historical_n0报告和 nomenclature_markdown 三处。按短任务，未复制该活稿；**主任务不能整文件覆盖主线，须保留另案已裁/采用的 E 改动，再合本案五函数与原P必要差分。** M0锁精简仍由另案处理。

本案所列技术缺口已在限定实际消费及反例中关闭，没有发现需重做文学链的硬阻点。未运行正式全池装配，不声称所有现行映射已经满足新契约；实际来源、A/C优先差分和 PROJECT 逐组投影签认仍由当前装配职责完成。主任务第三裁尚未发生，M2未因本稿接受，M3未开启。交稿与最终 freeze manifest 后不再改本稿/候选。
