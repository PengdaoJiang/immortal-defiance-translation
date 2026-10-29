# V06 488P6／489P45：两完整载体独立 C

C：`/root/review_v02_bounded_names`。P：`/root/complete_su219_221_drafts`。本件只审两份有效 P 的两完整英语段落与各自不可删源注；不审其余章稿，不改变中文、不建立全局新器名。正式目标：`data/editorial/m5/local-20261029/v06-482-489/local-issues-03/counter-review/counter-review.md`。

**结论：支持两项联合表达，无剩余必修，交不同真实 A。** 488P6 的支持是本次新增的有界判断：保留中文“战神车”现面、不作校字，采用 War-God Chariot 全段并保整注；旧 W 的条件候选不等于旧 A 已无条件批准该句。489P45 支持 surroundings 全段并保整注，但不裁定“时间”错误，不排除其有意的幻想读法。以下引用的完整载体及整注为审查对象，不另抄一套 P。

## 1. 有效输入、实际阅读与版本

下列四件在正式 producer 域实际完整读取并核 SHA；由 root 转达的原 P 准确候选确认及唯一正式接入状态接续，不另要求无变化的重复 cmp。

共同前缀 `data/editorial/m5/local-20261029/v06-482-489/local-issues-03/producer/`：

|文件|字节|SHA-256|本次实际对象|
|---|---:|---|---|
|`producer.md`|2772|`D2A9A12CBE80FC22569952BDFF66B0A9267B11B4A75DE42695922222DBF855D8`|489P45 全部理由、竞争路线与未知|
|`proposals.jsonl`|1442|`1028CA0A89599E0A2734F0D98B6B24A7B831D152007ED5CA1886F4DA7A729D44`|第1记录，`V06-489-COLORED-TIME-SURROUNDINGS`；完整 `target_en`＋`required_source_note_en`|
|`producer-war.md`|3003|`2AD7CCAF0A870B2FF9230EF55FA368073109C094ED8A7D6229E255CAC3D4B589`|488P6 全部理由及旧条件说明|
|`proposals-war.jsonl`|1389|`0676DCE9EA681677F2DB71529BC993C88A02DF9652B6D01698B4A8A4F5C0AC5B`|第1记录，`V06-488-WAR-GOD-CHARIOT`；完整 `target_en`＋`required_source_note_en`|

实际生成源：`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，整件 SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。两条 P 的完整 `source_zh` 与生成源逐字相同，段 SHA 也由实际文本重算核同，两目标 `patch_ids=[]`：

- `SU-000488-P0006`，source_line 31546，段 SHA `683B4CB7554EDFC5B38E8B9867BCA904D3AD73C00DC29CE6CECB7C22CBCBCA17`。
- `SU-000489-P0045`，source_line 31662，段 SHA `B092331B8A3C677DAFBD656272BA350A1D786A45A9E2C5EC7A4462566C7E333B`。

为本职判断完整实际读了 485P14–25、488P1–23/P40、489P43–49；为核英语 back 的此前位置，有限定位并读 487P4–6/P14–19/P21–23/P34–36/P38–45/P50–52。其中 487P43–44 的山顶宝塔下相见、488P20–23 的进入与七彩世界，是本句往返场景的直接依据。这是实际必要原文及定位所得段落的读域，不冒称读完四章，更不继承 P 对其余英语的自核为 C 批准。488P22 含既有 `PATCH-GLOBAL-0001`，本次只读取生成后原文，不处理该补丁。

## 2. 488P6：保战字、回指线索及旧条件如何在本次处分

### 旧许可的准确边界

本次沿原领域原件实际读取，而非以临时 navigation 的摘录充当旧锁：

1. `data/nomenclature/batches/attempts/m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md`，225104 B，SHA `E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7`，完整 L417、421、455、465。L421 明指本处 488P6；L455 的 War-God 以正式保留不纠为条件，末尾仍待中文局部裁定，不能截去条件冒称 accepted。L465 的常规主形为 **God-Felling Chariot**；它明确认为 God-Slaying 的杀死意过重，本次不能把 Slaying 当作既准对照。
2. `data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md`，13681 B，SHA `B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B`，实际 L23–29，所用核心 L27 明保战／射竞争字有限未决。
3. 当前 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.reading.json`，SHA `9110A3F6864E71E3757A9DE2DC5F16CB7ADDCABCA1337873A4D862F7B1A79A66`，完整 `/item_records/46`；其必要 item 及候选原件沿明确指针读自 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-20261013.producer.json`，SHA `E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8`，`/item_records/46/exact_current_projection/item` 与 `/rendering_candidates`。当前 selection/n4 和原件说明共同指向 NOM-000430、ENT-0165 的 God-Felling 主形，而不是把备选 God-Shooting 当最终名。
4. 当前 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023-adjudication/adjudication.json`，SHA `32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6`，完整 `/item_adjudications/46`。它明示继承原完整条件及未决，不消除具体冲突；记录中 accepted 不取消上述 L455、A27 的当地限制。

这些准确旧边够说明此处并非无旧处理，也够说明旧条件未自动兑现；无需重抄整器物链或对全史不存在进一步裁定作负证。本件不使用旧 actual-use 索引为空来证明源无用例。

### 新判断：可以保留不纠，不必假装已校才可译

我支持本处**中文仍按“战神车”读取并保留，来源、作者意图和战／射关系不裁成已解明；英语以该表面作 War-God Chariot，和完整说明共同消费**。这是一项明确的当地保留方案，不是宣布新中文规范名。不同 A 若采纳，须明确处分这项保留源面与联合英语；它将允许本处 M5 消费，而非追认旧 W 早已完成无条件裁决，更非解除全书战／射未知。C 不代替 A 宣布那一正式接受。

正面理由并不只有“不改中文”：485P18–24 连续称射神车，写得到传承、开第一道封印及魂兽／车刺变化；488P6 又把开第一封印的车和司徒南三招列为王林已有攻击手段。回指已有车的阅读有实际连续动作支撑，不需要因一个字形引入另一件新获车。与此同时，这些线索不能证明“战”必是误字，不能确定其为正式别号，更不能在英文补出该辆的序号或抹去原有三辆的实体区别。P 注中的 “points back to the chariot already in use” 在此是有根据的当地指称判断，不是对整个器物谱系的强行合并。

**候选比较。** War-God 留住战神＋车的可读构形，与旧条件词串一致但不靠一致即获准。Battle-God 也能表达武斗，不是错误；War-God 更自然凝练，不需要剧情真的出现一位战争神才可作器物威称，也不据此借入某宗教神祇。Zhanshen Chariot 可保音形差异，却隐去此处透明的战意象。直接 God-Felling 更利于认物，但在未校中文时抹掉战／射表面；仅说 the chariot 也损失具名威称。两者不能无说明替代 P。选择 War-God 不扩成全局正式别名。

**完整英语审查。** 第一短句的 “lacked no offensive forbidden arts” 在这份已有手段清单中读为不缺攻击手段，而非他穷尽天下全部禁法。forbidden arts 保源禁法的名目语气；488P2–5 谈仙术模仿及品阶，不提供全局禁止修习的门规事实，本句也没新增任何禁令。不能由此把所有禁法、禁制或挪移接口统一换词。第二句保 Situ Nan 的三式数量和所属；“with its first seal opened” 有 485P20/P24 的实际开启支撑，并未凭空断言已开第二至第五。末尾 “all means of attack” 让招式与器物并列为攻击手段，不额外把器物本体定为某一独立仙术类别。两句完整，未漏源内另一动作或条件。

485P15 的“第五”与 P20/P24 的“第一”确实并存；这里保 488 明写的第一，不修此前数字，也不让本条注冒做另一争点的裁定。P 的最小完整源注已说明此处与常规主形不同、回指线索及不立新器／不作中文校正；不另要求塞入全部旧器史。**处分：支持 `proposals-war.jsonl` 第1记录完整正文＋完整必注；单独摘 War-God 词头或删注均不在支持范围。**

## 3. 489P45：surroundings 是有损的场景取读，不是证明时间不可能

此处真正竞争不是英文能否顺口，而是中文“时间”能否仍是有意对象。**字面 seven-colored time around him changed 完全可作为幻想句成立**；时间显色、时间状态变化都不必先具备科学解释，也不必附带加速／倒流才可读。因此我不以“未说明时间机制”证明时间必错，更不把“世界”认作已有校字。

另一方面，488P20–23 已给出进入七彩门、眼前展开七彩世界；P40 再定位世界的一处；489P43–45 是留简、抓取、接触即变、视野模糊再清晰、人在山顶塔下。其明确可复原的叙事功能确为所见环境转换与位置返回。P 的 surroundings 将这条空间／感知链置于正文中心，不增一个可命名的传送术，也不一定认定独立宇宙。它能使该完整段落在尚未裁定时间字意图时可读，故可作为有界编辑取读。

**真实代价保留。** surroundings 在正文中确实失去“时间”作为名词的直接时间意义；不能说它是零承诺的逐字译法，也不能靠泛称覆盖便声称没有信息损失。反过来，world 虽与邻源更同字，却更像把“时间”径校为“世界”，又会抹去同一时间意象。字面 time 最忠实留表面，surroundings 最贴当地转换叙事；两者各有真实优势。我支持后者并不是排除前者，而是接受 P 明示且有限的取读及其补偿条件。

P 的完整源注先给 Chinese reads 的 time 表面，继而明确空间链／前文 world 是取读依据，声明不改中文，并以 intentional remains unresolved 留住有意读法。这足够让读者辨认译文作过实质选择；没有把竞争降为已证笔误。注必须随完整正文保存，不能只剩“spatial context”一句。中文现面、时间是否有意、是否另有时间现象仍未决；无须先假修字解除未知，亦不声称本注恢复了正文中全部即时时间感。

**完整英语审查。** “The instant his hand touched it” 保手接触玉简即变的先后；it 可承 P44 玉简，无需在本段重复新的器名。“the seven-colored surroundings changed” 保七彩及骤变，骤然性已由句首 instant 支撑。第二句 “It was as though the stars wheeled and shifted” 保斗转星移的星象转移比况及好似，不写实际斗宿移动或天文时间流逝；它不是本次新命名的术，也不是古籍直接借用认定。星群的整体英文表达没有把七彩误作七颗星。“His vision blurred; when it cleared” 保眼前一花／恢复正常；“back beneath the pagoda on the summit” 有 487P43–44 的原出发处、488 的进入链与 489 当前落点共同支撑，不是在此添一趟别的行程。没有增加时差、灰衣人与天运子的身份结论，亦未把 P48 的人物自述预先裁成事实。

**处分：支持 `proposals.jsonl` 第1记录完整正文＋完整必注；不支持删除注后的 surroundings 单句，不批准把源时间批量改成世界。** 本次没有主张新的外部词源或专业机制；星移比况仅按此处完整中国原文审其英语表现，不将旧别章招式名移入。

## 4. 冻结及下游范围

本 C 已完成两目标全部实际文学判断，不存在待作者后继的必修。未知按上文留存：战／射字的来历和全局名关系，时间的有意性及其与环境转换的关系，都不是本次已经解决的中文事实。旧主形及旧实体限制不变，其余英语没有取得本 C 的整章批准。

本件以此候选准确字节冻结，给 root 原样接入所列正式目标并核同后交不同 A；不冒称本人读了随后尚未安装的新地址，也不以重复无变化 cmp 新设手续。最终文学接受仍由实际独立 A 对两 P 与本 C 作出。
