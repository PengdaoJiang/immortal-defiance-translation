# SU1787 五完整联合：独立最终文学裁决 A

裁决任务：`/root/adjudicate_1787_five_joints`。日期：2026-11-02。

正式目标：`data/editorial/m5/local-20261102/v12-1785-1792/local-issues-02/adjudication/1787-five-joints-A.md`。

## 最终处分

**接受 C01—C05 原锁定的五个完整英文段落与各自注态联合，不要求改动载荷字节。** C01/P1、C02/P3、C03/P5 各保 notes 准确空串；C04/P33 的200 B原注、C05/P38的193 B原注必须分别随完整英文保留。此为本任务的独立最终文学 A，不是转录 C 的建议，不是五个词头的通用许可，也不预签 SU1787 其余48段或整章53段。

|对象|准确源段|锁定完整 EN / notes 字节|A 处分|
|---|---|---|---|
|C01|SU-001787-P0001|203 / 0|接受原完整联合；Gudao 两方关系只在本段成立|
|C02|SU-001787-P0003|317 / 0|接受原完整联合；仙皇一脉的皇尊不并入道古 owner|
|C03|SU-001787-P0005|131 / 0|接受原完整联合；郡域、三脉关系不升级为新族或共主认定|
|C04|SU-001787-P0033|365 / 200|接受原完整联合；spilling 是有根据的实际选读，原注不可删|
|C05|SU-001787-P0038|276 / 193|接受原完整联合；use all 是决心读法，不认证已达到或耗尽全力；原注不可删|

不改中文，不产生新实体 ID，不把“有限现持未找到同用法”倒推成“全史无准”或“本章必有新族”。root 是唯一正式写入、安装、收件和 Git 出口。本 A 不重新签旧命名包，不启动 M6/M7。

## 锁定输入、身份与实际阅读

三件正式输入均已实际读取完整内容并实测身份；五条 carrier 的中文、全部英文、完整注释均逐条对照，另连续阅读五段英语，不只审争点词。

1. P：`data/editorial/m5/local-20261102/v12-1785-1792/local-issues-02/producer/1787-five-joints-P.md`，10592 B，SHA-256 `8C1D7073548A50FCF78D2C4ACC8C89E571E8A54F3B8AC7A6BE6AB94C9F34E5E7`；作者 `/root/resume_1315_1322_drafts`。
2. 完整载荷：同一 producer 目录 `1787-five-joints-carriers.jsonl`，3699 B，SHA-256 `6C844234BBD40BF689DAD2DD0C097F3E9AAF89683FF33DFB4E9D15C7ADD70E83`。上表按其 object_id 与 source_paragraph_id 定位；不另复制载荷或另造英文版本。
3. C：`data/editorial/m5/local-20261102/v12-1785-1792/local-issues-02/counter-review/1787-five-joints-C.md`，13755 B，SHA-256 `CCC4F8CB1C4E8D4B37CFB3DEEB984095D4B3C6EAE84CE40CB82BF500CA95F30F`；反审 `/root/review_1787_five_joints`。

P、C、A 为上述三个不同的真实 canonical task_id。P 的各项竞争、选择成本和范围保留，以及 C 的五项支持与限定，均在下文给出实际处分；没有把 C 支持视作 A 已经完成。

### 本轮源文与必要原边

源文使用只读 `git show 340d9c4e502b9ae3a60f0f9593f50b4d82941674:<path>`，不检出旧树、不重建 build：

- `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`：按 ID 完整读 SU-001787 的53段；另读 SU-001786-P0051—P0058 的道古皇尊前接，以及 SU-001960-P0024—P0029 的 Gudao 人号限制。五项源 critical 字面、段 hash 与 carrier 相符。后出1960材料仅约束不得混并人物和组织，不倒写1787叙述。
- `data/source/history/source-units-8E0A7047DCB2.jsonl`：SU-001787 记录为显示1796《倔强的意志！》occ1、53段，无 patch。本轮没有从清理日志或英文版立论。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022.producer.reading.json`：读取 `/document/item_records/66`、`/73`、`/112` 的现行 owner、构形、候选、选择与有效范围；读取同名 `-counter/counter-review.json`、`-adjudication/adjudication.json` 中 NOM-000927、NOM-001063、NOM-001419 的准确处分。按上述 pin 补读 `M3-N2N4-20261011-TITLES.final-20261013.producer.json` 的 `/item_records/66` 完整记录。旧 promotion 的 SU-001082 错锚不覆盖当前 SU-001697-P0047 的修正。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.reading.json` 的 `/document/item_records/38`、`/62`、`/107`、`/115` 完整记录，以及对应 cultural C/A 四条准确处分。被 reference 缩引的三项实体定义，实际从上述 pin 的 `M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json` `/item_records/38/exact_current_projection/item`、`/62/exact_current_projection/item`、`/115/exact_current_projection/item` 补读，未把 pointer 当正文。
- 同 pin 的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-20261013.producer.json` `/item_records/177` 完整记录，含 `effective_current_original_P_operations` 内 AY L475 的完整原行。其 Commanderies 功能对应及初见不补各十二郡的限制保留；Ancients 的旧整体限定不自动改写此处古道。
- retained AY：`data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md` L300—313，含完整皇尊 L308、远古仙皇行与必要前接；实测117131 B、SHA-256 `A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405`。
- retained BS：同一 local-issues 的 `original-evidence/01a115c3-0f74-7f70-af99-79e0ecbfbb49/counter-review.md` L125—165，含完整 AY08；实测35801 B、SHA-256 `CBA283E759BADDD09B61EFD922B0478FE46B18DB285D93B4B9906BB5DF6C7083`。
- `data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/item-adjudication.tsv` 的 NOM-000927 完整行及同目录 `adjudication.md` AY08：明确政治归属、性别、授衔与力量分开，Daogu 不变 Gudao。

以上是为本五项实际使用补足的必要证据，不宣称本轮遍读整个 M3、AY/BS 全包或全史。旧准根的有效结论、原责任和限制继承不动；其表头、空索引、同音或无命中均不代替本轮的阳性语境。

## C01 / P1：接受完整 EN 与0注

第六年、进入含仙罡法则的虚无、全大陆平和、无战乱和摩擦不多，都在英文中成立。`little friction between` 是把原双项话题读成双方关系的真实句法选择：古道与仙族并列，随后两域分别展开，支持双方相处的全景读法；“各自”并不在这里强制变成各族内部争执。译文没有把摩擦不多升级为永无纷争，也没有把旁白改成王林的有限认知。

我接受 `Gudao`，依据不是“已有 Gudao 拼音头所以免审”。P1 的战争/摩擦、P2—3 的仙族七十二洲、P5 的三十六郡和古之三脉，以及 P6—7 洲郡与仙古两方领地，共同使本地指称落在政治—地域层。反过来，这组锚不能证明一个新建制“Gudao Clan”，也不能仅凭同形断言古道大天尊本人统辖三脉。

`between Gudao and the Immortal Clan` 的不对称专称可以读通：它不新增 Clan、realm 或 ruler，仍容纳以人号代其一方的转喻。读者无法仅凭 Gudao 知道古、道字义，并可能联想到同名人物，这是接受的真实损失，不是零注消除了歧义。the Ancients 更透明，却悄然抹掉道字及源称变化；the Ancient Dao 容易强化抽象道统；Daogu 则倒序并误收进一脉。当前正文已有两方关系，不必用注释先替源文解决它尚未明确的实体类别。故支持 P/C 的本地选择和无注方案，拒绝据此创建新族或共主的扩大解释。

## C02 / P3：接受完整 EN 与0注

本段的仙族七十二洲、仙祖、仙皇一脉构成明确所属，不是1786道古皇宫内人物的连续动作。旧 NOM-000927/ENT-0417 的 owner 不能因为 `Imperial Venerable` 表面相同而吸收这里；旧 AY 的 `of Daogu` 接口尤其没有这个授权。

我独立接受 `the Imperial Venerable of the Immortal Emperor's line`：皇的政治位格与尊的敬称构形可读，所属直接留在正文，源文先仙皇、后皇尊的两个称面没有被压成一个。`descended from ... and nominally ruling ...` 在英语里围绕持衔者展开，中文前置修饰更明显地落在一脉；这是从一脉的传承/名义统治落实到当段持位者的行文调整。其人明确属于该线，这一调整没有另造旁系祖源、实控宗派或另一个帝国，也未把“名义上”删掉。接受这个具体句法，不将其抽象成所有“一脉”皆可只译某一个人的规则。

`Immortal Emperor` 在此保仙皇的帝位性质；远古仙皇 NOM-001063 的 `Primeval Immortal Sovereign` / `Immortal Sovereign` 有特定人物和仙域范围，BS 也把与仙帝的区别留在本地，不能套成此处禁用 Emperor 的全书规则。反过来，本 A 不更改那个旧根。把本句全改为 the Immortal Emperor 会抹掉皇尊表面；Huangzun 隐去此处已明的尊位；无条件缩为 emperor 又弱化尊称。相同衔头在不同所属下使用不必等于同人或同一战力等级。

后半段的数万年闭关、出关、半个大陆、无穷仙气及“似”的不完全断言均保留。长主语后转为短景象句，可连续阅读。正文的所属足以承担身份区分，追加“另一位”、姓名、双帝制度注都会超出本地需要。支持 P/C 的完整零注联合，但不以它批准该 owner 的新合并或所有皇尊新用法。

## C03 / P5：接受完整 EN 与0注

`the three Ancient lineages in the thirty-six commanderies of Gudao` 将中文的郡域、三脉双话题接成空间关系，有 P5 自身并列及 P6—7 地理解释支持。它不是绝对无解释的抄写：`in` 确定三脉在该郡域中，`of Gudao` 形成归属或称名关系；我审的是这些承诺在当前上下文是否成立，而非因没有增加 Realm 就称完全中立。

三脉不被替换为旧 NOM-000918 的古神、古妖、古魔 `Three Ancient Clans`，也不被纳入 NOM-001225/001284 的单一 Daogu 支脉。Ancient 的大写标记当地古系，lineages 保脉的支系关系，未添加三脉的姓名或平均郡数。little happened 与 passed the year in peace 保“不多”和平静度年；They 回接三脉并不把郡拟成人格主体。郡域范围和三脉没有漏掉。

`of Gudao` 确有让陌生读者把 Gudao 当地方名或领有者的风险；P1 同名政治一方、P5 两层地理足以维持此段阅读，不要求译者替源预断一个领土所有者。the Ancients 省事但改源称，Gudao's realm 额外强调统域，Daogu 更有具体错并风险。故接受 P/C 的原完整句与0注，同时明确这一结果不能作为 Gudao 新地理实体、三脉共主或同于旧古道个人根的身份凭证。

## C04 / P33：接受完整 EN 与原200 B注

P/C 都承认 `spilling` 并非原“益处”的直接字义，我同意这个责任判断。益处的 benefit 意义不能在“嘴角不断的—鲜血”构式里自然提供流血动作；按获益读则需要补出谁从何物获益、怎样获益，而不是保守地逐字无增译。P26—32 的挤压、本源耗竭、保护妻子及痛苦，P33 自身的暴增压力、模糊视线和将难承受，共同正面支持伤势恶化、嘴角不断出血。依据不只是益/溢音形相近，也不靠后来事件证明这里原字该换。

`Blood kept spilling from the corners of Wang Lin's mouth` 确定了血向外流出的持续动作，较 appearing 更强；它没有增加喷射、主动吐血、治疗或从血获益。源鲜血的“鲜”未另作形容，但物质、身体部位、不断发生的状态均可读。抽象 benefit 的残留与原异常句法不能同时无损进入正文；在这个位置，spilling 的明确身体动作比保留一个无法归属的 benefit 更能维持叙事因果。

其余整段保留一月、两月、三月到又一年的推进，第八年的当天，虚无如凝固压身，已经模糊的视线和隐约自知将要承受不住。英文未写已经失明、倒下或死亡；`dimly understood` 与将来限度保持认识层次。

原注准确呈现益处、溢出的字面区别，并承认 spilling 是 contextual reading；它不是把“错字”确认为作者事实，也不改变中文。接受正文选择是因上述语境可支持，不是因为“有注就都可用”。支持 C 原建议，原200 B注为联合不可分割部分；不得据此形成无注溢出直译或通用益处→溢出规则。

## C05 / P38：接受完整 EN 与原193 B注；收窄 C 的一项理由

`It would use all its strength` 是本次最需要保住量限层次的选择。“近它全部的力量”仍可提出趋近投入全力、逼近力量上限而未到的竞争；“全部”本身不能把“近”逻辑抹掉。我不采纳把该竞争概括成“主动将努力控制在近全量”的过窄说法：趋近而未至也可能是能力所限，不等于有意留力。此点收窄 C 的理由，但不改变对其锁定载荷的最终支持。

当前句连续以“意念”“不愿”“要”“哪怕死亡”“也要”表达蚊王抗命、不离开和继续送行的意志，不是在测量它已经释放多少力量。译文先以 `a single resolve` 定调，再以 `would` 表达该决心；因而 use all 的全量落在愿望与投入取向，不是叙述者宣告全力已经抵达，更不等于 strength exhausted。P36 的疲惫使这个区分更重要，而不是更可以忽略。后文追赶、被禁锢及失散不充当“近必为尽”的校字证明。

`draw near its full strength` 更留近字，却把这段拒绝离别的意志拉向力量阈值；`nearly all its strength` 把异常动词位置直接定成近似数量；`do everything it could` 保意愿而丢力量构件。原选读较强，且牺牲了趋近未满的可能，但在当前意志段落及完整原注共同保留选择痕迹的条件下可以接受。正文不是因此获得近→尽的无条件替换权。

完整段落的全身一震、嘶吼、八方传播、意念、第一次不听从和不愿离开均被保住。源 P27 是无声嘶吼，本段却写声音传播；英语照各自原段，不替源校声学一致性。`carry him a little farther` 比“更远的一程”多一点低量色彩，确有稍微弱化距离的代价，不能说 little 等于无意义虚词。但这里保有“再往前送”的增量、继续相伴的目标及哪怕死的极限决心，并未断定终点很近或蚊王只愿尽少量努力；其轻微距离着色不构成必须返工的失真。

原193 B注准确保近/尽之别，明确 English takes this as the resolve；对照尽的 exhaust 字义不是本段已耗尽全力的事实断言。支持原 EN 与原注的完整联合，不支持删除原注、宣称源已写尽或把决心升级成既成成就。

## 安装边界

五项文学处分到上述准确载荷及注态为止，任何新改写均不借本 A 自动通过。P 关于 P12 数字、P41/P46 接触动作或其余48段的说明在本轮只是范围背景，不获本 A 的独立预签。SU1787 整章是否具备完整 P/C/A 与所需既有检查，仍由其真实后续链决定；这里不以局部 A 抹掉章级待办。

本轮只提交此候选给 root，没有正式目录修改、Git 写入、中文补丁、旧根重签、英文版使用或新增机械 QA 工具。必要 retained 原件与明确 pin 已足以支撑本裁决，不以缺失旧 build 地址制造新历史门槛。
