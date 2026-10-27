# 根 assembler 的精确机械映射

这是新候选中的一次 17 行排除，不是修改旧片段或建立长期历史来源白名单。本 job 没有编辑 `scripts/research/translation-preparation/assemble_current_m2_draft.py`；受检版本锁为 `90232A25419445066FBDE451678F104844722107B04DDAFAB10D8E81F6EB723B`。其 receipt 已写候选根部，本次不改该部分。

最小落点是在全部片段合并、groups 确定之后，当前约第 736 行 `source_metadata = {row["source_id"]: row for row in sources}` 之前，先核并排除未选追加。这样不必改前面的 OLD_SOURCES 恢复与九项历史词汇投影段，也不重开其来源或文学判断；这些中间记录最终不会写入新候选 sources。更早直接停用 OLD_SOURCES 会牵动现有九项断言，且仍不能解决另三条尾部记录，不是此次最小机械落点。

实施次序如下；采用本任务独立 C/A 后由根在新目录操作，原 -m 和原片段保留：

1. 按正式表完整字段与行序核 `sources` 的正式前缀，当前 74 行；不得只比较 ID 集。不得排除正式前缀里的未选来源。
2. 从最终 groups 的 positive `required_claim_ids` 找到 origins 的 source_id，并合入 inherited members 的 TP-only `external_claims[*].source_id`。这里只收集已有声明，不判断文学真假，不修改任何 claim/group/member；真正资格、审裁与失锁检查仍交标准 validator。
3. 计算追加区 ID 与上述当前选择集之差，必须恰为下表 17 个 ID；同时断言这些 ID 与正式前缀及当前选择都不交叉。若差异另有变化，报确切冲突，不自动删其他来源，不扩大排除规则。
4. 保持行序和剩余记录字段，排除追加区这 17 行。对本次原 -m 字节作纯删除时得到 823 行、749 追加及下面 after 锁。历史 origins 文件及全部 selected 链保持原字节；既有 `historical_sources_restored` 只能解释为中间历史恢复数量，不能继续把它报告成最终追加数。本次去向可写入既有 assembly-summary 的本次运行摘要，不新增来源注册表或 proof。
5. 再沿原 assembler 生成 member projections、候选表、manifest 和报告。来源过滤不改变 selected member projection 的实质输入。source-fields 等其他已裁变更仍按其独立载荷合并，不能为追求下述单独 after 哈希撤销那些变更。完整新包装重新走真实 validator、PROJECT 与现有 m2-repair-assemble，不让旧签名签未来包装。

锁值与断言：

| 对象 | SHA-256 |
| --- | --- |
| 冻结 pipeline before | 31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294 |
| 正式 sources 74 行原字节 | E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66 |
| -m sources 840 行 before | 6943478E313B4CEC86BE935A4B80342D28CDB595FFDC8145233D805F6C8EAFA0 |
| -m origins 原字节，必须保留 | 9570CF7E9652D9C1973F883AAE14ED770E906A667CF62545C08712045D7ED135 |
| -m dispositions 本次只读 | DBD3C9196E24CCA300E6EF8EEA66BA952FF180D166C5390858C7AE59A7F319BE |
| -m sources 仅排除 17 行的内存 after | A46A8DC2DF960BAE0B2B5489B7635D7C08B78BB939F4488AD66639091E66258D |

精确 ID 和旧引用如下。所有当前 required_claim_ids／TP external_claims 引用数均为零；status 是原值，不是本次重新认可。每条 source record 的 raw before SHA-256 另载 [source-tail-projection.json](source-tail-projection.json)，这只是交审差分，不供 validator 作豁免输入。

| 排除的候选追加 source_id | 保持原字节的历史 claim_id | 原 status |
| --- | --- | --- |
| SRC-CCDI-XIAOTI-RENZHI-BEN | ZHOR-003889 | supported |
| SRC-EDUCLOUD-DAYIN-CHAOSHI | ZHOR-003990 | supported |
| SRC-CPC-12371-XINGHUO-LIAOYUAN | ZHOR-004654 | supported |
| SRC-GMW-QINGYUAN-KANSHAN | ZHOR-005312 | supported |
| SRC-AHTCM-YUANYIN | ZHOR-003926 | supported |
| SRC-BJ-LANDSCAPE-BLUE-ROSE | ZHOR-005042 | supported |
| SRC-BUCM-SIX-QI-YINYANG | ZHOR-004396、ZHOR-004398 | supported |
| SRC-CDA-NEIDAN-SHENWAI | ZHOR-003950 | supported |
| SRC-GB-STANDARD | ZHOR-005053、ZHOR-005115 | supported |
| SRC-HUBEI-ANCESTRAL-RESIDENCE-RITE | ZHOR-004632 | supported |
| SRC-TCMB-METEOR-HAMMER | ZHOR-004495 | supported |
| SRC-UCAS-CLASSICAL-SWORD-DANCE | ZHOR-004930 | supported |
| SRC-UIBE-IZUMO-MEMORY | ZHOR-005143 | supported |
| SRC-YAAN-MENGSHAN-DISCIPLE | ZHOR-003830 | supported |
| SRC-M2-L499B-008 | ZHOR-012868 | superseded |
| SRC-M2-L499B-009 | ZHOR-012869 | superseded |
| SRC-M2-L499A-040 | 无历史 origins 引用 | 无 |

可复核命令为本 job 内 `python -B audit-tail-projection.py`，它对冻结 -m 作内存 raw-record 过滤并返回同一数据投影，不创建来源表、不修改 claim、不调用文学 validator。`python -B test-source-tail.py` 运行真实函数的合成正负例及同一真实结构对账；输出的 valid 只属于明确合成夹具。本 job 不提供真实全池 valid 或接受凭证。
