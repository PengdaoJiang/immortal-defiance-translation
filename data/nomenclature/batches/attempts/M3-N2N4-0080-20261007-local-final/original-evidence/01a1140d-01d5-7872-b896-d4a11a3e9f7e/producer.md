# 0080 F01—F05 有限返修 P

2026-10-07。真实 task_id：`01a1140d-01d5-7872-b896-d4a11a3e9f7e`，GPT-6 Astra/xhigh，取自本 job 宿主 `stdout.jsonl` 的首条 `thread.started.thread_id`。本稿只续接 ah 的局部文学争点，由本 job `handoff-locks.json` 冻结后交另一真实 Astra C。**未 accepted**；不签 C/A，不创建正式 subject、编号或 receipt。

基稿为 `build/cli-construction/m3-0080-bounded-rework-producer-20261006-ah/job-01`（P `01a110b8-21ad-7fe1-92ef-641ea76943dd`），独立 C 为 e（`01a113fc-9250-7151-9187-8e063bd7aa6e`），本次依根 A `59022EF9CA110E97697BDAC58FEE0C2DAD8217B1D5FD1755DA1BB4D570999D6B` 返修。所有实际中文阅读只取固定副本 `root-m3-read-source-20261007-a`，定本 D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00，manifest 86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB。没有混读运行中根源；正式新版本绑定由根在新 M2 通过后处理。

## 已完成的自然判断批次

已完整读根 AGENTS、指定 A、ah 主稿/来源说明、e 主稿/来源意见及全部 `review-cases.jsonl`；截断输出已补齐。只提取受影响的 P 字段。第一个中文批次完整读 389P54—56、390P45—50、1078P14—17，共 13 段，以下为本 P 实际选择。

- **F01 / D0337**：选 **Uncle, am I nothing more to you than a body for Sister Wan'er to awaken in?**。读过她要求王林看“真正的我”、随后他回避的邻文后，本 P 采用这句（亦与 C 的示例相同），由 `to you` 明确“在你眼中”的归因，`nothing more … than` 承“难道只是”的悲伤质问；`I` 是周茹，`Uncle` 与 `Sister Wan'er` 留在原关系中，后者仍是借身体苏醒者。不是借 C 示例免除 P 选择，也不是重译整段。原 span [24,52) 不扩；末尾问号是该短句的英文标点，不另输出双问号。
- **F02 / D0424**：选 **Just you wait! I, Grandpa Xu, am telling you—just you wait!**。两次 `just you wait` 明确是威胁，保反复；`I, Grandpa Xu` 保自夸、自指，`am telling you` 承“你给许爷爷等着”的施压语势，不是等待许立国，也未增报复动作、手段或结果。完整覆盖“你等着，你给许爷爷等着”这一短句；前句 D0423 的 `me, your Grandpa Xu` 是“放出来”的实际受事，原样保留。扩展范围及标点消费见精确差分。

第二个中文批次完整读 1160P2—6、1248P1—16、1915P52—57、266P36—42，共 34 段；本次合计 47 个去重正文段，0 个独立题名。1915 的固定 manifest 止于 P57，没有把不存在的 P58 记作已读。F01—F05 所需局部均已读完；其余用例明确继承，不声称本次重读。

- **F03**：D0503/504/505 的 note 统一选“苍松子关于吴青与当前借名者的判断与话语；不据此断定完全无声。”P3 与 P5 末皆具名苍松子，三次吕子浩属于他的盘算；不能沿用吕烟菲声源。D0532 的 note 选“水道子独处自语，向不在场的当前借名者遥指呼名；保第二人称呼语，不作当面对话，英语保Lü Zihao。”P3 的自语、P10 的喃喃、P14 的无极宗地点与 P16 的场景切换支持此限度。四处 `Lü Zihao`、原 candidate_id、955/956 接口及 route 保持。
- **F04**：D0041 的 role 选 `repeated farewell address as Wang Lin departs; complete naming span`。P53 是托付、P56 是离去，P57 的轻叹承告别；删 `dying` 所添的临死场景。`Zhou Yi—Brother Zhou—forget me`、原 span 和去向不变。
- **F05**：D0012 的 role 选 `master's affectionate address to his disciple`。P37—41 的师父/弟子互认已经足够，不作父子类比。`Huan'er` 和 P37 的 `young master of the Ink-Wash Order` 保留。来源句改为“保少门主的当地身份地位；称谓本身不认证领袖之子、父子关系或血缘继承，不译艺术流派。”不为此接受 395 全项目译名。

## 完整受审表示与覆盖顺序

**完整受审稿 = 锁定 ah 全稿 + 本 job `precise-delta.json` 的精确覆盖 + 本说明的局部解释。** `input-locks.json` 列 14 个直接输入的路径和散列；不是把 ah 全表或旧阅读责任复制署给本 P。基稿锁 B0ABDBC2C7EE150EA85BB6012A82FCFF7AA25AD44D81AAD4CB5B0A379C2BAA5F；item-decisions C8E7EE2E38DF71B88AA737DAB184913C44ADBB58ABF586B46EB11C55CD41EE86；use-delta 6F93E66E16361512751E3B9F5CC240ED7BD4CA34FBAC39576D09CB59F71406B4；C 锁 991A5D5AE6C8879CCB9F5C3036C72D6BB52806338F8F53CEE6C94F74E6FEA866。

差分对每个唯一 selector 同时给 exact `before` 与 `after`；先核基稿散列和 before，再局部替换，未列字段/记录不动。八条 use 替换只改两处英语及六条说明；D0424 同步改 span、surface、role、note。三条 item override 分别为 224/D0337、454/D0337、220/D0424。另对 2159 的 `local_relationship_scope` 及其 `six_tests.ecological_niche` 重复说明作同一局部限定：旧未显示师门的说明不得套到已明确师徒的 266P37—41，也不把后段信息前移。此为 F05 必要同步，没有重判未读首见或扩大披露。

两条 prose 替换仅更新 ah 主稿所嵌 F01 英语及 source-notes 的少门主血缘措辞；原文件不改。所有相对旧文件引用仍按 ah 目录解析并叠加上述覆盖，不误指本 job 同名主稿。`before` 保存的是被覆盖旧值，不能再当并行有效选择；旧 C 的示例仍属旧意见，只有本 P 明选的 after 生效。

以下 span 为段落原文 Unicode 字符 **0-based、左闭右开**，包括原段开头两个全角空格的索引：

| 局部 | 锚点 | 最终 span | 完整 surface |
|---|---|---|---|
| D0337 | SU-000390-P0048 | [24,52) | 叔叔，小茹儿在你眼中，难道只是一具让婉儿姐姐苏醒的躯体么 |
| D0424 | SU-001078-P0016 | [21,32)，原 [27,30) | 你等着，你给许爷爷等着 |
| D0503 | SU-001160-P0005 | [85,88) | 吕子浩 |
| D0504 | SU-001160-P0005 | [113,116) | 吕子浩 |
| D0505 | SU-001160-P0005 | [119,122) | 吕子浩 |
| D0532 | SU-001248-P0012 | [3,6) | 吕子浩 |
| D0041 | SU-001915-P0057 | [3,13) | 周佚，周大哥，忘了我 |
| D0012 | SU-000266-P0040 | [3,5) | 欢儿 |

553 条 coverage 观察原字节保持，均解析到更新后的唯一 selected delta；它们不是独立英文输出。D0309“小茹儿”[27,30) 仍归 D0337；D0424 原“许爷爷”[27,30) 现在完全嵌套于新的 [21,32)，只输出整句一次。因此嵌套观察由 66 变 67，selected delta 仍 487，coverage 仍 553，无新增编号。D0423“你家许爷爷”[12,17) 在前句，完整原样继承，不与扩展 span 相交。新短句中的“你/给/等着”不再交给下游另译或补一次名字。

D0337 的英文末问号兑现源 [52,53) 的“？”一次，D0424 末叹号兑现源 [32,33) 的“！”一次；这是边界标点绑定，词语 span 不吞邻句。D0424 前源逗号 [20,21) 与末引号 [33,34) 留在外部；内部英文叹号、破折号是已选短句的节奏。两句都不是直接塞回姓名字符的字符串替换。

## 继承与核验限度

280 基本选择、原 253 未变项、1594P35 的 Ping'er 有界未决、1251 具名与自述先后、955/956 的 52 映射/48 段及全部原 candidate_id/route 保持。其余当地声源、条件、排除、读音残余和同拼写对象分立照锁稿的有效范围继承；ah 的 456 段、e 的 503 段及更早 P/C/g/i 的实际范围、真实署属和 i 仅有输出锁的限度均不改。本次没有全量重读或重新认证排除池。

没有新外访或文化结论。来源 URL、访问日期、页码与原取证责任沿 ah/e 锁稿及 A 的限采：Yale 只支持 perfected 构件，the Perfected 的当地称号句法、Exalted Immortal、Ink-Wash Order 仍属本地文学构成；不认证宗教身份、阶梯、画派或 395 的全项目译名。旧英译、平台目录、已废 M3 英语均未作证据。

`reading-scope.json` 列实际 47 段及散列；`verify-local.py` 只读核验局部差分，不是装配器或正式 pipeline 的替代。`local-validation.json` 记录 14 输入散列、八条完整 span、三条 override 及九处受影响链接、两处 item 说明同步、标点和无交叠检查通过；280 基本英语不变。没有生成全表、改 pipeline/validator 或宣称正式 package QA。

本 P 确认以上组合就是应交 C 的实际英语与表示。由另一真实 C 审此锁定差分，再由根 A 明确裁定；正式整体仍待新 M2 通过后绑定 B571 并作标准 QA。本稿不是当前正式 M3 接受。止于 M3，未进入 M4、试译或全文翻译。
