# M1 三处单字修订生产交接

本次完整生产候选已备齐，可交另一真实任务独立反审；尚未接受或安装。真实P为 `01a1109f-db65-7b52-b0f2-79b38596b972`，取本job `stdout.jsonl` 首条 `thread.started`，上下文为 `full-context`。只生产本次M1前件，不代签C/A，不改变已接受阶段。

## 三处中文理由与最小影响

| 锚点／底本行 | 唯一改字 | 中文理由与保留边界 |
|---|---|---|
| SU-000169-P0097／9017 | 化身后期 → 化神后期 | 六欲魔君观察气息，继以“距离婴变……只差一步”及“这等修为”，指境阶而非化身。保观察者、惊疑与未到婴变。P0099立刻否定“婴变丹”的猜测，故不以服丹作为已证事实。 |
| SU-000289-P0026／17889 | 化身中期 → 化神中期 | 同段“成功化神后”、孙雷“修为”及失黑珠后降至元婴构成明确的境阶连续关系。保“没了此珠……便会”的条件和“日后成就第二元神”的将来意义。 |
| SU-000298-P0025／18517 | 婴便期 → 婴变期 | 同段前一个“婴变期修士”与后一个“每一个……修士”同类回指，前段另写婴变中期。保中年男子的自信及未见此人的反差，不升为旁白保证。 |

实际新读35段：169的P0089—P0104、289的P0021—P0029、298的P0020—P0029。三段完整原文／候选及单字符位置在 `data/alignment/carryover/m3-local-three-20261006/exact-diff.json`，邻文在同目录 `local-context.json`。完整中文论证与继承理由在 `inheritance.md`，由每份生产JSON单向锁定。鼎期、突破结期和其余字没有本次修订。

实际读取指定0079 A全文和锁P/C中的中文请求；核其确切锁。机械前件handoff `CF17B4F7CD448FD981AB5E2030B02E246BE100266426F1E3DDC8ACA50462F07D` 的说明、patch候选、试算和组合差分M1部分已完整读取，声明的全部输入／输出锁实核相符。其投影是机械前件，本稿另承担以上中文判断。当前已接受M1共同C/A的责任、处置和限制用于继承；没有递归重读早期全文历史。

## 已接受范围的精确继承

当前182批／2093个scope的546条真实P/C/A收据及锁稿均以现行标准函数核验：收据身份互异、链边、输出hash、scope subject、批subject、当前manifest全部相符。它们仍是原链责任。本轮保留2090个未变scope的完整受治理载荷；现行notes中的历史“Read”不改署本P。三个实变scope也继承既有全文判断和原校改，只加本次一字与对应issue、局部说明。57个 `unresolvable` scope和全部原 `unresolved-source-condition` 关系逐字段保全，不把它们改为已解决。

全部182批manifest变化来自三份全局表增加三条；typo-candidates字节不变。源文及治理subject真正变化的只有SU-000169、289、298，对应M1-V03-04、M1-V04-09、M1-V04-10。六个相邻scope仅有manifest邻接hash变化：168、170、288、290、297、299；它们的受治理载荷不变。这九个scope输入的逐字段差分已列出，不扩成全书重读。

每批精确继承文件在 `data/alignment/carryover/m3-local-three-20261006/batches/<batch>.json`，保原三份完整收据、原subject、原P路径和本次scope去向；同目录 `accepted-receipts.tsv` 是现行546行的原字段摘录，不是新发行收据。`input-locks.json` 实锁776份直接输入；未据锁定声称全文阅读这些文件。`.before.json` 是本次按现行源重算的前态manifest，不冒充早年输入正文。

## 完整候选与实际核验

本job `data/editorial/patches.json`、`issues.tsv`、`issue-scopes.tsv` 是完整拟安装表，各仅增三条；原patch记录及两张TSV的原字节前缀保持。`typo-candidates.tsv` 为原字节参照。patch共400→403条，标准实际应用388→391条。每条新patch绑定不可变底本hash、物理行、确切词串及一次命中。候选中的 `approved`／`repair-applied` 是待C/A后安装的目标状态，用于标准投影，不是本P宣布接受。

直接调用未改的当前 `scripts/novel_pipeline.py`，锁为 `B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`。先读根前态，再仅在本进程将模块ROOT重定位为本job，调用原补丁验证、应用、分段、scope、batch、manifest和subject函数。未改代码、验证器或配置，未造局部锁协议。生成程序在 `build/prepare_candidate.py`；它拒绝对已有handoff的冻结目录重写。本次输入、数据生成步骤和生产时间均已保留，供后继在获授权隔离环境复算；脚本保本次身份断言，不是后继任务自动代签本P的入口。

候选critical在 `build/zh-critical.candidate.txt`，由标准应用及CRLF序列化生成：

- 前态：`D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`
- 候选：`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`

恰3个段落各改变1个字符，其余120704份段落记录（含10个前置段）逐字段相同；段ID、diplomatic、源行、题头、边界、卷归属和标准批划分不变。原四全局表及候选锁见 `exact-diff.json`，各批全部前后manifest见 `manifests/`，采用与标准canonical hash相同的紧凑UTF-8字节。

182份实际生产JSON位于 `data/alignment/batches/<batch>.m3-local-three-20261006.production.json`，完整绑定各scope的目标状态、issue、notes、源hash、scope subject及批subject。`batch-index.json` 给标准顺序及确切锁。`governed-scope-payloads.jsonl` 给2093份待装配载荷，治理指针不进入subject。每批生产内容均为本P确认的表示，后续机械不得补中文判断或更换notes。

真实P收据候选为 `data/alignment/carryover/m3-local-three-20261006/producer-receipts.candidate.tsv`，标准顺序使用 `RCP-20261006-1001`—`1182`。182行均已具真实身份和非空P输出锁；标准receipt校验通过，接受链数量为0。它们尚未进入正式registry。未创建本轮C/A工件、身份或收据。预留2001—2182、3001—3182只供后继真实任务按相同批序使用。

实际核验记录在 `build/pipeline-trial.json`。未运行本轮完整三任务链校验、`validate_chinese_alignment`完整接受验证、`m1-assemble`、全库入口或M2/M3验证，未将缺C/A的候选包装为通过接受。保护核对覆盖2515份根输入及既有工件，实际前后字节相同，详见 `build/protected-before.json`、`protected-after.json`；其中包含底本、当前定本、gate、M2 snapshot、registry及全部registry所指向的既有输出。

## 交根及后继独立C

本轮C应审这里冻结的完整P、三个实际改字、2090份未变载荷的精确继承和182份实际manifest／subject；C的意见由该真实任务负责。本稿不预填建议、不生成C/A。受审输入以 `handoff-locks.json` 为准，所有 `data/` 路径相对本job候选根解析；其中直接前件的路径按 `input-locks.json` 声明相对仓库根解析。

根在真实C/A完成后，按相同相对路径原字节归档P及共同材料，核当前四输入、底本、registry与受审前态无漂移，再按既有生命周期处置旧链。标准m1-assemble要求每批恰有一条当前accepted A；不能同时保留两个活跃accepted链。旧行的身份、输入、输出和边不改写，新链按本轮真实P/C/A追加。正式 `zh-review.tsv` 由标准assembler产生，不由本job填入未来C/A指针。候选三表只由根在受控合入中替换；同一受审字节的生成定本和最终QA随后按现行契约完成。任何文学或输入实变须显式返回受影响链，不由机械静默改稿。

M2两forms、唯一段落锚／引文及版本衔接仍是机械前件所述后续依赖，本任务不生成其候选，不重开M2、TP/N0，也不声称M3完成。无外研、英文候选、发布、推送或其它任务派工。冻结后停止。
