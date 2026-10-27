# M3 最终表交接定位

**状态：只读机械定位，未形成候选表、正式写入或文学接受。** 不发收据、不改代码、不做全表 QA，也不重做既有文学研究。下述计数限定于锁定的 FB 组合与其明示输入。

## 基底与可复用载荷

- FB 组合基底：`build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/`。`candidate-combination/output-locks.json` SHA-256 为 `4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB`。FB 的交接及 reconciliation、FD 独立机械核验报告均按派单摘要匹配。FD 只证明其报告明列的文件锁、差分和机械字段；不替代 P/C/A。
- 现行 `AGENTS.md` SHA-256 与 FD 报告一致：`94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1`。M2 当前快照仍 stale；FJ 的完成态 subject 补充尚不构成后继快照接受。本交接不计算或填入未来 M2 哈希。
- FB 可直接作为唯一候选组合出口的机械输入：1,236 条本地 owner 行；1,232 个暂定 owner ID（ENT-1012–1557 共546，TERM-1310–1995 共686）；4个类别接口仍无标准 ID；24个英语字段仍按 hold 留空。EY03 对固定 TERM-0789–1309 的652项字段差分已入稿（520 pinyin、132 category），唯 TERM-1284/pinyin 仍空；FA 的626项空栏 pinyin 补值及126项既有值保持原样。固定 REND-004349–006969 的2,621个映射未重派。上述新 owner 行仍是 provisional。
- `materialization/owner-english-field-holds.jsonl`、owner preparation sources、`producer-row-association-screen` 及三份当前主选面保留了实际值、来源哈希和限制，可供唯一出口按锁定输入消费；不得将主选投影当成正式 N2–N4 表或接受收据。`NOM-003359`–`NOM-003395` 的37个保留组织 ID 已出现在主选投影中，但未新增进 `nomenclature/items.tsv`；主选面的 `selection_state` 将其记为英语 P/C/A 已完成、待 current M2 binding，这个锁定状态可沿用核对，不能代替当前版本绑定和标准表链接。
- FG 的 `reading-notes.md` 与 `pinyin-field-delta.tsv` 未并入 FB，也未过真正 P/C/A：NOM-002131/TERM-1539「八爪刀兽」建议 `ba zhua dao shou`，保留 `ba zhao dao shou`；NOM-003310/TERM-1981「湮空炼星」建议 `yin kong lian xing`，保留 `yan kong lian xing`；NOM-003284/TERM-1284「千金散去还复来」建议 `qian jin san qu huan fu lai`，保留 `qian jin san qu hai fu lai`。三项都只是 draft-unaccepted，须由后续真实文学生产者确认，不能由本机械交接替选。

## 标准表契约缺口

1. **完整中文对象集尚未落表。** 当前 `data/nomenclature/items.tsv` 有3,338行：3,318 active、20 retired。FB 主选投影 `nomenclature/english-main-selections.tsv` 有3,355个 item 行，其中恰含那37个保留组织 ID；因此“3,355 active / 20 retired”是应交接的目标范围，不是当前标准 `items.tsv` 已覆盖的事实。唯一出口须以受治理的中文输入补齐37行及其适用链接，再以完整3,355 active对象和20条retired历史行重算相关 subject；不得从主选表反造中文身份或自行填字段。
2. **18个标签不是标准 M3 dossier package。** FB 主选投影 `package` 字段的18组计数为：`0078=18, 0079=94, 0080=280, abilities=171, allusions=174, artifacts=316, culture=206, formations=78, materials=146, measures=18, organizations=248, other=129, persons=199, places=369, species=106, techniques=445, titles=343, wanglin=15`（合计3,355）。它们是现有选择/用法分组，可供构造成员映射；标准 M3 package 必须由 `dossiers.tsv` 的 `stage=M3`、`research_batch_id` 声明。当前锁定表中1,526条 M3 dossier 全为 `superseded`，只留77个历史 package ID，0个有效 M3 package。完成时须让全部3,355 active对象恰好归属一个有效 package；18个分组标签本身不等于已落下的 M3 package ID 或三任务收据链。
3. **英语及 NAME 状态是可追溯输入，不是当前接受证明。** FB candidate 表现状：

   | 表 | 行数及状态 | 交接解释 |
   |---|---|---|
   | `english-precedents.tsv` | 2,170：995 verified、1,169 excluded、6 deprecated | 保留 source/locator 与范围；不得借本任务新增研究，后续只按当前 M2/M3 subject 和适用链消费。 |
   | `rendering-candidates.tsv` | 6,331：18 approved、1,682 shortlisted、2,706 proposed、1,925 rejected | 保留既有状态；候选值不自动成为正式主选。 |
   | `name-analysis.tsv`（NAME） | 1,296：18 approved、273 reviewed、481 proposed、524 superseded | 现有结构和建议可追溯；最终名字仍须满足适用的独立审裁与链接。 |
   | `dossiers.tsv` | 8,008：M2 6,482（3,296 accepted、3,186 superseded）；M3 1,526 全 superseded | 表内没有有效 M3 package 链；历史锁稿是否可继承只按其实际有效版本和范围判断，不因本表缺链自动重做或自动接受。 |

4. **termbase 已有固定值与暂定增量须分层。** FB candidate 有1,460 entities（748 approved、546 provisional、161 freeze-candidate、5 deprecated）及1,995 terms（746 approved、1,235 provisional、14 deprecated）；本轮新加的546/686 ID 行分别是 ENT/TERM 暂定区间。aliases 22、relations 5、term-variants 1沿用原表。`term-status-representation-proposal.tsv` 的28项生命周期提案、FGS 的 `source_kind` 提案及 ENT-0348 的 `first_source_unit`/`notes` 退休提案均未写入正式行；它们仍待实际 P/C/A 处置。

## 用法与既有映射定位

- `materialization/m3-package-membership.tsv` 和 `effective-use-source-index.tsv` 各有3,318个现有 active item 行，带 package 标签、英语主选/locator/source hash、effective A 路径与哈希、局部 overlay、M2 dossier 链接或用法 payload 路径。前者状态明示为 candidate materialization，不是正式 M3 接受。
- `rendering-linkage.tsv` 覆盖3,318行：727行已有 rendering ID，2,591行仍在 linkage gaps。此映射可用来定位已有记录，不能据缺项推定文学证据缺失。
- 用法索引的 `explicit_projection_row_count` 按 item 加总为12,250；这不是跨 item 去重后的原文使用数。0079 子集 `0079-actual-use-projection.jsonl` 覆盖94个 item，按 `(source_unit_id, paragraph_id, span_start, span_end)` 去重为9,666条段落/span记录；其中9,239条标为 literal scan only、127条 focal-anchor context、297条 exact indexed range 内已读命中、3条 substring 排除。该子集不是全书核准用法普查。不得把43,723条聚合记录写成43,723个唯一原文用法；本交接未宣称全书唯一用法总数。
- 固定 TERM/REND 映射和三份主选面的1,232个新增 owner ID 已由 FB/FD 按锁定范围核过。4个类别接口 NOM-000929、NOM-001934、NOM-002134、NOM-002989 仍保留完整草稿、标准类别与 ID 空白。24个英语字段 hold、7项多构式边界（部分重叠）及上述四个类别接口都是原稿的实际保留条件。
- nickname 的现有表示枚举只允许 person/author/manifestation/ancient-god；它只是待 P/C/A 决定的表示契约，不能把动物个体强判为 person。现行 approved `english_form` 契约要求 Latin 字母，因此纯数字 `4876` 与该格式约束冲突；须服从真实 P/C/A 的表示裁定，不得无条件加 `No.`。全表尚未完成也不等于文学证据缺失。

## 下一次标准计算入口与顺序

`data/nomenclature/schema.md` 的 M3 N2–N4 package contract 与 promotion invariants，配合 `scripts/novel_pipeline.py` 中既有入口：`m3_n2n4_batches()`、`m3_n2n4_batch_input_manifest_sha256()`、`m3_n2n4_batch_subject_sha256()`。前者只从有效 M3 dossier 的 `research_batch_id` 取成员；输入 manifest 绑定已 captured 的 M2 snapshot hash、Chinese projection hash及各成员 M2 item subject；M3 subject再绑定 lifecycle/research status、source metadata、英语行和精确 termbase promotion projection。当前 M2 stale 时不能据 FJ 补充制造未来 hash 或当前 M3 subject。

待后继 M2 独立接受后，唯一出口再以完整3,355 active中文对象、真实18组成员映射、锁定 P/C/A 实值与适用的FG裁定生成最终候选；文学件逐包走真实且互异的 producer→counter-reviewer→adjudicator。正式推广仍由既有 `m3-assemble` 一次提交完整 `nomenclature/`、`termbase/`、`research/sources.tsv` 和全套 package receipts；PROJECT receipt、snapshot capture 在其后。本交接本身不启动这些步骤，也不赋予任何输入接受状态。
