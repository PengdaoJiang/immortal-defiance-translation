# 新中文源候选独立机械核验

日期：2026-10-11  
核验任务身份：`01a12995-0033-79f0-908c-11f7f7f5b094`（本 job `stdout.jsonl` 首个 `thread.started.thread_id`）  
角色：冻结候选的独立机械核验；不是新的文学研究、终裁或正式安装。

## 结论与边界

我按冻结候选的 `delivery.md`、`handoff-locks.json` 和锁定输入核验了候选，并在本 job 的 `candidate-reproduction-01/` 使用 `python -B` 复现。冻结交接锁列出的57项输入、64项输出均与文件字节及长度相符；无锁定不匹配。复现的11项核心候选产物与冻结稿逐字节一致。64项锁定输出中62项逐字节一致；另两项元数据文件 `delivery.md`、`read-only-verification.json` 因本 job 的任务身份和输出目录不同而字节不同。交接锁自身不在其输出列表中，复现版 `handoff-locks.json` 另有任务 ID、候选根路径及相应锁值差异。没有文学候选字节差异。

30条补丁均逐项追溯 `source-patch-lineage` 中的原 P/C/A 链，核对对应提案、反审及A明确处分中的实际源文锚点、原 payload、拟替换 payload 和次数，并独立比较候选字节。各 P/C/A 任务身份互异。该核验不替代文学审裁，也不把准备稿的自述作为唯一依据。核验结果不是正式接受或安装；正式写入仍由主任务办理。

## 候选及输入锁

冻结准备稿位于 `build/cli-construction/m3-frozen-delivery-and-source-20261011-do/job-02/candidate/`。本次实际读取哈希：

- `delivery.md`：`84021AB1867C2E3480BF387232A1F7B8BD60A20DCDAEFBCE139A775942D8B7`
- `handoff-locks.json`：`18587319442054AEBC3B63510798B91E9FCA5E974217B28032966409533CBA5E`
- 冻结准备脚本 `prepare_source_candidate.py`：`7449A0F12D013B138625BC91C68513B7B2489D599A1C34A318778CA393C71C46`
- 标准管线 `scripts/novel_pipeline.py`：`B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`

冻结候选锁定的主产物哈希为：补丁 `EDEE72D5AE94D31E4DEF6242BD83AC677088E9AA59F22135D3B976ED4B653586`；critical `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`；段落清单 `EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204`；源单元清单 `EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64`。正式输入仍为底本 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`、正式补丁账本 `7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA`、critical `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`。

清理日志只按冻结输入所列的来源哈希用途核对，没有作为小说语料读入或处理。

## 补丁、锚点及范围核对

共核30条、30段、29个源单元；分组为 measures 4、persons 14、species 4、organizations 4、canglong-three 2、container-670 1、camp-1518 1。基线物理行、替换前后文本及出现次数均逐项核对；30个基线锚点各出现一次，目标行不重叠。候选补丁保留原正式账本记录；补丁中没有混入 notes、claim、姓名结构或其他非小说文本改动。

重点边界核对如下：

- 人物1103P26只替换所裁第一次“青霜”，同段第二次保留；1664P52仅在最后一个“烨寞”后插入“之子”。
- 组织1906、1911、1982、2025分别只改裁定片段“宗族→宗主”“宗主→老祖”“悼亡祖→悼亡族”“古道一脉→道古一脉”，行内其余文字保留。
- 670案采用C/A核准的 `SU-000666-P0052—P0054` 与 `SU-000667-P0001—P0006` 定位；未把P稿原有错误的 `SU-000667-P0052—P0006` 改写进历史记录。
- 1518仅采用P10；P30及整个SU-001537不变。苍龙1253P16原样保留。

有限未决范围只作对应源面未变核对：measure 1969P3、person 506P2、species 798P36及Ji/Jiqiong相关SU-001098、SU-001112、SU-001114。组织新增七项保留范围核对R004、R021、R036、R037、R042、R043、R044的对应源段；具体段落ID见 `build/verification-results.json`。另核对1518P30、SU-001537全47段及苍龙1253P16未变。这是对既有有限保留范围的定向核查，不是穷尽负审。

## 标准管线重建与差异

复现使用标准管线的清单校验、补丁账本校验、基线读取、补丁应用和语料切分函数；没有改动标准管线。当前基线重建得到126,983条基线物理行、126,984条critical物理记录、120,697段及2,079个源单元。物理记录净增1来自既有正式补丁：STRUCT-0001（源行5887，输出2条）、TERM-0001（41591，输出2条）、STRUCT-0003（41655，输出0条）；本次30条新增补丁各输出1条。结构签名和拓扑签名均未变化。

候选段落清单与标准重建完全一致；候选源单元清单也与其候选critical重建完全一致。现行正式源单元清单与正式补丁的标准重建并非全匹配：仅3行的派生 `critical_sha256` 不同，其余字段相同。旧清单未改写。

| 源单元 | 正式清单哈希 | 标准重建哈希 |
|---|---|---|
| SU-000169 | `EF7EF061AA5962412124EB02106E502B06D987EF5821CC8D18FE8A369FEFB588` | `1EB4A3664FFA5AC3C5D724C5342BF002065B30923CB826E3352BCE0662AD6F61` |
| SU-000289 | `9B05BC67B73F501942D37E76D8634F9B5E33C33057749E7DEED371641BE74A16` | `FF2B5889E54B2810906D519E8C9819F068E040411508C75248DE1AEC6B1602F7` |
| SU-000298 | `FCABD3BD2BBE194D4311A9E669A85294815591D825A068D302926DB96466A3C4` | `044814F5DAA5B01170A218E9A7E752C58BD3DB14C843C371E8F93D11AF1174EA` |

候选相对正式源单元清单有32个变化：本次涉及的29个源单元，以及上述3个继承的派生哈希差异。SU-001664另因两字插入而使 `character_count` 从3035变为3037；没有其他意外字段变化。完整逐项差异在 `build/source-unit-manifest-diff.json`，30条补丁与实际行差异在 `build/patch-diff.json`。

## 复现方法和交付文件

我将冻结准备脚本复制到本 job，并仅把第21行 `TASK_ID` 改为本任务真实身份；原脚本与副本逐行比较只有这一处差异。用 `python -B prepare_source_candidate.py --output-root candidate-reproduction-01` 在本 job 内运行，未触碰准备任务目录、其临时stage或pyc。复现范围包括冻结锁内64项输出以及标准管线生成的候选；任务身份、输出路径等元数据差异与文学字节差异分开记录。

本 job 的 `handoff-locks.json` 汇总冻结输入锁、复现输出锁及本次报告和核验结果的哈希；`build/input-output-hash-lock.json` 为本次交付的独立输入/输出哈希索引。自动核验结果、精确补丁差异、源单元清单差异分别见 `build/verification-results.json`、`build/patch-diff.json`、`build/source-unit-manifest-diff.json`。没有改动源文、正式表、收据或旧锁；没有执行正式合并，也不宣告M1、M2或M3接受。
