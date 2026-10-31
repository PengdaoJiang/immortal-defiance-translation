# SU-001523 P15／P35 独立 A：百万修灵印与破损的认主例外

- adjudicator_task_id: `/root/adjudicate_1416_1420_surfaces`
- producer_task_id: `/root/resume_1323_1330_drafts`
- counter_reviewer_task_id: `/root/review_1470_1475_surfaces`
- 日期：2026-10-31（UTC）
- formal_target: `data/editorial/m5/local-20261031/v10-1516-1523/local-issues/adjudication/1523-seal-and-exception-A.md`
- 本人是真实独立终裁 A，与上述 P、C 均不同；不生产本章，不代 P 改字，不派子工。本文仅在授权临时目录形成，root 是唯一正式放域、安装和提交者；本文交出时不冒称已经本人正式域 cmp 冻结。

## 1. 终裁先行：只接受两个准确组合

**A15：接受 P15 所交完整引语＋实际 `null` 注态。** `Million-Cultivator Spirit Seal` 在本地成立为新完整称名，不是旧单词头拼接后的免审形式。百万落到修炼者、修偏取人类属而非活动、灵偏向 spirit 而非单纯灵效，都是本次实际承担的选择；不能据此认证百万修士施印、百万魂入印、百万个印，或把它并作封界大阵／古息叶封印的完整别名。保留修灵活动、百万灵性对象、numinous、较少解释及拼音等真实竞争，不宣称中文唯一分词已获证明。无需给当前 P 加必注。

**A35：接受 P35 所交完整段＋原整条必注。** `except someone it accepted` 是对现有破损字面的有界英文解释，不是“任何”本来就等于“认可”，也不是据角色后来身份修定原文。其→弓、例外→弓所接受者两步推断，必须连同本案全部负担与原注消费。不得去注、回加 `chose`、点名例外者、抹掉 `as though` 或将读法升格成全知机制。

**没有对这两个冻结组合的强制改字要求；没有签其余 54 段或全章。** P4 的另一条源面链不在本案，不被本接受合并或重新判定。root 应交原作者准确消费下面两段及对应注态；既有全章生产／双核责任不由本 A 代签，也不要求重做已经完成且未变的其他文学工作。

对 P/C 理由的实质处分同时生效：

1. 采用 C 对 P 的纠正：**Cultivation 不必等于 repair，也不必明说修复某些灵。** 本 A 不凭弱化这一竞争者而批准人类属路线。
2. 进一步限缩 C §4.1 的“拿命换资格”概括：P23 的“以生机推动”、P36 的祭献生机请求操弓，**不是用命换得认主资格的明文**。生命力驱动、拿到器物、器物认主三者不能合一步。C 后面的施受分界可以继承，这个过强概括不继承。
3. 保留 C 指出的个人施事／主动意愿、男性属格／物属格、全无例外／不定例外、循环表达及必注的真实成本；但以下独立比较才是本人接受的理由，不以 C 支持、旧头词已准或“已有注”为批准充分条件。

## 2. 有效输入、实际阅读和源核对

### 2.1 冻结 P/C

| 角色原件（相对 repo） | bytes | SHA256 |
|---|---:|---|
| `data/editorial/m5/local-20261031/v10-1516-1523/local-issues/producer/1523-seal-and-exception-P.json` | 28920 | `C32E819E8BE8D2D4B419A3A3B6834C2E94E52AA90AA81A36B46A9CA8C55D9A59` |
| `data/editorial/m5/local-20261031/v10-1516-1523/local-issues/counter-review/1523-seal-and-exception-C.md` | 30678 | `9B141DBC9568DB3956A6AB4779B74808B668667C1F3BAB28FA96C10730474F36` |

两件均本人实际完整读完并验锁，包括 P 的两条整载体、全部 context／根说明／竞争说明及制作状态，C 的两条支持、全部限制、根绑定与终端范围。root 已转达两原作者本人域 cmp 冻结；P 内较早的生产进度不是本 A 把未冻稿当已冻稿的依据，也不抹掉之后真实冻结。本人不借 P 声称读完 107 段或其全章双核来冒称自己的阅读。

### 2.2 当前生成源，不替换为猜测的校正字

本人调用 `scripts.novel_pipeline._current_corpus_for_assembly()`，只读生成当前 critical corpus；逐项核对 P 两个 source 加 26 条 context 的 **28 条记录／26 个唯一锚**，正文、critical SHA256、patch_ids、source_line 均与当前 native 记录一致。另实际读 P17–22 六段，连成 **SU-001523 P8–38＋SU-001522 P50，共 32 个唯一中文段落**；不是整 56 段的重新英译验收。

- 留存生成源：`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B，SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`，本人重验字节锁。
- 本次 native 当前 corpus critical SHA256：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。
- SU-001523：第1533章《幽冥醒》，56 段；unit critical SHA256 `3ABB1255D2B095F757693C2D0586ABCEBBAC328F1D7E51216BD92EFD669CFF7A`。源单元序号与章题号不同，不自行统一改号。
- P15：source_line 93792；critical／diplomatic SHA256 均为 `8AD29BF49F3FD475BDF56B07AD30B7BB8791DAFDC64B1699C48B9EA548378849`；patch_ids `[]`。
- P35：source_line 93812；critical／diplomatic SHA256 均为 `A137847078C2C8646FC15B9EE3E1D3088F57A99A85B7A21E577B6A6DB2563963`；patch_ids `[]`。
- SU-001522 P50：line 93773，critical SHA256 `0BDEBED469F1BEE8D555207521B563FAF3D412D28EE36EFD5F6F6BF3657FD1B3`，带 `PATCH-GLOBAL-0156`。消费现行“那模糊的声音平静”等生成正文，不把未校基线重复字回灌，不把此补丁说成改过本案任何／认可。

完整近文及锚已经在冻结 P 和 C §2 留存，不在本 A 再复制一份近文库。本人实际读到：七彩闪动与断弦；老人抵挡、退入阵内并发言；弦随后破阵、破古息叶封印而杀数万修士；老人消失、余音贬低未认主的弓；王林决定取弓、右手毁、左手再抓、断体并被抛退；感知排斥、操弓须付生机、仍感无法认主；下一段幽冥兽因痛醒来。最后一项只校段落相接，不把它译进 P35，也不再开已准种属名。

## 3. A15：完整引语／null 的准确文本与独立判断

### 3.1 原件文本

**现行中文：**

“七彩道人，你果然还是出手了，这是你第三次机会，也是最后一次！百万修灵印……既然你要主动破开此印，老夫便等着就是！”

**接受的完整英文：**

“Seven-Colored Daoist, you have acted after all. This is your third chance—and your last! The Million-Cultivator Spirit Seal… Since you mean to break this seal yourself, I shall wait!”

**接受的实际注态：** `null`，不是空注、未交注或可任选删注。

英文正文 UTF-8（不含段外换行）：192 B／`57483AE01931B42893013B33F27EF16686BC0F4E077BC6A55F87A341BCF744D9`。

### 3.2 源名的语法没有被本 A“校清”

“百万修灵印”没有显式词界。句末“此印”、动词“破开”给出封印类单体的可靠最低中心，但不能替中间修灵两字决定全部内部关系。所交英语实际读成 **[Million-Cultivator] [Spirit Seal]**：百万与修者联系，灵修饰印。它不是完全不解释的透明逐字转写；hyphen 已帮助英语读者明确一个数量化的人类属修饰语。接受时必须承认这比中文形式少一部分分词开放性。

我选择这一路的正面理由是：同场确为修炼者世界，修士作为参与者、承受者在近文明确出现；用修缩接修者，给这个骤然报出的名提供可理解的人物类属。百万是完整保留的数词而非含糊的 many；灵、印分别保留精神／灵性限定与封禁中心。当前名没有接上 of their souls、cast by、made from、imprisoning 等介词关系，因而不必一并指定这些人是施法者、囚禁对象、供能者还是其他关联者。这个**已经选择类属、仍未选择机制**的边界，足以支撑此处紧缩称名；不能倒说它丝毫不含额外解析。

灵取 `Spirit` 也不是无代价。它较容易使英语读者想到精神性力量或灵性对象，而 `Numinous` 会更强调灵妙效力，未必指一个可分离的灵体。此处没有定义两者；我采用较直接、紧凑且能与 Seal 形成可读名词组的 Spirit，保这层灵性内容，不把它实定为一个有个体意识的 seal spirit，尤其不把百万直接计成一百万个魂。源里后接“阵灵”也不能反向证明此印就是那个阵灵或以其为材料。没有借词的现代／古老印象取消 Numinous 的资格。

数词在称名中保留，不等于旁白已经验明现场恰有百万修士，更不许可用数万近人反校百万。P18–19 明说古息叶所困是残存数万界外修士；P17 所破为封界大阵，P19 又有另一封印被破。这些相邻对象可以出现在同一破坏链，**相邻不就是同名、同机制、同数量集合**。当前引语只忽然提印、责对方主动破它；本 A 不给印补空间坐标、所封之人、造印历史或与某阵完全同一的结论。

### 3.3 真正竞争及其取舍

- **修灵＝修炼灵性／灵的修炼活动。** `Million-Spirit Cultivation Seal` 或 `Millionfold Spirit-Cultivation Seal` 可以保活动中心；它们不是只能表达“修复坏灵”。Cultivation 完全可以是修炼／培育而非 repair，甚至仍不说明详细工序。因此 P 对这一路的那项过强排除撤销，C 的纠正成立。区别在于前者把百万更多落到 spirits，后者把百万更多落到层次／倍数等修炼量；小说本句没有把这个量的受体讲清。相较之下，P 的名借确实可见的修炼者类属来定一处词界，少说过程而保紧缩语气。这里是有理由的偏选，不是活动义被证伪。
- **`Seal of a Million Cultivators’ Spirits`。** 真竞争，能让修与灵的连接更直观；但属格多确定了“那些人的灵”这一所属关系。源既未说明取魂，也未说灵全部属于那百万个人。当前名仍可能引发读者这样的联想，然而没有把它写成不可回避的语法事实；我不为求一眼易懂而采用更满的属格。
- **`Million-Cultivator Numinous Seal`。** 保住人类属和灵效，未必更错、更现代或更学术而不可用。其优势是降低灵体化，代价是弱化 Spirit 所保的精神性一面，并使此句的名词节拍更长。没有所读源证让灵效读法成为唯一应选，因此不要求换词；这不构成全书禁止 Numinous。
- **`Million-Cultivator Seal`／`Million-Spirit Seal`。** 前者省灵，后者省修并更直接计数灵体，各有确实的简洁价值，但会把源实际留下的构件删去。我不以较短为足够理由采用它们，也不把后者暗中当成本次批准的无害短形。
- **`Baiwan Xiuling Seal`，或只音写修灵而保 million。** 这比直接写百万修士更少固定中间词界，是合理的编辑路线，不是“拼音天然没审”。全音写会遮掉明确百万，局部音写仍让读者失去修／灵可感的语言信息，且无法凭音写决定它是专名、活动或类属。本地没有另立 Xiuling 固有名／教派的正面证据，我取可读英语名并承担词界选择，不以拼音给自己免除解释责任。

上述取舍不导出任何中文校字，没有把原文改作“百万修士灵印”，也未宣称找到名的经典原型、唯一英文术名或作者实际借典。对这个新完整小说组合没有借旧根作自动许可；本案也没有用有限导航制造“全史从无旧准”的保证。

### 3.4 整个声音、动作和 null

`Seven-Colored Daoist` 依 PERSONS79 当前有效形；当面呼语去掉叙事冠词 the，未另改成七彩光、Seven-Hued 的旧候选，亦未因 P8 的光便提前认定实体肉身在场。P15 原有完整称呼才是这里把力量介入指向该名人物的直接依据；其余神秘身份继续不明。

`you have acted after all` 把果然还是的预期／事后确认收成一句克制的断言；较逐项 surely／still 少了字面重复，未添“忍不住”、背约或恐惧。`third chance—and your last` 保第三与末次的递进重压，指的是老人此时对对方机会的断言，不由 A 清点过去三次确已成功或与别人叫王林取弓的次数合并。破折号使最后一次成为尖锐追加，感叹号保其当场警告力度。

`The Million-Cultivator Spirit Seal…` 的定冠词和大写让突出的名词片段可读成说话人识得／提起的一个特定称名，省略号保住未展开。它比泛泛 `a seal` 更确定；源的独立点名与随后此印足以承担这点，但不足以设立全书通行、人人熟知的官方名号。下句转小写 this seal 是本句显明回指，未授权另造新短名。

`Since you mean to break this seal yourself` 不是已经破成。mean to 保要的意欲，yourself 使对方自己承担主动破印的施事，较 `of your own accord` 更着重“由你本人”而非仅“自愿”，这是实际细差。主动原就将发起者放在你身上，且近文所见是七彩力量介入；英语自己动手不排使用工具或透过力量，尚未说必须肉身在印前。故我接受此重心，不把它解释成“不许借力／不得代理”的世界法则；也不把意欲删成命令或未来必定成功。

`I shall wait` 保老人回应式的等待与自持，不添援助、批准、必胜、盼望或等待期限。I 压掉老夫的显式年老自称，这不是零损失；近文已经是老人，英语通过直斥、最后机会及 shall 的庄重笃定保持声音，不另加 lord／this venerable one。就是所带轻描淡写的姿态压进了短促的结尾，仍可成立，而非说英语把每个语气粒子逐字恢复。

我接受 **null** 的理由不是“名字无需解释”。本句源自身是一个不展开机制的紧缩称名，当前英语没有另用说明句替它解谜；其新增的词界决定尚能在称名自身承担，读者即使不知道谁造印、百万怎样相关，仍能理解末次警告与等待。解释修灵歧义的注当然可以成为另一套负担更显明的方案，本 A 不把它判作多余或破坏文学的必然错误；但就当前所交全文，增加这种编辑声音并非达到准确可读所不可少。P35 不同：那里已经跨过可见的破损句法给出关系，披露不能省。二者区别是源面问题和所作解释的程度，不是给一切专名放行无注。

## 4. A35：完整段／整必注的准确文本与独立判断

### 4.1 原件文本

**现行中文：**

他的眼前已然模糊，拿到这把弓的代价，实在是太大，就在其身子随着弓内大力抛出的刹那，王林清晰的感受到，在那弓内，有一股极强的排斥之力，似天下间，除了其任何之人，无人可以让其认主！

**接受的完整英文：**

His vision was blurring. The price of taking the bow was far too great. As its force hurled him back, Wang Lin distinctly sensed an immense repulsion within it—as though no one in the world could make it acknowledge a master except someone it accepted!

**不可拆去的完整必注：**

The Chinese phrase after “except” contains “its/his” followed by “any person,” leaving the exception unclear. The translation takes it as someone the bow accepts; no eligible person is identified here.

- 正文 UTF-8（不含段外换行）：254 B／`9D18A8A84892215D94A3D0CA816F1952F8ACBBEBB618E353F54200EFFD7A54C4`。
- 注文 UTF-8（不含段外换行）：213 B／`97777AAA34F48FBBA0F2701FB841E282615F52873C81AAF2E70F160467572BC6`。

### 4.2 整段不是只有最后几个词

前文已经取弓而重伤：P29 抓住、P30 右手毁后左手再抓、P31 左臂虽伤仍持弓、P32–34 身体断开并被抛退。因此 `taking the bow` 表取到器物所付的巨大代价，不保证已驯服、已认主或能够无代价使用，也不把他写成尚未摸到弓。`far too great` 保“实在太大”的痛切评价，而不是一个金钱价格或旁白衡量之后决定不得占有。

`His vision was blurring` 可读为伤后视野正在发糊；源“已然模糊”更直接是模糊已成的状态。所交进行式带一点过程色彩，且没有独立 already 标记，不能称完全恢复原完成侧重。我接受其作为即时受伤感官状态的自然叙述：句中没有刚开始才模糊、此前仍看得清或随后继续恶化的承诺，下一句马上转向代价与感知；不因为文风顺就许可另加失明、昏厥或视觉恢复。

`As its force hurled him back` 将弓内大力与身体被抛保持为同时发生的原因／动作链。back 有 P34 明说“向后抛出”的正证，不是从任何战斗惯例想象后退；hurled 对抛出和大力的强度合适，不改成他主动跳开或自行飞退。as 将感知置于被抛之中，较原“刹那”压缩了极短瞬间的显词，未添等他落地才感觉到。

`distinctly sensed an immense repulsion within it` 保清晰感到的是弓内强烈排斥，不因句末要保猜测便把整个触感削成不确定。英语 repulsion 是力量／抗拒的语义，不补心里的厌恶对象或电磁机制。其后破折号与 `as though` 把“天下间……无人……”罩在据此生出的感觉／推知内：**他清楚感到阻力，不等于他清楚验证了天下所有人的认主资格。** 这是完整句的关键层次。

### 4.3 破损例外的独立选择：新增的是关系，不是发现了原字

源实际为“除了其任何之人”。除了明确要求面对例外，任何之人又保留任一人的普遍性，其可涉物可涉人／属格；这些部分与后接无人并列，不能只靠英语词序调整就得到清楚的规则。当前没有认可二字，也没有获准补丁。P 将残缺处读作“认可之人”的假说可以解释它，但不是字形、音近或剧情要求推出的既定校勘结果。

本人接受 `except someone it accepted`，不是因为它恰好平顺，而是因为它在保例外的同时，尽量把新增关系限制在**同句本来就在展示的弓—人承认关系**：弓有排斥，弓能／不能认主；接受者正是这个关系的另一面，不是凭空添加血统测试、造物主契约或修为阈值。其反复落在弓内力量与认主的局部链，使把破损处关键其也落到弓有近句支持，虽不能证明每个其必同指。相比指定某个远处男性或一组亲属，这一选择少增加独立的身份条件。

这仍然不等于“认主所以任何必为认可”。当前英语必须承担把 any person 的表面关系换成接受者关系、抛开男性属格的可能、给未决原句一条完整可读逻辑的三重成本。文下注把这些跨越显明，而本人批准的正文比较理由来自上一段的近句关系和源明存的例外标记；如果没有这些支撑，即使附同样长的注也不能随便编一个例外。

`except someone it accepted` 与 `make it acknowledge a master` 确有循环感：能使弓认主的，是弓所接受的人。它没有回答“为什么接受这个人”，英语甚至让读者更明显感到定义未展开。我不为消除这种循环补血族／李姓／灵魂等条件。在当前暴力排斥、持有仍不等认主的场面里，这种循环仍有作用：把得到认可的主动关系留给器物，而不是把强抓到手等同于对它取得不受限制的使用权。它并未详证器物具有人的完整心理或自由意志。

`someone` 是不定的例外类别，不是 the man 那样指向已经确认的一人；在 no one…could…except someone…、as though 的组合中，不迫使读者认为现实中已经有一个获接受的人。`accepted` 的过去形与当下过去时叙述一致，也可处于假设性质的关系中；它不是 had already accepted，不能抽离 whole sentence 证明某人更早认主成功。注中用现在时 accepts 概括译法，也没有倒改故事时序。**不回加 chose**：那个动词会进一步突出有意识甄选／决定，当前冻结 P 已没有它，本 A 不批准未交的旧尝试。

`make it acknowledge a master` 承旧施受边，由人促使器物认主，不是人向器物效忠；泛指 a master 没有明确说必须认另一第三者为主，本地默认讨论取弓者与弓的关系。英语语法本可容纳有人替别人促成认主，这是宽泛表达的可能，不因此创设一套第三人授主权制度，也不把 generic a master 硬改成已确定的 Wang Lin。没有把 master 翻成法定产权认证或将 acknowledge 自动等同 refine／bind。

### 4.4 竞争不能靠后见、注或通顺抹掉

**其作“他的”：** `except his people`、某男所属之人、亲属或代理都是真实方向。SU1522 P50 有“李族”资格声称及“代他”说法，这使人物／属籍关系并非全无叙事材料；不能宣称因为唯一先行人未明便完全不可能。但译成 his people 仍增添群体归属，kin 更增亲属边；若指定某男，还须把远近先行项锁定。当前弓—认主关系在本句更集中，故我偏取它，不借这点宣布男性解释已被排除。

**直接 `except him`：** 可以保其指男，却牺牲任何之人的其余结构并须承担男的身份。王林是近处显名者，但刚受到严重排斥，当前并无一个顺畅、明确的“唯他已获认主”结论可承。伤害不能反证他未来永远不可能获资格，也不能用后文发展提前宣布他就是此处例外。所交 someone 的非指名性比 him 更适合当前未明状态。

**无例外的绝对拒绝：** P23 的“无人可以让其认主”与 P37 的“无法认主”是强而具体的支持，不应稻草化成胡乱删词。保持绝对 no one 甚至更贴当时受伤后的绝望压力，而且可附同样诚实的破损注。我仍选保 except，因为源明有除了，且本句以似提出一种感到的资格壁垒；保一个不知是否实现的被接受类别，能保住这个结构，不必承诺确有人成功。无例外路线会将除了看成噪声或废弃起句，改变的不是零字面。它可以另提后继，但不是本次已批准文本。

**保普遍例外／保破损：** 直接留下 `except any person of its/his…`，或正文标示未完的例外，在注中列解析，较少替作者修成关系。这一文学路线真正存在，未必只能是坏英语；读者可以理解“这里文字有损”而不必得到完整资格规则。代价是把伤势紧迫、由阻力生出判断的流动叙述断为显式校勘残片，并仍须解释其与任何怎样接合。当前方案选择保正文感知的可读结构、把原损坏放到必注；我接受这个分工，不宣称它比所有保残句方案客观少增义。

**据李族或后文校原字：** 不采用。P50 是上一单元那位模糊声音的宣称，P23 又有余音的无人之断言，P35 为王林当下感觉，P37 延续他的无法认主感。即使旧根全书用法已经概括李姓血脉，也不能把所有时点和声源抹成一次全知说明。P35 既不负责复述 P50 的李族答案，也不负责宣布那个说法假；它的 except 不被直接替换成 Li clan、Li Guang、王林或旧主之人。

### 4.5 生机、操弓与认主：对 C 的必要限缩

C §4.1 的“继而提拿命换资格”，若仅指冒生命代价临时推动器物，可理解为松散摘要；**若把资格理解为认主资格，就不是源明文，不能进入本 A 的正证链**。P23 对照的是认主则至宝与以生机推动的弱；P36 说操控必须祭献自身生机请求，否则拿着也无法开弓。这两处正好要求分开持有、驱动与认主，不是说献生命就进入 accepted 那个类别。

因此，我不以“可以献命获得认主”证明必有例外，也不把 except someone it accepted 暗读成 except whoever sacrificed life force。源没有在 P35 给出认主的操作办法。C 对 CULTURE120 施受与炼化分界的其余说明成立，当前载体也没有实际写错这个机制，所以理由的这项限缩不连坐退回整段。

### 4.6 必注逐句效力与边界

首句 `The Chinese phrase after “except” contains “its/his” followed by “any person,” leaving the exception unclear.` 明确把其的两个英文属格方向、任何之人的表面意义和例外不明都告诉读者。它是对源片段的简短释义，不是在声称原中文直接出现英文或已有 accepted；未把认可暗藏为“正确源文”。这不列尽其的全部古今语法，也不必为本段注写一篇校勘论文。

次句 `The translation takes it as someone the bow accepts` 正面承认所采用的关系属于 translation takes it as，不是原作者唯一读法。末项 `no eligible person is identified here` 仅指这个破损例外／当前载体未指名某位合格者，**不抹掉 P50 提过李族类别**，也不等于“全书从无资格线索”或“现实绝无合格者”。王林在同段被点名为感知者，不因此就是例外获准者；“这里无人获指名”为例外与“段中完全无人名”不是一回事。

注使编辑介入可见，不能退还正文已经舍去的字面普遍性和男性方向，也不能消除循环表达的成本。我在承认这些损失后才接受此联合方案。删注、改成泛泛“source unclear”、把 accepts 换成已选定唯一人，都会改变本次能承担的披露量；不在本批准内。反过来，本文讨论的替案都未被偷偷装入最终句。

## 5. 当前准边与精确旧根：实际读什么、继承什么

### 5.1 本次新增实际读取的当前项

本次不是只看英文主头或 C 的归纳。本人经各实际 `.producer.reading.json` 的 `source_git_commit` 与 `original`，读取下述准确原 P 字节，验 bytes／SHA；完整阅读对应 item record 的 M2 最低义、selection、全部候选、name_analysis、promotion、n2/n3/n4、继承／用法定位字段，再读对应当前 C/A 整项。固定 commit 为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`，没有恢复退休 build 镜像。

- **PERSONS /79，NOM-001188／ENT-0555／REND-005096**：当前选择 the Seven-Colored Daoist；较早 Seven-Hued 等候选仍在原件中，不因旧 shortlist 字样恢复。首见身份推测、不同七彩对象不凭颜色合人、实际称呼声源等边界保留。新增本地呼语及行动断言由本案承担，不是名根自动包全句。
- **CULTURE /120，NOM-002053／TERM-0990／REND-005780**：acknowledge a master；持有不等承认、炼化未必等于认主、暂借不等长期关系，器物与人效忠的施受不同。此根给本句语义资源，不给“任何”补成“认可”的许可。
- **ARTIFACTS /99，NOM-001220／ENT-0568／REND-005123；/100，NOM-001232／ENT-0576／REND-005131**：本人本次实际读这些当前完整项及 C/A，而非借用 C 之前 1520 案的阅读声明。弓与原箭分别、所有权习称与真实已认主分别、原箭与幻化箭分别；旧物历史不会自动把本句 the bow 扩成长名或授予当前王林已获认主的地位。两目标英文并未出现 Li Guang 全名；这里读根为防倒灌，而不是新签该名的当地长称。

当前 PERSONS、CULTURE 的旧整包 A 以及 ARTIFACTS 的旧整包 A，本人先前任务已经真实完整读过；本次继承未变有效意见、重验锁，并读以下新适用精确原段，不重复旧整包语义全文。**Wang Lin** 承本人已读 WANGLIN /0 的现行 P/C/A 与有效旧边，准确绑定见本人已冻 `data/editorial/m5/local-20261031/v10-1532-1539/local-surfaces-01/adjudication/1532-P29-P38-A.md` §5（23094 B／`ABFE67DD1A64BCCAF1018CC6BD7767BD27D6EE22F31F0CCE15712658B43CFEF2`）；不把既有姓名称形等同于本段感知和资格的预签。

### 5.2 必要旧段的本人实读

1. `M3-persons-20261007-complete/current-decisions.md` **L48 整行**：the Seven-Colored Daoist／Seven Colors；历史完整者与当今第一魂不是所有时点同一指向，非所有七彩光都是他；此处不得借旧概括多揭身份。
2. `M3-cultural-20261011-complete/P-CU-item-index.tsv` **L122 整行**，追到 `P-BL-producer.md` **L281–301 完整适用节，认主本条 L294**，以及 `P-BL-use-decisions.md` **L176–188 所见原段，其中认主相关完整节 L180–184**。实际已看到 1522–26 弓李姓血脉的范围，不假装根里无此资料；也不把这个全书用法摘要写入 P35 原位。accept someone as its master、make the treasure acknowledge him 的施受资源确在原 P，不是从主头随意截改。
3. `C-DD-item-review.md` **L131 整行**：支持原组合及施受限定，认主后还要本命炼化，二者不合成 bind。`C-DD-use-review.md` **U2／L15–25 完整**：一般修炼与认识动作限定，不冒称它独立审过本段破损例外；后邻 U3 随读取窗口可见，不扩为本案再裁对象。旧文化 A 的优先顺序和有效 BL/BZ 条件继续约束，已读未变全文不重做。
4. `m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md` **L534–535 两整行**：Li Guang’s bow／arrow、单物转手而习称保持、虚箭不并原箭、当处未辨真假不提前揭；原器物 A **§8／L29** 实读复核，并继承此前全文实际阅读的有效部分。没有依据“器物旧准”宣布持有＝认主。

以上当前／旧链足以处理本案。没有把旧书中所有认主实例、未来李族身份或整个物件传承史重新追一遍；没有用缺少某旧镜像制造全史停工门槛。既有未决仍按自身范围存在，不被本案洗成全包无条件批准。

### 5.3 本案实际依赖文件锁

下列路径均在 `data/nomenclature/batches/attempts/` 下，除特别说明外为当前留存原件；大文件 hash 只验证身份，不声称逐字文学重读整个包。

| 文件／原 P 绑定 | bytes | SHA256 |
|---|---:|---|
| `M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json`（上述固定 Git 原字节） | 3574418 | `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E` |
| `M3-N2N4-20261011-PERSONS.cultural-20261022-counter/counter-review.json` | 53763 | `F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E` |
| `M3-N2N4-20261011-PERSONS.cultural-20261022-adjudication/adjudication.json` | 142149 | `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9` |
| `M3-N2N4-20261011-CULTURE.cultural-20261022.producer.json`（上述固定 Git 原字节） | 2525413 | `F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851` |
| `M3-N2N4-20261011-CULTURE.cultural-20261022-counter/counter-review.json` | 54601 | `4CC634E8D312E91A34FECA443CFA5067D513A52E5DD3C88652F8ED8CBDB3E161` |
| `M3-N2N4-20261011-CULTURE.cultural-20261022-adjudication/adjudication.json` | 147054 | `EDA46B39BBF684565392E57376C1EE9CBFAB107E56A5C342B3B4949DB72D206C` |
| `M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.json`（上述固定 Git 原字节） | 3126239 | `6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD` |
| `M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023-counter/counter-review.json` | 148307 | `6D2F9B63E9CE82B2419EC48CAA936D4FB58C7B55739A87961CC6C6CF2D06FE50` |
| `M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023-adjudication/adjudication.json` | 263566 | `32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6` |
| `M3-persons-20261007-complete/current-decisions.md` | 33733 | `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478` |
| `M3-persons-20261007-complete/adjudication.md` | 5883 | `3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1` |
| `M3-cultural-20261011-complete/P-CU-item-index.tsv` | 267502 | `C0FE404AF887B498C69B32543EEB2C51A53573EC4A3910496240C6EC5364C280` |
| `M3-cultural-20261011-complete/P-BL-producer.md` | 104421 | `7A73C0747FC0142E010EAE0790D6D082E80BFDDBA0EFE0FC39B9702556E784F4` |
| `M3-cultural-20261011-complete/P-BL-use-decisions.md` | 52880 | `F11CF34B3658F73D03253F4D1339F671B3DDDD6FFABFCBFDDAA66452B9CF0F65` |
| `M3-cultural-20261011-complete/C-DD-item-review.md` | 76886 | `485163DC7FCC2924BE7959C9A8AFD4F53E96F7E4D86FCBFFAACBC0DD3C092E44` |
| `M3-cultural-20261011-complete/C-DD-use-review.md` | 15930 | `3E4F3180D557975684D17EAE9B33DB21EAEC4A7FD53B7800605D15F1F25A6461` |
| `M3-cultural-20261011-complete/adjudication.md` | 13044 | `0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3` |
| `m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md` | 225104 | `E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7` |
| `M3-artifacts-20261007-complete/adjudication.md` | 13681 | `B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B` |

reading wrapper 只为取得准确原字节，不以 wrapper hash 冒原 P 签名；精确路径分别为上表三个 P stem 加 `.producer.reading.json`（替代 `.producer.json` 的 reading 后缀），它们的原件绑定本次均按内部 original 实际核对。正式可消费原件、准确 Git 原字节和以上有限原段已经足够，无须另造永久镜像或新注册表。

## 6. 终端边界

最终只有 §3.1 的整引语／null 与 §4.1 的整段／整必注。A15 未准全书别名及百万机制；A35 未准任何→认可的中文修订、唯一获认主者、全书资格统一模型或 conscious choice 的新动作。修灵活动路线和无例外路线仍是真竞争而不是待被消灭的错误；本次偏选不把其他合法方案悄悄纳入批准文本。

本案没有新增“来自某经典／宗教／历史术制”的正面外部结论，因此没有附会外证或声称已排尽文化来源。文学比较来自实际小说近文、当前有效根与英语载体，而不是现成英文版或平台译名。未读全史、未替其他源面/正文签字，未改中文、未写正式仓，未启动 M6/M7。

root 放入 formal_target 后，由本人仅作候选—正式件 cmp、bytes 与 SHA256 确认冻结；未变的实质阅读不因此重复。原作者仍须准确消费这个最终组合及其限制，不可由本 A 代完成未完生产，也不需重做已经完成且无冲突的其他正文。
