# 新增稳定 NOM 的原受审成员映射：限定技术复核及纠正

2026-10-04。本任务实际 ID 为 `01a10467-8aba-74e3-9bab-ab7716b2d8a0`，实读本 job 宿主管理 `stdout.jsonl` 首条 `thread.started.thread_id`，未使用 owner 或继承环境身份。建议主任务第三裁采用本候选的**新增 ID 表示兼容**；不将以下真实样例的身份绑定拒绝计作已关闭，不自签 accepted，不代表 M2 接受。

先读根 AGENTS，执行入口使用宿主摘文，未重读 continuation 或历史。已读指定技术裁定、前 C 的 counter-review 与 handoff。确切主线先复制到本 job/candidate 后修改；未吸收其他活稿。所有写入和测试夹具均在本 job，未派辅助、外查或重新研究原著。既有 88 项测试按要求保留原文件、原断言实跑，其原有只读证据访问沿用原测试。

| 直接输入 | 实核 SHA256 |
| --- | --- |
| 主线 `scripts/novel_pipeline.py` | `8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951` |
| 前 C `counter-review.md` | `AB0E6DF3DFA6C1FEE17D3674604C8BE48B3CD6AF6D6203AF2772C00D9B6458A0` |
| `r1-20261004-three-social-idioms.assembly-input.json` | `4E2898D6192017047C45E8113C167084AA3E06F273A1DE4D52354369B5AB5C55` |
| `r1-20261004-eighteen-known.mechanical-draft.json` | `147962ACD098CA26C248604941D18B2BF8A00E6DA0366B95376A6A6C509BF3D4` |

完整输入及锁链哈希见 [input-locks.json](input-locks.json)。收尾再次实核这些锁与主线、六份原测试源码，均未变化。

本缺口成立：稳定 NOM 在 P/C/A 之后分配，旧稿不可能预写未来编号；原 `reviewed_scope` 的完整 NOM token 条件误拒这类机械继承。解决方式是在既有 schema 2 的 `reviewed_scope` 内增加一个可选 `original_member_token`，与同一 member 的 `item_id` 及唯一 `input_ids=["item:"+item_id]` 构成明示一一映射。不引入新 N1 包、补签收据或文学批准层，不回写旧稿。

实现只修改 `_validate_m2_external_inherited_chain` 与调用它的 `validate_m2_external_screening`，新增 43 行、删除 3 行。204 个其他顶层定义 AST 不变。精确差分为 [main-to-candidate.pipeline.diff](main-to-candidate.pipeline.diff)，完整代码为 [candidate/scripts/novel_pipeline.py](candidate/scripts/novel_pipeline.py)。

- 启用资格来自既有 `m2_external_input_census` 的实际结果：仅全部 variants 均为 `actual-addition` 的条目进入内部资格集合。分流 JSON 不能自行声明资格。固定 formal 或 repair 任一表已有的 NOM 不得用原 token 改指；也不把 TP 输入吸入这一例外。
- 原 token 须非空、无首尾空白或控制字符，并有字母／数字／汉字等词内字符。NOM/TP 编号不能冒作旧提案键。Unicode 完整边界阻止 `OLD-PROPOSAL` 匹配 `OLD-PROPOSAL-LONG`，也阻止“行云流水”吸纳“大行云流水”或“行云流水术”。未使用映射的现成 NOM／TP 仍走原完整 ID token 条件。
- 原范围仍须属于原 P/C 或其确锁附件，保原稿哈希、行范围、范围文本哈希、来源和采用链。当前锚、全部选用 claim/source/name-analysis、解释、限制及后续用法仍走原校验。没有从出现一个 token 推断语义同一或完整采用。
- 同一原 P 内容哈希＋完整 token 不能在同组或跨组分配给两个新增 ID；相同原稿字节改换引用路径也不能绕过。当前 member 的目标 ID、输入、claim 集仍须准确对应。不同旧键／同形异义之间是否同一，仍由当前 PROJECT 核完整原链及当前映射，代码不作文学归并。
- `_m2_external_inherited_member_projection` 原本就覆盖完整 `reviewed_scope`，因此新 token 自动进入投影哈希；原 PROJECT 的当前 group hash、screening hash 和 subject 也覆盖它。测试证实改 token 不重算即报 projection drift，重算也使旧 PROJECT subject／签名失效。正向组必须完整列出当前 checked_input_ids，不能仅列部分或省组。
- 原三任务、C 锁 P、A 锁 C、A 明确处置、现有失效 receipt、来源资格、普通正向／identity 完整 PROJECT、TP 和有限负向规则均未放宽。M0/M1、装配、snapshot、E 已采用兼容与 M3 门禁未改。

两份实际例均读取对应 P/C/A 字节锁、原成员范围、原提案／中文词形及已裁限义；新测试未读取原著或访问外源网页。真实样例的测试通过意为**按预期消除未来 ID 的错误，并继续拒绝独立身份缺口**，不是整条链通过。

| 实际例 | 原范围与当前映射 | 实跑结果与边界 |
| --- | --- | --- |
| 三社会“近水楼台先得月” | assembly-input 明定 `N11982-C-NEARMOON → NOM-003339`。C 第69–76行完整成员节，范围哈希 `7C701A151BF5F9A401A7780289E9B7E46CF0FF12352B8BB58B37EF0BA12D1272`；保辞典释义／转引的两条外源 claim、原 source 行、首锚980P18及完整人物话语限制。 | 不声明映射时报成员缺失；声明后该错消失。仍报 `adjudication does not identify all three task identities`：assembly-input 提供 A 的真实 UUID `01a1012c-710c-72e2-8fe3-efebbfe8ef65`，旧 A 正文仅说由宿主绑定，未列该 UUID。原 P/C 的 `/root/...` 路径在既有 `pipeline_governance` 中语法上受接纳；本次没有把它们替换成猜测 UUID，也不以语法通过证明身份真实性。 |
| 十八新增中的七项链“人不犯我，我不犯人” | 原 C 第43行完整成员行；范围哈希 `699B2EE86E66AAD7BB63B2E630D4C8C6D3214709D2450EF1C372D3A8FE9C3535`。旧 P/C 只用完整中文词形，机械稿的 `ITEM-TMP-REN-BU-FAN-WO` 是后来提案键，故采用原中文词形作 token。保475P43首锚锁、两条外源、来源资格、“我必杀人”及1019P12不得补句等限制。 | 不声明映射时报成员缺失；声明后该错消失。指定 mechanical-draft 的 seven 链只有 P_task、C_task、A 内容锁，未提供 A_task；旧 A 正文也将 UUID 交宿主绑定。夹具诚实留空，继续报 adjudication task_id 非规范及三任务不足。没有从 owner 猜补 A。该输入的 item_id／claim_id 原值为 null；测试中的 NOM-003341／ZHOR 配对仅为保留区间内的技术夹具，不声称已核主任务的正式逐项分配。 |

真实夹具与前后确切错误分别保存在 [real-three-social-nearmoon.fixture.json](real-three-social-nearmoon.fixture.json)、[real-eighteen-seven-first.fixture.json](real-eighteen-seven-first.fixture.json)。它们不是可直接交正式装配的完整候选。其 P/C/A 实锁分别如下：

| 链 | P | C | A |
| --- | --- | --- | --- |
| 三社会可读链 | `2E43410D12A87F8641640654511C95F6C0A2BE534F693A131441DA7C6B416C91`；P JSON `B659B91C10DD564FBCEF7246D2ED84CF6349EC0A5AD730AB331DE632A98E3575` | `44D65F3A72681FFF61E07F2480A3E98618ABBDD51075E8296C9E5F17AE9AECCF` | `2FEFABB459F03949807F653480AE70B449BA00F08DD2790551277D66B11777BF` |
| 七项可读链 | `BCE147528B70C26ADF0A26EABEB1D805E7414D20EBEC8382FE0225FBB1C2A28E` | `E09859418AF60DC5F1E0BD9B17739ABAB732A510E10FB7C46FC25D39D9FD7A8E` | `66277DF463C0977EBEABD804F495D97D8D35E079BC1C56220FB66062E7542032` |

上述身份问题属于现有证据包装／消费条件的独立接口；本任务没有认定原文学链无效或发现新语义冲突，也没有据此追加 N1 重研。不通过本次 token 字段绕过它们。主任务须据真实宿主记录完成身份绑定，并按既有受控链处理正文／宿主记录的消费接口；不能令旧任务补签，更不能把本候选的 104 项通过等同于两真实链正式放行。

实跑全部使用 `[historical staging]/nlp-py313/Scripts/python.exe -B -X utf8`。runner 显式编译本 job 的候选模块，保留仓库依赖的只读路径，并将旧 fixture 临时目录重定向本 job/tmp。启动时校验主线和六份原测试的基线锁；没有修改原测试断言。

| 记录 | 真实结果 |
| --- | --- |
| `tests-01.log` | 104项，4失败＋1错误。新增夹具用了不在合成语料里的词形，并误读旧 source_rows 的 record 嵌套；原88项通过。纠正夹具。 |
| `tests-02.log` | 104项，1失败。新增 PROJECT 用例在同一夹具反复创建相同测试 receipt ID；纠正为更新同一夹具链。原88项通过。 |
| `tests-final.log` | 104项全部通过，9.495秒。 |
| `tests-final-02.log` | 收紧相同原稿多路径去重、清除新增用例间的残余条目后，104项全部通过，9.522秒。 |
| `tests-final-03.log` | 为防复现时覆盖已有真实夹具，改为只读比较；2个新增用例因Windows CRLF与内存LF的字节比较失败，原88项仍通过。改用规范化只读文本比较，未重写既存夹具。 |
| `tests-final-04.log` | 最终104项全部通过，8.847秒。原88＋新16；0失败、0错误。 |

新16项涵盖真实三社会与七项样例、合法未来ID映射、既有两表身份拒绝、中文及提案键子串拒绝、token／范围／投影漂移、跨组及同字节异路径重复、未锁范围、三不同任务／前驱／稿锁、来源／锚／限制、失败链、完整 PROJECT 和 subject 失效。旧88项完整保留，含 TP、普通正向、identity、有限负向及既有阶段／原子装配回归。

| 最终交付 | SHA256 |
| --- | --- |
| candidate/scripts/novel_pipeline.py | `AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E` |
| candidate/tests/test_m2_new_id_inheritance.py | `EB30042C6DC98884267051C17E30958289960173961BCDED2F6440D083C86569` |
| candidate/tests/run_targeted.py | `E227A71C283D5D706D3082394EDADEA8E0BA52360B8A4C77DB1066CC7DDD2E91` |
| main-to-candidate.pipeline.diff | `DCE93B23952506472846F5DD101E00E0613394E692537BB37308AB47735192F0` |
| tests-final-04.log | `2983D07456C3059B9C882480F4951531DA7D1B6DDF266630BF24DC9DF6587499` |

自查见 [self-check.json](self-check.json)，新测试差分见 [new-tests.diff](new-tests.diff)，消费及复现说明见 [handoff.md](handoff.md)。主线、底本、patch、正式表、receipt、gate、锁稿及宿主管理文件未改；tmp 为空。未执行正式 m2-repair-assemble、未装配完整21项、未签PROJECT、未进入M3或翻译。本份交稿后冻结，等待主任务 A 受控采用。
