# M3 四包 N4 跨家族独立预检 v1

- 日期：2026-08-26
- 审计任务：`/root/m3_pipeline_audit`
- 性质：report-only independent preflight；不是正式 counter-review、adjudication 或 gate receipt。

## 结论

本轮在四个生产包的最终锁定版本上完成了全量 1,498 项交叉复读。四包 exact union 与正式 M2 active/zh-reviewed 集合完全相等：无遗漏、无越界、无跨包重复。

预检记录 31 条实质 finding，每条在 JSONL 中独占一个物理行：

- critical 4 条、high 22 条、medium 5 条；
- 28 条属于正式化前必须纠正或重算的 `blocking-correction`；
- 3 条属于必须补足 M2 锚定派生/义项规则后才能裁定的 `rationale-or-adjudication`；
- JSONL SHA-256：`743eddc72478f2978233433b7c58429e0af05af3e53a3b869f2180ffcdbdfc9d`。

本报告没有改写四个 producer 包、正式 nomenclature TSV、termbase、receipt、snapshot 或 gate。后续生产者改包后，正式 counter-review 必须重新读取新锁定哈希；本预检不能被转换成接受收据。

## 证据边界

只使用以下仓库内中文证据：中文 critical manifests、accepted M2 items/name/forms/dossiers、critical anchors、冻结 M2 seed census，以及本轮四个 M3 producer proposal。没有查询、导入、比较或借用现有英语版、平台目录、小说网站、fan glossary 或外部英译。

审计方法包括：

1. 将四包 `item_id` 与正式 M2 逐项 exact join；核对 `zh_form`、kind、depth、risk、M2 `context_anchor`。
2. 以受控中文根复扫跨包 English recommendation，检查同根异译、异主误并、pinyin/语义渲染切换、大小写、连字符、词头、境界 early/middle/late、器物/组织/称号派生。
3. 复读 producer 自带 N4 early/middle/late 锚；不把 substring hit 当作同 owner 证据。
4. 反向检查 M2 明锁的同形分义、身份 owner、产物—方法关系与披露边界，避免为了表面一致而错误合并。

## 输入锁与 exact coverage

| Producer package | Rows | JSONL SHA-256 | Report MD SHA-256 |
|---|---:|---|---|
| name | 334 | `bcf196a2b4746c4295b2afd31f1de55796ac414f815855f0bb88e4dabdb00b06` | `72308f18f1ea6f7fe4b289a76f2a31417edf0437b3e1996e7e6278f8c6dfaf09` |
| residual | 238 | `23c0f6b0e734b3d90352cc0dc05edebb3f04b4be6428907e1e2dd21af7a7bdb1` | `cb18d9ef2a9b257a625b13a59480951ec1c10e05f5e216a41c2cde0ad3594fd1` |
| system | 445 | `ff3e5b781ccd9ca9e7aad811da46ae4face27c3519e4092ce460be2a4da805cf` | `d5d61224d1614baa788be4c27cefa7e03e95eea2184f0587089d2b87474f69fb` |
| world | 481 | `2e71e5ec3d1e5f94710bdbe2a03907fdf30d92315bda0b35baf43f29130e5a06` | `9775c4fb0abc6ff06e0ab4568dd7d225dc0ecab0f26677c11d4aa789915c3de2` |

Coverage accounting：

- 正式 items：1,498；全部 `research_status=zh-reviewed`。
- 四包合计：334 + 238 + 445 + 481 = 1,498。
- 四包 union unique：1,498；missing 0；extra 0；duplicate-across-package 0。
- M2 accepted dossiers：1,498；与 items exact union 相等。
- depth：A 40、B 89、C 1,223、D 146。
- risk：critical 69、high 762、medium 624、low 43。

关键 M2 / critical 输入哈希：

| Input | SHA-256 |
|---|---|
| `data/nomenclature/items.tsv` | `a3fca64cc7d96b4ecbf8b5d74b6b5eb295d9096e6e4b5a75e0eff8f158587794` |
| `data/nomenclature/name-analysis.tsv` | `01cb73f02c78612c3ea2179d3f356a668b6ef889bb5858d6c2c9691ca264fe6c` |
| `data/nomenclature/forms.tsv` | `743e71ca0142cf340ff7e9c7d5f9a17d16704e29821861a42268c57a4bc8f7e6` |
| `data/nomenclature/dossiers.tsv` | `4af244cb3594e29a4615f9958d26dd87b861a4967b063873d7699d73490d6757` |
| `data/nomenclature/m2-seed-obligations.tsv` | `0e94f394990f73016a37874b207883a52e945e5c9762a0aa31b85daa1964d0f8` |
| `build/manifests/paragraphs.jsonl` | `0407b7a3180e5ce392898020a9eb3fbd63d6fdf6b132ec5575aaea628c8e556e` |
| `build/manifests/paratext.jsonl` | `2f4f0903af2a8308a7e7a96248dfc41b52c4304e703cf436b609ccfaccf157f6` |
| `build/manifests/source-units.jsonl` | `15c0b1856fa398e0294f5a9e220b0794741c2f5a3b8340598e890be35c9e8aec` |
| `data/termbase/terms.tsv` | `9e0a54954b8171eb3e879f30561378e0c8e5f496441487ab9041f23decdb2f4d` |
| `data/termbase/entities.tsv` | `fe475f96e40b7c6439b213561a50664970d1a1aaacd9f0b548fda6c38872068e` |
| `data/termbase/aliases.tsv` | `8613d2e71bc9f2a137006ab831729da4e910815b50a2cc09db1c23092bbeb214` |
| `data/termbase/term-variants.tsv` | `08a6cf73d18f79691df614068b83427857b4dedd2afec5b942a7dad9bb3a596f` |

## Finding 索引

完整 involved IDs、M2 anchors、诊断与纠正条件见同目录 JSONL。这里给出执行索引：

| Audit ID | Severity | Root / problem | Required disposition |
|---|---|---|---|
| M3XFA-0001 | high | 古神 proper root | `Ancient-God` 三项改为 open `Ancient God` |
| M3XFA-0002 | high | 雷仙 proper title root | Hall / Order 改为 open `Thunder Immortal` |
| M3XFA-0003 | high | 绿魔 binding | `Green Demon-Scorpion Soul` → `Green-Demon Scorpion Soul` |
| M3XFA-0004 | high | 修真 derivative | 明锁 `Cultivation of Reality` → attributive `Cultivation` 规则，或全族重裁 |
| M3XFA-0005 | high | 神识 | `Divine Consciousness` 两项回到 `Spiritual Perception` 根 |
| M3XFA-0006 | high | 灵力 / 妖力 | 统一 energy root；补 `Numinous Force` 流畅候选压力 |
| M3XFA-0007 | high | 天尊涅 | 先裁同一 root，再机械派生 Trial Grounds |
| M3XFA-0008 | critical | 尊 / 天尊 / 大天尊 | 修复 `Exalted` 名词头及 Grand/Heavenly/Exalt 三组件漂移 |
| M3XFA-0009 | medium | 五彩 | `Five-Colored` → `Five-Hued` |
| M3XFA-0010 | high | 极境 | 移除 false Realm/Insight-Domain heads，按 state/manifestation 分流 |
| M3XFA-0011 | high | 筑基 / 婴变 pills | 保留完整 realm roots |
| M3XFA-0012 | high | 问鼎 derivatives | `Apex Crystal` → `Ascendant Crystal`；文学 Apex 仅作许可派生 |
| M3XFA-0013 | high | 次空涅 | grade 与 arrow 分 owner、共享 root，不可一边语义一边 pinyin |
| M3XFA-0014 | medium | 土遁术 | `Earth-Escape Technique` → `Earth-Escape Art` |
| M3XFA-0015 | high | generated grammar | 至少 89 个坏 plural、12 个坏 attributive；445 项全量重生成人工复核 |
| M3XFA-0016 | medium | 意境 head order | 明锁 `Domain of Insight` 的许可 attributive `Insight Domain`，或统一 head order |
| M3XFA-0017 | critical | 轮回 | `Rebirth` / `Reincarnation` 跨包统一；建议 cyclic root `Reincarnation` |
| M3XFA-0018 | high | 刻 / 时辰 | 禁止静默固定换算；canonical 用 `ke` / `shichen` 或证明固定值 |
| M3XFA-0019 | critical | N4 substring probes | 重算 token-and-sense recurrence 与 early/middle/late |
| M3XFA-0020 | high | 山门 | institution/metonymy 不得固定成 physical `mountain gate` |
| M3XFA-0021 | critical | allusion inflection | 增加 title / nominal / finite / number/person derivatives |
| M3XFA-0022 | high | 仙力 | `immortal-power crystal` → `Immortal-Force Crystal` |
| M3XFA-0023 | high | 连道非 | `Liandaofei` → `Lian Daofei`，并修复 stale NAME-000256 |
| M3XFA-0024 | high | 剑气 | `Sword-Aura Sect` → `Sword-Qi Sect` 或提供分义证据 |
| M3XFA-0025 | high | 魂魄 | `soul jade slip` 不得抹掉 hun/po 双魂结构 |
| M3XFA-0026 | high | 传送 | `Transport` / `transference` root 统一 |
| M3XFA-0027 | high | 炉鼎 | living `Human Crucible` 不得回落为 artifact-like `Furnace Vessel` |
| M3XFA-0028 | medium | 枯符 | method/product 锁同一 participial root |
| M3XFA-0029 | high | 五行 | noun `Five Phases`、attributive `Five-Phase` |
| M3XFA-0030 | high | 因果 | 锚定 Karma（伦理/报应）与 Causality（机制）的义项规则，或统一 |
| M3XFA-0031 | medium | Yao capitalization | `Yao-Spirit Jade` / `Yao-Force Crystal`，但两物不得合并 |

## System grammar 的可复算下界

M3XFA-0015 不是抽样观感，而是可复算的确定下界：

- A：`canonical_singular` 以 `s` 结尾且 `controlled_plural == canonical_singular + "es"`，命中 43；剔除合法 `NOM-000723 Demon Lotus → Demon Lotuses`，剩 42 个坏形。
- B：singular/plural 都含首个 ` of `，`of` 前顶层 head 完全不变而仅 complement 被改写，且无 mass/invariant 声明，命中 62 个坏形。
- A∩B = 15；union = 42 + 62 − 15 = 89。
- 代表错误：`Immortal Methodses`、`Supernormal Powerses`、`Art of Restrictionses`、`Origin of Causalities`、`Great Formation ... Beingses`、`Yang ... Exalteds`。
- attributive 另有 12 个确定坏形：8 个以 `The-` 起首，把冠词焊入前置修饰语；4 个含 `,-`，跨逗号/并列项机械连字符化。

纠正规则必须是 head-aware：`HEAD of COMPLEMENT` 只屈折真正 head；已复数、mass、专名或 clausal title 不得机械追加字尾；带冠词、逗号、并列或完整从句的形式必须写 owner-specific derivative 或明确声明无独立 attributive。不能只修报告中的样本。

## N4 probe 污染补充

M3XFA-0019 的 JSONL 列出核心证据。全局复扫还确认：

- `NOM-000034 丈` 的 late probe 是 `丈夫`，不是长度单位。
- `NOM-000500 道不同` 的 middle/late 是数量词 `七道/九道` + `不同`，不是典故短语。
- `NOM-000018 古神` 的 late probe 是 `太古神境`，跨越词界且属于另一正式 item。
- `NOM-000203 魔头` 的 late probe 是 `古魔 + 头颅`，不是 `魔头` owner。
- `NOM-000188 炼魂` 的 middle 是组织 `炼魂宗`、late 是 `魂衍道`；术法/宗门本来应分 owner。
- `NOM-000595 元气` 的晚期 hits 多为普通“元气受损”，不能自动证明首锚的古代宇宙生成义。

相对地，`NOM-000157 传送阵` 的三期 formation anchors 与 `NOM-000614 元力` 的技术能量 anchors 具有实质相关性；正式 counter 仍须分别对照 `本源`、`元气` 和 compound boundaries，而不能只凭字面命中接受。

## Allusion / poetic grammar 补充

M3XFA-0021 的五个核心 item 已直接证明固定 I/she/单数/finite clause 不能覆盖 producer 自己的锚。另有四个同类成员必须在正式 counter 中逐项检查：

- `NOM-000496 鸠占鹊巢`：`如……一样` 结构需要 nominal/gerund derivative。
- `NOM-000573 扭转乾坤`：`被人……` 结构需要 participial/nominal derivative。
- `NOM-001357 金蝉脱壳`：middle 的 `类似于……` 需要 nominal/gerund，late 的 `他……` 需要 finite past。
- `NOM-001408 瞒天过海`：late 的 `做到……一般` 需要 nominal/gerund。

这些派生必须保留典故回声，但不能把词条 citation form 当成不可屈折的 prose replacement。

## 已压力测试但不作为硬 finding 的项目

下列项目已经复读；不应为了表面一致而强改，但正式 counter 仍须记录判断：

- `仙人 → transcendent`：M2 明锁早期凡人视角下的修行者/超凡 species；producer 已比较 Immortal。它不是现阶段确定的跨包漂移，但仍要用三个锚测试 `transcendent(s)` 的持续文学自然度与 Immortal family 的边界。
- `神通`：system 已声明 capacity noun versus performed Art 的派生分工，并保留 Supernormal root，因此不再报 Art/Power 硬漂移；`Supernormal Powerses` 仍属于 M3XFA-0015。
- `天道`：`The Way of Heaven` / `Heavenly Dao` 可由 system 已写明的 classical-semantic versus retained-technical/attributive 分工解释；正式化时仍须把 residual/world 成员显式绑定到该规则。
- `结丹`：`Elixir Formation` 及 Early/Middle/Late/Stage 家族内部一致；“elixir/core”语义选择留给正式文学 counter，不因跨包形式而拒绝。
- `元神 → Original Spirit` 与 `神识 → Spiritual Perception` 必须保持分离；`飞升 → Ascension` 与 `问鼎 → Ascendant Stage` 也不得合并。
- `造化`：`Transformative Opportunity`、pill 的 Fortune-Crafting、诗性 Fortune 可按机会/产物/章题分流；需要 item rationale，但当前没有证据证明是异主误并。
- `铁柱 → Iron Pillar`：M2 的避邪/养育小名解释支持意义名路线；正式 promotion 若触及 frozen alias，应更新同 owner form，不得另造身份。
- `真人 → the Perfected` 与 `上人 → Venerable` 在各自称号家族内一致。
- `法宝 → arcane treasure` 与 `法器 → arcane implement` 保持正式 M2 分类差异。

## 已验证的一致家族与应保持分离

以下家族在锁定 producer 版本中已经修复或保持一致，不另造 finding：

- Daogu：`道古国师 / 道古气 / 道古化命术` 已统一 Daogu root。
- Luotian：`罗天幻镜` 已回到 Luotian family，不再误作 All-Heaven。
- Heaven's Defiance：珠、门、title、诗性 compound 已一致；与作品标题 `Immortal Defiance` 明确分离。
- Xiangang、Nichen、Shigu、Jigu、Vermilion Bird、Cloudsea、Kunxu、Donglin、Seven-Hued、Tianniu 的已列成员未发现新的真实 root drift。
- `墨云海 = Moyunhai` 是完整人名，不是 Cloudsea toponym 的同 owner substring。
- Immortal-Sealing（封仙印/石）与 Immortal Investiture（封仙）是 M2 锁定的不同 sense。
- `童子`：制度/侍从义 `acolyte` 与 modifier + 童子 的个人称号 `Child` 分 owner。
- `道果`：非物质果位与实体果实由 M2G-HOMO-0007 分开；`Fruit of the Dao` / `Dao Fruit` 不强制合并。
- `炼魂` 术法与 `炼魂宗` 组织分 owner；英文都保留 Soul Refining root。组织命中只说明 N4 probe 污染。
- 普通宇宙义 `乾坤` 与专名组织 `Qian-Kun Order` 没有 owner 合并证据。
- Blood Soul/Blood-Soul Pill、Purple Cloud/Purple-Cloud Pavilion、Fire Sparrow/Fire-Sparrow Clan、Qilin/Qilin-Beast City 等是正常 noun-versus-attributive morphology，不作为漂移。
- `NOM-000052 凝气` 与 `NOM-000053 凝气期` 共享 frozen `TERM-0005`；当前两项都选 `Qi Condensation`，已满足 TERMVAR-0001 的 promotion 边界。

M2 的同形身份保护继续有效：

- `许木`：NOM-000106 / 000266 / 000652 三条身份链不得合并。
- `吕子浩`：NOM-000955 原人物 ENT-0013 与 NOM-000956 王林化名 ENT-0001 不得合并。
- `黄龙`：NOM-000554 与 NOM-001498 是同名异人。
- `罗睺`：NOM-001464 species 与 NOM-001499 person-name 分 owner。
- `孙云`：NOM-000530 / 000620 在证据解决前维持分立/未决，不按表面串自动合并。

## Cross-family evidence 的覆盖警告

部分 producer 记录内嵌 `cross_package_family_evidence` 并声称 pass，但成员表漏纳了同根 system 项，例如 Ancient God 的 NOM-000493/部分 system derivatives、Thunder Immortal 的 NOM-000748、Green Demon 的 NOM-001362、Five-Hued 的 NOM-000375、Cultivation 的 NOM-000008。Daogu/Luotian/Tianniu/Seven-Hued/Vermilion Bird 等虽未发现实际英文漂移，也不能把漏成员的 pass 声明当作 exact global coverage。

正式 counter 必须从四包 exact union 或正式 batch membership 重建家族覆盖，不得相信 producer 自报的非穷尽 member list。

## 后续治理要求

1. Producer 先生成新的锁定候选包并给出精确哈希；本报告不修改原包。
2. 独立 counter-reviewer 重新读取新哈希，逐条核验 M3XFA-0001—0031 与补充 probe/allusion 成员确已处理。
3. 对 `rationale-or-adjudication` 项，counter 必须读取 item-specific M2 anchors 和 producer 的新 owner rule，不能用通用段落接受。
4. Adjudicator 读取锁定 producer + counter chain，记录明确 disposition；三 distinct canonical Codex task IDs 后才可 assemble formal TSV/termbase/receipts。
5. 本预检文件只作为 discovery evidence；不得为它创建 formal acceptance receipt，也不得据此推进 M3 gate。
