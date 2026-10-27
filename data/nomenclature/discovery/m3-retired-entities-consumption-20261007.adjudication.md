# 六项退役实体消费返修第三裁

disposition: adopt

2026-10-07。**采用下列实际冻结载荷；本有限返修无须 P 再修。** 原 A 要求的历史首锚消费和三条 ENPR 生命周期两项已得到足够证据支持，可交主任务在原受控边界及适用 QA 下合并。本裁定不安装，不建立正式 subject／receipt／accepted package，不宣布全 M3 完成。

本 A 为 `01a1148d-fe3c-7953-a75c-04f5acb12f79`；返修 P 为 `01a11475-9607-7723-ad6c-1cd667499603`，独立 C 为 `01a11482-2edd-7f22-9df7-ab70d41e2adc`。三者各从相应 job 宿主 `stdout.jsonl` 首条 `thread.started.thread_id` 核得，互异；摘录在本 job `bounded-verification.json`。未用 owner 或继承环境 ID 代签。

受审 P 位于 `build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01`，C 位于 `build/cli-construction/m3-retired-entities-consumption-rework-counter-20261007-ad/job-01`。以下实际锁均已核符；其余实际输入与证据锁见本 job `handoff-locks.json`。

| 文件 | SHA-256 |
| --- | --- |
| P handoff-locks.json | FF790364997AF0614499AF969B385AB3C509E5BE80B54084BA29AB436873C254 |
| P producer.md | D2664910FB98422A2DF79F79A81C3DA04BD5FEC854D6D4D7A49FCD616D849E9C |
| P candidate.patch | 94FF0ACBF9DAEAB0C4D4998B292C3B0E612578ECF39D026AB5DB4D7B40F91DAB |
| P candidate-entities.tsv | 4DE21D7192E517FD3C8AEEC767EDEFE0C8EE08D23796FF699801A6C05893FC1F |
| P candidate-english-precedents.tsv | 6407B0FD189303874FE8E8DEAEE17BC8A6DB5251306EB88EEF033D23E064E387 |
| C handoff-locks.json | A7D96E0CCA20932417FD2734DCAF140557726B4B6277BB5BB15F7A4DD17491A6 |
| C counter-review.md | 85E00DD39E048F53C4809FE1BF80A1698DA5C5B3046F9D7D1AC9E0AE6816E199 |
| C verification-summary.json | 7EC71BEDDD65DC8A82C129EAC147801361F2709D96EFF4EECA7DF8FD8263CE44 |

采用理由和边界如下。

1. **五实体与最小代码修复采用。** ENT-0237／0272／0348／0491／0501 逐字节承接原五行，各只改变 status 与 description。patch 仅改 `validate_termbase`、`termbase_audit_markdown`、`command_doctor`；deprecated entity 经原字段、ID、枚举和已填首单元存在检查后，仅略过当前主形命中，历史 FK 映射保留，非 deprecated 实体仍严格核锚，deprecated TERM、alias 锚和 relation 证据原规则不变。这准确落实保史含义，未制造夜字特例、当前别名或第二 owner。报告 current 是 `status != deprecated`，不等于 approved 或本轮新获英语接受；原总计数键保留。

   C 按原 patch 在隔离副本得到 pipeline `3F246EB0983FD0F6D19B76A4A1421CE757FF9C27051F367E0D24B2697AAFAFFF`，strict `valid=true`；对照三组仍复现旧唯一首锚错误，故证明是代码与五行共同完成修复。24 个定向案例实际为 **22 个应拒绝例、2 个应通过例**，后者是另一历史主形及完整历史 alias FK；三种非退役状态的错锚均有明确首锚错误。原 26 警告保留，空首单元原本允许 unresolved 警告，不能宣称一律必填拒绝。这些实测与完整差分足够本兼容范围；未把 foundation_valid 当 strict，也不扩大为其它14 TERM的处置。

2. **三 ENPR 精确生命周期差分采用。** ENPR-000752／000948／001229 只从 verified 改为 deprecated，仍分别属于 NOM-000620／000813／001082；英语、来源、证据及风险正文全部保留，不转授活动目标。共享 SRC-M3-LOC-PINYIN、已 excluded 的 ENPR-000815／001196 均保留。C 用标准 loader、唯一 ID 校验及原 ENPR 完整 AST 分支执行这三行，before 三个退役 item 冲突、after 零冲突且退出 verified 专业计数，六个负例仍拒。我另核保存分支与候选标准 AST 相同。这足够证明本次历史退出的实际消费；不新增英语判断，也不代表整库 `validate_nomenclature` 或全量 M3 QA。

   采用 C 对 P 许可 false 的纠正：隔离 import 未完整绑定模块路径及定义时默认参数；同一原 helper 在根 B614 和完整绑定候选均 true。C 首轮“两处路径足够”的假设失败及随后仅续剩余检查均有原日志，未改受审载荷。该失败不构成候选代码缺陷或重开 M2 的依据；不采用 P 的 false 作为当前英语门禁结论，不倒改 P 原稿。

3. **历史去向及投影界限照原 A 继承。** 原有限 A `data/nomenclature/discovery/m3-retired-entities-20261007.adjudication.md`（`F0BE58BF69AA278FA3E5FBAAC7C82CD9E9C21CC4084428E3DE541313C8F901C8`）的真实 t/u/x 责任链、六项身份与披露限度均保留：620→530／ENT-0206，683→682／ENT-0271，813→514／ENT-0199，1052→431／ENT-0166，1082→969／ENT-0442，1729→878／ENT-0391。NOM-001729 无新 ENT；七 FORM-000409／000423／000533／000535／000536／000546／000547 及六活动目标不变。旧夜字仅保史，历史英语不自动转为目标 alias；尤其未再批准 ENT-0391 的旧英语或首见说明。原 A 当时的 rework-required 保留，此次裁定只闭合新载荷的两项返修。

   C 实算十二相关 M2 subject 不变、六目标 M3 不变；620／813／1082 的 M3 subject 因 ENPR status 按预期变化。正式合并须绑定本轮实际新载荷及真实 P/C/A，不能拿旧 subject 假签。M2 全局 projection F0CA 沿既有接受继承，未重算；M1 B571、M2 D82B、正式表及根 pipeline B614 均未改。本修复不改 M2 投影输入或算法；改变的是 termbase 的当前首锚适用范围及三条 M3 英语附件状态。主任务应在与在途正式候选相容的受控边界使用本锁，并完成原有适用 QA／受管接受手续；不为本次有限采用另设全库重跑关卡。

实际审读已完成：根规则、宿主摘入当前入口、返修短任务、原 A、本轮完整 P/C、三份载荷、P 检查结果、C 完整验证脚本及上述各项实测／投影记录、必要原代码。A 另做 34 个直接输入锁核对（33 个有既有锁，另锁宿主本份 prompt），精确行差分、当前相关行及 AST 一致性核对，全部通过；未运行新 pipeline、重算 subject 或开展第四轮身份／英语研究。根已核 C 的3107项引用全符按派工继承，本 A 不冒称再次全核；2959个 C 输入及其2956个运行时读取路径主要属标准函数传递锁核，不是文学重读。全部本范围未读位置已闭合；全量 M3 工作不在本份交付内。

本文、bounded-verification.json 与 handoff-locks.json 交付即冻结，本 job 随即停止。无安装、正式 receipt／subject／accepted 写入、试译、全文翻译或发布。
