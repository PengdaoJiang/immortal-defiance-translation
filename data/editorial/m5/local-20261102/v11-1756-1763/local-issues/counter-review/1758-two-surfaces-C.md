# SU1758 P10/P53：双否定与幕／墓表面的独立反审

task_id: /root/review_1758_two_surfaces
role: counter-reviewer
stage: M5
scope: SU-001758-P0010、SU-001758-P0053，各完整英文正文与不可拆出的整条注释
formal_target: data/editorial/m5/local-20261102/v11-1756-1763/local-issues/counter-review/1758-two-surfaces-C.md
confirmed_at_utc: 2026-11-02T08:03:03Z
status: 独立C完成；两项均建议按所锁完整组合采用，待独立A；不构成全章接受或安装授权

## 结论先行

**两项均建议原样采用，且都只能连同各自原注采用。** P10的英语保留两个不所支持的较长时长，不能为了叙事顺畅而改成短时；其与限时语境的真实张力必须留在注中。P53以现成 Graveyard of the Ancients 承接本处所指，是有正面语境依据而非零损失的局部判断；幕的帘帐表面确实未进入正文，原注将该损失及选择公开。此建议既不删改中文字，也不把幕地登记为墓地的全局别名。

这里的“采用”是C建议，不是跳过A的接受状态。未提出新英译根、源补丁或全章重写。P中关于其他53段、血类根、妾侍或自查过程的记述已随全文读过，但没有借此对那些段落另行发出文学通过。

## 实际阅读与对象锁

完整阅读以下两份正式输入；前一轮工具显示的截断没有冒充完整阅读，随后已重读完整P正文：

1. `data/editorial/m5/local-20261102/v11-1756-1763/local-issues/producer/1758-two-surfaces-P.md`，18930 B，SHA256 `5535BF57ECDBCBEB08B732154860C30E06096C7DEE5BA16B779E647C6A74FF47`；P责任 `/root/resume_1307_1314_drafts`。
2. `data/research/sources/reading-extracts/20261102-su1758-surface-words.md`，4582 B，SHA256 `66906D0E5B36C44A0173079EADEA3072BF04E1CC486E0954F7B5EDE7C9249076`。其妾／侍部分不成为本C扩大范围的理由。

本C绑定P中两个“Complete proposed English”与各紧随的“Complete mandatory proposed note”，不是只审问题词：

|对象|正文身份（不含末换行）|原注身份|
|---|---|---|
|P10|371 B / `C5DB62A82AD348C6AD3EFF02150F41054DAA62E1F9C659AF280FC966FF5155B0`|272 B / `70D332B2E8F15A2DC5D805F8BE0E297372B029701DAA9C0C8AB53AA47644CC62`|
|P53|140 B / `C1CF14A6673337C0734A283BF39B654EFB692183D2EB1EB83D59BD703465E966`|267 B / `38201BEB671CE6E0FB95E4F184EF2B136A863A3F74CF6ADAF15E0D69C1373B34`|

按原生ID从 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 读了SU1758 P4–11、P26–29、P52–55，以及原地名锚SU1305 P13。P10源行107643，critical/diplomatic为 `74A74C06E1CD31FF222A8DE705FF9B10C24A5CD34503738F6B78C916D5EDCAF3`；P53源行107686，为 `80BF01705D792334CC7255F61EDB0F455AC57C1116B038F225640466DE538589`；两段原生patch_ids均为空。本C不借空列表作全书无异文证明。

必要地名根的实际消费：

- 经 `M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.reading.json` 的明确原版本入口，以只读 `git show 340d9c4e502b9ae3a60f0f9593f50b4d82941674:data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json` 读取完整 `/item_records/136`。原P为5497456 B / `D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948`，内含原P184的完整句及其条件；没有用庞大reader的一次截断显示代替该记录。
- 读 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022-counter/counter-review.json` 的 `/item_reviews/136` 及同系列 `-adjudication/adjudication.json` 的 `/item_adjudications/136`，并读其明确继承的 `PLACES.cultural-20261022-counter/counter-review.json` 和 `PLACES.cultural-20261022-adjudication/adjudication.json` 对应136记录。
- 完整读 `data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md`，22621 B / `4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93`。采用其“实际语境可作有界回指、不得机械并址或无声源修”的既有限制，不重开其余地名判断。
- 2026-11-02实际打开并读[教育部《国语辞典简编本》幕](https://dict.concised.moe.edu.tw/dictView.jsp?ID=5082)的字义段：帘幔、帐篷／营帐、府署简称及戏剧等义与研究附件的有界陈述相符。这里只复核幕确有不同语义，不以词典证明本书整名、地点同一或作者误字。

未读取整执行入口、无关历史、既有英文版或平台目录；未另造校验工具、复跑整章机械QA或进行Git写操作。

## C1：P10完整正文＋原注——建议采用

### 极性与语境不是同一层证据

“不会不长”的两个不不能在英语中凭空少掉一个。`will not be short` 保留的是“不会落在不长／短这一侧”的断言；它没有规定确切分钟数，也没有升级为永久冰封。前句的名词化 `The time they remain sealed in the ice` 稍重，但读者清楚所量的是封住这些来者的持续时间，不是空气温度或凝冰所需时间。

另一方面，P5明说修为**太高**便不能阻止太久，P10随即列举修为高深及带主人气息者，按因果语势，读者自然期待的是“封不久”。P28玄罗决定提供足够时间，P29又说想要多久便给多久，更使短时危险成为真实叙事压力。因而不能把长时译文评为毫无代价的字面忠实。

但“太高”与“高深”并非形式逻辑上同一阈值，较长时间也不必等于完成传承所需时间；这里是强烈张力，不是已获数学反证的矛盾。反过来，也不能自造阈值、冰层机制或女古神预知玄罗来把张力讲没。P没有如此补写。玄罗的后出援手只支持需要更多时间，不可倒灌成女古神此时话语的知识。

我不建议改成 `will not hold them long`：那会以情节上的高度合理性覆盖现行字面。也不建议用 `for some time` 逃避选择，它会把明确极性磨成无方向的模糊话。若未来的源层另有有效中文后继，届时才重绑定；本C不预批那个后继。

### 其余句法与动作

`Some ... and some ...` 可以有交集，未把两类人强分成不相交阵营；`my master's aura` 保留说者与主人的关系，没有提前插入某人的专名。女性古神的轻声、看向王林、右手抬起触眉、眉心旋涡、红光缓闪、血滴凝出并落至指尖都在。英语短句使旋涡紧接点眉；虽未另立一个 `immediately`，没有插入等待或改变施动，属可接受的叙事压缩，不构成本处需退回的时间改写。血仍只叫blood，未提前挪入下一阶段才说明的种类。

### 原注必须保留的作用与代价

原注准确指明双否定及所选长时读法，并使早先警告可见；“A reading with one negative would reverse the duration”足以交代较顺情节的竞争方向，却没有声称某个“不”已经校掉。注中“powerful intruders”的概括须理解为指向P5的条件警告，不是另造“所有强者都封不久”的一般法则。

这条注会打断血滴出现的紧凑节奏；英语正文也保留了本来让读者困惑的反向因果。我接受两项成本，因为本文没有权力静修否定，而原注让读者能辨别译者选择与源的不顺。不能在下游只留顺滑正文、删去注后仍声称已消费本C。

## C2：P53完整正文＋原注——建议采用

### 旧根支持什么，不支持什么

PLACES136/NOM-001083明确以古之**墓**地为名，旧P184选择 `the Graveyard of the Ancients`，Ancients限古族体系，不偷换为全人类祖先或只剩Ancient Gods。SU1305 P13本身是蓝梦允诺带往传说墓地并帮助吸收古魂，不能从已选名反推王林当时已经亲往，或证明传说所有细节。当前C/A的继承也不是对SU1758幕字的另一次实读裁定。

本段偏偏写古之**幕**地。幕不等墓；帘帐／营帐可以进入幻想地名，缺少眼前幕景不能排除隐喻性命名。“没有另一个索引项”更不构成自动同址证据。因此旧根在这里提供的是一个可用的既有名字及其边界，而不是现成的幕地别名许可。

新的正面理由在本句：道古传承的遗存清单、明确“埋藏”的道古之心、与已有古族墓地几乎同形的专名同时出现。几项相合，使回接已有墓地优于立即为一字差异造一个醒目新地点。仅“埋藏”单独不足证明墓地——心也可埋在营帐下——故我不把此推论升级为无疑同址或作者笔误；原注的 `I take it here as` 正是必要的可见限度。

### 得失与竞争译法

选Graveyard使读者保持已有古族遗存地点的叙事连贯，且不缩窄古族类别；损失则是幕的帘帐意象没有在正文发挥。`Curtain-Ground of the Ancients`更忠于这个字的可见构件，却会以一个高度显眼的新英语专名暗示另有命名地点，当前证据并不足以支持那种强读者预期。保音会藏住幕／墓差异，而匿名 `ancient burial ground` 仍已经选墓义，只把选择伪装成没选名。这里并无完全中性、无损的捷径。

原注直接列出幕及curtain/tent，与墓字对照，又承认curtain-ground没有被再现，不把损失藏在“统一词表”的理由里。`where the heart is buried`在此复述本段的埋藏断言，不是另外提供地图证据。词典仅支持幕的语义竞争真实存在；不认证任何虚构整名，P及附件在这条证据边界上没有越界。

### 整句清单与语气

`Most ... was now complete`保大半与此刻；`had yet to gain`把未得之眼和心置于传承语境，没有把王林现身写成缺了普通肉眼；`one left eye`保数量与左右，`buried`保心的处所状态。结尾感叹号承接获得大半传承的推进，不把未得之物说成已到手。随后P54还留“或者”一只左手，所以正文没有采用更封闭的“all that remained”；本C也不以本段双项表列取消后段的不确定补项。

原注会打断清单高潮，并让英语读者看见源形问题；这是真成本。但若选择已有墓地名而不留注，读者只会看到一个毫无疑义的规范名，恰好抹掉本题必须判断的幕表面。因此本C采用的是**正文与原注的联合方案**，不是正文词根单独通过。

## 交接边界

建议A分别明示处置C1/C2及两份原注的强制附带性。无返工项；保留的未决是源意是否本想短时、幕是否误字／另有帘帐命名，不把未决写成已解决。它们不阻止这个公开取舍的局部英语方案进入A，也不要求重开全章或M1–M4。

正式接收、ID／收据、安装和Git提交均留给root。本文件首次精确最终候选在获root接收后按上述formal_target保存；不要求把临时候选目录变成永久依赖。
