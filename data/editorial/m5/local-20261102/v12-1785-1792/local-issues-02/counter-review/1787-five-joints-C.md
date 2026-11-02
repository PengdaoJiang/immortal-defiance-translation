# SU1787 五完整联合：独立文学反审 C

反审任务：`/root/review_1787_five_joints`；日期：2026-11-02。

正式拟址：`data/editorial/m5/local-20261102/v12-1785-1792/local-issues-02/counter-review/1787-five-joints-C.md`。本文件仅为独立 C 候选，root 是唯一正式写入、收件与 Git 出口；不代 A、不签整章。

## 结论先行

建议支持 C01—C05 各自原锁定的**完整英文段落与注态联合**，无须改写这五项。C01/P1、C02/P3、C03/P5 的 notes 各为准确空串；C04/P33、C05/P38 的原注是此次支持对象不可分割的部分，不得在安装时删注、改成无注许可。该建议不是五个词头的通用许可，也不完成本章其余48段或全53段的 C/A。

支持 Gudao 是本两句的局部行文取舍，不是建立一个新族、新国家、个人领土或三脉共同首领的阳性认定；支持 P3 的 Imperial Venerable 是仙皇一脉此处新实际用途的独立判断，不能沿用道古皇尊的 owner。P33/P38 的正文均作了有意义的上下文选择；原字面及损失须随原注保留，不能伪称无解释的拼写转写。

## 完整输入及实际阅读

已完整阅读并独立比较原 P 的所有论证、五条 carrier 的全部中文、英文、注释，不仅审词头：

- `data/editorial/m5/local-20261102/v12-1785-1792/local-issues-02/producer/1787-five-joints-P.md`：10592 B；SHA-256 `8C1D7073548A50FCF78D2C4ACC8C89E571E8A54F3B8AC7A6BE6AB94C9F34E5E7`。
- 同目录 `1787-five-joints-carriers.jsonl`：3699 B；SHA-256 `6C844234BBD40BF689DAD2DD0C097F3E9AAF89683FF33DFB4E9D15C7ADD70E83`。

两文件实测身份与派发相符。以下 C01—C05 精确指向该 carrier 的 object_id 和 source_paragraph_id；正文不另造第二份载荷。

本轮源文 reader：只读 `git show 340d9c4e502b9ae3a60f0f9593f50b4d82941674:<path>`，按 SU/段 ID 输出。该 pin 有实测对应可达 ref：`refs/heads/main`（检查时 tip `084857b84bd694f358e8954a6389d3cbeeb14b01`）。使用路径：

- `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`：SU-001787 全53段连续阅读；另读 SU-001786 全58段作为前接，重点 P51—58 的道古皇尊与本章 P3 的身份区别；SU-001960-P0024—P0029 仅用于核实 Gudao 个人根的限制，不把后出信息写入本章正文。
- `data/source/history/source-units-8E0A7047DCB2.jsonl`：SU-001787，显示1796《倔强的意志！》occ1，53段。五个争点 native 字面与 carrier 相符，源 unit 无 patch；不是从源清理日志或英文版本立论。

必要根读取范围（JSON pointer 采用零基下标）：

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022.producer.reading.json` 的 `/document/item_records/66`（NOM-000927）完整记录、`/112`（NOM-001419）个人根及其实际构形限制、`/73`（NOM-001063）远古仙皇的限定记录；同名 cultural 目录的 `-counter/counter-review.json` 与 `-adjudication/adjudication.json` 中 NOM-000927 的准确当前处分。旧不变链继承，不重新给 M3 盖章。
- `data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/item-adjudication.tsv` 中 NOM-000927 完整行及同目录 `adjudication.md` 的 AY08；该 A 明确保 Daogu 政治归属，不变成 Gudao 个人。当前 NOM927 的实体限定已改到 SU-001697-P0047，不回用旧错误 SU-001082 跨词锚。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.reading.json` 的 `/document/item_records/38`、`/62`、`/107`、`/115` 完整记录，以及对应 current cultural C/A 四项；分别是 Ancient Clan、Three Ancient Clans、Daogu lineage、Daogu Clan，不是本次古道词形的自动许可。被 reading ref 缩引的三项 item 正文已用上述 pin 的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json` `/item_records/38`、`/62`、`/115` 读取。
- 同 pin 的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-20261013.producer.json` `/item_records/177`（NOM-001406）完整记录，包含 `effective_current_original_P_operations` 内保留的 AY L475 完整原行：Commanderies 是功能对应，不声称中国真实郡制；Ancients 是原古族集合的限定，不因此改本段古道为古族。亦读同 pin 的 TITLES.final-20261013 `/item_records/66` 原记录，仅补足当前 reading 明确指向的旧内容；旧 owner 错锚不恢复。
- 补读 retained AY 原 P `data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md` L300—313（含完整皇尊 L308）：实测117131 B、SHA-256 `A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405`；同 local-issues 的 `original-evidence/01a115c3-0f74-7f70-af99-79e0ecbfbb49/counter-review.md` L125—165，含完整 AY08 及必要前接。P/C 均把皇位、战力、授衔和持有人分开，未授权从 Daogu 偷换为当前仙皇一脉。

本轮未宣称重读全部 M3、全书术语历史、AY/BS 全包或所有实际用法。旧选择表中的 build 地址不被重建，未作全局 hash 搜索；实际使用上述准确 retained domain 与明确 pin 的必要原件。不存在以有限索引无命中证明“全史无准”或“本章出现新族”的推断。当前根、所保留的完整必要原行及实际 native 足以判断此次局部取舍。

## C01 / SU-001787-P0001：支持完整 EN + 0 B 注

首句保留第六年的时间层、王林进入的虚无及仙罡法则关系；后两分句保留大陆平和、没有战乱、双方摩擦不多，没有把“不多”升级成毫无摩擦。句法自然，叙述全景转入两个方面的政治关系，未转成王林所知的间接报告。

原文确实是“古道与仙族”，不是“道古与仙族”。本章 P2—3 的七十二洲及仙皇一脉，P5 的三十六郡/古之三脉，P6 的洲郡和 P7 的仙古两方领地，为 collective/territorial 读法提供了正面上下文，不能把 Gudao 只理解成正在做某个动作的个人。不过，这些锚也不能独自证明存在一个正式名为 Gudao 的新族，更不能排除个人名指代其一方的转喻。

我支持原文 `between Gudao and the Immortal Clan`：两方并列可成立；不补 Clan、realm 或 ruler，保持原专称的未完全解开的边界。其代价是真正保留音译的不透明，以及与既有 Gudao 人号的潜在联想；此代价没有被“零注”消灭。相较之下，the Ancients 更流畅且便于接地理，但会把当前道字及原称变化无痕取消；the Ancient Dao 将它读成整体道统/理念的风险更大；Daogu 则不仅换序，还把三脉范围压进一脉。现句的最小承诺较好，完整上下文足以承载，零注可支持。

## C02 / SU-001787-P0003：支持完整 EN + 0 B 注

这一段不是前章站在道古皇宫的皇袍男子的继续活动。源文清楚给仙族七十二洲、仙祖、仙皇一脉；当前 NOM927 的道古 owner 不覆盖这一处，不能因英文同衔而合人。

`the Imperial Venerable of the Immortal Emperor's line` 让本地所属在正文直接可读，保留“皇尊”与先出现“仙皇”的两个表面。descended 与 nominally ruling 在英文中围绕当段持衔者及其一脉展开：没有把名义统治写成实控，也没有否认统治权由一脉承继。虽把中文长前置链转为英语主语后修饰，局部政治意义未变。数万年闭关、出关和半个大陆“似”被无尽仙气笼罩也都在整段中准确保留。

我独立支持此处继续使用 Imperial Venerable，而非继承同形词头即自动通过。the Immortal Emperor 更简洁，却会吞掉源后写皇尊的区别；the emperor / Sovereign 减弱尊的正式称谓构形；Huangzun 保音而遮蔽此处已经明确的帝皇尊位。相同称号并不要求相同人物或相同制度级别，本段前置所属能阻断最有害的身份混同，无须补姓名、补“另一个”或用读者注解释未写出的双帝结构。因此原零注成立，许可只到该完整段落。

仙皇一脉中的 Immortal Emperor 也不能被旧“远古仙皇”的短式 Immortal Sovereign 自动覆盖：该 NOM1063 明确约束远古仙域人物，排除其他仙界统治者；旧 P/C 的皇/帝区分不是全书无条件统一表。本句在仙罡七十二洲的世系/名义统治语境下，Emperor 能给出仙皇的帝位性质，又以另一个 Imperial Venerable 保住源文两个称面；支持此完整构式，不将其扩大为远古仙皇的后继改名。

## C03 / SU-001787-P0005：支持完整 EN + 0 B 注

`the three Ancient lineages in the thirty-six commanderies of Gudao` 把中文两个并列话题在英文中接为当地三脉。P6—7 接续洲郡、两方领地，支持此空间容纳关系；这不是把“of”说成零解释，而是有本段前后文支撑的选择。三脉在此为地方政治/血统支系，不可机械换成旧 NOM918 所指古神、古妖、古魔 Three Ancient Clans。little happened、passed the year in peace 保留了“不多”与安静度年的叙述强度，They 可承接三脉，不要求郡成为有意志的人物。

of Gudao 仍容纳归属或人名转喻读法，且单名看似地方名的可能性真实存在；我不将其升格为命名权属结论。相比 Gudao's realm，现句没有新增国家头；相比 commanderies of the Ancients，没有静换古道为古族；相比 Daogu，没有把三脉压成一个支脉。三十六郡与三脉两层没有遗漏，也没有预补各十二郡或统一首领。此完整句与 C01 联读，零注可以承受；两个句子均不得被拆出用来创建新族根或覆写既有 owner。

## C04 / SU-001787-P0033：支持完整 EN + 原200 B 注

此处明确发生了语义取舍，不仅是近形字技术处理。原“益处”作为 benefit 的常用名词意义，放在“嘴角不断的—鲜血”的位置，不能自行给出血液流出的动作；正文选择 spilling，确实补成持续流血。反向理解为从血获益会把这一节转成得到助力，但源段没有获益的施受关系，而 P26—32 连续压力、本源枯竭、保护妻子、疼痛，P33 本身又写暴增挤压、视线模糊、将不能支撑，共同支持恶化的身体症状。这里是连续正面语境，不是仅凭益/溢的形音相近猜校。

`Blood kept spilling from the corners of Wang Lin's mouth` 比 merely appearing 更明确地给血流出；但它不新增吐血攻击、伤口位置或治疗效果。保留鲜血的“新鲜”形容不是此处辨义必需，blood 已保所述物。其余整段完整保月数推进、又一年、第八年这一天、虚无似凝固压身、视线渐模糊和“隐隐明白/将要”的认知与将来限度，没有写成已倒下或失明。

原注准确说源为益处而非溢出，并明示 spilling 是上下文读法、不是中文校改。它没有把拼写错误认证成作者事实。注不能替正文免责，但在上述正文选择已有语境支撑后，恰好保住真实不规则字面；支持原完整段与原注绑定。不得删注后将其列成无争议源文直译，也不在本次修改中文。

## C05 / SU-001787-P0038：支持完整 EN + 原193 B 注

“近它全部的力量”可竞争地读作趋近其力量上限，不能说“全部”二字已逻辑排除近似量。与此同时，正文不处于力量测量或能力抵达说明，而是蚊王第一次拒命、不要离开、哪怕死亡仍要送行的意志陈述。前面的疲惫不堪与本句的“哪怕死亡”让“投入所有力量”的意愿比“将努力量控制在接近全量”更符合该情感推进。后事并不能证明源字应改尽，也不需要拿后事完成这种证明。

我支持 `It would use all its strength`：would 承担决心，不认证它后来实际达到、释放或耗尽了全部力量。与 nearly all its strength 比，它保留全部的投入取向而不把近误定为数字量词；与 draw near its full strength 比，避免把当前牺牲意志主要写成靠近某个能力阈值；与 do everything it could 比，保住力量构件。这是较强但有根据的选择，不是机械同字认定。

整段其余部分也成立：shuddered and roared、八方传播、意念传达、第一次不听从与不愿离开都在；没有为适应之前的无声叙述而删去本段有声传播。`carry him a little farther` 比单用 farther 多一点语用上的低量色彩，但在“更远的一程”且只求再送一段的当前语境中，可作为追加行程的表达，不宣告终点距离很短，也未削去哪怕死的决心；不构成阻断性失真。此支持不扩成所有“更远”都需加 little 的规则。

原注准确披露近/尽的不同，以及英语按 use its full strength 选择；“尽”的 exhaust 是对照字义，不是声称本句已经把力量消耗殆尽。中文未变且竞争读法没有被掩埋。支持原 EN 与原注作为一个对象，不支持把本结果推广为近→尽的通用自动修正。

## 处置与权限界限

五项建议均为“支持原锁定完整联合，保上述限度”。其条件是意义和使用边界，不要求增加新的正文或注释字节。后续 A 应读完整 P、carrier 和本 C 独立处置；本 C 无未来 A 身份或接受状态。

没有核发 Gudao 新族/新地理实体 ID；没有将仙皇一脉的皇尊合并到 NOM927/ENT-0417；没有改中文源字、重开旧命名根、导入英文版、替其余48段预签或启动 M6/M7。当前五项结论形成后，不再以无关旧地址不可读扩大历史审查门槛。
