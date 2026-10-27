# v2 未选来源尾项：独立技术 C

2026-10-04。结论：建议原样采用 P 的一个条件增量及精确 17 行候选删除投影；本范围未发现需要纠正的代码或数据差分。此为独立技术反审，待根任务读取锁定 P/C 后作 A；没有安装或正式接受 M2。

本次真实 C 为 `01a1059d-a97b-7ba0-97ab-6df06c3510a8`，取自本 job 宿主维护的 `stdout.jsonl` 首条 `thread.started`。P 为 `01a1058f-9fc6-7b12-9a4f-eba24f0043fb`；其 `request.json` 的 task_id、completed/exit_code=0 与其 `thread.started` 相符。未用 owner、继承环境 ID 或合成夹具身份签署。

已读根 AGENTS.md，使用宿主摘入入口。全文读取 P 的 producer.md、assembler-mapping.md、patch、source-tail-projection.json，以及测试实现和首轮失败/最终结果。P 的 sha256.json.files 全部 9 锁及投影列出的全部 9 输入锁相符，详见 [input-lock-verification.json](input-lock-verification.json)。request 的 prompt_sha256 对应宿主展开后的 job/prompt.txt；其原始字节核验通过，不把短提示路径误作该哈希对象。

| 受审 P 产物 | SHA-256 |
| --- | --- |
| producer.md | 93324D5566B181D5D689A67DE7581B8919EBF85E16EC459186C782858CD0C5F7 |
| assembler-mapping.md | 22A2B0AD1D30A0999719022AE463FF7AC805C2922FF9F8E7F24B33FFB1CC471F |
| candidate-unselected-source-tail.patch | 3D8F8DC9EA1897E5A767386323A917BFC2A1E75D2DD7640722A5A6E0451C26EC |
| source-tail-projection.json | 5192D8811CE23EEAEFE28082E01692FB7A68BFE1324064187B0FACB2D46A0861 |

基底 pipeline 为 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。已裁来源安装 route 补丁 `7F26E89731801B6FDD4FD6700083FAEC937FE2AC65F44C36DB6EF3565CAFEBA6` 仅作为既有依赖在内存组合；本 C 不重做其 85 检查或旧文学审查。未读取历史 claim 正文、已撤研究或英文候选内容；对受保护文件可作整字节哈希，实际历史行分析只留下 claim_id/item_id/source_id/status。

## 条件边界与旁路判断

采用本 job [candidate-unselected-source-tail.patch](candidate-unselected-source-tail.patch)，与 P 文件逐字节相同。AST 检查确认整个增量仅改变 validate_nomenclature 中一个 if 条件，加入已有 current_claim_receipt，其他 AST 不变。该变量为 `not external_route or claim_id in required_claim_ids_v2`：非 v2 恒为真；v2 所选 claim 为真；只有 v2 未选历史行不再为 unknown-source 检查强制恢复旧源。

这没有把缺来源的当前 claim 变为合格。当前所选 NOM 仍需存在、supported、正确 item/group 附着和合格中文来源；继承 member 的 claim/source/input 集合、projection、P/C/A 身份及前序锁仍核验。无继承链的新研究 NOM 缺源也拒绝。TP-only 继续走 external_claims 的原有来源资格和继承链检查，此 if 不管理 TP-only 资格。当前 NOM/TP 缺源、错 item、错误 status、member 撤 claim/改 input、伪装负向、无链、P/C/A 文件失锁、前序锁错误及任务身份复用均在本次实际测试中拒绝。

仅清掉 required_claim_ids、保留旧 member，会因 claim membership 不符失败。更完整地把正向组改成 no-additional-external、撤链、清 required_claim_ids 并删追加源，可以形成另一份结构有效的候选去向，但不能继承先前 PROJECT：本 C 的交易检查明确在 subject_sha256/完整 screening 绑定处拒绝。此处仍由真正独立 PROJECT P/C/A 对新去向负责，代码不能替代“是否确实无需另查”的文学判断。本条件没有提供沿用旧签名的通路。

PROJECT 漏整个正向覆盖、漏 checked_input_ids、缺链、以及伪造 saved valid 报告均保留拒绝路径。来源 helper 仍消费同次真实校验结果；历史 supported 引用仍不能把未选追加源变成当前所选来源。未添加 unused 白名单、历史源注册表、额外证明层或新的验收规则。

## 17 行删除投影

采用本 job [source-tail-projection.json](source-tail-projection.json)，与 P 投影逐字节相同。除重跑 P 的结构对账，本 C 另从冻结 -m 的 dispositions、member external_claims 及 origins 的四个允许字段独立算当前来源集合，再从追加区求差；未把安装 C 的旧 unselected_additions 列表作为该独立算法的选择输入。独立结果与所交 17 行及每行 raw-record 哈希全部一致。

当前结构为 2118 组、1667 个 selected NOM claim、573 个 NOM 来源与 210 个 TP 来源，合并 750 源。原 840=74 正式前缀+766 追加；删除 17 后为 823=74+749。17 个 ID 与正式前缀、当前 NOM/TP 来源集合均无交集。这是来源表结构投影，不能计作研究完成量。

| 删除的未选追加来源 | 保留的原历史引用及 status |
| --- | --- |
| SRC-CCDI-XIAOTI-RENZHI-BEN | ZHOR-003889 supported |
| SRC-EDUCLOUD-DAYIN-CHAOSHI | ZHOR-003990 supported |
| SRC-CPC-12371-XINGHUO-LIAOYUAN | ZHOR-004654 supported |
| SRC-GMW-QINGYUAN-KANSHAN | ZHOR-005312 supported |
| SRC-AHTCM-YUANYIN | ZHOR-003926 supported |
| SRC-BJ-LANDSCAPE-BLUE-ROSE | ZHOR-005042 supported |
| SRC-BUCM-SIX-QI-YINYANG | ZHOR-004396、ZHOR-004398 supported |
| SRC-CDA-NEIDAN-SHENWAI | ZHOR-003950 supported |
| SRC-GB-STANDARD | ZHOR-005053、ZHOR-005115 supported |
| SRC-HUBEI-ANCESTRAL-RESIDENCE-RITE | ZHOR-004632 supported |
| SRC-TCMB-METEOR-HAMMER | ZHOR-004495 supported |
| SRC-UCAS-CLASSICAL-SWORD-DANCE | ZHOR-004930 supported |
| SRC-UIBE-IZUMO-MEMORY | ZHOR-005143 supported |
| SRC-YAAN-MENGSHAN-DISCIPLE | ZHOR-003830 supported |
| SRC-M2-L499B-008 | ZHOR-012868 superseded |
| SRC-M2-L499B-009 | ZHOR-012869 superseded |
| SRC-M2-L499A-040 | 无 origins 引用 |

正式 74 行按完整字段、行序和原始字节比较相同，连表头及换行均保留；不是只比 source_id 集合。其锁仍为 `E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66`。当前 -m sources before 锁 `6943478E313B4CEC86BE935A4B80342D28CDB595FFDC8145233D805F6C8EAFA0`，仅作这次 raw-record 删除得到 `A46A8DC2DF960BAE0B2B5489B7635D7C08B78BB939F4488AD66639091E66258D`。

16 条 supported 历史引用分布于 14 源，另两源各有一条 superseded 引用，最后一源无引用。origins 全文件字节锁 `9570CF7E9652D9C1973F883AAE14ED770E906A667CF62545C08712045D7ED135` 前后不变，故其 source/status/文字/receipt 全部保留。supported 原状态不是本次新认可；历史 IDs 仍列 historical_claim_receipts_not_revalidated，当前 groups、accepted dossier 数和满足输入数不因合成历史行增入而增加。旧 supported 总行计数可能仍含历史，不能把它用作当前采用或接受数。

根按 P assembler-mapping.md 的有限落点实施：最终 groups 确定后、source_metadata/projection 构造前，以当前 NOM/TP 实际选择核追加区差集恰为这 17 个 ID，再保持正式前缀、顺序和保留字段过滤。差集变化时报告具体冲突，不自动扩大删除。此投影是一次性受审差分，不是 validator 白名单。上述 after 哈希只对应冻结 -m 的纯删除；其他已裁来源字段修正并入后不应强求同一 after 哈希。新包装重新按标准管线及真实 PROJECT 审裁，不能沿用旧签名。

## 实际验证与限制

本 job 运行 `python -B test-source-tail.py`：24/24，通过，0 failure/0 error；48 个受保护文件前后哈希相同。复制的 P 测试和审计脚本字节未改，依赖其以 __file__ 推导 JOB 的写入定位，在本 C job 自动使用新的夹具目录。11 个本增量定向行为、11 个必要既有交互、1 个 AST 最小差分、1 个真实结构投影；不是重新完成既有 route 的全部 85 检查。结果见 [retest-results.txt](retest-results.txt) 和 [retest-results.json](retest-results.json)。

本 job 另运行 `python -B counter-independent-tests.py`：15/15，通过，0 failure/0 error；含 14 个独立合成边界测试方法及 1 个独立真实投影重算。P/C/A 三文件失锁、两前序锁和复用身份、四个历史字段变化使用各自子例。包括 P 的全部锁稿及宿主文件在内，63 个受保护文件前后哈希相同。结果见 [independent-results.txt](independent-results.txt) 和 [independent-results.json](independent-results.json)。合计 39 个测试方法，未把子例重复计数。

旧非 v2 对来源存在与来源缺失的完整 validator 报告分别作前后逐值比较，结果一致；缺失来源仍报 unknown source_id。非 v2 有效阶段接受不是这两个合成夹具的证明范围。git apply --check 在基底 pipeline 上通过；实际生产文件未应用补丁。两 patch 的组合仅在测试内存中执行。

核过 P 首次测试记录：首轮为 23 通过、1 个正例夹具顺序错误，PROJECT 在追加历史行之后发生 subject 不匹配。P 最终测试改为先放入历史字节再签 PROJECT，生产 patch 未改变；该错误记录保留。独立 C 更进一步：对已通过合成交易的历史行分别改 source_id、status、claim_text、evidence_receipt_id，四次均由真实交易以 subject_sha256 不匹配拒绝；恢复原字节后再次通过。没有放宽 subject 规则。

合成 corpus、UUID、receipt、P/C/A 文稿以及 M0/M1 基础替身仅检验程序分支，不构成真实文学审裁或接受。真实 screening、nomenclature、来源选择、PROJECT 和 snapshot 函数运行；未执行真实全池文学 validator，未重做旧 claim 研究或负向全池审查。冻结 -m 的旧 saved report 仍为 valid=false、388 errors。本次通过不能代替其余有限修复、实际全池新报告、根 A 或正式 m2-repair-assemble。

本 C 交付后停止。所有产物仅在本 job；主 pipeline、正式表、receipt、gate、底本、P/他人/已冻结文件均未改。最终文件锁见 [sha256.json](sha256.json)。
