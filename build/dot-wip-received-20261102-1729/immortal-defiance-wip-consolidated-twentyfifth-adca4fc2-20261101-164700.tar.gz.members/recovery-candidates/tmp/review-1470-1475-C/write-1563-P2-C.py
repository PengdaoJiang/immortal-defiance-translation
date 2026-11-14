from pathlib import Path
import json,hashlib
r=Path('.');t=Path('[historical staging path omitted]');base='data/editorial/m5/local-20261031/v10-1556-1563/local-surfaces-05/producer/'
locks=[(base+'1563-P2-P.md',5949,'DE8922081ED7937E07FB23D871FC39214887CDF68F77FD9546A7142EB2787ED8'),(base+'carriers.jsonl',767,'097C188FF3DFEB450B75A346E7FB8957E4801C4271DD351111877A2CB4DF290E'),('data/research/m5/local-20261031/1563-yanhun-P-sources.md',1619,'F5EF51E81002CDE82858BF950075B5DE6E1734C43F3EDAEEEC9554151B582914')]
for f,n,h in locks:
 b=(r/f).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest().upper()==h
c=json.loads((r/(base+'carriers.jsonl')).read_text());s=json.loads((t/'1563-P2-source.json').read_text());sr={x['paragraph_id']:x for x in s['paragraphs']};assert len(sr)==9;z=sr['SU-001563-P0002'];assert z['zh_critical']==c['zh_critical'] and z['critical_sha256']==c['source_critical_sha256'] and z['patch_ids']==[]
p=(r/(base+'1563-P2-P.md')).read_text();assert c['en'] in p and c['notes'] in p
rootlocks=json.loads((t/'1563-root-locks.json').read_text())
for x in rootlocks['locks']:
 b=(r/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest().upper()==x['sha256']
text='''# SU-001563 段2：颜魂的美人借代与颜色竞争——独立 C

- counter_reviewer_task_id: `/root/review_1470_1475_surfaces`
- producer_task_id: `/root/resume_1315_1322_drafts`
- formal_target: `data/editorial/m5/local-20261031/v10-1556-1563/local-surfaces-05/counter-review/1563-P2-C.md`
- 阅读、独立外源核验及成稿日：2026-10-31 UTC。
- 范围/状态：P2是SU1563第二段，不是第二版P。完整窄C候选，待root原字节落域后本人cmp冻结；不是A，不写正式项目。

## 1. 先报处分：支持完整段＋原整条必注，保颜色读法为强竞争

**支持冻结P的完整英语及原完整必注联合送不同A，无必改字。** `beauty's soul` 是以颜的面容义借指所忆女子、并结合近文美感作的局部文学解释，不是词典给出的颜魂定译，也不是把颜校成芳/香。当前英文明示一位美丽女子的魂，比单字颜更确定；这种前置明确性与颜色路线在正文被压后的损失都必须保在审裁理由里。

颜色读法非常有力：同段紧接“那红色的魂”，字典也列色彩，不能因重复就删它，不能把colored一概判为种族词而硬拒。P4同一女子与红蝶意象相接、P5说“这蝴蝶很美”，确实给美人路线正证；但P5不是一条脱离比喻的面貌鉴定，我不把它夸称“原文已直接把颜定义为美人”。我仍支持当前选择，因为这是连续回忆同一骄傲女子的抒情段，正文以人的气质承形象、再以red soul保颜色，整注则明确这一步不是原字的唯一词义。

该支持不由注自动产生，不将未定“颜魂”新立术名，不认证已死亡、复活或实际魂体现在出现在眼前，也不并入另案墓灵/坟灵载体。整章其它59段和已完成链不在本C新签范围。

## 2. 完整受审输入及联合载体

已完整实际读并核内容锁：

- P：`data/editorial/m5/local-20261031/v10-1556-1563/local-surfaces-05/producer/1563-P2-P.md`，5949 B / `DE8922081ED7937E07FB23D871FC39214887CDF68F77FD9546A7142EB2787ED8`。
- carrier：同producer目录 `carriers.jsonl`，767 B / `097C188FF3DFEB450B75A346E7FB8957E4801C4271DD351111877A2CB4DF290E`。
- P研究：`data/research/m5/local-20261031/1563-yanhun-P-sources.md`，1619 B / `F5EF51E81002CDE82858BF950075B5DE6E1734C43F3EDAEEEC9554151B582914`。

原P本人已正式域冻结，文件内仍留交root后cmp等写作时态不使它变成未冻结稿，也不由本C去改。P本身列的整英文/整注与唯一C01载体逐字相同。

目标 `SU-001563-P0002`，source_line 96173；critical SHA256 `C6A51E61DAC380666FBF67BF2667FB71C9AD8547755EEC8FA4EB3F3910132F15`；patch_ids `[]`。

完整当前中文：

'''+c['zh_critical']+'''

完整P英语，内容174 UTF-8字节 / `C44148825E472C19DEC6544401B9106CCFB98E97BAFE2F481B54E7808F2F36D4`：

'''+c['en']+'''

完整P必注，内容228 UTF-8字节 / `7E1F0B57424221BDCB53083767F6C6FA8AA519580ADB94DC60BF3DE8641769D9`：

'''+c['notes']+'''

字段字节不计JSON引号或行末换行。notes不是null或可任选注；本C不把原整注截成只剩“contextual reading”。

## 3. 真实当前源与必要上下文

源以现行 `scripts/novel_pipeline.py::_current_corpus_for_assembly()` 只读生成，目标逐字及段hash与P核同。SU1563 unit critical SHA256 `34C32AEA487AFF9A2A3E83DCF809E3A7BDBE8E4E88D1C4E2027B1ED66429889E`；corpus critical SHA256 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。持久源原件 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。未以原始基线替critical，未校颜字。P另列unit manifest作其原来源，本C的unit核验来自实际native对象，不冒重新通读其manifest全体。

本次实际读9段：SU1562P65–P67与SU1563P1–P6。P65–P66只是前一谈话与饮酒的近接；P67周武泰在魂醉中说红蝶“可能没死”，是可能性话语，不是复活已成或死亡已定的全知认证。1563P1王林举杯的手停顿，P2才似见当年意象，P3明确红蝶一生短而绚丽、如今仍记得；P4是宁死不屈、冷傲的女子并比为红芒所化蝴蝶，P5说这蝴蝶很美、令人长记，P6仍写追忆。

这些句子给回忆对象、女性指向、骄傲与美感的正面材料，也保住眼前的认识层。P2的似不能译成魂确已回到王林身前；P3“一生很短”及后文任何真实命运不被本C用来取消P67的未定声源。无需再读全60段或追到另一复魂机制，来为当前抒情句指定实体身份。

## 4. 独立字义来源：支持面容与颜色，不直接签“美人魂”

2026-10-31约17:19 UTC，本C实际打开[教育部《重编国语辞典修订本》“顏”条](https://dict.revised.moe.edu.tw/dictView.jsp?ID=11004&q=1&word=%E9%A1%8F)，完整读显示字头、读音及六项释义（工具L29–38）。义项包括额、脸色/面容、面子名誉、色彩、匾额、姓。P研究所述六义与实际页相合，面容和色彩均有正证，不是P由拼音臆造。

本案只采用面容与色彩这两条可与当前完整段接合的义域。词条并未在这页给出“颜魂”的整词解释，**也没有把颜无条件定义成beauty/美人**。从面容到人，再从所忆女子到美丽女子，需要小说局部语境和文学转喻承担；词条的例诗不自动承担这两步，更不证明《仙逆》借那首诗。[实际字条](https://dict.revised.moe.edu.tw/dictView.jsp?ID=11004&q=1&word=%E9%A1%8F)

额、面子、匾额、姓虽同样列在条中，当前“似现一缕—红魂—骄傲孤独—回忆红蝶”没有相应挂接证据。这里可有限不取它们，不等于这些义不存在；尤其不能因姓氏义存在便给红蝶造姓颜的身份。没有追最早用词、全史词源、小说作者意图或固定术语的穷尽证明。该最小来源足以约束本案，不须因文化字便泛做宗教魂论或把已有音写当免审理由。

## 5. beauty's soul的两步解释及实际代价

### 5.1 面容→女子：不是魂藏在脸里

当前“颜魂”把颜与魂相连，若取面容义，可以诗性地以容貌/可见形象借指人物，从而说她的魂。P2虽未直接重名，但P1接红蝶消息、P3点名红蝶，所忆同一女子非常清楚；不会因提前给女性领属就新并出另一人物。魂与其人在抒情回忆里互相映照，也不必立一个脸部专属魂器官。

但这一步仍是转喻，不是源显写“女子的魂”；不能以“读起来当然是人”抹去颜可能只修饰颜色的方向。英文属格把原压缩复合结构展开为拥有者＋魂，是选择了关系而非仅换字。

### 5.2 女子→beauty：有近文支撑，但不是裸字既定义

P4反复“女子”，将她与最璀璨红芒所化蝴蝶相接，P5评价这蝴蝶很美，P3又先说存在绚丽；这些是同一连续追忆，足以使把所忆者称作a beauty具有文学可辩护性。它不需要从很远的未来角色归属倒推，也不靠人物百科判她是美女。

同时，P5赞的是已成比喻的蝴蝶，绚丽也可以指生命/存在的光彩，不等简单容貌排行。因此C不把这些句子夸成原文当处明言“颜就是美人”；当前英语在P2提前把潜在的容貌借代和美感合为一个明确女性名词，仍有真实增明。

`that proud beauty` 带一点英语惯用的美丽女子称呼语域，会把审美注意力先拉到人，弱化原复合词中颜色未定性。后续pride/solitude与发光维持其冷傲孤独，不把她仅缩成可观赏外貌，更不以beautiful soul改写为道德善良。这一人格化取向与回忆中她宁死不屈、冷傲的主体相容，是C接受它的正面文学理由，不是仅因更好听。

### 5.3 颜色没有消失，但它的字义优先被改变

主文仍有a red soul，实际红色完全保留；不因此就可声称颜的颜色路线已被等量保留。第一称谓现在先是美人所有的魂，第二才点红；若源颜本在说色，原来由泛色到红色的同位落实关系就变成由人到颜色。原注披露这种改变，但不能令正文同时保持两种构造。C支持的恰是有此可见损失的组合，不给不注版本同样许可。

## 6. 强竞争与更公平的英语比较

### 6.1 颜色路线，不能被词汇联想一票否决

`a colored soul`、`a soul of color`，乃至把颜色作为形容词更自然组织的完整句，均可接颜的色彩义与紧随的red soul。重复不是硬伤：先泛称带色的魂、再同位落实红，能够对应源本来重复的“魂”。魂/红魂的双称也并不需要译者替作者删繁。

colored在某些英语搭配中有不适当历史/种族联想，但这里明确是soul且随即red，不足判这词在此必然种族化；a soul of color也不必然变成某个独立“颜色之灵”类别。这些风险应依完整句评估，不能当颜色义的反证。相反，颜色路线在最靠近本句的证据上很强，且可避免从面容到美丽女子的两步增明。

当前方案胜在把读者先导向正在被怀念的具体骄傲女子，再让红色与其气质、生命光芒并置，抒情指向较集中；颜色方案胜在保字义开放与先色后红的结构。两者并非一真一伪。C选择支持P的局部文学权衡，不宣称颜色解释必须排除，也不代写一条颜色全句去充当已经交付的第二P。

### 6.2 face/countenance路线

`a face's soul`／`a soul of her countenance` 更直接保面容构件，作为诗性说法可以成立，不能一听奇异就断必有脸内藏魂机制。它们的问题是在本场回忆人物时，英语更容易让部位自身与人的魂分离，或者使读者先处理一个陌生抽象归属；源并未另讲面部魂、脸具或容貌脱离者。P选择以面容借人，是处理这种英语关系的一条可行路，却不是字典已判唯一路。

### 6.3 其他路线

- **her proud soul**：人物与骄傲清楚，最流畅，但将颜的语义悬置直接抹去。若无说明，并不比当前更少取舍。
- **a beautiful soul**：把美落到魂本身，英语容易读为精神/道德高洁，不等同所忆女子之美；当前源并未用颜评价善恶。它虽可诗性，但不宜仅因都含beauty而当当前属格的自由同义替换。
- **a wisp of red soul**：把颜与下一红色合并，可减少困惑，却少了源的两个称谓与同位重说。不能称自动完整对应。
- **yan-soul**：保未选义标记，但对英语读者像新魂类/术语，反而遮住这一次抒情构式；音写不保证语义无损，也不能自动无需研究。
- **按芳魂/香魂理解而不保原颜**：可能给出熟悉的女魂修辞，却没有本案中文字证据。本C不接受把beauty's soul称为已经校定的芳魂对应，原颜必须留源与注中。

## 7. 完整载体其余部分的独立判断

### 7.1 认识范围与时间

`Before his eyes there seemed to rise` 保“眼前似浮现”的主观似现，没有写实际红魂降临。`from long ago` 让那当年的形象进入当前回忆，不把如今王林眼前的似现回推为当年王林也在这一刻回忆；它也不单独判断魂已经死亡多久。

a wisp保一缕，`of ... soul`保所忆魂意象的纤细呈现，不扩成完整实体身体，也不解释为当前已切下一个新分魂。原一缕不能因为后文另一分魂技术就升级成本句技术机制；本案与墓灵链分开。

### 7.2 骄傲、红、孤独及所指

首个proud落在beauty身上，较源“骄傲的一缕颜魂”更把气质归到人；后面its pride又保源第二次骄傲。P4同一女子冷傲给此转挂实际支持，不误写傲慢罪名。a red soul通过破折号同位回接前面这缕魂，并非另生第二个魂；its pride and solitude回这个魂/所忆人的形象，不把孤独归到整颗星球。

`in all its pride and solitude`加强完整呈现的语势，同时把原两次“带着”并为同一短组；all在此不是可量化“拥有全部孤独”，也没有多加因果。骄傲与孤独并置仍在，未以英文beautiful的潜在正面联想把孤独删掉。

### 7.3 发光动作的损失与可接受界限

`shining brightly`保明亮发光，较“绽放出”少了花开般由内向外展开的动态。它也用分词把末段亮光接到red soul，主文不再明确以一个绽放动作收尾；这是实际节奏/意象损失，不能说只是无差别词替换。

这里源意象是在王林回忆中持续绚丽的存在，邻文亦说存在绚丽和璀璨红芒，持续shining没有改成忽然熄灭或新一次爆炸；单句从一缕到光亮延展能承该语域。C认为这一压缩可接受，不因此强令原P另添bloomed/burst的闪变含义；若改词就是另一载荷，非此次预签。

### 7.4 朱雀星的必要现行接口

为整段地点短语，实际核的是 **NOM-000196朱雀星**，不是把196误当现行数组序号；现行PLACES m5-three-existing 的P/C/A指针为 `/item_records/15`、`/item_reviews/15`、`/item_adjudications/15`。主形Vermilion Bird Planet，owner ENT-0060，REND-000485。完整当前P所指原记录与当前C/A15已实际读：它是星球，不把朱雀国简称、星象或神兽当星球；不从whole-term英语先例再造身份。

reader的第15项是original_record_ref，本C沿其精确路径及SHA读实际留域原记录，未把ref小壳当全文。当前C/A只继承完整有效旧判断，不新审全星体史；本C也只继必要地方根及条件，不重裁该名。`upon Vermilion Bird Planet` 是原“在……上”的发生地点，未添绕星轨道、照亮全星的覆盖范围或将她等同朱雀神兽。此有效地点名不替颜魂的解释背书。

## 8. 整条必注的独立审查

首句直列源字颜魂，并说它将一个可表face或color的字与soul相接，符合实际字条与源词面。它没有说这是所有六义的完整字典摘要，也未假装颜魂整词已被权威收录。用“a word for”而非“一律等于”给词义解释留了可选择性。

第二句明确beauty's soul是所忆女子语境中的读法，不是中文更正；末句正面保颜色解释可能。三层合读能让读者知道：源未改为芳/香，主文选了人之美的方向，另一方向未被否认。它不借“contextual”一词宣布已经证明作者本意；也没加古诗、现实魂论、亡魂归处、颜姓人物或修行等级。

注仍有代价：在短抒情回忆中切到字义讨论，且会让读者注意一个原中文读者也可能顺读过去的罕见构形；正文已经给出的beauty先入印象，注不能取消。它也没有完整讲清“面容→女子→美丽女子”两步，仅用contextual reading概括，这要求本P/C/A理由真承担那两步，而不是让读者自己为译者找证据。本案理由已明确，短注无需扩成整份词源论文。

故**支持原整条必注作为必要联合部分**，不是因为有注就放行正文。若去掉颜色可能、改成“颜魂意为美人魂”、或删not a correction，就抹了本次关键限度；若正文改走颜色路线，注也要另作新组合，不可借本C复制批准。

## 9. 结案范围与供A处分的实质

建议独立A接受该冻结完整carrier＋整注，并显式承接以下余限：beauty's soul是有本地美感支持、但比颜字更确定的转喻；颜色读法仍强，不因colored联想或同位重复被排除；shining保亮而弱化绽放动态；似现/追忆不证现时真实亡魂或复活；只有当前词组，不建立颜魂全书类名。

无本C必改字，无中文patch，无新增研究附件；官方字条的独立读取、URL、日期与限度已在本C第4节保留，P研究仍原锁。PLACES必要接口按真实当前指针继承，不将它或墓灵另链替成本段完整接受。不同A尚须实审这一个联合对象；本C候选、root收件或字节核验均不等于最终接受。

### 必要现行根内容锁

当前PLACES reader的original锁为 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json`，5497456 B / `D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948`，source_git_commit `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。下列reader hash不冒该原签名；其15号ref实际指向下列C7CB原件15号记录。hash文件全字节不等于文学通读全包，实际范围仅NOM196及所需当前边。

'''
for x in rootlocks['locks']:text+=f"- `{x['path']}` — {x['bytes']} B / `{x['sha256']}`。\n"
text+='\n### 实际当前源锚锁\n\n'
for x in s['paragraphs']:text+=f"- `{x['paragraph_id']}` — `{x['critical_sha256']}`。\n"
text+='\n本C只写授权临时候选域；正式冻结以root按formal_target原字节放域后，本人cmp/bytes/SHA核同报告为准。\n'
f=t/'1563-P2-C.md';f.write_text(text);b=f.read_bytes();print(str(f),len(b),hashlib.sha256(b).hexdigest().upper())
for k in ['zh_critical','en','notes']:assert text.count(c[k])==1,k
print('P/carrier/research exact locks; source9 and target exact; entire EN/note once; correct PLANET NOM196 at current pointer15')
