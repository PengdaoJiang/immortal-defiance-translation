from pathlib import Path
import json,hashlib
R=Path('.');T=Path('[historical staging path omitted]');B='data/editorial/m5/local-20261031/v10-1572-1579/local-issues';D='data/editorial/m5/local-20261031/v10-1564-1571/local-issues'
p=json.loads((R/(B+'/producer/1572-last-two-calls-P.json')).read_text());sw=json.loads((T/'1572-last-calls-source-window.json').read_text());ps={x['paragraph_id']:x for x in sw['paragraphs']}
def H(b):return hashlib.sha256(b).hexdigest().upper()
def row(path,scope):
 b=(R/path).read_bytes();return f'| `{path}` | {len(b)} | `{H(b)}` | {scope} |\n'
s='''# SU1572 P1／P6 两末呼令——两个完整载体独立 A

- actual_adjudicator: `/root/adjudicate_1416_1420_surfaces`
- actual_producer: `/root/resume_1323_1330_drafts`
- actual_counter_reviewer: `/root/review_1334_source_control`
- adjudication_date: `2026-10-31`
- candidate_path: `[historical staging path omitted]`
- formal_target: `data/editorial/m5/local-20261031/v10-1572-1579/local-issues/adjudication/1572-last-two-calls-A.md`
- P1_disposition: **accepted — 原完整 158 B 英文／null**
- P6_disposition: **accepted — 原完整 182 B 英文／null**
- mandatory_revision: **none for either carrier**
- scope: **仅这两新完整段及各自 null；不重开原四载体，不把旧五脏 A 当本两句已签，不签整章。**

## 1. 分别接受及不可抹掉的代价

分别接受 P1、P6 的当前完整原字节／null，无必改项。已有五脏名根、原首次整注和本人原 A 的准许条件直接继承，但这两条新公式的语义、关系、声音和动作由本稿独立负责。

- **P1：** 保原重复 `The third`，不据前后五类和五指把它校成 fourth；源计数不齐仍可见。`It dissolves and shatters` 以双陈述谓词承化／碎，dissolves 比化窄，有邻 P4 融化的正面支持，不能反称字面化只可能是溶解。and 不明说因果，却仍带推进／先后联想；溶后又碎的物性张力不被另造凝固步骤掩盖。shatters 属女子宣告，不冒旁白已经显示了碎块。steeped in 加强带着的浸透感，弱化原显式逆接，接受其温柔与残忍压在一起的声色，不说无损。
- **P6：** heart 在类别链及 P8 胸口心脏停跳／石化中有强身体正证，仍不穷尽心的心智、情志余义。`No heart, no Dao!` 的双无并列在英语中**确有条件／因果联想**，不能因没写 because 就声称不表达关系。接受其狠厉收束，不把人物绝对话降成温和临时不便，也不认证这是全宇宙已验证的定律或已完成消灭 Dao。
- **两个 null：** 第一处 SU1571 P49 的原 264 B 必注仍按原接受位置／整内容保留；这里不机械重复。P1 加一条仅报告重复 third、却不诊断错误的注是真竞争，不是所有注都必定过度。现 null 保连招节奏且没有暗校；P6 亦不需新注替原话指定一个未证哲学体系。无注不免除新句责，也不准删除旧首次必注。

本 A 只接当前两新段，不扩大本人 1571 或本章 moon／sky／song 原 A 的签收范围，不代署 1577 后用，不改中文、手指序数或医学说明。

## 2. 完整有效 P/C 与准确对象

本轮已完整实际读新 P 的全部载荷、理由、竞争、继承与状态说明，并完整实际读新 C 的全部逐项判断和限制。root 确认二者已由原角色本人正式域 cmp 冻结；文件内部历史候选时态不被改写，也不作当前回退依据。

| 新输入 | bytes | SHA-256 | 本 A 阅读 |
|---|---:|---|---|
'''
s+=row(B+'/producer/1572-last-two-calls-P.json','完整有效 P；两完整载体、两个 null 与所有理由')
s+=row(B+'/counter-review/1572-last-two-calls-C.md','完整 C；独立支持及代价逐项处分')
s+='''
以下字符串来自 P `/carriers/0`、`/carriers/1`，并非本 A 改稿。字节锁不含 JSON 外围引号或另添换行。

'''
for c in p['carriers']:
 z=ps[c['anchor']];assert z['zh_critical']==c['complete_zh_critical'];assert z['critical_sha256']==c['critical_sha256'];assert z['source_line']==c['source_line'];assert z['patch_ids']==c['patch_ids']==[];assert c['proposed_note'] is None and c['note_bytes']==0 and c['note_sha256'] is None;assert len(c['proposed_complete_en'].encode())==c['en_bytes'] and H(c['proposed_complete_en'].encode())==c['en_sha256']
 s+=f"### {c['anchor']} — accepted／null\n\nsource_line `{c['source_line']}`；critical SHA `{c['critical_sha256']}`；实际 `patch_ids=[]`。\n\n原中文完整段：\n\n> {c['complete_zh_critical'].lstrip()}\n\n完整英文：\n\n> {c['proposed_complete_en']}\n\n英文值 **{c['en_bytes']} B / `{c['en_sha256']}`**；段注 **null**，note_bytes=0，note_sha256=null。\n\n"
s+='''## 3. 当前必要源与既读连续动作

本轮通过项目 `scripts.novel_pipeline._current_corpus_for_assembly()` 只读取当前生成对象，**新完整实读 SU1572 P1–10 共 10 段**，与 retained history 的中文、critical SHA、source_line、patch_ids 逐项相符；本两个目标及本轮所读十段无 patch。

本人在原 1571 案已实际完整读 P47–55 九段，掌握首次伸五指、肾／肺／脾三宣告与前三指动作。本轮以当前 native 这九段和本人原实读窗口的中文及锚字段核为未变，**沿原实际阅读继承，不再冒作九段新文学读量**。两部分构成当前所需连续语境，不需再读其它全章。

- SU1572：`第1582章 阴月有晴`，59 段；unit critical SHA `8E80928425FA0F48EAD2ACCC84A823CD5DB5873EC03183F14C87398EA58DA1BF`。
- 当前 critical corpus：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。
- 精确 retained 源：`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。

文件整体身份与 native 生成不等全书或59段文学通读。原 P 完整章双自核属于原 P，不转署为本 A。

### 3.1 序数、身体类别与手指实际线

既读 SU1571 P48 五指伸开，P49 第一为肾、小指弯并触掌，P54 第二为肺、无名指弯，P55 第三为脾、中指弯并触掌。当前 SU1572 P1 又写第三为肝、食指弯，P6 第五为心、最后大拇指缓弯成拳。

报数与实际连续动作显然存在不齐：两次第三，但前四指分别小、无名、中、食指，随后是拇指；P5 亦说五脏去四。这些材料支持连续五类攻击，却不授权把任何原字改第四，也不证明真的有两套重新开始编号的术。P1 的 third 数宣告中的类别次序，食指来自明确动作，不从某个解剖指编号推算。

五按传统类别计，并不按实际人体器官件数。已读前章双肾、当前 P2 双肺均明确是两侧；类别单数 liver／heart 不因此把整个五类重新变成恰好五件器官。这一文化根的旧条件有效，但当前身体毁伤仍是小说写出的具体事件，不以类别抽象性抹掉双肺或肝脏。

### 3.2 新源的结果与宣告不可合并

P2 写王林连续吐血、倒卷后退，双肺死而枯萎消散，无法呼啸却闷哼；P3 写脾腐烂、血入全身及恢复受损；P4 才明确肝在女子发话同时**直接融化**。它支持 P1 对化的具体化，但没有另外写肝碎片飞散、再次凝固或第三方受碎裂。

P5 写五脏去四、生机骤断、古伞消失；P6 是心的宣告及合拳，P7 才另有向远处王林轻挥一拳。P8 具体叙心停跳并渐石化，P9 胸口凹陷倒落，P10 王林仍忍痛动作。后续既不能被提前塞入 P6，也不能被用来消除她在 P6 所发绝对威胁的声势。

尤其 P8 不是心物质被彻底移走，而是心不再按原方式工作并变石；“无心”可承该术对心之功能／性质的毁伤宣告，不必补成挖出心脏的动作。P10 能行动不证明“无道”一句必须改成疑问或温和陈述，亦不证明 Dao 已被客观摧毁；两种过度推论都排除。

## 4. P1：重复 third、dissolves／shatters 与温柔杀机

### 4.1 保留不齐，比自作一致更忠实

`The third is the liver` 保现字其三，前章 spleen 同报第三的事实不被英文隐藏。P5 的数量及 P6 的第五使改 fourth 很诱人，但那将是另一次源修／解释，不是英语顺句的无成本整理。本稿没有这项权限，也无独立异本证明作者原字。

现 third 会使英语读者疑惑计数错误、人物故意重复或传写有误；保留它就是保留这份不确定性，不另认证其中哪一种。不能以“译文应看似无错”为理由静校，也不能为了证明忠实而强行宣称这是作者刻意的双第三机制。

一条简注仅说此处原文再次用第三，完全可以不作错误诊断；我采纳 C 对 P 原理由的这一实质限缩，不把所有注一概说成校勘过度。当前选择 null，是因为重复已经在连续公式中被如实呈现，未在英语悄悄抹掉，而新增提示会在最短的一击处单独突出数目问题。此收益可承担原样歧义，非证明本来数字一致。

### 4.2 化的收窄、碎的强度与而的关系

原化可广指变化、化开、消解；**dissolves** 选择物质失形／溶散，不保全部变化范围。邻 P4 的融化给这个选择强正证，超过只凭法术必会毁伤的推断。不过 dissolve 仍可能使人想到溶液或溶剂，英文未写实际溶剂、化学反应或温度，本 A 也不补这些机制。

**transforms and breaks** 更留化的开放性，未必比现选差，只是弱了当前融化的具体质感；**melts and shatters** 更贴热融图像，但 melt 亦可比喻或非热性失形，不能说它必然增加实有热源。两者都是真竞争，当前 dissolve 选择在失形可读性与不明热源之间居中，并非某个现代词天然不适合仙侠。

**shatters** 对碎取强烈粉碎／破裂感，比简单 breaks 更骤烈。在此句的宣告声口和既有毁脏动作中可承其强度，但不能由词形确定碎片数量、方向或材质。It 直接回指 liver，两个谓词仍共受事；不把后一个碎转移到王林全身、精神、灵魂或一道未明屏障。

溶解而后碎裂，在普通物性中确有张力。现 and 容先后、并行强化或相承结果，不是毫无关系的罗列；它比 **with its dissolution comes shattering** 少明写因果，但不能声称彻底排除了因果读。源而同样允许两种变化相承。把这张力完全修平，需要删一词或添凝固／重组等源未写步骤，本 A 不这样做。

P4 直接说融化，不单独报告碎片；这对化的正证不同时变成对碎已发生的全知认证。**正文用的是女子引语中的公式性现在时**，可以说其致害作用、发出施为宣告，未变成旁白逐镜显示全部结果。名为呼令不要求英语语法必为命令；`Let it dissolve and shatter!` 会更明确祈使，原现在式保陈述／施为的交叠，是当前可用的声口选择。

### 4.3 It、节拍与旧三公式不机械一致

源肝在类别句和后半句重复一次；英语用 It，确少了一次器官名的敲击。相邻 liver 是唯一明确先行词，两硬动词使公式仍短促、可听；这个压缩可接受，但不是因为旧三式也有代词就自动免审。

本句不强套原 failure brings injury／with its death comes the end／collapse brings decay 的格式。旧三式对而的结果化经过本地判断，不使此处必用 brings；dissolves and shatters 直接把化与碎都留给同一器官，少一层显式的结果关系展开。它也不能借旧句的已经接受将新程度和物性关系变成无需判断。

### 4.4 食指、柔声、温柔和残忍

`The woman bent her index finger` 保存实际食指弯曲，没有添指触掌。前文小指／中指的触掌不能机械复制到这里；也没有新指定左／右、指点王林某处或伸手抓住器官。这个动作在同一连续手势中有依靠，却不是现实医疗指诀的教学。

原“话语柔和中透出一个温柔”把声色与温柔再叠一层，现 `Her soft voice held a tenderness` 保两层质感；held 比透出静一些，弱了从语气中显露出来的过程。`a tenderness` 可表示一种温柔，不给它数成独立实体。随后 **steeped in cruel, murderous intent** 将带着的杀机强化为浸透感，扩大杀意对温柔的支配程度。

这里的强化有原文明确“残忍的杀机”作支撑，且能把柔和与杀伐压在一个紧密短语中，产生不提高音量的冷酷效果。代价是原“可这温柔，却是”的显式转折／复指被合并，英语更像温柔本身染透恶意。接受这个取舍，不称逆接被逐字保住。

温柔未被写成 feigned／false：她的声音确可温柔，同时有残忍杀意。murderous 在文学杀机语域里保意图，不是本 A 建立现实司法定罪；也不因担心褒义就抹去温柔。感叹号只落在公式，不将 soft voice 改喊叫。当前完整段的双重声色因此可保。

## 5. P6：No heart, no Dao 的关系与最后合拳

### 5.1 身体正证不取消心智余义

`The fifth is the heart` 接前四类和 P8 明确胸口之心，heart 比 mind 更直接承正在毁伤的器官。这个正证不是一般词典推论，而是本场具体动作和结果。第五仍照其五，不为先前第三重复把它改第四或另设第六种器官。

但心还可有意识、意向、情感等余义，英语 heart 也能承意志、勇气、情感，不等中文心全部外延。当前心／道对举可能利用这种跨身体与精神的张力；本 A 不以 P8 真的石化就宣告所有非身体联想都不许存在。相反，也没有充分证据在注中断言作者确定经营了某一特定心学或宗教双关。

P8 的石心仍有物态在身内，并非全然没有任何实体。No heart 的狠厉可以针对活心的丧失、心之功能被毁，或更广的心／志意味；本载体未加 out、torn out 或消灭物质，不把后段石化改成已挖心。用 heart 优先身体义，保余义开放，是这段具体选择，不是全书心只可一种译法。

### 5.2 双无的真实条件压力，不是假无关系

**No heart, no Dao!** 在英语里容易读成“没有前者，也就没有后者”。不加 if／without／because 只减少显式连接，并没有把条件／因果直觉消掉。我明确接受这份关系压力；若用“它只列两词，绝无因果”来为现译开脱，会失真。

源两个无并列也有由心到道的压迫和骤断，但仍未展开无道究竟指不能修道、失去所悟、心志断绝、身上道性被毁，还是更大的否定。现稿留 Dao，不指定 cultivation、life、faith，也不替它补个已确定的存在主语。这个保留并不软化宣告：她说的仍是“无道”，不是“暂时修行稍有不便”。

英语可由此听见失心即无道的绝对威胁，但它是该女子的施术话语，不因印在引号里就被 A 认证成所有人、所有时间与全宇宙的真理。人物能说绝对话，与叙述者已证明这条绝对话是两件事。没有新增 forever、for everyone、the Dao ceases to exist 或不可恢复的结论。

另一方面，不能仅说“人物夸口可不真”就免审所有内容。此公式必须仍有心／道两端、双否定和施术收束的源依据；现英文确实保这些结构，且强硬句势合最后闭拳的动作。这才是接受理由，而非允许随意给她编哲理。

### 5.3 真竞争的收益与损失

- **Without a heart, there is no Dao**：更显条件与存在关系，语法解释清楚；但会使原压缩并置的可能关系更固定。不是错误，只是另一次收紧。
- **No mind, no Way**：心智与道义路线是真实候选，Way 不因也可指路就荒谬；它却使紧邻受击器官的连贯性变弱，且会换动当前有效 Dao 词形，不能凭哲学联想自动优先。
- **No heart, no cultivation**：可清楚表达修炼受阻，但把开放的道压成实践能力，原未限定这一层。
- **Heartless, daoless**：短而像属性标签，heartless 又首先容易被理解为无情，daoless 是新造词；这会把身体损害／存在断语推向性格或状态形容。它不是因为 neologism 一概被禁，而是本地收益不抵对应损失。

当前两次 No 的对称、heart 的身体连接和 Dao 的未释跨度，能维持短促结句与仍未展开的关系。本 A 不把 Dao 旧根本身当作这条新完整关系的批准，也不另给 Dao 套一套心脏依赖论。

### 5.4 平静观察、不断倒退、拇指状态

`calmly watched Wang Lin retreat` 保她平静观察他的退势，没有旧未冻候选 stumble 的特定步态，也不加失足、逃跑或转身。不断没有独立写成 kept／continued，持续强度较源略弱；watched … retreat 的一段观察仍能承正在后退而非一个孤立小步，不宣告已停止。

calmly 只定她看人的举止／语态，不能推出内心绝无情绪，也不与 P1 温柔而残忍的声音冲突。王林是被观察者，英语没有把平静移给正在剧痛后退的他。

`her thumb, the last finger still extended` 比源“最后的大拇指”显化了仍伸开的状态。证据来自同一女子开始伸五指、随后四个不同手指各弯下、现在拇指弯而成拳的真实连续动作，而不是某个现实指脏映射或拇指天然必须排第五。没有写前四指复伸，普通动作连续性足以支持这次说明；接受不是宣布任何手势系列都可由缺叙述自由补状态。

指作为五指系统的普通说法容纳拇指，不由英语某些专业解剖分类再改源“五”或加说明。当前仍未给出左右手、准确弯曲角度、穴位或永久锁定前四指的规则。

`Slowly she bent … and closed her hand into a fist` 保缓慢弯拇指和合拳结果；closed 主动归于她，比源手掌成为拳更显操持，前面主动弯指的线索足以支持。没有提前那一下挥拳，没有说心已经停跳／成石，更没有把随后胸口凹陷的施受放进当前句。最后一指与成拳是同一连续收拢，不另添第二只拳。

## 6. 两个 null 与原首次整注的精确关系

**原主形仍为 Immortal Dao of the Five Viscera。** 原 SU1571 P49 的完整 264 B 注（SHA `EC5B342698E88CB3DF3C9568167BF5D34D88DF65F89C7AACDCEB5EC4CB2E094E`）已由本人在原链实际全文审过；本轮再次核原 P／正式 A 中的整注字符串与本人保存的载荷完全一致。它只讲传统五类而非器官件数、本次指序／破坏属于小说而非医疗程序，不等全史从无任何指—脏联系。

原主名与注的整组合不重开，不重复原外证研究。此次两段延续同一女子、同一次连续手势，章节分隔没有启动一套新时空或新攻击者；可沿首次解释而不机械在新章首再贴同一注。**这个许可以原首次整注仍在原接受组合中为前提**，不许删掉前注再用当前 null 证明全线可无注，也不为抽离上下文的独立摘录预签永不需说明。

两个新 null 各有自己的责任：

- P1 原样第三让真实文本不齐可见；有理由的非诊断注是竞争，但不强制新增。dissolve／shatter 的物性张力保为人物宣告，不靠旧五类注替它解释或认证已现碎块。
- P6 的心义开放、双无的条件联想与人物声源已由整句承担；新注如果断言心在此必同时等于心脏和心智，会比当前证据更强。如果仅提示角色话语非宇宙定律，也可能过度替她收回本来绝对的声势。当前 null 接受这些真实余义，不把它们消除为无争议。

旧注不替新公式免审，新公式 null 也不反向改变旧三条的 mandatory／null 状态。原 A 接受的前三公式和本 A 接受的后两公式都是有限具体组合，不新设一条全书器官术法无注准则。

## 7. 准根与已有链的实际继承

### 7.1 本人已裁的1571完整链，不冒新角色或新外访

原链实际 P `/root/resume_1331_1338_drafts`、C `/root/review_1416_1420_surfaces`、A 即本人 `/root/adjudicate_1416_1420_surfaces`。本人原案完整实读 P／C／研究、四完整载体及各注态，访问过当时实际来源并保 WHO 索引可见段而非完整 PDF 的取得限度；这些是既有亲读责任，不转署为本次新 C 的外访，也不重复研究给其加第二次接受。

原 A 已精确限定只四载体，组 B 是1571 P49／54／55；肝和心未在旧范围。本轮两个新完整段来自另一真实 P，由本次不同真实 C 完整反审后才交本人新裁，不是将原主根直接派生成“早已批准”。

Five Zang Organs／Five Solid Organs 等原真实竞争、Five Viscera 的专业与泛内脏余义、类别单数／双侧器官、failure／collapse 与结果式的代价原样有效。本案没有重选总名，不把这些对照做成现实医学指诀，不要求为两个小说局部公式再作无限历史负查。

| 1571 原有效输入 | bytes | SHA-256 | 此次责任 |
|---|---:|---|---|
'''
for path,scope in [(D+'/producer/1571-two-invocations-P.md','本人原案完整实际读，未变继承；本轮核 P49 整载荷／整注身份'),(D+'/counter-review/1571-two-invocations-C.md','本人原案全文实际读，未变意见及限定继承'),(D+'/adjudication/1571-two-invocations-A.md','本人已签且已亲自 cmp 冻；全文判断继承，不扩大原四载体'),('data/research/m5/local-20261031/1571-five-viscera-P-sources.md','本人原案实际全文读及所需外访责任继承，不冒本轮新外访')]:s+=row(path,scope)
s+='''
### 7.2 Dao 与 Wang Lin 的旧根不自动批准新关系

Dao 的开放义界和稳定词形沿本人 `1459-six-local-objects-A.md` 第二节中已实际读取的 CULTURE0／4／18 及完整原文化边；这里只需其中 Dao 的开放意义，不将 Heavenly Dao 偷换进 No Dao。没有为了无道另建一个道派、信仰或本体 owner，也不以既有 Dao 主形自动推出无心必无道。

Wang Lin 沿本人 `1532-P29-P38-A.md` §5 的 WANGLIN0 完整亲读准边，本段明确为正在后退的王林，名根不改变其动作状态。以下两件各自原范围未重开：

| 已有本人 A | bytes | SHA-256 | 此次实际继承 |
|---|---:|---|---|
'''
for path,scope in [
('data/editorial/m5/local-20261030/v09-1459-1467/local-issues/adjudication/1459-six-local-objects-A.md','第二节已读 Dao 开放义界／准根责任；不重做六对象'),
('data/editorial/m5/local-20261031/v10-1532-1539/local-surfaces-01/adjudication/1532-P29-P38-A.md','§5 WANGLIN0 已读亲署责任；不重做两源面')]:s+=row(path,scope)
s+='''
当前这两新完整段都不出 Immortal Dao of the Five Viscera 整名，只以序数和器官续报；“同一术”来自实际连续上下文，不来自仅有相同 body 词。源根、义界、句责和上下文各守各的作用。

本章先前 `1572-moon-sky-song-A.md` 已接受的四载体保持原锁与原范围，不在本案重读／重判；本案也不再重新确认 1576 的其它源面。没有英文版、平台目录、全史检索、中文改写或新外源断言。

## 8. 对 P/C 的最终处置和下游消费

| 争点／对象 | A 处分 | 准确限制 |
|---|---|---|
| P1 完整158 B／null | 接受，无必改 | third 照源重复；不诊断错字、不发明第二套起数 |
| 化／碎及而 | 接受 dissolve 的有源具体化与 shatters 宣告；保真竞争 | 不由 P4 融化证明碎片已经显现；不添溶剂／热源／重凝步骤；and 非零关系 |
| P1 温柔／杀机、食指 | 完整接受，承担 steeped in 与逆接压缩代价 | 不添假温柔、喊叫、触掌或左右手／医学图 |
| P6 完整182 B／null | 接受，无必改 | 第五照源；heart 优先身体而不封死心智余义 |
| No heart, no Dao | 接受有真实条件联想的强断语 | 不称全无因果，不降为临时不便，不认证全宇宙定律／已灭 Dao |
| 最后拇指、仍伸开、成拳 | 接受同一实际手势链支持的展开 | 不据文化根推指序；不提前 P7 挥拳或 P8 石心结果 |
| C 两项支持且无必改 | 结论分别采纳，按本 A 实质理由消费 | 特别保非纠正性序数注的真实竞争、因果联想、程度／节奏损失 |
| 旧主根、首次264 B整注 | 精确继承，不重复研究 | 原注不得删，不能以本 null 改写旧注态／把邻句算旧 A 已签 |

原作者应准确接回两个完整正文值及其 null，在保持原首次整注和既有局部组合的条件下完成自己的实际消费与自核。已完成且未变的全文阅读不要求重做；真正新改字、注或上下文使用仍归原作者负责，不预签未来后继。

本稿仅写临时候选。root 按 formal_target 原字节放正式域后，本 actual A 本人再核 candidate／formal 的 cmp、bytes、完整 SHA 并冻结。唯一正式出口不变；机械一致确认的是独立文学结论的字节身份，不代替本稿实际裁理。
'''
out=T/'1572-last-two-calls-A.md';out.write_text(s);b=out.read_bytes();print(out,len(b),H(b));print('formal_target',B+'/adjudication/'+out.name)
