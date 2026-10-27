# 0079 两处共享词族后继：独立双语 C

2026-10-11。C task_id：`01a129a3-ce00-7bf2-8c26-c0972a9cddc0`，只取本 job 首条 `thread.started.thread_id`。直接 P：`01a12993-b706-7d20-8f3f-8878d4392c80`，二者互异。本人只任 C；以下是审读建议，非 A、accepted、正式收据、安装或 M3 通过。

**支持锁定 P 的 32 个主操作及 25 个同操作镜像。81 条用途记录中，79 条支持其新差分或既有继承；第 2、3 行的长形实际英语与有效 form 及 P 正文冲突，不支持原样消费。** 问题局限于一个源段内的两条字段，交适格 A 明确处置；不撤两处新词根，不重开已裁整包。逐操作、逐镜像与逐用途理由在 [decisions.json](decisions.json)、[operation-review.md](operation-review.md) 和 [use-review.md](use-review.md)。

受审 P 目录为 `build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01`，不是其日志中的中途草稿。

| 锁定入口 | SHA-256 |
|---|---|
| handoff-locks.json | 3ED554C20E5A0C837CD278C6E353F9EEBAC05E9FDA018E18A50ACE9F48775DEF |
| producer.md | BD204C0561BD84E1F35D6265F7A96298365EF3385B92624217DD930BEF4F2671 |
| precise-operations.json | C1BEF5DC4EEC53052FCF22F9015134101CB574F5E29A505CD3F88528353C79AF |
| affected-uses.jsonl | F680509603A3E5AD4B796AFF9B004D46DAB875D45DC39DB741FDD2C808CCE2E7 |
| composition-preview.md | A2F2481AF09D1176052EB2822C0CAC7ADA3D7841E29896927F973452D7F3ED40 |

## C1：两条长形被父名字段遮盖

`affected-uses.jsonl` 第 2、3 行分别绑定 SU-001126-P0051 的 [10,13) 肉之劫和 [14,17) 骨之劫。原分配第 6669、6670 行明确挂 FORM-000530、FORM-000531。这里不是普通肉劫／骨劫短形。

| 用途记录 | P 当前 english_unit | 已锁长形 |
|---|---|---|
| 2：肉之劫 / FORM-000530 | Flesh Ordeal | Ordeal of the Flesh |
| 3：骨之劫 / FORM-000531 | Bone Ordeal | Ordeal of the Bones |

n 的 current_forms，BA use-confirmation 的形式段、BF 对 14 形式的意见，以及 remaining A 均保该长形。受审 P 也明确说长短形不改，操作 9、10 仅改它们的首损说明；25 镜像中的 BA use-confirmation 新行同样保长形。故这里是本次交付内部的实际消费冲突。短名本身能指同一劫，却不能一边称“长形全不变”，一边把精确跨度的 english_unit 填成父短名且不给局部重选理由。

只读脚本的序列化分支将非952的 R1 记录统一取 item.producer_choice，解释了为何出现此结果；它能重现错误，不能使错误获得文学采用。因此 P 的机械 pass 与本 C1 并不矛盾。

**C 建议：支持 P 正文所定的长形继承，不支持这两个 english_unit 字面值作对应长形的实际消费。** A 可在现有锁定组合内明确排除这两处父名覆盖，继承上表已有长形；若需要单独的新载荷，则只对这两行另留后继。两种处理都须由 A 明写，不能让装配自行猜优先级。本 C 不代改冻结稿，也不预签任何未来文件；上表长形引用的是现存已裁字节，不是本人另造两条新译名。父名 Bone Ordeal / Flesh Ordeal、其余20处骨肉分配、952的13处及其他范围均不因此撤回。

## R1：新词根、计数与实际句法

支持 **First Impairment, Two Ordeals** 作为952及FORM522/523的名表值。First保存首损的序次，Impairment与已裁 Three Impairments同根，Two明确内部二劫。逗号体现名称的并列列式；孤立名表不承担全句的从属关系，所以正文必须消费 P 已给的句法单位。

13处已逐一对源核读：1126P51、1143P6的前导“第”随同一个旧分配扩入，不另造命中；1143P2的 **the First Impairment comprises two ordeals** 恰好展开隐含述谓，后两分句的二、三仍各自保留。1143P9、1146P17和1179P4的 **the First Impairment and its two ordeals** 保损与劫的展开；其余指定正文用 **the two ordeals of the First Impairment** 保嵌套。1145P12还须在外消费“中的肉劫”，不能把 Flesh Ordeal删掉或重复中的。1696P13的“这”需要全句一次实现，不能逐串拼成 these the。1143标题按文化既裁 **The First Impairment: Two Ordeals**，只消费标题中的命名跨度；章号不改。

1143P2给系统的两、两、三；P9—10、P20及P27—28又叙先损伤、首损结束、骨劫来临。两种尺度可以共存，within/of不将其压成所有事件同时发生。1126P50—55中提早、身体不完善及心血办法都保王林据涂司记忆的认识；能否成功没有把握。1145骨劫消散后肉劫来临，1146P17仍抵抗、P18才成功。1696古妖和古魔各自历劫，不用古神初历代替它们的时点。

对1283的操作6，我审的是整个新句，支持其 **Third Impairment’s three ordeals**。1696P41—46与2045P62—66把它放在第三损的第二项，2046P14—16明说并非元神一次分三，而是三次分裂后融合。保引号内 earlier “second calamity” 是保当地“第二劫”的称法和序数层级，不是改选另一套当前英语，也不是把第一／第二分神轮次认作总劫序。three ordeals是系统名称中的三项计数，须连同P正文和1982有效解释，保末赐的性质纠正；不能拆出该短句独立证明三个灾祸。

2046P17的通常不死与P20—23的完全分裂、不能融合及死亡风险各有条件；P23的古道成功仍有传闻声源。P的限定没有将它们扁平化。主名 **Ancient Dao’s Threefold Spirit-Splitting** 继承，不加 original；对作用对象元神的论述才接 original spirit。1283的21处称名（含标题）逐处继承主名及局部声源，新use_policy仅协调共享根与层级。

1982在锁定n/ap有效条目中没有Loss字串，支持**无操作**。13处分配继承 **Gift of the Ancient Ancestor**。1696早称最强劫、1700的可能额外传承、2045王林读碑、2046P24后叙明言不能称劫难及三损六劫后的赏赐，保持各自顺序。P25—27的或许、传闻、据说、未知所得；2051期待、2052P9—10传闻与疑问、P12似将结束而P14发现未结束、2053P48古道说所得不同，均不得被名表归并为必然获赐。历史 adopted_m2_scope 的“最强一劫”不重压有效 n3/use_policy。

3276/3320的说明改为First Impairment可支持；骨劫／肉劫依旧不同成员，不凭传统同名关系加机制。它们15/7个分配中，20处短形可照原主名继承；另两处长形按C1处分。

继承文化DH→DI→A的1994P51 **Second Impairment**及2033**P50**修正。本轮读了1994P50—52、2033P48—52：后者P49谈第三损，P50以有机会／或许回说第二损，P51转祖庙开启权。源文序称张力不允许静改Second为Third。

## R2：确指元神的构件接续

支持R06-ORD-140—143的四个完整新单位，分别为两条 **original spirits at or below the level of five Profound Ordeals**、一条 **original spirits of cultivators at or above the level of five Profound Ordeals**、一条 **there were not enough original spirits of Profound-Ordeal cultivators**。

1908P49从几十个大能元神中选合用者；P50吞九个，P52先七个、因为不足再吞一个空劫初期元神。复数、修士属主、五的上下含界、not enough都保住了。九、七为元神数量，五为玄劫尺度，末添一个不是第八个玄劫元神；at the level不新增每个修士实渡五次的完整履历，也不裁两个含界组必须精密互斥。143中because仍在源单位外部，完整句法不能漏因果或重复不够。P49魂脉与相邻神脉保持原字；速神诀整术及其技术包不在本 C 改动范围。

支持095/096/374/435/438各两处说明，独立名词 **the original spirit** 与前置 **original-spirit consolidation / bodily/original-spirit sequence** 的区分正确。98P1司徒南说的是元婴，仍 **Primordial Infant**；406P11—17及31—36给身体去凡根、元神凝实的当地先后，遁天P35的观察也在该场景。不能将早期“肉身不变”或后期次序单独提成全书无例外机理。374的Early由BA既有覆盖限定为修为初期，不复活已撤的第一身体操作解释。

八条d2只改引用理由中的元神根，n=6/7/38/39/40/41/42/43仍为原X路由、原序数和跨度。637P55第二步化元神，P56第三步炼内脏隔五感，P57神识灭绝而灵智保留；共用过程理由不使第三步也变成直接炼元神。638P22的一次失败、不能再夺舍故不能另融，P34加天鬼的设想，P39散魔之魂准备祭养第二元神而尚属计划，P40—43融合磨灭、相连、痛苦与执念条件，全保。神识、天鬼、散魔魂及杜建元神不因共同参与而合为同物。

**Primordial Infant、Spirit Transformation、泛Spirit/Divine、神识与Spirit-Splitting主名均未改。** BA覆盖字段和未选的旧比较保历史，不作全局字符串替换。五项310/188/66/83/118，共765处主名分配仅继承，未宣称本次重新读完。

## 阅读、组合与有限QA

已完整读受审P主稿、successor-spec、32主操作、25镜像、composition-preview、81用途、source-read-scope及只读验证脚本；从所锁源证读了189个完整段、两条完整标题，逐字与当前生成段表／标题表复核。没有只看局部摘句代替这些段落。实际源阅读清单在 [reading-scope.json](reading-scope.json)。

完整读remaining A（66A59021…）、文化完整A（0C955D9F…）、文化local-final A及其Q1有效行；完整读直接BA producer、effective-representation、literary-delta、use-confirmation和BF counter-review，目的仅为本案有效组合与责任继承。n的十项全文、四个R06及八条d2和相应manifest理由已读；ap的1982完整文学条目、所有被指镜像字段和两个原长形分配已核。D decisions读取R02及R06相关原决定；文化BZ魂神组、CU元神/三损行、DD U4/U12及DI Q1链按本案依赖读。额外显示的既有其他项意见不计作本 C 再裁整包。

有效次序继承 remaining A及既闭合局部后继 → BA指定覆盖 → n/ap未被覆盖部分，再在本次指定字段应用受审P；C1须经A明裁才有最终消费路径。未选Loss备选仍原字保存，不能作为另一现行选择。n/ap旧gap或被覆盖当前定义不得随整行重放。

复跑P只读验证得到7份本地载荷可重现；本 C另以 [verify_review.py](verify_review.py)核交接及11份输出、46份P输入、两任务首事件、32操作与25镜像的地址旧新值、81分配和源段／标题锁，检查本 C逐项处置覆盖。程序没有挑词或判定C1；机器通过仅证明字节和链接。详见 [qa.json](qa.json) 和 [input-verification.json](input-verification.json)。本 C产物可读表由本人逐项撰写的decisions序列化，表格与JSON相同，不是程序推导文学判断。

当前读本B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0；段表4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD；M2快照D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA均核锁。中文projection F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C只继承既有绑定，未重算全库。未安装源修、化灵草、苍龙不冒作当前版本。

母根与外源专业依据沿文化A及其原P/C日期、范围和限度继承。本 C没有新网页访问，不把旧Golden Elixir、DILA等访问记作自己取得，也没有新增外部来源或借用主张。此案新判断基于锁定双语组合和小说直接用法。

三路由final及两份DL有效A按remaining A的确切范围继承；未复裁，未读写DP在途稿。383P77完整“结期”保字有界未决，不补丹、不造Jie Stage、不增人类审阅义务。94项、14形式、9666用法的原完整阅读仍属旧P/C/A。

本件只交当前job，冻结即停。未修改输入、源文、正式表、旧锁、收据或宿主管理文件，未派助手。主任务将现有P和本C的完整锁链交适格A，A须明确处置C1；本C既不替A裁定，也不要求主任务重做已审整包文学工作。

