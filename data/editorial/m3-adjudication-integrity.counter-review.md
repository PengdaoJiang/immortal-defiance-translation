# M3 自动合成裁定完整性复核：counter-review dossier

## 锁定对象与 recommendation

- `review_of_receipt_id`: `RCP-20260827-1500`
- producer 输出：`data/editorial/m3-adjudication-integrity.producer.md`
- producer 输出 SHA-256：`B4E875D6B31F9A1F154F8B452881EC5E033470D738A30D6EB28B95065460F1A2`
- governed `subject_sha256`: `B568D8CEEC4358C4A02E1746A7C72DA32AF2A831D69A42F7BEF853F2A96BBC83`
- `recommendation`: `accepted`

这里的 `accepted` 表示：我接受 producer 对本次完整性审查提出的 `rework-required` 建议。它不表示接受当前 M3 的 1,526 项英文命名，也不把 producer 本身变成新的 M3 adjudication。

我在开始文学复核前重新计算了 producer 文件的字节 hash；它与收据 `RCP-20260827-1500` 完全相同。随后独立读取 canonical `items.tsv`、`rendering-candidates.tsv`、termbase、critical paragraph manifest、77 组 producer／counter／adjudication artifact、对应 231 条正式收据和自动合成脚本，没有把 producer dossier 当作事实清单直接复述。

## 全链机械核验与文学效力

机械链本身无漂移：77 个 scope 各有 producer、counter-reviewer、adjudicator 三条收据；三个 task ID 彼此不同；231 个输出文件 hash、两级 `review_of_receipt_id`、输入／输出 hash、batch subject 和逐项 ID 集合全部相接。1,526 个 item 无缺失、无重复。81 个 `SELECTED_OVERRIDES` 与当前 approved rendering 逐项一致，81 条 rationale 也都逐字进入正式 producer artifact。

文学接受则不能成立，理由并非“措辞相似”这么单薄：

1. 1,526 个 counter recommendation 全部是 `accepted`，1,526 个 adjudication disposition 也全部是 `accepted`。全部 counter 都以同一句收尾：`The checked occurrences support the same M2 owner and do not require a late sense split or a different English root.`
2. 361 个 producer item 明写只有首锚，`middle and late uses require owner revalidation`；该 361 项的有序 ID 清单 SHA-256 确为 `5857FEC24816CBE13FCAD3485569B8D2E2419EAEDA15CCC3E25BA2D154EAFFF8`。counter 没有补出任何中晚 owner 判断，却仍给出上述全书同 owner 结论。
3. 其余 producer backcheck 大多也是待执行的条件句或核查指令，例如 `only if this occurrence resolves...`、`challenge ... before retaining`，而不是已经完成的 owner verdict。counter 复制这些指令后用统一句声称问题已经解决，没有留下可复核的句法、指称或叙事关系判断。
4. `m3-adjudication-synthesis.py` 在任一 counter recommendation 不等于 `accepted` 时直接抛错；通过后又固定写入逐项及 batch-level `accepted`。它可以重放一个已经作出的裁定，却不能证明 adjudicator 比较过 producer 与 counter，更不能表达 adjudicator 与二者不同的结论。

所以 producer 的核心判断成立：现有 77 个 adjudication 都失去文学证明力。保留其历史字节、候选、来源边界、owner 提案和 item subject 是正确的；把它们继续当作 M3 `accepted` authority 则不正确。

## 五项已确认错误

### NOM-000188「炼魂」

当前为 `TERM-0138` / `Soul Refining`，batch `M3-N2N4-0010`。M2 已明确只收术法义，正式证据是 `SU-000370-P0056` 的“修那炼魂之术……炼出魂漩”和 `SU-000517-P0058` 的“炼魂宗内，有炼魂、抽魄、锁神三法”。M3 的 middle `SU-000998-P0016` 是组织名“炼魂宗”，late `SU-001835-P0021` 的词界是“修炼／魂衍道”。二者都不是 TERM-0138 recurrence。当前 rendering 可以留作候选，但现有 N4 backcheck 与 acceptance 必须撤回。

### NOM-000540 / NOM-001494「道果」

`NOM-000540` 是 `TERM-0332` / `Fruit of the Dao` 的抽象修证成果；`NOM-001494` 是 `ENT-0727` / `Dao Fruit` 的可取得、吞食、消化的实体果实。`SU-000479-P0002`、`SU-001151-P0022` 的“印成／印证道果”支持前者；`SU-001202-P0045` 的植物“诞生道果”、`SU-001534-P0020` 的“获得足够的道果”和 `SU-001612-P0047` 的“吞下的三个道果／没有消化”支持后者。NOM-000540 把 `SU-001612-P0047` 当作自己的 late 正证，直接违反 M2 分义。两种英文可以继续比较，但不能借错 owner backcheck 证明分立质量。

### NOM-001464「罗睺」

当前为 `TERM-0736` / `Luohou` 的凶兽 owner，batch `M3-N2N4-0074`。early `SU-002036-P0054` 和 middle `SU-002037-P0021` 是凶兽；late `SU-002043-P0016` 只有地名“罗睺郡内”。真正较晚的凶兽正证可见 `SU-002039-P0041`。现有 late anchor 是 place substring，不能支持 species owner；人物 NOM-001499 和地名也仍须保持分立。

### NOM-000059「化神」

当前为 `TERM-0009` / `Spirit Transformation`，batch `M3-N2N4-0003`。early `SU-000020-P0001` 与 middle `SU-001080-P0032` 是境界；late `SU-001831-P0043` 的词界是“所化／神通”，不是“化神”。较晚的真实境界语境可见 `SU-001712-P0011` 的“元婴修为／化神感悟”。此外 TERM-0009 的 `first_source_unit=SU-000046` 与已校正的 M2 首见 `SU-000020-P0001` 不一致，需在受控修复中同步纠正。

### NOM-000877「欲仙欲死」

当前为 `TERM-0479` / `Ecstasy-and-Agony Poison`，batch `M3-N2N4-0044`。`SU-000979-P0047`、`SU-001081-P0040` 是具名毒物；late `SU-001956-P0024` 说按摩产生“飘飘欲仙，欲仙欲死的快感”，是普通成语义。M2 已明示这种普通表达为反例，因此该 late anchor 不是毒物 recurrence。

以上错误均由完整 critical paragraph、M2 明示义界与实际 M3 backcheck 交叉确认，不是由字符串扫描自动裁定。

## 土遁 owner／variant 必须回开，且范围需包含伪土遁关系

producer 把 NOM-000227「土遁之术」与 NOM-000233「土遁术」列为高概率 owner 结构问题；独立复核得到更直接的共指证据：

- `SU-000159-P0026` 在同一句先说“土遁之术……无法再次使用”，紧接着说“难以让土遁术施展开来”，两个表层指向同一次、同一施术。
- `SU-000125-P0079` 明说王林修炼的是“伪土遁术”，随后又以“这土遁术在他的脚下”回指它。

因此，当前 `TERM-0160` 与 `TERM-0165` 被分别证明为独立 owner 的说法没有足够依据；它们同为 `Earth-Escape Art` 也不是偶然的英文碰撞。M2 必须回开 NOM-000227、NOM-000233 的概念／表层关系，并把 NOM-000231 / `TERM-0163`「伪土遁术」及 NOM-000232 / `TERM-0164`「五行遁术」纳入同一上下位与简称审查。正式链应决定是共享 owner、受控 variant、上下位 technique，还是语境简称；本 counter 不在未走 M2 三任务链前直接写死合并方案。

## 25-item recall 的精确边界

我打开了 producer 所列 25 项每一个 backcheck 引用的完整 critical paragraph。结果是：25/25 的完整段落都实际包含该项完整中文表层；原召回命中来自锁定 excerpt 的截断或省略。因此，这 25 项作为“表层没有出现”的 lexical recall 全部是假阳性，不能用于自动驳回。

但“完整表层存在”不等于“owner 正确”。NOM-000877 的 late 段落虽完整含有“欲仙欲死”，语义仍是普通成语，故仍是已确认错 owner。另有一项应升为高优先、但尚不直接定错：NOM-000248 / `TERM-0173` / `Killing Aura` 的 M2 owner 只收由修炼形成、可作为力量运使的“杀气”，而 M3 middle `SU-001034-P0002` 以“满腔杀意”“滔天杀气”作气势比较，late `SU-001851-P0028` 也可能只是察觉敌意。新 reviewer 应把这两锚与 `SU-000126-P0025` 的三气修炼义逐句分开。它是新增高优先 owner challenge，不是本 dossier 已裁定的第六项错误。

## 81 个 override 与 42/39 分流

机械复核确认：override 共 81 项；producer 的两组分别为 42 与 39，无遗漏、无交集；全部 selected form 与当前 approved row 一致，全部 item-specific rationale 已进入正式 producer artifact。

我接受这两组作为人工复核优先级：39 项明显需要重做候选比较；42 项保留了较强的中文语义纠偏方向。不同意把“42”解释为可预先保留的结果。`sect seat`、`Heart-Intent Five-Phase Formula`、`Foremost Human Crucible of the Rank-Five Star Domain`、Humanward／Heavenward Realm、`A Bow of Devotion`、`Myriad-Void Bone Gate`、`Three Hundred Failed-Creation Realms` 等即使方向有据，仍有连续英语、声律、解释过度或词堆风险。故 42/39 只能决定先看什么、重点看什么；81 项都必须在新 counter 与 adjudication 中重新取得明确 disposition。Python 常量也不应继续成为决定入口，决定应迁入可读数据／dossier，代码只读并验证它。

## 是否全量 reopen

不能只修五项后恢复当前 M3。五项错误证明自动同构链确实放过了反例；361 项的明示未复核和全 1,526 项的统一 acceptance 又证明缺陷覆盖所有 77 batch。完整处置应是：

1. 历史 77 组 producer／counter／adjudication 字节全部保留；当前 77 个 adjudication 作为文学 authority 全部 supersede/reopen。
2. M2 先处理土遁 owner／variant 簇；其余四类错锚与道果 pair 主要是 M3 backcheck 修复，不应反向破坏正确的 M2 分义。NOM-000248 进入同一高优先复核队列。
3. 现有 producer 的来源、候选、M2/M3 subjects 和真实 item-specific rationale 可作为新 review 输入，不必为制造新字数而重写。
4. 859 个 focus item、129 个 depth A/B item、81 个 override、28 个跨 owner 碰撞项的并集确为 888 项，适合高强度反审；其余 638 项可以简洁审查，但仍须由真实 counter 和 adjudicator 作出逐项或明确覆盖的文学判断。
5. 新 adjudicator 必须能够在 counter 接受时驳回，也能在 counter 反对时经证据比较后接受；任何程序都不得把 `counter=accepted` 当作 `adjudication=accepted` 的推导规则。

最终 recommendation：`accepted`——接受 producer 的 `rework-required`，并按上述边界重开全部 77 个 M3 acceptance；五项确错优先修复，土遁簇回开 M2 owner／variant，NOM-000248 高优先复核，25-item lexical recall 与 42/39 分组均只作人工召回和排序，不作机器裁决。
