# staging 退役审计

- 审计日期：2026-08-27
- 审计范围：`data/nomenclature/staging/`、`data/editorial/staging/`
- 审计性质：只读盘点与 canonical coverage 复核；除本报告外未修改、迁移或删除任何文件
- 结论：两个 staging 目录已经形成一次性生成器、候选树、receipt candidate 和缓存的混合堆积。绝大部分可以退役，但必须先迁出 26 个仍有历史价值的文件，并等 M3 完整性复核锁定自动裁定生成器的证据。

## 1. 总量与分类

两个目录合计 103 个文件、24,152,290 bytes，全部为 Git 未跟踪文件。

| 分类 | 文件数 | bytes | 处置 |
|---|---:|---:|---|
| 7 个 Python 一次性生成/审计脚本 | 7 | 319,030 | 完整性复核取证结束后删除，不迁为活跃代码 |
| `__pycache__` / `.pyc` | 7 | 326,545 | 可直接删除 |
| receipt candidate / registry 副本 | 13 | 2,284,197 | 清除流水线默认引用后删除 |
| 与当前 canonical byte-identical 的 M3 数据副本 | 20 | 11,827,588 | 删除 |
| 其他候选树、hash、自审、finalization 等中间物 | 30 | 8,604,625 | 删除 |
| 应保留或迁入 history 的判断/返工证据 | 26 | 790,305 | 先迁移，后清空 staging |
| **合计** | **103** | **24,152,290** | 迁移 26 个文件后可从 staging 删除 77 个文件、23,361,985 bytes |

## 2. 引用关系

仓库外部对这些 staging 文件的真实引用只有三类：

1. `scripts/novel_pipeline.py` 的 `M3_CANDIDATE_ROOT`、`M3_CONSOLIDATED_RECEIPTS_PATH`、`M4_CONSOLIDATED_RECEIPTS_PATH` 及相应 CLI 默认值仍指向 staging。删除前应移除这些默认依赖，或要求调用者显式提供一次性 candidate；通用 `receipts-assemble --candidate` 已足以承接历史 receipt 合并。
2. `data/editorial/m3-adjudication-integrity.producer.md` 正在以 `data/nomenclature/staging/m3-adjudication-synthesis.py` 作为“counter accepted 即自动写 accepted adjudication”的缺陷证据。该脚本不能早于独立 counter-review 和 adjudication 的证据锁定而删除。
3. `tests/test_nomenclature.py` 中的 staging 路径是测试夹具示例，不依赖这些实体文件。

未发现正式 dossier、receipt output path、构建产物或其他生产命令依赖 `m2-triad-gap-repair/` 实体目录。两个 staging 目录均未纳入 Git，因此直接删除不可通过 Git 恢复。

## 3. canonical coverage 证据

### 3.1 M3 canonical 数据与 receipt

- `m3-candidate/` 中 20 个 nomenclature / research / termbase 数据文件与当前正式文件逐字节一致，共 11,827,588 bytes。涵盖 11 个 `data/nomenclature/` 文件、`data/research/sources.tsv` 和 8 个 `data/termbase/` 文件。
- 13 个 receipt TSV 共重复 4,912 个 receipt row 实例。4,912/4,912 的 `receipt_id`、task、role、stage、scope、input/output hash、output path、review edge 和 context policy 均已存在于 `data/governance/task-receipts.tsv`；4,909 行全字段一致。仅 `task-receipts.batch-interim.tsv` 中 3 行保留 PROJECT 合并前的 lifecycle/notes，最终 `assembly-candidate/task-receipts.tsv` 的 1,422 行则 1,422/1,422 全字段一致。
- 81 个 `SELECTED_OVERRIDES` 与正式 `data/nomenclature/rendering-candidates.tsv` 的 81 个 approved form 逐项一致；81 条 `OVERRIDE_RATIONALES` 也 81/81 原文存在于各 approved row 的 `notes`，并重复进入正式 M3 producer/counter dossiers。
- 30 条 replacement-M2 family control、30 条 chronology、30 条 duplicate-owner note、27 条 special syntax shape、17 组 owner-resolved/focused anchor 判断都能在正式 discovery、rendering rows 或 `data/nomenclature/batches/M3-N2N4-*.producer/counter-review.json` 中找到原文或结构化落点。
- 7 个 `SPECIAL_OWNER_DIRECT` 全部与正式 `items.tsv` 的 canonical owner 一致；6 个 `SPECIAL_SHARE_BASE` 全部与其 base item 共享相同正式 owner。

### 3.2 语法选择

- `m3-system-grammar-fix.py` 与 `m3-producer-synthesis.py` 的 plural 分组完全一致：A-only 27、B-only 47、overlap 15，合计 89。
- 正式 `data/nomenclature/discovery/m3-system-rendering-production-v1.jsonl` 对这 89 项全部保留 `grammar_correction_audit`。
- 40 个 `HEAD_PLURALS` 的实际复数形式 40/40 原文存在于正式 discovery；49 个 invariant 项保留正式 citation-level invariant 判断。
- 12 个 attributive 项全部保留 `grammar_correction_audit`，其中 8 个有独立 attributive form，4 个明确写明没有独立 attributive。12 个实际选择 12/12 原文存在于正式 discovery。
- plural 与 attributive 合并后影响 95 个唯一 item；没有只存在 Python 中而未迁出的语法选择。

### 3.3 M2 repair 正面决定

- `repair-spec.json` 的 28 个新增 item 中 338 个长度至少 4 的结构/义界/证据字符串，338/338 可在当前正式 nomenclature、正式 discovery 或正式 batch dossiers 中找到原文。
- 15 个既有 item 更新中的 190 个同类字符串，190/190 已正式落地。
- 26 个新增 form 的 item、表层、relation、anchor、notes 全部已正式落地；23 条 scope rationale 和 3 条 N0 scope review 也全部已有正式落点。
- 当前正式 M2 snapshot 锁定 1,526-item Chinese projection。M2 candidate 与当前 TSV 不再 byte-identical，是因为 M3 后续加入了英文命名与 owner promotion；这不是遗漏证据。

### 3.4 coverage 不等于文学认可

本节只证明 staging 决定是否已迁出，不能证明决定本身正确。当前 M3 完整性复核已经发现错误的 N4 backcheck owner 和需重开的 owner/variant 问题；删除生成器不能替代重新 producer → counter-reviewer → adjudicator。

## 4. 七个 Python 脚本逐项结论

| 脚本 | 行数 | bytes | SHA-256 | 独有文学决定 | 处置 |
|---|---:|---:|---|---|---|
| `m3-producer-synthesis.py` | 3,337 | 201,496 | `547289178B96094C9D2C1DB0BBFD511F3171EB765A3671BF714D9BAE5A05689E` | 81 定名、81 理由、语法、owner 和锚判断均已正式落地；31 条 cross-audit resolution 的简明映射仅在 staging report 保留 | 先迁 31 条 resolution，再删除 |
| `m3-adjudication-synthesis.py` | 418 | 18,362 | `0BA655FBDF292F9D6634A39A343166E835C4A214B6D5332DC784421829E2F9B2` | 没有独立裁定；代码把 `counter recommendation == accepted` 机械转写为 accepted adjudication | M3 完整性链取证完成后删除；不得保留为裁定权威 |
| `m3-system-grammar-fix.py` | 232 | 12,521 | `35EB50D0E2A1C1FA7C78ADCBE88B8955A1D6495645BAA7B529C4AFE1E824E5AC` | 89 plural / 12 attributive 已全部进入正式 discovery | 删除 |
| `m2-triad-gap-repair/build_candidate.py` | 934 | 40,394 | `4F17329186CB5ABDCC15DC9D90AD12E1BAD314202630402991C9616B18B8A835` | 正面决定已正式落地；8 条负面 owner 决定和 1 条迁移理由在输入 spec/report 中而非代码中 | 先迁 spec/report 决定，再删除 |
| `m2-triad-gap-repair/audit_candidate.py` | 451 | 18,573 | `5B351E6ABE64E5BF1A97F9513490F14A597245455188ACD83EF290FB53F203F4` | 无；只生成结构、自审、hash 事实 | 删除 |
| `m2-triad-gap-repair/adjudicate_batches.py` | 399 | 17,474 | `041C2FE5169A7EA1B31109F2511FEFB417098AAD193168A4A72EA426178E9DBE` | 无独立裁定；同样以 recommendation 一致性批量生成 accepted rationale | 完整性治理处置后删除，不作为文学判断来源 |
| `m2-triad-gap-repair/finalize_project.py` | 237 | 10,210 | `9C456075BE6D6551664BC6D085C3D39409BB8CB6750BDCAE4BC4A5CD0EA356BD` | PROJECT 文本已存在正式 dossier；脚本没有应继续执行的独有判断 | 完整性治理处置后删除 |

## 5. 必须先迁出的 8 条负面 owner 决定与 1 条迁移理由

建议创建一个简短、可读、非可执行的 canonical discovery：

`data/nomenclature/discovery/m2-triad-gap-repair-negative-decisions-v1.md`

同时把原始 `repair-spec.json` 和 `candidate/producer-report.json` 原字节移到：

`data/editorial/history/m2-triad-gap-repair-20260826/`

下列每项都应在新 Markdown 中获得同名 anchor；在此之前不要删除源文件。

| 稳定表层/ID | 决定 | 源 JSON pointer | 建议目标 anchor |
|---|---|---|---|
| `三香／三根苍香` | `upper-level-description-not-owner`：由苍香上位类与三根成员完整表达，不另造第四集合 owner。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/0` | `m2-triad-gap-repair-negative-decisions-v1.md#三香三根苍香` |
| `天地人三方之幻界` | `descriptive-collective-not-owner`：由人方界、地方界、天方界三成员及少帝试炼制度表达。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/1` | `m2-triad-gap-repair-negative-decisions-v1.md#天地人三方之幻界` |
| `混沌不灭雷` | `derived-manifestation-not-new-owner-in-this-repair`：仪式中由不灭圣雷分化／降临的临时形态；本轮不扩大为稳定独立 owner。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/2` | `m2-triad-gap-repair-negative-decisions-v1.md#混沌不灭雷` |
| `天牛穴` | `bounded-member-form`：挂 `NOM-001514`，但单穴成员与七穴整体不可互换。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/3` | `m2-triad-gap-repair-negative-decisions-v1.md#天牛穴` |
| `七彩第一变／第二变／第三变` | `structured-stage-forms`：挂 `NOM-001361` 七彩三变，不另立三个术法 owner。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/4` | `m2-triad-gap-repair-negative-decisions-v1.md#七彩三变阶段表层` |
| `念雷` | `abbreviation`：挂 `NOM-001102` 灵念之雷；更早“想念雷蛙”是跨词假命中。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/5` | `m2-triad-gap-repair-negative-decisions-v1.md#念雷` |
| `乾坤道` | `existing-owner-confirmed-no-m2-change`：`NOM-001387` 既有 organization 与锚正确；只在 M3 family 关联武封大天尊。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/6` | `m2-triad-gap-repair-negative-decisions-v1.md#乾坤道` |
| `初之规则` | `existing-owner-confirmed-no-m2-change`：`NOM-001919` 既有本书义保留，不纳入 repair。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/excluded_candidates/7` | `m2-triad-gap-repair-negative-decisions-v1.md#初之规则` |
| `NOM-000892` | owner scope 从 `SU-001003` 迁至 `SU-001004`：canonical 由标题异写“梵天”迁到正文稳定表层“焚天”。 | `data/nomenclature/staging/m2-triad-gap-repair/repair-spec.json#/n0_owner_moves/0` | `m2-triad-gap-repair-negative-decisions-v1.md#NOM-000892` |

`candidate/producer-report.json#/excluded_candidates/0..7` 是前 8 条的第二份完整副本，可作为迁移后的原始 provenance；不需要继续留在 staging。

## 6. 必须先迁出的 31 条 cross-audit resolution

正式 `m3-cross-package-family-audit-v1.jsonl/.md` 记录了 31 个 finding，但下面这些“producer 如何处置 finding”的简明映射仅存在于 staging Python 和 `producer-synthesis-report.json`。建议：

1. 创建 `data/nomenclature/discovery/m3-cross-package-family-resolutions-v1.md`，每条以 `M3XFA-*` 为 anchor；
2. 把原始 `m3-candidate/producer-synthesis-report.json` 移到 `data/editorial/history/m3-producer-synthesis-20260827/producer-synthesis-report.json`；
3. 新 Markdown 明确说明这些是 producer resolution，不是独立 counter 或 adjudication。

| ID | resolution | 源 JSON pointer | 建议目标 anchor |
|---|---|---|---|
| `M3XFA-0001` | Ancient God 在 `NOM-000731/000784/001070` 保持 open compound；以 1,526-item union 重建全 family。 | `producer-synthesis-report.json#/cross_package_audit_consumption/producer_resolutions/M3XFA-0001` | `m3-cross-package-family-resolutions-v1.md#M3XFA-0001` |
| `M3XFA-0002` | Thunder Immortal 在 `NOM-000662/001099` 及 envoy、formation、hall、rank、order family 保持 open compound。 | `.../producer_resolutions/M3XFA-0002` | `...md#M3XFA-0002` |
| `M3XFA-0003` | `NOM-001362` 采用 Green-Demon Scorpion Soul，Green-Demon 先成受控 ethnonym。 | `.../producer_resolutions/M3XFA-0003` | `...md#M3XFA-0003` |
| `M3XFA-0004` | `NOM-000008` citation 为 Cultivation of Reality；只在已记录 compounds 中许可 attributive Cultivation。 | `.../producer_resolutions/M3XFA-0004` | `...md#M3XFA-0004` |
| `M3XFA-0005` | `NOM-000194/000305` 继承 Spiritual Perception；拒绝 Divine Consciousness family drift。 | `.../producer_resolutions/M3XFA-0005` | `...md#M3XFA-0005` |
| `M3XFA-0006` | `NOM-000066` 在 955 hits 下比较 Spirit Force / Spiritual Power 后保留 Numinous Force；Yao Force、Immortal Force 分立。 | `.../producer_resolutions/M3XFA-0006` | `...md#M3XFA-0006` |
| `M3XFA-0007` | `NOM-001389/001390` 共享完整 Heavenly Exalt Nirvana 根；仅 place derivative 加 Trial Grounds。 | `.../producer_resolutions/M3XFA-0007` | `...md#M3XFA-0007` |
| `M3XFA-0008` | Solar Exalts、Heavenly Exalt、Grand Heavenly Exalt 分别控制 `NOM-001272`、`001389/390`、`001437`，不漂移为 Exalted head。 | `.../producer_resolutions/M3XFA-0008` | `...md#M3XFA-0008` |
| `M3XFA-0009` | `NOM-000375` 用 Five-Hued，加入 exact cross-package five-hued family，拒绝 Five-Colored。 | `.../producer_resolutions/M3XFA-0009` | `...md#M3XFA-0009` |
| `M3XFA-0010` | 极境按 sense 分流：attained state 为 Apex State，manifested object 为 Five-Hued Apex Manifestation，不误作 spatial realm。 | `.../producer_resolutions/M3XFA-0010` | `...md#M3XFA-0010` |
| `M3XFA-0011` | Foundation Establishment Pill 与 Nascent-Soul Transformation Pill 继承完整 registered ladder roots。 | `.../producer_resolutions/M3XFA-0011` | `...md#M3XFA-0011` |
| `M3XFA-0012` | `NOM-000443` 为 Ascendant Crystal；`NOM-000591` 明确达到 Ascendant Stage，与 Ascension/飞升 family 分立。 | `.../producer_resolutions/M3XFA-0012` | `...md#M3XFA-0012` |
| `M3XFA-0013` | `NOM-001492` 保持独立 artifact owner，但继承完整 Lesser Void Nirvana grade root。 | `.../producer_resolutions/M3XFA-0013` | `...md#M3XFA-0013` |
| `M3XFA-0014` | `NOM-000233` 按 performed-technique morphology 用 Earth-Escape Art。 | `.../producer_resolutions/M3XFA-0014` | `...md#M3XFA-0014` |
| `M3XFA-0015` | 系统 discovery 修复 89 个 plural 与 12 个 attributive 字段；正式 derivative review 复制 item-specific forms。 | `.../producer_resolutions/M3XFA-0015` | `...md#M3XFA-0015` |
| `M3XFA-0016` | Domain of Insight 为 canonical；Insight Domain 只作为 named compounds 的 attributive inversion。 | `.../producer_resolutions/M3XFA-0016` | `...md#M3XFA-0016` |
| `M3XFA-0017` | 9 个轮回成员加入 `lexeme.reincarnation`；`NOM-000093/000394/001293` 不再误分为 Rebirth。 | `.../producer_resolutions/M3XFA-0017` | `...md#M3XFA-0017` |
| `M3XFA-0018` | `NOM-000028/000038` 保留 ke、shichen；现代钟表值仅作局部解释，不作普遍换算。 | `.../producer_resolutions/M3XFA-0018` | `...md#M3XFA-0018` |
| `M3XFA-0019` | 重算 measure-shaped regex；虚/禁单字计数标为 substring census；污染 raw hits 不作 owner recurrence。 | `.../producer_resolutions/M3XFA-0019` | `...md#M3XFA-0019` |
| `M3XFA-0020` | `NOM-000030` 选择 institutional sect seat，语境许可 sect grounds，拒绝自动回代 physical mountain gate。 | `.../producer_resolutions/M3XFA-0020` | `...md#M3XFA-0020` |
| `M3XFA-0021` | 9 个 allusion/poetic owner 分别取得 citation、finite、nominal、person/tense/number、voice derivatives，不冻结整句。 | `.../producer_resolutions/M3XFA-0021` | `...md#M3XFA-0021` |
| `M3XFA-0022` | `NOM-000556` 为 Immortal-Force Crystal，继承 Immortal Force 根。 | `.../producer_resolutions/M3XFA-0022` | `...md#M3XFA-0022` |
| `M3XFA-0023` | `NOM-001227` 为 Lian Daofei，保留 M2 已证 surname/given-name pinyin route。 | `.../producer_resolutions/M3XFA-0023` | `...md#M3XFA-0023` |
| `M3XFA-0024` | `NOM-000330` 为 Sword-Qi Sect，加入受控 sword-qi family；拒绝 aura。 | `.../producer_resolutions/M3XFA-0024` | `...md#M3XFA-0024` |
| `M3XFA-0025` | `NOM-000170` 为 Hun-and-Po Jade Slip，保留两个中文 soul constituent。 | `.../producer_resolutions/M3XFA-0025` | `...md#M3XFA-0025` |
| `M3XFA-0026` | `NOM-000206` 为 Transport Jade Talisman；transport/teleportation derivatives 按 category 分立。 | `.../producer_resolutions/M3XFA-0026` | `...md#M3XFA-0026` |
| `M3XFA-0027` | `NOM-001036` 为 Foremost Human Crucible of the Rank-Five Star Domain，保持 disclosure-bounded title-person owner。 | `.../producer_resolutions/M3XFA-0027` | `...md#M3XFA-0027` |
| `M3XFA-0028` | `NOM-001493` 为 Withered Talisman，与 production art 分立但保留 product-state root。 | `.../producer_resolutions/M3XFA-0028` | `...md#M3XFA-0028` |
| `M3XFA-0029` | `NOM-000603/000670/001294` 明分 standalone Five Phases 与 pre-head Five-Phase。 | `.../producer_resolutions/M3XFA-0029` | `...md#M3XFA-0029` |
| `M3XFA-0030` | Karma 限于 ethical/retributive narrative；Causality 限于 insight domain、origin、seal、formation 的 formal mechanism。 | `.../producer_resolutions/M3XFA-0030` | `...md#M3XFA-0030` |
| `M3XFA-0031` | Yao-Spirit Jade / Yao-Force Crystal 中 Yao 大写；`NOM-000556/557` 视角相关但保持不同 TERM owner。 | `.../producer_resolutions/M3XFA-0031` | `...md#M3XFA-0031` |

本表中省略号 `.../producer_resolutions/` 均展开为：

`data/nomenclature/staging/m3-candidate/producer-synthesis-report.json#/cross_package_audit_consumption/producer_resolutions/`

## 7. 应整体迁入 history 的 23 个 rework-history 文件

目标根：`data/editorial/history/m2-coverage-status-rework-20260826/`。保持下列相对层级和原字节不变。共 23 文件、442,292 bytes。

| bytes | 当前精确路径 |
|---:|---|
| 5,809 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/counter-rework-report.json` |
| 2,410 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/counter-rework-report.md` |
| 8,224 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-adjudications/M2-N0-V09-17.m2-repair-20260826.adjudication.json` |
| 8,222 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-adjudications/M2-N0-V09-23.m2-repair-20260826.adjudication.json` |
| 8,225 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-adjudications/M2-N0-V09-24.m2-repair-20260826.adjudication.json` |
| 8,224 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-adjudications/M2-N0-V10-04.m2-repair-20260826.adjudication.json` |
| 8,226 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-adjudications/M2-N0-V10-06.m2-repair-20260826.adjudication.json` |
| 8,229 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-adjudications/M2-N0-V12-12.m2-repair-20260826.adjudication.json` |
| 35,967 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-counters/M2-N0-V09-17.m2-repair-20260826.counter-review.json` |
| 36,473 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-counters/M2-N0-V09-23.m2-repair-20260826.counter-review.json` |
| 35,849 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-counters/M2-N0-V09-24.m2-repair-20260826.counter-review.json` |
| 35,640 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-counters/M2-N0-V10-04.m2-repair-20260826.counter-review.json` |
| 35,546 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-counters/M2-N0-V10-06.m2-repair-20260826.counter-review.json` |
| 37,468 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-counters/M2-N0-V12-12.m2-repair-20260826.counter-review.json` |
| 6,859 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-lock/hashes.sha256` |
| 15,593 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-lock/self-audit.json` |
| 23,278 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-producers/M2-N0-V09-17.m2-repair-20260826.producer.json` |
| 24,047 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-producers/M2-N0-V09-23.m2-repair-20260826.producer.json` |
| 23,243 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-producers/M2-N0-V09-24.m2-repair-20260826.producer.json` |
| 22,897 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-producers/M2-N0-V10-04.m2-repair-20260826.producer.json` |
| 22,666 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-producers/M2-N0-V10-06.m2-repair-20260826.producer.json` |
| 25,138 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/old-producers/M2-N0-V12-12.m2-repair-20260826.producer.json` |
| 4,059 | `data/nomenclature/staging/m2-triad-gap-repair/rework-history/coverage-status-rework-20260826/rework-report.md` |

这些文件没有与当前 receipt `output_sha256` 相同的行；它们是正式合并前被返工的旧 candidate bytes，而非当前 accepted artifact。仍建议保留，因为 counter-rework report、old lock 与前后 producer/counter/adjudication 能解释为何六个 scope 被退回，属于有用的编辑史，不应继续混在 staging。

## 8. 建议删除清单

完成第 5—7 节迁移、M3 完整性链取证和 pipeline 默认引用清理后，可删除：

1. 7 个 `.py` 和全部 7 个 `.pyc`；
2. `data/editorial/staging/m4-consolidated-receipts.tsv`；
3. staging 根下全部 M3 receipt TSV；
4. `m3-candidate/` 中除已迁 `producer-synthesis-report.json` 外的全部 24 个文件；
5. `m3-candidate-finalization-report.json`；
6. `m2-triad-gap-repair/candidate/` 与 `assembly-candidate/` 的 canonical 数据副本、receipt registry、自审、hash、manifest、migration report；
7. `m2-triad-gap-repair/receipt-map.tsv`；
8. 已迁出 `repair-spec.json`、`producer-report.json` 和 `rework-history/` 后剩余的整个 `m2-triad-gap-repair/`；
9. 空的 `data/nomenclature/staging/` 与 `data/editorial/staging/` 目录。

## 9. 残余风险与安全顺序

1. 先完成 M3 integrity producer → distinct counter-reviewer → adjudicator；否则删除 `m3-adjudication-synthesis.py` 会消失当前缺陷证据。
2. 再创建两份 readable decision record，并迁移本报告指定的 26 个 history 文件；迁移后复算 hash，确认原字节一致。
3. 再移除 pipeline 对 M3/M4 staging candidate 的默认路径依赖。
4. 再删除 77 个纯 staging 文件；删除后运行 receipt validation、nomenclature QA、milestone/gate 和全量测试。
5. 最后确认不存在任何正式 receipt output path 指向 staging，且两份新 readable record 能从稳定 ID 反查到 canonical TSV/dossier。

最大的残余风险不是文件丢失，而是把“决定已经复制进正式表”误当作“决定已被可信裁定”。M3 当前已知的错误 owner backcheck 必须通过新的文学复核链修正；本报告只为退役执行代码和中间副本提供边界。
