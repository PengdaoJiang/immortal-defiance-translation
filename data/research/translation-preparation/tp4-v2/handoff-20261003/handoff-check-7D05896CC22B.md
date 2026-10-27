# TP4 v2 → M2/M3 交接核对

核查日期：2026-10-03。范围限于冻结身份、568 条来源处置的映射完整性，以及现有阶段入口。继承 TP 已记录的同版保义核对；不重跑 TP3、不复审 427 条文学判断。本稿是交接检查，不构成 owner 签署或正式 accepted。

## 输入与源版本

| 对象 | SHA256 | 核对 |
| --- | --- | --- |
| docs/research/translation-preparation/tp4-materials-v2.md | 2D6E648355D54C5C0E4A5FCBD32E350E6BFD27077868D9CB48089AED1CCF71E6 | 与任务声明一致 |
| build/translation-preparation/tp4-v2/materials-v2.json | 63F8DE753FA0C0A5712690B37E68D6F939BDC94499AC5735198A8FC1319C5805 | 与任务声明一致 |
| docs/research/translation-preparation/tp4-outcome-v2-20261003.md | 1F8D6FADB5EA9486B32C602D08FBD4151C560FEC289FC50726FABE4ACFBDD7D0 | 本次读取版本 |
| 当前 build/zh-critical.txt | AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46 | 当前定本 |
| TP 固定研究快照 [historical staging]/data/source/zh-critical.snapshot.txt | AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46 | 与当前定本相同 |

scripts/research/translation-preparation/source_read.py 将 SNAPSHOT 固定指向上述研究快照；它不会随项目定本的后续修订自动更新。

## 427 条材料与 568 条处置

- JSON 有 427 个唯一材料 ID；Markdown 有 427 个 TP-### 标题，ID 与标题逐条一致。
- 映射记录为 568 条：535 条 retained、33 条普通处置。568 个 (source_id, source_label) 组合唯一；556 条有 source_id，另 12 条以各自唯一的 source_label 识别，均有具体整合稿入口。94 个不同 decision.path 文件均存在且 SHA 与映射锁一致。
- 所有 535 条保留映射都有有效材料去向；427 条材料各自至少有一个保留来源。33 条普通处置均无 final_entry_ids，没有被升格。7 条保留来源按原记录分流到两个材料项；例如 B008-C05 → TP-001/TP-038、B054-N02 → TP-138/TP-348。映射导出的来源 ID 集与每个材料项内的 source_ids 逐项一致，无悬空来源或错挂。
- JSON 的 packaging_repair_selfcheck 记录 entry_bodies_unchanged=true、source_mappings_unchanged=true；仅 TP-348 的包装记录改变，body_changes=0，Markdown 可由绑定的两处修补重现。沿既有核对继承，不重审其余材料。

## M2/M3 与后阶段去向

按材料 search_names 对现有 data/nomenclature/items.tsv 与 forms.tsv 作精确表层字符串交叉：1492 个词串中 357 个有精确入口；235 条材料至少命中一项，192 条未命中任何精确表层。命中只提供查找入口，不表示语义或 N1 已接受，也不表示同一材料中的其他词串已承接。例：

- TP-002 石珠 → NOM-000039
- TP-004 霹雳弹 → FORM-000180 → NOM-001781
- TP-006 凝气期 → NOM-000053；灵动期 → FORM-000179 → NOM-000053
- TP-014 修魔盆地／修魔盘地 → FORM-000207／FORM-000208 → NOM-000212

现存 135 条 M2 seed obligation 共含 115 个不同中文表层，均能在旧 items/forms 找到精确入口；其中 46 个表层也出现在 TP search_names。这是可继承的定位证据，不替代当前源版本下的 N0/N1 接受。

另有部分命中的材料包含未命中的竞争表层，不能因其中一个表层已有入口就视作整项承接：

- TP-052 展白 → NOM-001901；展空无精确入口。
- TP-062 坤晶岩 → NOM-000469；昆晶石无精确入口。
- TP-401 龙鬼 → NOM-001432；龟鬼同音及玄武误联说明无精确入口。
- TP-406 上道玄 → NOM-001422；上玄道无精确入口。
- TP-407 速神诀 → NOM-001388；速神决无精确入口。

**须由主任务在全量 N0/N1 中局部判定的精确候选入口**：以下 TP 条目的 search_names 在本次对照中均无精确 items/forms 命中；仅作定位提示，不能据此断言对象漏盘，也不能自动立为新条目。

- 名称、器物、功法或源字疑点：TP-007 藤刑森／藤邢森；TP-017 假丹／真内丹／地丹／天丹／元丹／荒兽元神；TP-053 冯玉山／孙玉山；TP-057 廖凡的铜钟／铜种／此种；TP-085 燿金果／金灵根；TP-094 十崩战意／十崩拳意；TP-112 五府／四虚一实／四令；TP-178 灭神矛／灭神印；TP-184 白阳木／白杨木；TP-206 火灵／火龙灵／火灵龙。
- 可能影响中文文化背景判定：TP-001 大道无情／斩断凡尘；TP-101 天妖城等称名及“天地玄黄宇宙洪荒”；TP-230 “生为人杰死亦鬼雄”；TP-412 神圣／妖圣／魔圣及道古称号。

当前 M2 控制快照 data/editorial/m2-chinese-nomenclature-snapshot.json 状态为 stale，锁定 SHA 852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835，与当前定本 AF047… 不同；该快照记 2,093 个范围、1,526 个项目。data/nomenclature/manifest.json 同样锁在 852B…，自身说明其是待三任务链确认的 repair candidate。虽 dossiers.tsv 有 1,970 条 M2 accepted 记录，控制快照仍 stale，不能据这些行宣称当前 M2 已通过。表中 1,526 条 M3 dossier 全为 superseded；当前没有可继承为有效的 M3 接受链。旧候选召回报告也锁在 852B…，其 raw 候选均标 unreviewed，只可作发现线索。

TP 中非名物的声源、意象、节奏、呼应及局部文学提示继续留在 TP 材料，供获准的后阶段按需使用；不转成 M2/N1 条目。普通来源处置仍按普通来源保留。

## 后续正式源修订时的局部迁移

若 M1 获准的修订改变正式中文定本：在 data/editorial/patches.json 以基线哈希及精确锚点记录，并通过 scripts/novel_pipeline.py build 生成新 build/zh-critical.txt；按改动段落 ID 对照材料 JSON 中的 explicit_su_anchors、first_anchor，仅重读并迁移受影响的 TP 判断。无实质影响的锁稿沿现有同版证据继承；实质变化则更新受影响判断和依赖，并让关联 M2 项目／快照按现有链重审。source_read.py 仍读固定 TP 快照，不能拿它冒充新定本；不以单换 hash 代替内容迁移。M2 与 M3 的有效接受状态仍分别取决于各自的完整覆盖和独立审理。
