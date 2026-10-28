# V03 local-issues-02：五记录新增称形与完整载体独立反审

- C task_id：`/root/review_v02_bounded_names`；role：counter-reviewer；stage：M5；context_policy：full-context。
- P task_id：`/root/complete_su219_221_drafts`。
- 日期：2026-10-28（UTC）。
- 正式意向：`data/editorial/m5/local-20261028/v03-153-162/local-issues-02/counter-review/counter-review.md`。
- C结论：祖魔输入身份的错误已由真实P2准确纠正；在P1＋P2有效表示下，无剩余必须返修项，可交不同真实A。不是accepted状态，不批准任何整章。

## 1. 精确有效输入与本C范围

完整实读本包P原件与窄P2，保留原件不覆写：

| 本域正式原件 | bytes | SHA-256 |
|---|---:|---|
| `data/editorial/m5/local-20261028/v03-153-162/local-issues-02/producer/producer.md` | 3416 | `225DF3E151BC3B9B5825A313938CB450E10CE63B4ADCA09DDBBD26CA5A8DAFD7` |
| `data/editorial/m5/local-20261028/v03-153-162/local-issues-02/producer/proposals.jsonl` | 19251 | `5BF460795C2128C187AEA4D0704E1F62634D963272D6B03D1CDCBB0B64FBD788` |
| `data/editorial/m5/local-20261028/v03-153-162/local-issues-02/producer/producer-revision-02.md` | 4420 | `85C1041BAB43B7DC9A3C02E5EE2D9A6EB2DF0E1360F2E08605DA4ADCDB3808D2` |

有效优先级：P2只替代`V03-160-ANCESTRAL-DEMON-HEART`的reason／limits及原producer.md同一错误前提；十称形、所有source与target载体均沿原JSONL。P2没有借本C尚未冻结的全文冒签，也没有改写旧祖魔接受。本文仅引准确原件，不复制全部英文及上游链。

实际审域是五记录、十主／短称形、20载体行、18不同源段：

- 寄生蛟蛇1称形／1行；
- 离天蟾蜍、离天、赤角蟒3称形／11行；
- 祖魔之心1称形／1行；
- 假丹、地丹、天丹、元丹4称形／6行；
- 冥毒1称形／1行。

160P39、P41同时在兽名与兽丹记录出现；两处重复的完整source与target各自逐字相同，不能算成新增两段。源仍是 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，SHA-256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。已逐行核20载体的真实paragraph_id、source_zh与source_critical_sha256，均与该生成源相同。

本C实际完整读155P5–22、158P62–75、160P25–50及P71–79、162P40–45，共73段；为核祖魔错误再完整读104P9–14六段，合79个唯一中文段。没有把作者已读567段据为自己的阅读，也未声称本轮重审全书物种、所有旧use附件或所有排除项。

## 2. 发现、最小修复与继承边界

本C先发现原P把NOM-002618说成“后期祖魔人物”不实，立即向root报告，不等成稿或A才返修。104P12已经明确以巨魔族辨认斧标的条件句解释祖魔／上古魔族；当前items把它列为species并指向TERM-1737，已准词根是ancestral demon。本C读到的既准语数限制并不把祖魔必定限定为一个独一人物，也不把它机械扩成现代生物纲。

P2撤回了原JSON与producer说明中的同一错误，明确承此前词根，只把本次新判断放在完整至宝名组合、名物大写及160P34的使用上。这个修复准确，且没有以“仍未知心的具体主人”为借口抹掉已准祖源语义。Ancestral Demon Heart与该词根相容，不必因理由纠正而改译或再抄18段。

本次实读并消费的相关接口，均仅限未变根义和本地限制，不是重新接受整包：

- `data/nomenclature/batches/attempts/M3-species-20261007-complete/producer.md`，SHA `255F004B32CFEE16D723A1C519B2563B5FA4DAC5A4479F22C7F098F5AF9A32E7`，当地四阶三品及157–158群兽限制；`producer-inherited.md`，SHA `0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A`，荒兽／次荒、上品grade与160内丹化元神的明确限制。
- `data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md`，SHA `51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984`，NOM-002618完整行：ancestral demon、祖源意味、an／the依当地唯一性，不添Archdemon阶级或“最强”。
- 当前SPECIES P的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.cultural-20261022.producer.reading.json`，SHA `5B4B5D773860E527B2348423C178DB64E519071D25EBA6F76B37E3E8CD8CFF06`，`/document/item_records/5`、`/67`、`/83`所承Giant Demon Clan／primal beast／ancestral demon的选择与适用边界；同前缀`-adjudication/adjudication.json`，SHA `3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3`，对应三项当前accepted继承处置。读取的是这些必要接口，不是重审该大文件所有项目。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023.producer.reading.json`，SHA `AF3E39FD0ECA5E4CF954850F8DE317BAB2A0F79EAD7A6BE12C660A6DB6E729D5`，`/document/item_records/154`：Ming、单字题名的声音选择及实际文化理由，Ming Method／Ming Practice仅在回指该玉简时可用。其明确允许Darkness／Nether作为文学方向，不以没有真实冥界为由否定。
- 同TECHNIQUES前缀`-adjudication/adjudication.json`，SHA `ECDFDDF3FB0B7E81558AE4996D1DC7793858E7027C1F3DFEA196759950D49959`，`/item_adjudications/154`接受准确未变继承；原 `data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv` L152–158已读，SHA `12E86B52AD642C3C472ADD23BFF405784CAE7F982A39C2DEDC424C1463E9838F`，156行为冥及姑且自名限制。

上述reading原件是明确保留的当前阅读入口，不复活其内部旧build地址，也不把历史candidate字样覆盖当前A。有限技术检索未取得完整新头的正面许可，不是全史不存在许可的证明。

## 3. 五记录的独立称形判断

### 寄生蛟蛇 → parasitic jiao-serpent

保留。parasitic保依附寄生的命名关系，不能因这一奇幻身体结构无法直接套现代寄生生物学而删掉源字。nested只表达层套，反而把原名改成观察者的空间概括。jiao-serpent让蛟与蛇的复合仍可辨，读起来较陌生但不长到妨碍急喝；这不等于dragon在任何蛟名中都被禁止。

本C于2026-10-28另实读教育部[《重編國語辭典修訂本》蛟](https://dict.revised.moe.edu.tw/dictView.jsp?ID=5636&la=1&powerMode=0)及[《國語辭典簡編本》寄生](https://dict.concised.moe.edu.tw/dictView.jsp?ID=21664&la=0&powerMode=0)：前者支持蛟的龙类传说背景，后者支持依附他物生存的基础关系。它们只供词义与文化边界，不证明本小说直接借某经典，也不替小说的九蛇结构制定生命周期。155P19的红色蛟龙是本地随后显形，不能因已读后段就在P16补颜色、现代物种或后期Xu同一性。

### 离天蟾蜍／离天／赤角蟒 → Heaven-Leaving Toad／Heaven-Leaving／Red-Horned Python

三形可保。Heaven-Leaving保离与天的离去意象，呼语省去Toad后仍能听出同一称名；相比Litian，英语读者可以直接感到名字的语义。代价是呼名稍长，然而两个实际短呼都处在孟驼子对陪伴多年的蟾蜍说话、决意牺牲它的场合，节奏可承。Skyfaring会另加遨游动作；这里不要求小说先证明飞天能力，才准用源名的语义。

Red-Horned Python保原复合名；158P63的独角红蟒是对应对象，但不要反过来把所有红蟒都认成此名。原名的赤角不是给所有蟒类做角数或颜色的规则。全称、短呼与the toad的局部回指可共存，不必把每一次代称机械扩写。这里不认月宫蟾、三足蟾蜍、实际飞天能力或跨书独一物种。

### 祖魔之心 → Ancestral Demon Heart（按P2）

保留。此处确有已准ancestral demon根义，不是完全新造“祖魔”，也不是借一个后期人物之名。复合至宝名在末句揭示中简洁，能保heart及祖源意象。Heart of the Ancestral Demon也有语言可行性，但更容易让读者先认一个独一主人；本句尚不需要作该个体判断。P2的新比较与未知边界有据。

巨魔族的至宝与孟服食是原文明示，不能被保守说明抹掉；是否具体来自104尸体、个体主人是谁、器官在当下的物质形态，则不由这句或已准根义一次认证。千年内较快晋阶仍是千年尺度，不改成立刻跨阶。

### 兽丹四分类 → false core／earth core／heaven core／primordial core

四形可保。core承被取出、拳大、吞食的实体内丹，不误成炼制药丸或人修境界；false与genuine对照表达暂凝储灵，并不暗示某个伪造者。earth／heaven保成对的名物层次，不替换成英语数字等级。primordial为元的本原意味提供可读名形，但不能让它的词音与primal beast靠近就把元丹提早说成荒兽元神。

P42–45明确先区分异兽假丹与真正内丹，再按灵级下／中／上品给地／天／元丹，最后荒兽才化元神。英文grade与tier／level的当地关系可读；小写分类与人修大写Stage分开。P43与结丹的相似不是完全同一晋阶制度，英文后半明确保different；不借人修假丹旧项授本场类别，也不据此重开人修术语。

### 冥毒 → Ming poison

保留为本次完整新称形，不冒充旧Ming许可已经自动包括poison。其近邻从单字冥到“姑且冥决”、再到九层产毒条件，保Ming能让读者听出同源。Nether Poison可以承冥的文化意味，不能因虚构或未证阴司就宣布不可译；但它会在这一紧接复现里换掉已准短根的声音。本次所选与当场阅读动线相称，同时承认它没有直接给英语读者幽冥意象。

返璞归真在这里是九层后的状态描述，未改成宗派名或阴司机制。名字不能抹掉九层条件，亦不把王林阅读功法改成已经练成该毒。

## 4. 全部18不同完整载体的处置

下表每行均指原JSON完整target_en；“保留”是本C建议。两重复段的判断同时覆盖所属两记录，未拆成只审词头的碎片。

| 完整源段 | C处置及新判断 |
|---|---|
| SU-000155-P0016 | 保留。颈头交接处相见、略犹豫、急喊撤离均在；孟说体内九蛇、最内才本体及具荒兽神通，英文不偷改总数，也不把说者识别升格为现代寄生定律。P20的动机揣测不倒写进这句。 |
| SU-000158-P0064 | 保留。蟾蜍替命应可使孟不受伤但蟾必死，与赤角蟒可替却恐伤孟是两个不同条件。中品／灵级／巅峰保层次。血滴由原色渐淡至乳白、落蟒头的过程在，不补成功逃脱。 |
| SU-000160-P0034 | 按P2保留英语。千年准备、元婴后期到化神中期、因服至宝而进展较快均在；名物揭示不认定心的个体主人，亦不删巨魔族所属。 |
| SU-000160-P0036 | 保留。数千年不离不弃的陪伴与从下品至上品巅峰都在；次荒不写成已荒，再数千年加灵药才might well，保两个条件及可能强度。primal tier不误成一种已经到达的新动物身体。 |
| SU-000160-P0037 | 保留。瞬移不可用是当前地方限制，非全书不能瞬移；抚蟾、低语与把希望寄它的直呼同在。Heaven-Leaving作名字，不把“离天”误写成当场起飞指令。 |
| SU-000160-P0039（兽名／兽丹两记录） | 保留同一完整载体。闭眼再开、无情目光、得罪式歉语、抓取与抽回、拳大墨色元丹及强灵力波动俱在。forgive me不代表蟾蜍已经同意；原丹并未提前有独立元神人格。 |
| SU-000160-P0040 | 保留。失丹后的倾倒、微声、背包逐个裂开、恶臭黑液遍身和无力汩汩均有，未先写它已经死去。 |
| SU-000160-P0041（兽名／兽丹两记录） | 保留同一完整载体。the toad明确回指离天蟾蜍；孟吞元丹、身体抽动、脸上黑气、脓包破与毒液溅壁生黑烟按顺序写，不把毒液误作元丹本体。 |
| SU-000160-P0042 | 保留。真正内丹只在灵兽层次出现；部分异兽的假丹只为暂凝储灵，不变所有异兽恒无内丹外形，也不加造假动机。 |
| SU-000160-P0043 | 保留。内丹为神通根本、下品灵级地丹、与人修结丹相似而仍不同，三个说明层次不吞并。没有把地丹直接改成一个人修阶段。 |
| SU-000160-P0044 | 保留。中品地转天，上品天转元；距荒兽元神一步仍是尚未到达，不用primordial一词提前取消差距。 |
| SU-000160-P0045 | 保留。只有到荒兽境界才发生内丹化元神；末尾荒野天地之兽保描写，不额外登记第二种新物种或数值品阶。 |
| SU-000160-P0046 | 保留。孟伏地、抓蟾、吼而按额的施受方向清楚，不误成蟾蜍主动跳上额头，也不与吞丹合成一个动作。 |
| SU-000160-P0047 | 保留。液由蟾背增多、经孟脸部脓包渐入、最终整蟾化黑水被吸收，主宾与终态俱在；不改成仅吸去一些毒液而蟾仍完整。 |
| SU-000160-P0048 | 保留。驼峰胀大、颗粒鼓包遍背、远看有几分像先前蟾蜍，英语保resemblance，不断言孟从此永久成为这个物种。 |
| SU-000160-P0050 | 保留。黑电、深呼吸、沙哑自语的节奏完整；短时化神圆满与肯定能冲出的自信都在孟话内。代价过大、被迫与叹息保留，不把此前数千年陪伴抹成随手消耗无代价物品；不以他处后期改写本段圆满。 |
| SU-000160-P0079 | 保留。持续的神识与声波攻击、仅凭一口灵气硬冲、本命法宝破碎造成心神震动以及若非合体恐已身亡都在；probably保“恐怕”，不建立所有本命宝一碎主人必死的通则。 |
| SU-000162-P0043 | 保留。只有第九层返璞归真才能排毒、得真正冥毒并恢复正常，之前种种变异以脓包最明显；would保条件。P44的失智危险及P45只取法术是邻文限制，不被本句名字变成已练成或必然失智。 |

## 5. 未决与交付界限

保留的未知不是待补百科任务：寄生蛟蛇的现代生理分类／生命周期；离天命名的具体来历及是否独立跨书种类；祖魔之心的具体个体主人、与104尸体同一性及未明物质形态；各兽丹与所有其他丹类的全局对应；冥毒的宗教机制与所有未来用途，均不由本包解决。名称字义、人物判断与叙事实效各守原强度。

唯一实质返修是祖魔输入身份／先后关系，已由P2关闭；原件保留错误历史，由准确后继覆盖，不另改旧祖魔接受。其它四记录沿原P，所有18不同英文载体不变。新文化补查只支持上述有限字义，不认证最早出处或作者直接借典。

01天竺是另一包；本C不借其已冻结状态代替02的A。已交SU157、其他旧稿、全章最后自核及正式M5 draft安装仍各归本职责任；无新机械准入层、无全书负证任务。root唯一正式写入／台账／Git；本C在候选准确置入本域后核字节确认冻结。
