# SU-000220：完整未冻结候选

作者 `/root/complete_su220_draft`；仅负责本单元。调度明确指定 `gpt-6-astra` / `xhigh`，这是调度证据，不冒充运行时内部模型自检。

**交付**：`SU-000220.json`，152 个非空目标段，P0001—P0152 与 T0001—T0152 顺序一一对应；标题 **Because His Surname Was Teng**。SHA256 `7E71961D7937BC553C1006BFC6772CCD00817BCC7B8F93E98E23EB7E9E476419`，54577 bytes。状态 draft、未冻结；144 段本次起草，八个已接受完整段原样接入。不是摘要、样章或整章接受结论。

## 本次真实阅读与依赖

路径均相对仓库。本人完整读过 AGENTS、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md`、translation-unit schema，以及指定的五项入口：

- `data/editorial/m5/local-20261025/su220/complete-draft/paused-work.md`；同 su220 下 `resumed/production-notes.md`。
- `data/nomenclature/batches/attempts/M5-local-naming-20261025/su220-six-addresses/chinese/adjudication/adjudication.md`；同六称形 `english/adjudication/adjudication.md`。
- 同 M5-local-naming 下 `su220-purple-palace/english/adjudication/adjudication.md`。

另完整实读六称形 `english/producer/english-proposals.jsonl`（SHA `0314642B5C496C45C16E1C8AEB9631510C4B8AA752D94AA0FACB23A73B91592C`）的六条提案、七个完整 actual uses、所有条件与未知；完整实读紫府同名提案原件（SHA `81E4C1F3F1607542C06321ED72303EA9F83C0DCF5C36F041AC9688E4E0E94AD0`）及四句载荷。六中文称形、七英语段及 P81 的既有接受照继承，不重裁，也不将旧作者已读算成本人已读。

**生成中文**：沿六称形 `chinese/producer/input-locks.json` 的原 path/SHA/bytes，通过现成 `_m2_domain_original_bytes` 核对以下保留原件，没有恢复旧 build：

| 领域原件 | SHA256 | bytes |
|---|---|---:|
| `data/source/history/zh-critical-B180D6461297.txt` | `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0` | 20375184 |
| `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` | `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD` | 80836528 |
| `data/source/history/source-units-8E0A7047DCB2.jsonl` | `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141` | 1370066 |

本人实读 P1—152，起草后逐段中英对回、连续英文顺读。单元 critical SHA `BDAB07FC112764B9B9558348E0938175DAA74DF89E200C12ED78EE6224369E16`；既有 `_current_critical_structure` / `_current_critical_unit` 另核单元边界、152 段和 manifest 一致。全文件 hash 校验不冒全书阅读。

**本单元称名／构式**：定点读当前 items/forms、entities/aliases/terms、NAME 及 CULTURE、PERSONS、0078、0080、ORGANIZATIONS、ARTIFACTS、MEASURES、WANGLIN、0079 的本章相关字段；未整读所有大包或全表。必要旧引用沿 `data/editorial/m5/local-20261025/su219-221/prior-draft/input-locks-SU220.json` 和同 su220 的 `resumed/input-locks.json`，不刷新原锁。退役字节经现成 `GitPinnedEditorialView` 明确取 commit `242df26b1efe6139c420bf3d34b7f1e602ccaccb`，原 path/SHA/bytes 不变。具体后继覆盖已实读：

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013/actual-use-current.jsonl`，SHA `5B508AECEC9011B1BEC792AA5B2D8F8EC3787519B8C7544C4531977BCCCA1F2D`，行 1246 `/current_projection/payload/payload_rows/68`：P113 条件称面。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-20261013/current-effective-representations.jsonl`，SHA `3967893AF32F5BED2F9F40F94C6AFB8BDCEBAACF5A19AC82D670CD48A8A1A996`：所需“煞星”完整条件段，取小写 **scourge**。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.cultural-20261022/current-assets/M3-N2N4-20261011-MEASURES.final-m2-20261015/actual-use-current.jsonl`，SHA `EE9DCFFD2F84E07795D0F4A30E0CDC91A54725FB4579677DFC282E8EC797336B`：行 22、1094 的 representation_contract、完整 shared_rules 1—8 与 P65 ke_followup。
- MEASURES 的 c1 旧 build 边缺席已报告根；随后两相关边均由现成读取器核原锁实读：`data/nomenclature/batches/attempts/M3-measures-20261007-complete/original-evidence/01a113fc-9183-7af0-a0ba-714c22fa900f/use-map.jsonl`（SHA `BEBDB6FC06602E99723FE63641850505BCEA4500BD275EB169DE3EF351489A8A`，458469 bytes，行 348—349，P85/P91）；同 original-evidence 下 `01a113fc-9185-7413-aa60-0d79ef6e1840/use-map.jsonl`（SHA `05F3638FDA11706FE319D8862D429B2F4BEF4282DF09DEB4A1FB921FCC6712A7`，135586 bytes，行 489—492，P3/P79/P80/P151）。六原行和同包 `producer.md` 共享构式 1—8 均完整读到。

上述构式遵循逐锚覆盖 > 完整段共享规则 > 旧行：时间用 **incense-span**；P85/P91 只半段时长；P65 取 **for long**；P80 保区域而不补半径、直径、各方向或轴向。三支实物香不混为时间单位。没有新工具、全包复制、外访、既有英文版或平台目录使用；不因全局 stale 重开 M1—M4。

## 八段继承与未消除的限制

P17、37、47、51、55、56、68、81 已逐字核同接受载荷。六称形保周姓、李伯非已证血亲、父亲与先祖区别、王虎未决昵称身份及翠儿自称声源；不补未知全名、世系或命名缘由。牌位不证王林已死或灵魂在场。

P81 不扩 Purple Palace 的精确身体位置，不将 azure qi、phantom image 和魂提前合一；P82、P88 才按原处点魂。无记忆、半炷香期限及 Tusi 的主观用途判断均保其范围；吞血、捕红芒与吞魂不合并机制。

仍保三处具体张力：P60 女子额头之后原“他天灵穴”译为 **his crown**，不暗改 her；P90 保原“400年前”的回溯时点，不改成四百年间；P113 **School of Heaven's Way** 只对应“天道宗”的条件称面，周边“天道门”仍 **Order of Heaven's Way**，既有 contextual identity conflict 未裁决。

P98 少年回溯不添未成年性细节、不改年龄，与当下成年场景分开；成人既存文本不一律概述。复仇灭族宣告、人物轻蔑和“姓藤”反复保原声源，不替作者美化。72 枚药、女子三枚、后人一生一枚、玉简仅三次及直系血脉条件分别保留；境界者与体内 Primordial Infant 区分；七目标及随后九十三目标不混入额外遇杀者。

## 自核与交付边界

本人对回修正了 P6 程度、P25 马前蹄动作、P39 chilling yin qi、P53 younger kin、P80 自称王林及 P127—128 scourge 等，交付 SHA 已含修订。现无技术读取阻点；上列源文张力和未知未假报清除。

现成 `validate_translation_units(..., formal_entry_authorized=False, validation_only=True)` 通过：152/152 覆盖、152 非空、0 errors、0 warnings；JSON schema、152 源段 hash、八接受段逐字核验均通过。仅在系统临时目录生成校验所需单行 candidate-only status fixture，随后自动删除，未触碰正式台账；返回 entry_authorized=false、production_authorized=false，不据此宣称生产准入或独立文学接受。

只交仓库外候选和本说明，未改不可变源、正式译稿、台账、receipt 或 Git。根为唯一安装出口；安放后待本人确认准确输出再冻结。独立 C/A 和整章接受尚未发生。
