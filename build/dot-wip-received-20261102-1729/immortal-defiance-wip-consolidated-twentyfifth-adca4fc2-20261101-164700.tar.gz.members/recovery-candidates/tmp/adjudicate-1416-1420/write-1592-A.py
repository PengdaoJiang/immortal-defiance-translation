from pathlib import Path
import hashlib,re,json
root=Path('.')
base='data/editorial/m5/local-20261031/v10-1588-1595/local-issues/'
inputs=[(base+'producer/1592-learning-rain-qin-P.md',6365,'9983D7C7F68F38A7446A22C670EF6E05B8D18DDAA016B8AE5CF677BF7805CD5D'),(base+'counter-review/1592-learning-rain-qin-C.md',12166,'699C2C251BA59EAA37B4571B6335B9178526565A72AEC0A4BEFA3FDC51880E6F'),('data/research/m5/local-20261031/1592-learning-qin-P-sources.md',3453,'9877B2ECCE8622115B837FA30C6B899BF46BAC9BBC01C9E84596141866EE587C')]
for p,n,h in inputs:
 b=(root/p).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest().upper()==h,p
text='''# SU1592 学富五车／生与天／中断琴诗——三完整对象独立 A

- actual_adjudicator: `/root/adjudicate_1416_1420_surfaces`
- actual_producer: `/root/resume_1331_1338_drafts`
- actual_counter_reviewer: `/root/review_1592_learning_rain_qin`
- date: `2026-10-31`
- candidate_path: `[historical staging path omitted]`
- formal_target: `data/editorial/m5/local-20261031/v10-1588-1595/local-issues/adjudication/1592-learning-rain-qin-A.md`
- disposition_P24: **accepted-as-is — 原376 B完整英文／null**
- disposition_P36: **accepted-as-is — 原154 B完整英文＋原196 B整必注**
- disposition_P45: **accepted-as-is — 原147 B完整英文／null**
- mandatory_revision: **none for these three exact joint objects**
- scope: **仅SU-001592-P0024、P0036、P0045；不签本章63段，不审P51称呼，不把邻章或平行段的英语并入。**

## 1. 终裁与关键限缩

三个对象分别接受，理由各异，不能以“文化意象已保”或“有注披露”一概准入：

1. **P24五车**保学习之丰的可见夸量，并且明确是老者自评；不用庄子背景替叙述者认定他的才学，也不将五车当真实财产或精确读书履历。无注确实失去惠施／《庄子》的可识别出处，而不等于文化无损。
2. **P36出生处所**是对现存与字的有损局部改解。死于大地、中间流淌及四组实际平行提供很强的处所支持，却不消除与天共生／相伴的真句法。当前原注须整条随行；不得据英文或平行把中文与改成于。新增平行是语句流传与角色记忆的证据，不是本场雨之宇宙起源的客观认证。
3. **P45琴诗**选择耳之舒适及乐音流畅，舍去耳根的根部／听觉根义、得所的安顿处所感，以及白居易诗句身份的即时识别。这个选择在被打断的引诗场面可以成立；不是字典已经直接把整句译成ease／flow，也不是已找到专业完整英译。

对P／C我另作两点实质限缩：`heard words`把得语落实为听得，比“梦中得一语”更具体，不能用旧章真正听过墨智的话，证明本次梦里必有已识别声源；`as`虽可表同时，也容许因果联想，不能保证英语读者完全不读为琴声使耳舒适。两处成本不足以退当前完整组合，但必须如实承认，不能在消费时改说成完全保留所有可能。

接受的是这些准确英文与注态，而不是替P润色后的假想版本。原作者仍须准确安装、核对上下文及完成自己的全章责任；本A不回签其他已读中文的英文，不给后来新整句预签。

## 2. 有效输入、完整载体及原注态

已完整实际读有效P、完整C及研究附件全部内容；核P／C真实独立身份、全部论证与竞争、载体原串和注态。以下均按root已确认的原角色本人正式域cmp冻结锁消费，文件内旧的待放域／未准文案不更改、不误作当前交接未完成。

| 正式输入 | bytes | SHA-256 |
|---|---:|---|
| `data/editorial/m5/local-20261031/v10-1588-1595/local-issues/producer/1592-learning-rain-qin-P.md` | 6365 | `9983D7C7F68F38A7446A22C670EF6E05B8D18DDAA016B8AE5CF677BF7805CD5D` |
| `data/editorial/m5/local-20261031/v10-1588-1595/local-issues/counter-review/1592-learning-rain-qin-C.md` | 12166 | `699C2C251BA59EAA37B4571B6335B9178526565A72AEC0A4BEFA3FDC51880E6F` |
| `data/research/m5/local-20261031/1592-learning-qin-P-sources.md` | 3453 | `9877B2ECCE8622115B837FA30C6B899BF46BAC9BBC01C9E84596141866EE587C` |

### 2.1 P24：自报才学与仕途失意

`SU-001592-P0024`；source_line `97926`；history一基行 `93110`；critical SHA `228D78D4E0566C466C311A4742D41B2601DB796EFFC6BEC9756C75B1C1E0D863`；patch `[]`。

完整中文，省源行首缩进：

> “敢问先生一句，在下学富五车，自问才华高人一等，往日里同乡学子相见，无人在学识上高出于我，但为何别人入仕成达，而我则三十年落魄至今！”一个神色没落的老者，带着迷茫，向着王林一拜。

完整原英文：

> “May I ask you a question, sir? My learning would fill five carts. I believe my talent surpasses that of others. Among the students of my home district, I have never met anyone whose learning exceeds mine. Why, then, have others prospered in official service, while I have languished for thirty years?” An old man bowed to Wang Lin, dejection and bewilderment on his face.

**376 B / `BF826267B36A39259C55D689FF65EC5482608CF0C369D55F9815A1270F75B26E`**。

原注态：**`null`**。不是另有未列英文注，也不以空字符串／0 B哈希冒充null。

### 2.2 P36：梦中所得的雨之言

`SU-001592-P0036`；source_line `97938`；history一基行 `93122`；critical SHA `00133DFC3E9B60B3059E7011CE0E8103B1E9B1CF6E3BDF297C6EDFC41E96E84D`；patch `[]`。

完整中文，省源行首缩进：

> “我梦中曾得一语，便以此语送你，这雨生与天，死于大地，中间流淌的过程，就是一生！”

完整原英文：

> “I once heard words in a dream. Let me give them to you: rain is born in the sky and dies upon the earth. Its flowing passage between them is a life!”

**154 B / `CE10830643124FA5A090AFB5C9504FF709721AAE279D9017CF4EEFC9A887A4CD`**。

完整原必注：

> The source writes yu (与, “with”) in “rain is born with heaven.” The translation reads it as yu (于, “in”), in parallel with rain dying upon the earth; the Chinese text is unchanged.

**196 B / `E598E0F32D5225E451BF0B1BA08EEA4B874683FD745CEE6598CB8F4DB7D15DB6`**。

此注是当前接受条件，不可只取最后的雨句或只取英文而取消其注。注中with版本是对现存源面的释读，不是另一份已校文本。

### 2.3 P45：来客引古语，王林中断

`SU-001592-P0045`；source_line `97947`；history一基行 `93131`；critical SHA `C587F69C22CF6F32475DA65AEB9806268245C0B4E7C24B96675AC3FEBCDB4294`；patch `[]`。

完整中文，省源行首缩进：

> “先生，古语有云，耳根得所琴初畅……”那文士还没等说完，便被王林打断。

完整原英文：

> “Sir, there is an old saying: ‘The ear finds ease as the qin begins to flow…’” Before the scholar could finish, Wang Lin interrupted him.

**147 B / `2B792998552CAFBCF25278B80D8B1A82525F7156BC419F3C2070A50C8A23E94A`**。

原注态：**`null`**。接受当前中断形式，不补诗名、作者、后续诗句或角色尚未提出的问题。

上列英文字段／注的字节数均仅计UTF-8原串，不含Markdown引号标记或文件另添换行。三个源段实际无patch，英语解释不回写中文。

## 3. 实际中文范围与旧准继承，不冒整章读责

本轮已从既有 `scripts.novel_pipeline._current_corpus_for_assembly()` 取得当前生成源，critical corpus `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`；按锚核正文、source_line、critical SHA与patch，并对必要历史原件作实际核对。

- `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`：80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。
- `data/source/history/source-units-8E0A7047DCB2.jsonl`：1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。
- SU1592实际单位：第1602章《你敢！》，63段，unit critical `C35C6CC3B3E0ADAD566291CFC18EEE39C1F9C026F5C6862ABCAD8BB1DDE60F62`。

**完整实际读45个必要源段**：本章P17–49共33段；SU268 P45–47、SU899 P52–54、SU1082 P17–19、SU1153 P1–3各三段，共12平行上下文。不是只搜到几个关键词。本章这33段均无patch；全部45段不能笼统说无patch，268 P46有下述独立修订。

### 3.1 本章的三条声源不可混

P17–23先由董云问生死；P23王林命送客，随后P24出现神色没落的老者。P24的五车自述属于这个新问者，不能因前客官位／功名给他补同一身份。P25王林以山有高低答复并再送客，P26听众思索，不能由王林作答推知老者确为全国最博学者。

P27是少年问雨；P28–34穿插王林登高饮酒与旁观者，包括自称朕者及其身边人。P35明写王林转头望向少年，P36因此是王林送给少年的话，不是前面失意老者、董云或外间皇帝所言。P37有人因雨之言恭敬离去，P38叙述这让他们知晓大儒之称不虚；这是本场听众对其领悟与威望的确认，不是叙述者把具体宇宙起源逐项认证。

P39–44再经问仙与不同来客之后，P45文士开始引古语，王林打断。P46王林说自己忘却文赋、所悟乃自身想法，是拒绝这一问法，并未明确否认白居易、琴乐或耳之感受。P47–49转向因果问答与取酒，不能代P45补出他原本要问什么。三个问者／答者的声源各自清楚。

本次不读P51称呼来抢另一链范围，也不把P27、P46等只为声源所读的中文当作已经签了其英文。

### 3.2 四组平行的准确能力与限制

| 实际锚与上下文 | 核得的正证 | 不得推出 |
|---|---|---|
| 268 P45–47；P46 source_line16583，critical `F23A2A045BD57C4E06CEF1D6964A65DD2C546EC8C18DA04638358D14C5892D38` | 雨出生于天／死于大地／过程为人生；前后说话与P47王林向墨智致意衔接 | 1592梦中必有墨智本人出场或正发声 |
| 899 P52–54；P53 source_line56863，critical `D4B86FB8D0157D574F92A9B492B301D4292CD35531AD7BFEF77084810D2148A0` | P52好似听到旧感悟，P53重现出生于天一组话，P54王林自论生死与雨之本源 | “好似听到”不等1592明确记载了可识别梦中声源，也不使每次记忆都成为宇宙事实 |
| 1082 P17–19；P18 source_line67722，critical `0D961BF9C9CA8FDFD7CD3538B078DC3E497A0DFC9016FD873566D0B83D099243` | 王林向墨智提雨生于天、死于地，并自言记忆犹新；前后有重逢回忆 | 1592应删梦、改成现实重逢叙述，或把当年说话人补入当前英文 |
| 1153 P1–3；P2 source_line71819，critical `A81FBB5F1B00397F800D4E49181C286BA2D56069EE194D9460640C4220001975` | 又引用朋友之语而质问雨是否真生于天，P3转说循环／因果 | 不能一面只取于字作旁证，一面把其中质疑抹掉、宣雨出生天空已是全书不可动摇定律 |

**268 P46的 `PATCH-GLOBAL-0103`只把说道这里改为说到这里。**本人实际对读diplomatic与critical，出生于天中的于在原件即有，不是由此patch造出的于。其余三组核心引句锚的patch为空。这个区分保留真实平行的证据强度，也防止拿平行的既有修订谎称1592与字已经校过。

这些是同一语句族的连续正证，能让处所读远不只是气象常识猜字。它们仍不是1592该字的异本见证，更不能跨锚更换整句话。1153位于1592之前而非本地未来揭示；本A只取其实际文本对单一宇宙断言的制约，不把不同场景、说话时刻和世界层次硬合成同一次叙述。

### 3.3 只继承必要且未变的旧边

- **Wang Lin**：沿本人已完整实读的WANGLIN/0普通同一人物称名有效P/C/A。最近本人正式已冻 `data/editorial/m5/local-20261031/v10-1580-1587/local-surfaces-06/adjudication/1586-P50-A.md` §3.2，22524 B / `4B40034257607C6CA217DDF4C345B594D88241CF598A331A37E4D19FA54D042C`，已列准确当前根与读责；本轮核正式原字节仍一致。不重开名字，不用名字根替本次动作／台词担保。
- **普通qin器类与乐音转喻**：继承本人正式已冻 `data/editorial/m5/local-20261031/v10-1572-1579/local-issues/adjudication/1572-moon-sky-song-A.md` §6.3的有界既读判断，44527 B / `43A5534A5140FC792CDA8DF32499D8394217CC4731D2E29A127B8A9A674F58A4`，本轮核字节未变。此前的琴与其乐音可转喻，不等此次新诗句已准；本次ease／flow／as及null全部另判。不是借某个法器琴名或曲名签白居易句，也不新增琴弦材质、调式或法术类别。
- **sir／scholar／official service**在本案是普通礼貌、文士和仕途语境，不自动立新称号／科举资格。1585秀才、1588桂花酒、1592P51另一称呼链与无关海歌根都不作本案批准来源。

P记其有限查找未取得两个完整典故载体的既有处分，不能转述成全史从未有此词。有限当前目录定位亦不升级为已完整读某个无关文化包；本案不为每个普通名词另造全史gate。

## 4. 实际外证与材料层级

以下均在本轮实际打开并读必要正文，不只转抄P/C摘要；2026-10-31 UTC。外源只供组件／典源／竞争解释，不是小说源文的校勘权，也不免新完整英文的判断。

### 4.1 学富五车的文化量象

[教育部《成语典》学富五车](https://dict.idioms.moe.edu.tw/idiomView.jsp?ID=720)。已实际读词头、释义、典源及说明／使用材料。其核心是读书与学识丰厚，以五车书的典故构成夸量；典源涉及惠施与《庄子·天下》。原典同时存在对其道术的批评，但成语的通行用义不能因此自动含有“学识虽多而道理邪误”的必然评语。

这支持当前保存五与车的文化形象，不能证明小说老者实际上读了恰好五车书、其才学客观优于全部同乡，或叙述者正在把他比作受批评的惠施。该页文字也不是当前英语完整句的既有专业译文。

[Chen ZHANG，Harvard 2017博士论文](https://dash.harvard.edu/server/api/core/bitstreams/26a8e282-0da7-4e6c-9c1b-a82928d3bb22/content)。实际核封面作者／学位信息及打印页141（PDF零基148）完整必要页、相邻论述；不冒335页整本实读。作者为Chen ZHANG，不是误署别的学者。该页讨论杨万里《诚斋诗话》及黄庭坚利用旧语，英语有“five cartloads of books”，并联系惠施／庄子。

它给五车书在专业英语中的可行成分正证，不能反过来要求小说必须加入books，更不证明 `My learning would fill five carts` 已有别人完整审定。这里不借另页诗句、整本论文权威或普通名气抬高证据。

### 4.2 琴酒诗句的本源与异文

[《万首唐人绝句》四库本转写，卷十四《琴酒》](https://zh.wikisource.org/zh-hans/萬首唐人絶句_%28四庫全書本%29/全覽1)。实际读卷十四题头／编者及白居易诗组定位，并读《琴酒》完整必要四句与邻题。开句为耳根得所琴初畅，和小说给出的字面相合；后文涉及心地、酒、启期与三四乐。

本轮用的是公共转写，不是假称看过原刻影像。它足以给当前引句一个正面诗源归属、帮助理解耳／琴关系；不能把小说来客未说完的部分补进英语，更不能因知道完整诗而判他接下来一定要询问酒或荣启期。诗源作者白居易是研究所得，小说台词只称古语，两个信息层不混。

[Silkqin《琴书大全》卷二十B诗篇，编号10](https://www.silkqin.com/02qnpu/26qsdq/qs20shi2b.htm)。实际读页面标题、编号10、作者／题名、完整短诗及页脚引用说明；此处首句是**耳根得聽琴初暢**，不是得所。网页给英文题名Qin and Wine，并未在该条提供本句完整英文翻译。

所以它能确认同诗传统及琴的音乐背景，却不能冒作ease／flow的专业整行英译，也不能把得聽偷偷替换小说得所。本轮未看该条所指影印页，不判异文的年代、优劣或抄误；研究里记录的其他打不开页面亦不当作已取得内容。没有声称全世界不存在本诗英译，只说明**本轮实际所用页面没有提供当前完整英译**。

### 4.3 A实际补核：耳根与得所不等于纯“好听”

为判P45词面损失，另外实际打开三条官方词条，完整读必要词头／释义和所列例证：

- [教育部《重编国语辞典修订本》耳根](https://dict.revised.moe.edu.tw/dictView.jsp?ID=148417&la=0&powerMode=0)。包含耳畔、耳的根部及佛教六根中的听觉根等层次。
- [教育部《国语辞典简编本》耳根](https://dict.concised.moe.edu.tw/dictView.jsp?ID=39905&la=0&powerMode=0)。根部及耳边／听觉处境的例义，足以说明其不限于解剖位置，也不只是凭诗境临时发明的转喻。
- [教育部《重编国语辞典修订本》得所](https://dict.revised.moe.edu.tw/dictView.jsp?ID=42084&la=0&powerMode=0)。合宜安置／对待的意义及实际例证，支持所含“安顿得当”的关系，不直接定义成耳朵舒服。

因此当前ear是对听觉入口／感受者的压缩；ease是对安顿舒适的解释。官方词条不是当前诗句的逐句注解，不能把其佛教词义强灌进这场引诗，也不能绝对宣其诗中全无佛教余响。词条措辞不用于建立医学机制、解剖变化或某个神经理论。

以上新增正证只帮助如实判成本。没有借作者传记或未来人物寻找隐藏答案，也不把“耳根”同小说作者署名相同就证明诗里在暗指作者本人。

## 5. P24：五车意象与自报声音

### 5.1 保存的是什么，不是把比喻改成书车清单

`My learning would fill five carts`把抽象学问放进可装载的量象。源成语本有书多、学识丰的转化，英文不是无端增加“五个交通工具参与现场”的事件；没有说老者带来五车、拥有五车，或有五车考试证书。

would在这里是假设把学识装载出来的容量，不是“如果我将来读书”的未实现条件，也不把角色自夸变成译者替他怀疑才学。五的象征性夸量与车的器物陌生感均可见，读者即使不知惠施仍可从learning／fill看懂丰厚自称；车与实际书籍的桥接不如原成语对熟悉中文的读者那样自动。

车译carts而非chariots，避免战车／礼仪车的额外显著性；但cart具体形制、大小和一车多少册全部未给，不能把它换算成读书统计。保五不等要求把典故数量当实测。

这也不是纯流畅性胜利：学识装满车在现代英语里刻意异质，读者可能先想到实际货物或其书藏。上下句明确讲learning／talent／students，可把它约束为学问的夸张。其轻微突兀在老者带着自信与困惑的发言中有文学用处，故值得保留。

### 5.2 真竞争与无注损失

- **I am deeply learned／very well read**：自然、即懂，准确传大义；未必“粗俗”或绝对不足。但删除了五车意象、典故残影与自夸的具体尺度。本案宁保可读的异质比喻，不因此给所有学识成语同一处理。
- **I have read five cartloads of books**：专业材料证有five cartloads成分，且books把原典书载关系直接显明，是强竞争，不宜说一加books必造伪物。代价是英文更像已完成的读书履历／数量，且把原直接自称学问的metaphor换成行为陈述。若也按夸张理解，这条仍可成立；只是当前不需要把它定为更优。
- **My learning amounts to five cartloads／enough books to fill five carts**等：可使容量更清楚，也可能把知识丰厚改成藏书多；不是唯一无损办法。现句抽象learning为主语较贴近学富。
- **直接说明惠施／《庄子》或加短注**：有助识别文化来源，并非任何短注都会破坏场景。这里选择null，是让老者的抱怨与王林山喻紧接，不将发言中途变成典源解说；代价是一般读者未必知道它是成语，更不知惠施背景。该代价真实，不能称保了五车便保了全部典故。

不把原典对惠施之道的批评译入这个老者，也不把典故识别的缺口解释为小说故意把他写成迂腐。文本容许自负、困惑和求解并存，角色评价仍由具体言行而非外部典源替代。

### 5.3 其余整段的声气、行为与时间

`May I ask you a question, sir?`保敢问和先生的敬意，拆成完整问句而稍显规整；在下的自谦没有另用this humble one复现，低姿态因此较弱，但礼貌请求、sir与最后的一拜仍在。sir此处不授爵位、官职或固定名号。

`I believe my talent surpasses that of others`给自问一个明确自评框架，不由叙述者保证天分高。后一句把比较限于遇到的同乡学子，`I have never met anyone ...`不变成天下无人能及；home district取乡里所属，不能凭district臆定小说行政级别为某县或郡。

英文把往日相见概括为从前到现在未遇更高学识者，保经验范围，却弱化反复相见的场景感。这个压缩和角色夸量相容，不补“每次考试我都第一”或具体资历。

`prospered in official service`把入仕成达凝成从仕后的显达，进入官场这一步由in official service含入，不另叙录用经过；不等经商发财或已经拜相。`have languished for thirty years`保三十年持续失意至今，不独立认证三十年患病、饥饿或连续落榜。languish确有困顿／受煎熬联想，较一般unsuccessful情绪更浓，但神色没落、迷茫与落魄支持这股声气。

源用感叹收“为何”，英文用问号，愤懑的敲击稍弱、真求解更显；但Why, then与前后反差仍让抱怨成立。没有把最后一句改成纯平和采访。

`An old man bowed to Wang Lin`保老者、拜和受礼者；不变跪拜、叩首或正式拜师。`dejection and bewilderment on his face`把神色没落与带着迷茫落在可见面容上，后者原也可较内在，英语合并可见表情是小幅具体化，有原前置神色支撑，不制造人物被读心。

**P24处分：原376 B＋null可接受。**不需要为保五车强加典源注；也不以无注证明文化损失不存在。

## 6. P36：与／于、雨之生死与发言归属

### 6.1 处所读何以有力，仍不是中文校勘

现源是生与天，不是生于天。于读得到本句死于大地的平行，并把中间流淌接成上端到下端的空间过程。既有四组生于天／出生于天语族正证，进一步表明这不是仅凭“雨从天上来”替作者造一句通俗常识。

但“与天”可保with，读雨伴天而生、与天共生或相伴存在；它不必荒谬到“天与雨必在同一秒由某神创造”。与可使天从出生地点变成伴生对象，后面的死于地仍能提供终点；两端不完全对称也可形成诗性的异质。因此不能以平行好读、气象常识或旧章于字直接排掉这条。

主选in the sky把本句压向空间端点，舍去共生／同行。它有充分叙事与语族支持而可以接受，却不证明与是排印错误，不恢复“本应如此”的中文；相同yu读音也不是校勘证据。根本区别是**公开的英语解释性选择**，非未经授权修复底本。

### 6.2 天、地、中间与生命的具体承诺

sky将天自然空间化，比heaven少宇宙、天意或超越性余响；这一损失不能靠小写就假装没有。**heaven**也不一定意味着一位人格神，**Heaven**可有秩序或超越性而非必指基督教；不能为证明sky好就把所有heaven路线说成错误宗教。

当前雨、下落过程与大地的配合使sky合适；保born／dies仍有强烈生命化，并非全改成condenses／falls／soaks into soil的气象说明。earth为地面／大地这一端，不授冥界或某个已命名世界；upon有落到地面的落点感，未添加雨渗入、蒸发或复活的机制。

`Its flowing passage between them`把中间关系明确回指sky与earth，是当前locative读的相应代价与优势；不是独立增出第三个界域。流淌的过程被凝成flowing passage，保过程而略强化一路经过。不能将它倒解成“雨在天空与地面之间生存的时间已精确测出”。

`is a life!`保就是一生的断言与感叹，但仍是王林给少年的比喻言说。a life没有把当前一生换成旧章明确人生的人类专属说明，也没有概括成所有宇宙生命必服从唯一雨循环。读者可由此联想到人的一生；这种寓意不等译者增写人类总定律。

源这雨有指示感，英语直接rain略泛化为雨这一现象。当前少年问“什么是雨”的一般问题、前后生命类比支持泛指，而并无本段现场落雨可必须指着“这一滴”。不补this particular rainstorm或一场新降雨事件，亦承认去掉this后箴言口气更强。

### 6.3 梦中得一语：heard的缩窄不能转嫁给平行

`I once heard words in a dream`完整保第一人称、过去所得与梦。得并未限定感官方式：梦中悟出、忽然浮现、一句自然到来，都是比heard更宽的可能。**A saying once came to me in a dream**之类确实减少听觉承诺，不能被列为英文不通或与源冲突。

当前heard的理由是对象为可转赠的语，下一句实际按话语讲出；梦中获语自然可听觉化，且全书相关语族确有现实听取、记忆如听的背景。它不凭空新增一道命令、一个显形人或专名声源。但这终究把未限定的得收窄成听到，不是完全无增义。

268的墨智、899的好似听到与1082的记忆，只支持话语可被听取／复现的叙事关联。不能从这些锚倒推出1592梦里谁站在哪里说话，更不能删dream以恢复所谓真实记忆。当场王林如何表述自己的梦，和研究者认识到语族旧出处，是两个层级。

因此本A允许这个有限的感官化选择，而不把它升为梦的客观机制。若后文作者要交代听者、说话者或梦境人物，必须按新实际源另审，不能拿本heard认定已经有名。

`once`在此可为曾经，不取确切一次排他计数；`words`复数是一个话语的若干词，下一冒号串仍为一条完整所得，不把一语分成多份格言。若读者不注意，也可能感觉一段模糊的话而非明确一句；这是英语习惯所作粒度调整，不足以破坏自报。

`Let me give them to you`将便以此语送你处理为口头转赠，语气更有面向听者的邀示；不增加物质赠品、传功或交出记忆。you由P35锁少年，不能挪给老者、帝王或全城众人。其他人可以旁听，受赠称谓仍单指眼前问者。

### 6.4 真竞争的取舍与整注本身

- **born with heaven**：保与及伴生，诗性有力，原字负担较少；空间端点不如本主选对称，但这不是必退理由。本案选择locative，因为本句结构与实际语族的合力更强，不将with列成全书禁解。
- **born of／from heaven**：可接来源，也带天为产生者／来源之义，不等于纯于的处所或与的共生；若用它并非天然无增义。当前不另认证天意造雨。
- **born in heaven／under the heavens**：各可保天的文化余响或宽空间，却改变in the sky的具体读感，仍需自己的完整组合判断。不能借本A自动批准任意天／于替换。
- **改成普通水文过程或删生死比喻**：避免宇宙解释风险，却损最关键的人生寄喻，本案不取。

原196 B注准确指出与及with读，并明言英语取于／in而中文不变。它没有宣“错字已修”，也没有借新找到的平行把结论装成唯一原义。注选死于地的句内平行作简明依据，未穷尽本A所读四组语族，不因此失实；无需为了证明查过更多而把注膨胀成整章索引。

注中“rain is born with heaven”是其给与的主要读法，不能当作原件的逐字直译或另一历史证本。与仍可有相伴等细差，英文with也容许多种伴生关系；注未逐项列尽，接受的是必要披露而非全面语法百科。

这条注196 B比正文154 B还长，会打断人物短促有力的箴言与现场反应，且让读者显著注意译者的源面处理。这个负担真实，但这里正文明确越过与的通常句法，透明度价值大于节奏损失。不能以读者可能跳过注为由免正文责任，也不能因有注就接受任何未经支持的改读。

**P36处分：原154 B＋原196 B整必注可接受。**heard／sky／between／generic rain均在本次完整责任内，接受不只落在in这个介词。

## 7. P45：中断诗句的耳、处所与琴声

### 7.1 耳根并不只剩一个普通ear，亦不必在此立宗教说

ear能指听觉器官及听者感受，因而可承担琴声使听觉得其安顿的基本关系。源耳根同时可有根部／耳畔、感受根的文化层；将它压成ear抹了根的可见字面，不是完整保存。

官方条目说明它可用听觉处境与六根意义解释，却不能证明本诗句每次引用都在讲佛教六根的具体理论。现段只有古语引句与中断，邻段也没有对此建宗教解释。主选不额外加sense-root、auditory faculty或Buddhist organ，可避免把原有限提示展开成术语宣讲；代价是熟悉根义的读者所听到的哲学余音减弱。

**the root of the ear／the hearing faculty**不是假对手：前者可保存身体根部和陌生性，后者可提示感官功能，各有读感。前者英语容易让人停在解剖部位，后者可能像技术论述；但都不是先验错误。当前用ear为诗句的感受主项，在短而中断的引用里较不抢走角色问答节奏，故可取。

“耳根”也与小说作者常见署名相同；单凭此字串、或因引诗发生在小说中，不能证明说话人暗指作者或作者正在自我现身。本A不补作者名、不查未来人物来解谜，也不宣这种读者联想绝不可能。可肯定的是当前句法中耳与琴构成听觉关系，而被打断的是文士，不是作者化身的明示发言。

### 7.2 得所的安顿关系，ease是解释不是字典直译

得所含得到合适的位置／安顿、处置得宜。`finds ease`取听觉安适的结果，让英语立即可通；它没有让ear真的移动到一个房间，也不需要先假设患耳疾后康复。

但**the ear finds its proper place**可以是比喻性的“各得其所”，未必真说耳朵搬家，不能因有place就把它贬成荒诞解剖。**finds a resting place／comes into its own**亦各可保安顿或合宜感，前者可能多静止／休憩，后者更像充分发挥。它们证明保空间余义不是不可能，只是会更显陌生或改换焦点。

当前ease把合宜安置的关系压成舒适状态，失去所作为归处的可见形象；其收益是让“耳遇琴声而安”的核心感受即时成立。诗的完整语境耳／琴与心／酒相对，能支持安适理解，但不是已知后半句便可偷偷在当前英语加入心地忘机或饮酒半酣。

所以本A不接受“字典得所就是ease”的说法，而接受这一个有证据、有损失的诗行解释。若后继需要保存耳根／所的反复意象，不能单凭本句ease将后面的空间语言一律删掉。

### 7.3 琴初畅：乐音转喻、起始与as

`the qin begins to flow`让器物名代其发出的音乐。耳是感受方、qin是声源，在音乐引语中可被读成流畅展开，非琴身融成液体。这种转喻本身有文学惯例与当前语境支持，但需要读者知道qin为琴；保拼写不是自动保了陌生读者的识别能力。

现句未译成泛泛music，保乐器特性；也未加silk strings、zither的具体结构、七弦或某个法器名字。普通qin的有界继承支持器类，不替这次flow的新语感预先背书。

begins保初，flow取畅的畅达与连贯，偏音乐运动而非原畅也可能包含的舒展愉悦。**the qin first sounds freely／its notes open out／music grows unimpeded**等各能改变明暗，未必劣于主选；但只说the music is pleasing会同时薄化琴、初和展开动态。本案保此三个成分，允许其略带抽象的音流感。

这里是引用古语，不等现场已经响起琴声、谁正在演奏或何种曲调从中开始。本P45载体没有叙述当场演奏的动作，不能因flow把引句变成新增表演事件。

`as`把两个紧接分句连接，最自然可以是同时／随着，也**可能被读成“因为琴声初畅，耳得到舒适”**。P将其说成同时而非强因果可说明其意图，不能约束读者所有理解。原无明写连词，当前连接确实加显关系。

该加显在耳作为听觉感受者、琴为乐音来源的句内相配下合理；不必假称全无因果，也不应升级成“凡琴开始演奏，每个人必得安适”的普遍规律。主选没有only if／must／therefore等必要或充分条件标记，局部经验联想尚在诗的容量内。

### 7.4 旧语、作者、未说完与无注

`Sir, there is an old saying`保先生与古语的引入。old saying可泛指一句流传古语，并不必断定它原本是无作者的俗谚；但相对于“a line of old verse”，诗的文类身份较弱。小说本身未在此说诗、白居易或《琴酒》，当前不替来客加上明确书目；本轮研究识别了出处，读者未必识别，二者不能混同。

内层引号使古语与文士整句发言相分，ellipsis保中断未完。外层叙述 `Before the scholar could finish, Wang Lin interrupted him`明确主动中断者与受中断者，不让读者只凭省略号猜成文士自己沉默、害怕或忘词。could finish在此是尚未说完的机会，不是生理失语。

scholar取文士而非学位持有人；不因为本章许多学子求教，就给这个文士补秀才、举人或特定官位。Wang Lin保受访人姓名，未换为某个称号。P46不让文士继续问文赋，可以解释中断之突兀，但本段没有自带愤怒、副词roughly或轻蔑评语，英文也不增加。

原其未说完可能包括所引古语余文，也可能包括随后的提问；英文finish不限定“读完整首诗”，是合适的开放度。不能因研究知道后句，就把他说完的目标缩成特定完整诗。

**null的实际损失**：一般英语读者不知白居易、不知《琴酒》、不见耳根字面、难觉七字诗行与后续对偶。当前节奏也换成英文抒情散句，不能宣“保耳琴初畅便无损保诗”。

短注标明诗源本可以提高文化可见性，并非任何注都必然破坏中断；只是当前已明确古语、只给出首个七言句便被打断，注若解释完整诗或后句反会让译者替文士完成被拒绝的引文。就这个狭窄场景，维持null、保可读诗意残片是可接受的取舍。它不立“所有诗句都不注”的全书政策，也不禁未来在实际需要处辨明诗人。

尤其不得拿Silkqin得聽来抹掉当前得所，从而声称finds ease已经不存在空间损失；也不得把网页英文题名当当前147 B整句的专业背书。

**P45处分：原147 B＋null可接受。**accept范围含ear／ease／as／qin／flow、完整引用标点及中断叙述，不只批准一个琴的拼写。

## 8. 对P／C各项意见的最终处置

| 问题 | 独立处分 |
|---|---|
| P24保五车而无注 | 同意当前可读性与夸量价值；保典源身份不可即时识别的损失，不以成语典抬高角色才学为事实 |
| 把books／cartloads路线视为增物 | 限缩：可作有依据的典故显化，非凡加books必错；当前不选是为保自称学问而非读书履历 |
| P36以句内平行及梦中雨意象解释 | 同意有力，但必须保与天伴生真竞争；本章语境不等已经校于 |
| C新增268／899／1082／1153平行 | 实际全读所需12段并采作语族证据；核清268patch只改说道；不据平行签本次梦的声源或宇宙定律 |
| heard保梦中得语 | 允许局部听觉化，明确比得语收窄；较少感官承诺的came to me路线仍有效 |
| P36整注 | 原196 B准确披露两字及英语改解，必须保；长于正文的中断成本已计入，非有注自动免审 |
| P45耳根→ear／得所→ease | 接受有损听觉舒适读，不说官方词条直接等于ease；proper place可为真比喻，不作荒谬对手 |
| P的as“同时而非强因果” | 限缩为可主读同时、亦可引因果联想；不能承诺英语绝不带因果，现有句内关系足以容许有限连接 |
| 白居易／Silkqin | 中文典源归属有正证；得聽变体及英文题名不能替小说得所或冒专业整句英译 |
| P45无注 | 接受当前短引被打断场景的null；承认诗人／题名／耳根与处所层弱化，不补后句、不授后继全句 |

本案没有实际互相冲突而需要连带退回的对象。三个接受各有独立证据，不以某一项获准抹掉另外两项的成本；若以后只改其中一段／一注，应在实际改动范围重接责任，不能倒称本A准了新串。

## 9. 精确消费／冻结条件

1. P24只接受上列376 B英文＋`null`；P36只接受154 B英文＋196 B整必注；P45只接受147 B英文＋`null`。不许把null擅改补注后仍沿用本锁，亦不准把mandatory注降为内部备注。
2. 三源锚的中文、patch与历史字面不变。生与天不静校为生于天；耳根得所不借外部得聽变体替换；学富五车不补为字面藏书量。
3. 不从本A推出1592P51称呼、P27雨问、P46答文赋、全章63段或四组平行英语已准。它们的中文是必要证据，不是被本A署名的译稿。
4. 沿已有普通Wang Lin／qin有界准边，不新立琴曲、神格、宇宙定律、文学作者化身、科举资格或政府头衔。后继实际完整载体仍由其作者准确消费，不预先接受。
5. root是唯一正式写入／提交者；本A仅写上述candidate_path，交准确bytes／SHA-256与formal_target。root原字节放域后，本人另行实际cmp、核两端bytes与完整SHA，再发冻结回执。在那个实际动作之前，不把候选状态冒作已经正式本人冻结。

**最终：三对象各自accepted-as-is；保原注态与全部范围限制，无mandatory revision，无全章接受。**
'''
# Exact carrier and note strings must occur in frozen P and in candidate unchanged.
ptext=(root/inputs[0][0]).read_text()
checks=[('“May I ask you a question, sir? My learning would fill five carts. I believe my talent surpasses that of others. Among the students of my home district, I have never met anyone whose learning exceeds mine. Why, then, have others prospered in official service, while I have languished for thirty years?” An old man bowed to Wang Lin, dejection and bewilderment on his face.',376,'BF826267B36A39259C55D689FF65EC5482608CF0C369D55F9815A1270F75B26E'),('“I once heard words in a dream. Let me give them to you: rain is born in the sky and dies upon the earth. Its flowing passage between them is a life!”',154,'CE10830643124FA5A090AFB5C9504FF709721AAE279D9017CF4EEFC9A887A4CD'),('The source writes yu (与, “with”) in “rain is born with heaven.” The translation reads it as yu (于, “in”), in parallel with rain dying upon the earth; the Chinese text is unchanged.',196,'E598E0F32D5225E451BF0B1BA08EEA4B874683FD745CEE6598CB8F4DB7D15DB6'),('“Sir, there is an old saying: ‘The ear finds ease as the qin begins to flow…’” Before the scholar could finish, Wang Lin interrupted him.',147,'2B792998552CAFBCF25278B80D8B1A82525F7156BC419F3C2070A50C8A23E94A')]
for s,n,h in checks:
 assert s in ptext and text.count(s)==1
 assert len(s.encode())==n and hashlib.sha256(s.encode()).hexdigest().upper()==h
source=json.loads(Path('[historical staging path omitted]').read_text())
for ordinal in [24,36,45]:
 d=next(x for x in source if x['paragraph_id']==f'SU-001592-P{ordinal:04d}')
 assert d['zh_critical'].lstrip() in text and d['critical_sha256'] in text and d['patch_ids']==[]
out=Path('[historical staging path omitted]');out.write_text(text)
b=out.read_bytes();print('candidate',str(out),'bytes',len(b),'sha256',hashlib.sha256(b).hexdigest().upper());print('four strings and three native anchors checked; inputs exact')
