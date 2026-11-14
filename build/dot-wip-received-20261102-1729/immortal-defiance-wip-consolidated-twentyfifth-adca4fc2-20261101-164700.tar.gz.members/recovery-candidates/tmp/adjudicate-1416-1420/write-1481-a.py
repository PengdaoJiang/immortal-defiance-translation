import json
from pathlib import Path
repo=Path('.')
batch=Path('data/editorial/m5/local-20261031/v10-1476-1483/local-surfaces-03')
c=json.loads((repo/batch/'producer/carrier.jsonl').read_text())
text='''# SU1481 P41：为何人来之时——独立完整载体 A

2026-10-31。实际独立终裁 A：`/root/adjudicate_1416_1420_surfaces`。实际 P：`/root/resume_1315_1322_drafts`；实际 C：`/root/review_1416_1420_surfaces`。三者不同；本人不生产该章英文、不代 P 修改载体，不以 C 的支持代替自身语义判断。

**终态：接受下列唯一完整英文段落与原完整必注的组合。** 正文选择“为何在来时杀人”的问责方向；“为谁而来”仍是有同场正证的真实竞争，并未被判错。没有删改中文人字，没有裁定误植，没有整章接受。Fellow Daoist 是本句鲁夫子对王林的实际礼称；本次不把其他人物的局部 Fellow Cultivator 接口泛化到受称王林，也不反向建立全书 Daoist 统一替换规则。

候选：`[historical staging path omitted]`。拟正式域：`data/editorial/m5/local-20261031/v10-1476-1483/local-surfaces-03/adjudication/1481-P41-A.md`。本人仅写候选；root 原字节放域后，仍须由本人另行 cmp／bytes／完整 SHA-256 确认冻结。本文不预报该步骤已发生。

## 1. 准确输入与本人实读边界

以下均消费 root 已告知的原 P／C 本人正式域冻结事实，并由本 A 复核实际字节和完整哈希；冻结原件中较早的“拟放域／等待”措辞不被误读为当前尚无有效 P／C。

| 输入（均在本批 local-surfaces-03 下） | bytes | SHA-256 |
|---|---:|---|
| producer/1481-P41-P.md | 6210 | 1DCDBA8FF84374DD6F128A2E52D2C891E8845D14600F7959D56FD15905740BE3 |
| producer/carrier.jsonl | 1040 | A8B0AEBB02AAD61BD89828E56EF9E380DC4BA7D8529746B6EAB84BDA605D1A0E |
| counter-review/1481-P41-C.md | 11619 | D8D220AE7F6AFDC29B92F713AC92C60419B3FC0C3C77E5C2B900CFB21576A842 |

本人已完整读上述 P 全文、C 全文及 JSONL 的完整中文／英文／整注，不能把本次对象缩成一个 why 或一个礼称。实际读的必要生成源为 **SU1480 P35–60、SU1481 P34–54**；未称本次全读两章，亦不借 P 的八章／全章阅读替本人背书。先前已实际核过、现未变的名称有效根和规则继承；本案另实读 PLACES/15、PERSONS/55 的当前本书义／选定形式／设计与 owner、相应 C/A 条目及下列实际礼称表，不重复未变全文作为仪式。

生成中文来自 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B／`BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；清单 `data/source/history/source-units-8E0A7047DCB2.jsonl`，1370066 B／`8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。SU1481 实际题头为第1491章《一声道友尽沧桑》，54 段，unit critical `D1A13B964FA6C03F8478CAD8B314C48166D5CAA503D46FD67A3278F844E0B87C`。本对象 `SU-001481-P0041`，source_line 91143，critical／diplomatic 均为 `44A932F79FF9F96BAE32135CACB88FCEDF7DB4D0B5EC6AE2A91AC3FB10A15998`，实际 `patch_ids=[]`。以真实段锚为准，不从题头正常与否推定该句正常。

## 2. 唯一受准的完整组合

### 中文锚（原样；不是校改提案）

> {{ZH}}

### 完整英文

> {{EN}}

### 完整必注

> {{NOTE}}

以上正文与注同时受准。不给去注正文、删去末句的半注或随后自行改写的正文预签接受；新改只按实际影响范围处理，不连坐本章无冲突部分。

## 3. 问责读法成立，但不是“人必衍”的证明

本句先借旧日联手与有限交情建立本应欢迎的礼貌前提，转折后点出十一名布阵者被杀，叙述又明确声音转锐、双眼眯起。紧接的 P42 王林第一回应是“杀人自有王某道理”。由这套实际问答关系，英文把发问核心放在 **why … did you kill eleven men**，不是凭英语顺畅替中文删一个字：鲁夫子是在追究来者杀其布阵者的理由，王林承认自己有杀人的理由而拒绝详答。所选方向能让寒暄到冲突的转折连续发生，也没有提前替王林说出报复缘由或把鲁夫子的责问变成叙述者已证实的道德结论。

然而，P42 不止第一半句。王林随即指向血神子并说“我只要此人”，这也是 **为何人＝为／何人、为谁而来** 的正面同场证据。不能因为这一句同样可以理解成主动解释来意，就称它对竞争毫无支持；也不能拿前一半“杀人自有道理”将后一半消音。若发问追索“你为谁而来，却杀我布阵者”，王林指认目标恰有答复功能。这一路比普通“中文不顺所以删人”更值得保留。

独立权衡后，本 A 仍接受当前问责主线：原句的“但”、杀人宾语及冷厉收束把十一名死者放在当场冲突中心；P42 先处理杀人理由再说明所要对象，支持英文先问为什么杀人。for-whom 若成为正文唯一方向，则要重新安排“来之时”与后半杀人的句法关系，且把来意对象推为首要问项。它能成立，却非不付语序／重点代价的唯一逐字对应。当前正文同样有代价：**人所容纳的来意对象线索未进入正文提问，而移由必注保存**；本案接受的是这一透明但非零损失的分工，不是宣布 why-kill 吸收了另一读法的一切意义。

把“人来之时”理解为另有人到来，也并非字面绝对不可能，但本句接连用道友／你我指向王林，前后行动和回答均围绕王林来此，没有引入第三名来客的支持。它不足以要求当前正文另添一人。机械拼成 why person when coming 不能成为文学英语中的无选择中立方案；改作 How could you kill … 又会把询问原因偏成道德惊斥并弱化来时关系。故均不替换当前对象。

**处分 P 与 C 的理由边界：**采纳 P 所举当场问责与直接回应证据，但不将其升级为唯一校字；采纳 C 明确保留的为谁而来竞争，且以 P42 的后半回应给予实质权重，而非只在结尾留一句空泛不确定。C 支持整注不能自动担保整段；本 A 先独立判定正文是可成立的选择，才接受注所承担的余义披露。

## 4. “来时”、十一人和星阵：整段的实际行动承诺

1480 P50 交代以众多修真星组织的现场阵势及布置工作；P51–53 分处十一道剑气的杀人过程，P54 显出震动，P56 才写王林本人出现在阵外。因而英文 **when you came here** 及注中 **on arrival** 只能在本段读为这一来临事件／到来过程中的杀人，不能偷换成“王林已进入阵内以后才杀人”，也不能抹去剑气先至、本体后到的明确顺序。原句本来就在以“来临／来之时”追究这一轮杀人，普通英语 when … came 并不精确承诺抵达那一瞬间先于剑气。正文未加 after entering、inside the formation 或 after his arrival；在此前行动序列下，当前措辞可承受这层范围，故不因可作更精密改写而退回。

**eleven men setting up my planetary formation** 保持十一这一确数，并以正在布阵的身份锁定被杀对象；不把他们全改成鲁夫子的弟子、族人或整座阵法的全部参与者。men 是此处人物群体的普通英语表达，不另登记一条人物性别／门属设定。源“杀我星阵布阵十一人”既有“我”的说话者口径，也有作业关系；英语 my 维持鲁夫子宣称的控制／属己关系，不核定星阵中全部星球的私人产权。

planetary formation 在已读现场的多星阵势中有具体所指，不是单颗行星表面的一座普通建筑，也不是天上星座；它是小写普通构式，未另立 Star Array 专名。当前正文不替鲁夫子补出十一人的姓名，不替王林增加误杀、不知情或事先警告等情节。原有阵势规模、剑气路径及谁为何被杀由邻段原叙事承担，不要求本句复述全部前章，也不能在安装时为求独立可读而扩写这些未在载体中的内容。

## 5. 联手、交情、自称与礼势：不能把别人的接口搬来

**We fought side by side** 对应曾经联手，邻段 P34／P36 的旧事回顾和 P44 对短暂联合的说明允许战斗合作义；side by side 是英语中共同作战的自然说法，不据此增加两人当年身体始终相邻的位置图。英文过去时已把旧事与 today 的当前相逢分开，虽未逐字输出也／曾的全部助词，却没有写成首次联手或本次并肩。

**There is some friendship between us** 把“算是略有交情”的有限关系放在 some 中。与“勉强算有一点交情”相比，这句弱化了算是的自我衡量痕迹；但 some 不等于深厚情谊，且整段明确由鲁夫子借旧关系要求对方给面子。P44 又明示两人实际联合并不长。这一有限、带修辞目的的说话者主张可以成立，不据此把亲密友谊认证为叙述事实。

**I should have welcomed your arrival gladly today** 处理鲁夫子以本名自称及“本应喜悦相迎”。I 的收益是英语直接交谈自然；损失是源中第三人称自称的自持姿态不再由姓名重复显现，改由礼貌前提和随后的转锐承担。should have 置于 But 之前，表示原本应有的欢迎被这次杀人破坏，不凭它新增一项实际未履行的正式礼仪。gladly 保持喜悦，不改成外加的宴请／隆重仪式。

本句 **Fellow Daoist 的受称者是王林，发话者是鲁夫子**。它不是 P36 王林称鲁夫子，也不是 P37 王林称炎雷子。PERSONS 对另两人的实际 Fellow Cultivator 用法有其对象和载体，不是所有汉语道友都必须换成同一英语词面的全书法律。反过来，本句接受 Fellow Daoist 也不撤销那些不同对象的既有效决定。

当前 WANGLIN 有效命名链沿其社会称呼表，已明确给出 Fellow Daoist Xu／Fellow Daoist Wang／Fellow Daoist Wang Lin，并说明 Daoist 是本虚构修行世界敬称，不认证现实受戒身份。原表本身并未替每一个新裸呼语做完文学判断；本案的裸 **Fellow Daoist** 由源两次裸道友及鲁夫子的真实交涉语境承担。说话者先谈往昔联手与交情、继而质问，P48 又以王林道友和欠情提出请求；这是保有同道礼面而要求对等尊重的交涉，不是师门称谓或授予宗教资格。省去姓名与原裸呼语相合，不私加 Wang／Wang Lin。Fellow Daoist 在这里可承载这层礼势，故准用，不是仅因表里出现过该字符串就自动批准。

P37–39 的 Senior→Fellow／Senior 转换涉及炎雷子与王林具体的修为、记忆和礼让；不能把该段的转折全部移到鲁夫子嘴里，声称鲁夫子刚刚把前辈降为同辈，或宣布本章一切人际等级已被拉平。C 对受称者及语用边界的限缩正确；P 关于“本章从 Senior 到同辈”的宽说只能作为邻场背景，不能充当本句新发生同一称谓转换的证据。

**Master Lu's voice sharpened / His eyes narrowed, a cold light showing within them** 连续保留言语、眼睛和寒意三个层次。以 voice 处理言辞一锐，少了言词措辞本身的直接标签，但前述质问已实际体现内容变锋利，不会只剩音量变化。cold light 是眼神的叙事形象，不新增法光攻击。源句末叹号改用问号会减少表面爆发标点力度，然而 why 质问、But 转折和 voice sharpened 保住追责的锋芒；没有把鲁夫子写得平和请教，也未提前让他动手。

## 6. 必要准根及其不扩大范围

以下是实际消费的准确已准根，不是本 A 重新命名或借准根自动批准整段。当前大 P 原件按 reading locator 的 pinned Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 读取并核对原 bytes／SHA；不把 reading 的摘要投影伪作原大 P。

1. **朱雀星，PLACES /item_records/15，NOM-000196／ENT-0060，REND-000485，Vermilion Bird Planet。** 本书义为完整修真星体，不是朱雀国简称、神兽本体或天空星象。当前 P `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json`，5497456 B／`D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948`；同 stem `-counter/counter-review.json`，123083 B／`6CA67EBC9D670DCCDD7CB3A8A11109795530CE91A52836616FAEEAA2465BDBF1`，`-adjudication/adjudication.json`，305580 B／`CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10`。相应 /15 当前 C/A 为有效旧链承接，不冒称它们重做新文学阅读。本段所忆同一星球，on 的场所用法适用，不另给朱雀文化作外部神话认证。
2. **鲁夫子，PERSONS /item_records/55，NOM-000942／ENT-0425，REND-002157，Master Lu。** 当前 P `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json`，3574418 B／`766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`；同 stem `-counter/counter-review.json`，53763 B／`F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E`，`-adjudication/adjudication.json`，142149 B／`6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9`。相应 /55 有效继承；另实读 `M3-persons-20261007-complete/current-decisions.md` L40，33733 B／`82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478`。Master Lu 保整体道号与夫子敬意，Lu 不核定本姓，Master 不认证师生、学院教授或孔子身份；本句叙述的所有格自然可用。
3. **受称王林的社会称呼接口。** 沿本人在前案已实读的现行 WANGLIN NOM-000005 完整本书义／准形／owner 和相应 C/A，不重做未变王林定名。现行 stem 为 `data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018`：P 408379 B／`C9E7D5B878D13866AC2AE0090700EE3B596586063D06AD5E1E29BEFEBDF82D6B`，C 121587 B／`65BFF78AFFE59EAC7EA0346334F48F501BAFEBDEC54AD7549B84D61BCD85B364`，A 108504 B／`B045A0D8838E541570D4139D74DE22CC5ED6F429BE07E590D95D5C5798A4297E`。本案另实读其有效原 `data/nomenclature/batches/attempts/M3-wanglin-20261007-complete/original-evidence/01a1147c-705c-70d2-ae67-85a815da90fc/representation.md` 执行范围、姓名及社会称呼相关表，17022 B／`6DA88C11402F0F480CAC652778127BFEC9E955B1A2E79285F537E041278E7148`，尤 L33。只承接适用构式和限制；新裸呼语的当地用途由本链第5节实际承担，不新造 Wang Lin 的 alias。

本案无须外部字典来证明源人字应删，也无须英语小说／平台译名或全书检索；没有以这些方式制造中文校勘权。

## 7. 整注的足够性与最终责任

整注先显出完整不稳片段“为何人来之时”，再列 why／person／when coming 的可见线索，说明正文选择杀人问责方向，随后明确不确立删人，并给出为谁而来的竞争。这不是把三项英语提示宣布为唯一互不重叠的中文分词：为何可作 why，亦可在竞争中读作“为／何人”。后一整句正是防止前述提示被误读为唯一句法的必要限制。

注没有宣告“正确中文应为为何来之时”，没有称作者误植，也没有为全书同形授权处理。它同样不替正文新增某人姓名或核准问句究竟为谁。既有正文虽选择明确，但已由第3–5节判为有本地依据且代价可承受；这时保留整个注才能让读者知道正文所放弃的竞争，而不是拿脚注挽救本来不成立的英语。

因此唯一最终状态为 **accepted：第2节完整英文＋完整必注**。不是无注批准；不是中文改字；不是独立许可 for-whom 替代正文；不是对 SU1481 全章、题头、其他道友载体或 M5 整体的接受。P、C 原有事实核对、声源边界、无权扩义及准确消费责任全部保留。原作者仍须准确安装这一整段及整注，并完成其负责的完整生产／自核；本 A 不代报全章已过，不要求重复已完成且未变化的全文语义阅读。实际新冲突只在其影响处窄退，未变有效旧结论继续继承。
'''
text=text.replace('{{ZH}}',c['zh_critical'].strip()).replace('{{EN}}',c['en']).replace('{{NOTE}}',c['notes'])
p=Path('[historical staging path omitted]');p.write_text(text)
assert '\n> '+c['en']+'\n' in text and '\n> '+c['notes']+'\n' in text
