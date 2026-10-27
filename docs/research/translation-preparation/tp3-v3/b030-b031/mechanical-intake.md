# TP3 CLI机械接稿：B030 / B031

本记录由当前接稿任务 01a0ff08-ec18-7272-ae67-46fbf8683f12 完成；该ID取自本job宿主 stdout.jsonl 的首个 thread.started 事件。两份原job的生产者ID均取自各自 stdout.jsonl 中唯一的 thread.started 事件，不使用 owner 或继承环境身份。

本任务只做机械接稿：核身份、输入与产物哈希、固定范围显示、计数、截断和运行事件。没有重新审读候选、补提候选、做独立文学核查或声称盲读。两个初选稿仍是TP3候选材料，不是 approved 或正式接受。

## 接稿摘要

| 批次 | 原job | 生产者真实 task ID | 请求模型／档位 | 固定范围 | 完整显示核对 | 初选数 |
| --- | --- | --- | --- | --- | --- | --- |
| B030 | tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-02 | 01a0feea-f7a9-7d91-8d5c-1a96295e8701 | gpt-6-luna / max | 32源；1,799段；99,464字符 | 1,799/1,799；99,464/99,464 | 9 |
| B031 | tp3-cli-mechanical-b020-b024-b030-b031-20261003/job-03 | 01a0feea-f7b3-7d00-89ff-298f2dded9fe | gpt-6-luna / max | 32源；1,833段；103,059字符 | 1,833/1,833；103,059/103,059 | 7 |

两份 request.json 的 task_id 均与唯一 thread.started ID相同；各有一个 turn.completed，request状态为completed、退出码0。公开日志中没有 item.failed、非零 command_execution 或 turn失败事件。模型及档位是请求值，服务端实际路由未独立核实。

## 输入、范围与锁定文件

生产稿、production.json、request.json 和 stdout.jsonl 均按原job相对路径绑定。报告声明的 production.md SHA256 与实算一致；各输入JSON所列AGENTS、准则、执行说明、范围、reader及中文源指纹均与当前文件相符。source_read.py 配置指向的只读registry和原文快照也已实算。

- 中文原文快照：AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46
- 原文registry：605F95BF81EF5FB531E8EA6DCC35F7A125821937FE625A132F780568A6075889
- TP3 scope：F1FC1E7BC0FF9EE30997E50B36CE7B2897EED688B699964FD665F3DACE1AE037
- source_read.py：FD3B69A07BE0A9B2921ADD89B84B8D378E6FF9248671C943111DCE3986E6CA88

B030 的 production.json 没有单列registry输入；接稿时按现有 reader 的只读配置路径另算，结果与本任务给定SHA一致。B031还列出项目 build/zh-critical.txt，其实算SHA与原文快照相同。完整逐项输入检查见两份 ingestion JSON。

### B030范围与显示

B030固定范围为序号929–960，首末锚点 SU-000929-P0001 至 SU-000960-P0063。production.json的17个初读窗口均标记完整，合计1,799段和99,464字符；指定审计器逐字匹配到固定范围全部段落，缺失／部分数为0。包括未选正文在内的固定分母完整显示。窗口及段落显示中有50次范围内重复段落显示。

公开执行记录有17次 source_read --window、52次 --paragraph、13次 --query；另有一次 --help，没有 --prepare。两次段落读取落在本批固定序号范围之外，作为额外查读不计入覆盖。生产JSON记有12条查询记录及1条截断恢复记录，因此与公开日志的13次query调用数相合；该批额外query/window/paragraph调用共65次（52+13+0），超过24次参考工作量。

production.json记录一次宽查询首轮输出被截断并随后完整重查；但公开stdout中对应aggregated_output字段没有可识别的截断标记。因此保留为生产记录中的截断／恢复声明，不声称已从该字段独立复核。该查询及其他query命中均不计入固定范围完整性，也不用于证明全书不存在。

审计器按命令文本子串搜寻source_read调用，B030因此多计入一个非读取命令事件 item_101；该事件没有匹配正文段落。另有两次范围外段落读取也没有本批段落匹配。审计器的70条reader_command_evidence中，实际固定／段落读取命令为69条，另含上述一条误命中；范围覆盖仍由完整固定窗口的逐字匹配成立。

production.json记载的started_at为07:21:08.114+08:00，口径是首次本地范围核验测时；宿主request.json另记started_at为07:20:06.660806+08:00。两种时间分别保留，不改写历史记录。

## B031范围与显示

B031固定范围为序号961–992，首末锚点 SU-000961-P0001 至 SU-000992-P0059。production.json的17个初读窗口均标记完整，合计1,833段和103,059字符；指定审计器逐字匹配到固定范围全部段落，缺失／部分数为0。包括未选正文在内的固定分母完整显示。窗口及段落显示中有20次范围内重复段落显示。

公开执行记录有20次 source_read --window、31次 --paragraph、14次 --query；其中初读固定窗口为17次，另有3次范围外窗口查读；另有11次范围外段落查读。范围外查读不计入固定范围。另有一次 --help，没有 --prepare。production.json记载的额外调用总数48（3+31+14），超过24次参考工作量；其 exceeded_reference_count 为true。

B031的production.json没有verified started_at；host request另有started_at 2026-10-03T07:20:06.660861+08:00。该request时间单独记录，没有补写进production.json。审计器51条阅读证据与20次窗口加31次段落读取相符；未匹配项均为上述范围外读取，没有覆盖缺口。

## 文件指纹与审计

所有以下哈希均为SHA256。原job文件未改；相对路径仍以其原job目录为基准。

| 批次 | production.md | production.json | request.json | stdout.jsonl | 本job审计 | 本job接稿清单 |
| --- | --- | --- | --- | --- | --- | --- |
| B030 | 3157DBEB0DC8C9F99ACF45F2B41F72B17BC23545B376B0AA635AAA3025D85E05 | 171E5CAB351F58F799FE1C2E334E75A96B575AB5D82A983B26676698A1C995B1 | 05770BE535AE7A7362F3E0DCF3E9C48CE9DC90FA8D030F65B2909AD54C0EA3FD | D86984396D9BDA9B134C2CC56F9DD404997E4457416C792F06B9080DBDE60C34 | 08A379F4030646B526D6A4BB345E3C0F8823E2758D56F02956EECBF6645E9B7B | 06F337BD22D4770487B8B06D8372189E11DEC193CCB6CB8E4198E8E733AD158D |
| B031 | 074C1970CFBA985E0740F298FA6EEE07823FB5FFA5B78DCB2EF7B7C2C4C73F75 | B55A6733E8F7CC9607479562E8D2817475B3D4CA51C823CC6294134D627357D4 | 7013C74D285CAED05FE62FD080D2300416353A96260EEB05E811B46FC78AD9E8 | 445346994944693C97B5F56301ACA7F7AED7D34B269E884EE12F169828F1F7AD | 0B1A652474531BA69C9A0E0C1B5AB11046FA17DB8905C5141E42E65153B3A32D | 8D80EF21376D04A3B76EDEA647CAEFA0023DD85A56BCBB614475975D7884F6BD |

两份审计均由指定的 audit_cli_tp3_reading.py 执行一次；其SHA256为 FFF4540444E5818A32628330EB5C782F6CEBADBF4A99DC3BFF0E80F6A0E2BF38。审计只核对公开命令输出、身份、固定源文本显示与运行状态，不判断阅读质量或候选文学正确性。

## 建议的 raw-to-canonical 映射

由唯一主任务另行受控字节拷贝；本接稿任务没有创建下列canonical文件。

| 原始文件 | 建议canonical目标 |
| --- | --- |
| job-02/production.md | docs/research/translation-preparation/tp3-b030-production.md |
| job-02/production.json | build/translation-preparation/tp3-v3/b030-production.json |
| job-03/production.md | docs/research/translation-preparation/tp3-b031-production.md |
| job-03/production.json | build/translation-preparation/tp3-v3/b031-production.json |
