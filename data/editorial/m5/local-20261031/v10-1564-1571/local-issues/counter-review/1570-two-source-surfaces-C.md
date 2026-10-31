# SU-001570 P3／P39：再起手中、再抛出中——两对象独立 C

- counter_reviewer_task_id: `/root/review_1470_1475_surfaces`
- producer_task_id: `/root/resume_1331_1338_drafts`
- formal_target: `data/editorial/m5/local-20261031/v10-1564-1571/local-issues/counter-review/1570-two-source-surfaces-C.md`
- 阅读与成稿：2026-10-31 UTC。
- 仅此两完整英文＋各自完整必注；候选只写授权临时目录，root 唯一放域，本人随后 cmp 冻结。不是 A 或全章译文签收。

## 1. 两项处分分别列明

| 对象 | 本 C 建议 | 仍存成本／限制 |
| --- | --- | --- |
| P3，再起手中；181 B整英文＋290 B整注 | 支持此有注的局部顺接解释，交不同 A | 不把再／起正面译作第二次出现或另一次举手；原重复及另起动作的可能是真损失，正文不因通顺便等于校定在其手中。 |
| P39，再抛出中；41 B整英文＋248 B整注 | 支持此有注的同一投掷续写，交不同 A | 丢失再的显性重复力；再次投掷／又加投掷动作仍可成立，不用“未重抓”或物理直觉判其不可能。 |

二者结论相同，理由强度不完全相同。P39有明确的上一段抓住并下抛、这一段手消散、下一段王林落水的连续动作链，且“中”本身给过程内定位，作为同一投掷的近接续写有较强正证。P3能确认的是右手举挥、手中出瓶、随后捏瓶；这些证据支持所译位置与当下动作，却**不能单独排除这又是一次出瓶**。P3的支持更依赖对不规整复合末句作有限简化、将重复疑点保在完整必注中的文学取舍，不得包装成重复路线已被反证。

两项都不是只因“再／在、起／其同音且换了顺口”就通过。原中文字不改，未假定有另一中文见证；注的坦诚亦非自动免责。本 C如下分别说明可证的最低动作、主文未保的成分、真正竞争路线及为何接受现有组合。若 A不同意某一处损失，应只准确处分该对象，不能把另一对象连带记为未审或拿它替代本案证据。

## 2. 实际 P 与完整载荷锁

完整实读正式 P：

`data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1570-two-source-surfaces-P.md`，7623 B / SHA256 `6746C5F2A91125B1CC39F6EEB81261D72FDD7B37E8EE36B0840337307F6BCF2E`。

P内部保留成稿时待root落域的描述；派单已确认原 P本人正式 cmp冻结，本 C实际核到正式字节同锁，不据历史状态文字推翻冻结，也不改旧字节。该 P没有另附carrier文件；本 C从实际引语块提取以下两组完整内容，UTF-8长度／hash均与 P自报一致，不把段末换行及Markdown引用符计入载荷。

### 2.1 P3完整联合载体

`SU-001570-P0003`，source_line96601，critical SHA256 `905BC1F88FBA04D139D9B90B8E3F790160F3804C6475932F82124BB537BA83F9`，patch_ids=[]。

实际完整中文：

　　那灰衣老者目光一闪，在王林这役灵印来临的瞬间，右手抬起向前一挥，立刻再起手中就出现了一个圆形的瓶子。

完整英语，181 B / `6377ADE6959AB26DCBD64CD8F0851ACBC710D6FE908C85455D36CAB569192D69`：

The old man in gray's eyes flashed. As Wang Lin's Spirit-Subjugating Seal approached, he raised his right hand and swept it forward. A round bottle immediately appeared in his hand.

完整必注，290 B / `A28F30E6C8FED7CDE23B3E1818B45E4C05F73CFD4003D6503949602119683F1C`：

The source has zai qi shouzhong (再起手中), an irregular phrase that includes “again” and “rise.” The translation follows the raised-hand action into the bottle’s appearance in that hand; it does not establish 在其手中 as a corrected reading or assert a second appearance.

### 2.2 P39完整联合载体

`SU-001570-P0039`，source_line96637，critical SHA256 `B90C4D397FCEE49E50E736A7441007FC15E2D922800A787C626ABBE70D27F17B`，patch_ids=[]。

实际完整中文：

　　再抛出中，右手，消散了。

完整英语，41 B / `FF1D1CFAACCB450AEF1D47E6964B2DDDCC09C615363CE239F07ACD7E09C9877F`：

As it threw him, the right hand vanished.

完整必注，248 B / `F7972A76DCE92EFAA4224C0C4FADDB6A1E6B2998818ABA592F78D28606B11722`：

The source writes zai (再, “again”). The translation takes this as continuation of the throw just described, rather than a distinct second throw; a repeated action remains a possible reading. No correction of the Chinese to 在 is established.

两份注均非null，亦非可随意省去的制作备忘。C支持的是对应整英文＋原整注，不支持把正文移走而隐去源面的重复疑点，也不把一份注挪给另一段。

## 3. 当前原文及补丁的真实范围

本次通过 `scripts/novel_pipeline.py::_current_corpus_for_assembly()` 只读取得当前 critical，实际完整阅读 P1–P4、P34–P40，共11段。SU-001570标题“第1580章 激战”，57段，unit critical SHA256 `A08893ED315C46E5E2C438C92CC5494116BFA0F95B9CECAD1BBAD7032EB2B08D`。两目标段及相关源锚均核实际输出，不单用原始《仙逆.txt》替代critical，不借 P已做57段双核声称 C也读过全章。

持久源链沿当前 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；该全书原件锁继承既有源绑定，本次新实读仅所列native源窗，不冒称新通读全文件。

尤其，unit的heading_kind为normal、unit对象的patch_ids为空，**都不表示各段没有patch**。本次 P38实际带 `PATCH-M1-FOR-F068`，并从 `data/editorial/patches.json` 的该精确对象核得：source_line96636，approved replace_text，expected为“纷纷纷纷面色一变”，replacement为“纷纷面色一变”，expected_occurrences=1。它只去除开头重复纷纷，不删同段后面的“纷纷退后”，也不涉及 P39的再。P3/P39确为未补丁段；这里没有为它们继承任何改字许可。

P1–P2：王林在金色掌印上，喷金血加强掌印，随掌印下按，水面受威压成漩涡。它们给 P3的敌方反应和役灵印接近建立现场，不证瓶子一生第一次出现。

P4：刚出现的瓶透明，内满黄色泥土；捏碎后泥土飞出，大袖挥动使泥土增多、在老者前方扩展。它承接同一瓶的即时操作，支持瓶在手边／手中可捏的具体呈现，但不会证明不存在更早或重复出瓶。没有把透明提前译成 P3的glass，也没有从此处替 P5的术名作裁定。

P34–P37：王林右臂护腕释古神之力，化成曾保护他的巨大虚影；虚影受三人杀招而崩溃，星点爆开，力量向三人推散。这些只用于辨认后续正在消散的右手究竟是谁的：是该虚影最后残存部分，不是 P3灰衣老者举出的右手，也不是王林本人的手先消失。

实际当前 P38／P40，完整必要近接为：

　　那三人纷纷面色一变，喷出鲜血中身子在这大力下纷纷退后，在他们的目中，那巨大的古神身子急速消散，先是双腿，而后是身体，在瞬息间，便只剩下了其右手，这古神右手一把抓住王林，向着下方水面，直接抛去。

　　王林眼中露出悲哀，他嘴角留下鲜血，其身体外弥漫了古神气息，砰的一声落在了下方的水面上，整个人沉入进了水底。

这条近接链提供动作和施受正证，而不认证古神虚影永久消灭、人物死亡或任何下一章结局。

## 4. P3所含现行名根：只核实际接口，不让准名替代源面判断

从 `data/nomenclature/dossiers.tsv` 当前accepted的 `DOS-008928`（NOM-000932）及 `data/governance/task-receipts.tsv` 对应 RCP-20261023-7641／7642／7643定位 TECHNIQUES 的当前 P/C/A，而不是使用早期 Spirit-Commanding Seal 的废案。主称为 **Spirit-Subjugating Seal**，owner TERM-0809，REND-004939；当前三件的相应零基指针为90，不把NOM编号当数组下标。

完整实际读当前reader的 `document/item_records/90`，及当前C `item_reviews/90`、当前A `item_adjudications/90`。该item保役灵印为施展出的术／可见掌印，而不是随身印玺法器；当前C/A明确完整继承未变旧链，不能仅把一个approved标签当全文文学理由。

reader对应已退休原P：
`data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023.producer.json`，4243690 B / `E70E305BD0617ECD62BEA245B0B913242FF8751EC051C7F43030B25ECD1C40BB`；wrapper source_git_commit=`340d9c4e502b9ae3a60f0f9593f50b4d82941674`。下面reader自身hash不是原P签名hash，不能互换。

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023.producer.reading.json`，2941026 B / `AF3E39FD0ECA5E4CF954850F8DE317BAB2A0F79EAD7A6BE12C660A6DB6E729D5`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023-counter/counter-review.json`，204366 B / `039DA784ECDB38021E2AA1B38F152875AB23C3BDF37B262117AD5D70A6AA8029`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023-adjudication/adjudication.json`，367117 B / `ECDFDDF3FB0B7E81558AE4996D1DC7793858E7027C1F3DFEA196759950D49959`。
- `data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/adjudication.md`，28547 B / `7C4313198B3431E229A969D097ACF803B271142E86B1464A3F6D2D323D5AE2D6`。
- `data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv`，240770 B / `12E86B52AD642C3C472ADD23BFF405784CAE7F982A39C2DEDC424C1463E9838F`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.cultural-20261022-counter/counter-review.json`，111250 B / `DDA01CA8874B41C4ACD630EBB4DE9C55507F95D79F56F470796B244E9704B610`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.cultural-20261022-adjudication/adjudication.json`，310922 B / `58A061059D59B2B17C210B583EDA5E84230846B8E2781B1CCC5E2F0567B5EBE3`。

本次还实读 current C/A直接所指cultural前代的同item90，以及最终有效 `M3-techniques-20261011-delegated-final/dispositions.tsv` 的**第92行**完整限制和其 `adjudication.md`，其中G1为本项采用理由。第92行保“仿悟／真印／缺纹／六指十指和建设压陆保阶段，不固定杀招；大手印form另列”。此处只继承命名及所指类别的可用边，不在1570 P3补后期真实身份、手指数目或所有历史功能。

当前reader所列 `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.cultural-20261022/current-assets/M3-N2N4-20261011-TECHNIQUES.final-20261013/actual-use-current.jsonl` 本地地址已退休；本次没有还原旧build或全库找hash，而依wrapper明确的上述commit，精确git show该路径并成功实读对应两个记录。其完整Git文件为3164754 B / `96D659B5624C93B865466DA4FCED871167465447F326CE1CEF5760DCB030D135`；所取source_key分别为 `2B2D4923AD5F7FC8B5A33F0C20F6471338CFDAD4C829A55EA9EB4BECFF227A32` 与 `82D56EBF94025F26777A8A5B7889370D31B4C7030C1F4DD1D4986A1C13A4D5EE`。前者保1093P23掌印推元神的实际锚，后者保上列完整P选择行及A处分行；没有把这两个结构记录说成1570现句已获旧A批准。

实际1570 P1–P3正是金色掌印迫近的术之具现，用 Spirit-Subjugating Seal合既有界线。它不译成老者手里另有一个seal实物，不把印与瓶合成一件器物。这解决的是整载体中的必要旧接口，**不能证明再起应当读作在其、不能替新整英文／整注自动放行**。P39英文没有要另立名根的称名；其right hand由当前近文实证辨认。Wang Lin根、P5葬零另链以及别处古神手势案均不重开。

## 5. P3再起手中：可确认的在手关系，不等于重复已被排除

### 5.1 正面动作链与源面的困难分别处理

源明确右手抬起、向前一挥，末句仍含手中、出现、一个圆形瓶子。无论把再起怎样接合，当前手部动作、瓶的出现及其在手中的位置是可辨认的主干；P4随即捏碎这一瓶进一步接实操作。因此英语将举挥动作接到在手中出瓶，并非仅靠同音猜出一个原句完全没有的位置或物体。

但再起手中不是一个已规整的“在其手中”locative。再可给重复义，起也有动作面；把它们径按在／其处理，会丢掉实际字形传递的候选意义。先前明确“抬起”已经在英语raised中译出，**不能把同一个raised再算作疑难位置那个起也已完整译出**。P说起与前述举手相连，可作为选择动作连续性的理由；不是证明末尾另起词不再有额外动作可能。

P的英语确实没有again，也没有another lift。它对本次呈现采取一条顺接链，而不是声称已还原原文正确字。我的支持保这个差别，不将正文可读性当成字形校勘证据。

### 5.2 再次出瓶是真正有力的竞争路线

`a round bottle appeared again in his raised hand`保再的重复力，又能保手、瓶形和出现动作，不能因为这几段没有写过另一瓶便拒绝。中文一个也不证明首次出现：再次拿出／显出一个瓶子在语义上可以成立；重复未必要求证明是完全同一实物。P4随后捏碎当前瓶与先前曾出现过瓶并不矛盾。

这一路的收益是正文直接让读者知道重复，不把这个线索降到注中。它的代价不是“绝不可能”，而是须在不规整的再起手中内把再明确分配给出现事件，并将起理解为已举手状态、再举或别种连接；同时让一个前次事件成为英文的明确预设。该预设有源字再为据，故不能称无证发明，但其具体附着和事件身份仍需选择。

另一次举手的路线则将再起落在手部动作上。前面已经举起并挥，后面再举也不是物理不可能；只是正文因此多一个独立举手动作，源本身没有规整写出其连接。C不要求靠常识排除此路，也不把“一次举挥更简洁”提升为作者意图。

### 5.3 为何仍支持这一完整有注组合

当前译文保最明确的现时动作和位置，避开在“第二次出瓶”与“另一次举手”之间强分配一项未规整附着的重复。它没有写 first、for the first time、only once、a brand-new bottle等排他限定；所以主文不明确否认早有出瓶。但**不否认重复不等于保留了再**：显性重复信号在主文仍然损失，必须承认。

本 C接受的取舍是：一处边界不规整的再起不在正文被固定成额外事件，当前可确认的举挥、手中出现及后续捏瓶保持连贯；原字及选择方向在必注中完整给出，使读者仍能辨认解释成本。相比机械补一个再举或再次出瓶，它在此可少承担一项具体重复归属；相比音写zai qi留下动作空洞，它保住搏斗段的有效行为链。这个理由是局部指称／句法与文学节奏的平衡，不是凡疑难都可删字的规则。

更保留重复的方案有其真实优势；本 C没有认定 P案是唯一正确。尤其若后续有必要的新证据直接证明本场再次出瓶，则这项有损读法必须按实际影响重新处理。此处不搜索全书来为“绝不存在前次瓶子”制造负证明，也不把有限未见当全局无准。

### 5.4 整英文及整注分别审

整英文首句the old man in gray's eyes flashed略带较长名词组所有格，仍清楚是灰衣老者目光一闪，不是把眼睛改成灰色；未添喜怒或身份。As ... approached保威胁来到时的应对，未写掌印已击中他。右手举起、向前挥的先后和方向保；round bottle保形状，不添玻璃／玉、器名、制造方法或新术名。第三句immediately保立刻，in his hand以同一局部手部动作自然回接，不把瓶写在空中或脚下。

290 B整注坦诚列实际再起手中，并给again／rise的词面提示；说translation follows是说明选择，非宣称原句各字都直译完成。末尾同时排除“已校为在其手中”与“已断言第二次出现”。它没有说第二次出现不可能，也没有宣称前次不存在。虽不像P39注那样明说repeated action remains possible，它已将again呈给读者并明确不在正文断定第二次；在本具体注态中，竞争没有被隐去或封死。

该注可以让人看到疑点，不能自己证明删减正确；上节的局部理由才是本 C接受依据。也不建议将注改写成“原文有明显错字，应为在其”来缩短，那会升级为本案未获授权的校字结论。本次支持**现有原整注**，没有替 P撰新注并视作已冻。

## 6. P39再抛出中：同一投掷续写与再次投掷

### 6.1 施受与消散对象先由当前源确定

P38先使古神虚影的腿、身消散，只剩右手；这只手一把抓住王林，向下方水面直接抛去。P39的右手承接这一余部；P40受抛的王林落水并沉底。这里有完整主语／受事关系，不靠普通hand词根许可猜它是何人的手。

`As it threw him, the right hand vanished`中的it回指这只施抛的手，him回指王林；英文前置从句中的it再由主句right hand明说，虽有代词先行的接法，紧邻P38已经给出明确主体，足以无歧义地接续。消失的是右手，不是王林；him没有凭空补另一受事。

源中“中”给出过程内的时间关系，故英语As把消散放在投掷过程中，有不依赖再→在校字的正面依据。它不译成投掷前先没手，也不额外宣告只有完全抛完之后手才消散；更不把throw延伸为手一路送他直到落水。P40只另接受抛者的落水后续。

### 6.2 同一投掷读的正证及其限度

P38的末尾已经给抓住与下抛，P39极短地补右手的最后状态，P40才接落水。按同一投掷的过程补述来组织，可以保三段焦点从“动作发出”转到“手的消失”再到“受事抵达”。这是一条实在的叙事结构，不只是“再抛出中换成在抛出中比较顺”。

不过，仅凭接续并不能逻辑排除又一次抛：再本身就是重复的可见正证。再一次抛掷也可仍通向同一水面并导致同样落水，因此P40并未裁定次数。源也不必须每一投掷动作都详写一次重抓，不能用未写重抓、手已消散到一只或动作太快来宣布再次投掷在本小说不可能。

所以P现句的收益是避免在这段极短收束里明确增划第二次投掷，让既有抛去与消散在同一过程衔接；它的损失则是没有在正文保再的重复提示。C承认这个对价，不把同一事件续写说成字面必然结论。

### 6.3 真正重复路线不作稻草人

`As it threw him again, the right hand vanished`可把再直接作用于抛出，英语自身通顺且能保原字提示。它不必强行画成王林被抛远、手追上、重新抓回、再投一次的复杂几何；也可指再次施加的投掷动作／续加一股投力。若 C先捏造那些必要步骤再以源未写为由拒绝，反而不公平。

然而“又施一股推力”也是解释，不是原文另写了推的mechanism；不能为了使again合物理便自行加上。保again的简单重复表达可以不说明具体过程，是确实可行的竞争。它的实际成本是把上段已经叙述的抛去之后又有一次同类动作明写出来，而目前短句的焦点可能只是补述该手的消散。两者都能接P40，局部源没有使一方绝对唯一。

与之相比，现有正文选择叙事回接，完整注把再和重复可能直接交代。C认为这在强近接链与过程中定位下可采用，且比P3的重复归属选择稍有更明确的事件结构支持；不是宣布再在此“本来就是在”。采用不扩成其它再字均可无注顺成在，更不由P38获准删重复纷纷推导P39也准删再。

### 6.4 原整注的收益、代价与准确性

248 B注第一句明确给源字再及again，第二句说明主文采取just described的同一投掷续接，紧接保 repeated action remains a possible reading；最后明确没有建立在字校读。它把分歧放在事件次数／衔接上，而非伪装成一个无需解释的字典义，是准确的说明。

这一注确实把正文未显的重复义留在旁注，读者主线感到的是手在既述抛掷时消失，而不是明确又抛一下。C不说此损失因注而归零，也不因注措辞稳妥便免看正文。此处之所以可保，是正文的施受、时间重叠和消散焦点都有近文正证，且注对另一实在路线未封口；不依赖“作者必误写再”的无证断言。

英文vanished对应消散了，是可接受的结果表达，但不再细描渐散的质地；P38已有身体急速逐部消散的现场，本句短促收束手的消失，不新增原子湮灭、永不复现或人物魂魄死亡。短句没有重复古神所有格，当前回指清楚，无需在此为古神重开名根或补身份注。

## 7. 可采用的边界与不同 A应明确处分之处

建议A分别接受这两组真实字节的有注解释，但须如实记：P3主文未译出疑难再／起的额外动作力，P39主文未译出再的重复力；两处都有能够成立的较重复路线。不能把C的支持登记为重复义已被外证排除、中文已校在其／在或来源已无疑点。

本 C没有提出必须由 P新增第二瓶或第二投的返工，也没有预签将来的无注稿或简注稿。若A认为任一重复损失不可承受，需给该对象明确不同处分，保留本C比较理由，交原P真实另名后继；root不能代改英文或用旧名根裁定填补这项文学判断。

P5葬零的另链、P13–P15命令、后续1571、其余55段与原P57段双核各保原责任。旧1540手势、1566箭面、1565until返工都不自动替本案批准或否决。这里不借其它案结果建立所有疑难字统一处理规则。

两处均为当前中文局部动作句法，无需新增外部文化／医学／历史正面命题；没有新增研究附件，不以外部词典替当前叙事裁决次数，也未查现有英文版本。当前产物不更改源patch、正式译文、状态或Git；只交两对象C，M6/M7不启动。

### 本次实际当前源锚

- `SU-001570-P0001`，source_line96599，`F6D243CEBC5F6E90FEECCCD960957938AA1E6F6851C959D341525F59A19AD827`；patch_ids=[]。
- `SU-001570-P0002`，source_line96600，`03E44E1569D928CEFDBF59512482AB4BA4DC635C42FF2E8DDC1D7D46B6C47ED1`；patch_ids=[]。
- `SU-001570-P0003`，source_line96601，`905BC1F88FBA04D139D9B90B8E3F790160F3804C6475932F82124BB537BA83F9`；patch_ids=[]。
- `SU-001570-P0004`，source_line96602，`0C1B86867A6DAE8894B421D98A9CEB4F1979FCB807D4100ECFC109BE5AF10A60`；patch_ids=[]。
- `SU-001570-P0034`，source_line96632，`DA958E6069D1AC329759F9B10AD5F944D92D14E196D64106F4572425113F144D`；patch_ids=[]。
- `SU-001570-P0035`，source_line96633，`514584EA7902B8DEAE2DF5F14B1BB019FB1970619D7CE44707B766B830E1948A`；patch_ids=[]。
- `SU-001570-P0036`，source_line96634，`C4BC2B11FE180E82FBC6D7015FC127938780AB90A2BC5FD073313DFCF4DE01B3`；patch_ids=[]。
- `SU-001570-P0037`，source_line96635，`3D8D539479E9C7AE6B4677B38941802263B6E28CD5B1A25CB52E9EF0D6FCC2CC`；patch_ids=[]。
- `SU-001570-P0038`，source_line96636，`A7D0A87CB679771A7B66DC1C3000828609A0CD12D02E8C7DEFAE57A098C8164C`；patch_ids=["PATCH-M1-FOR-F068"]。
- `SU-001570-P0039`，source_line96637，`B90C4D397FCEE49E50E736A7441007FC15E2D922800A787C626ABBE70D27F17B`；patch_ids=[]。
- `SU-001570-P0040`，source_line96638，`0C300E7F2AC62333B86D916CBF4C70AFA6656EF45483ABBE5E61273E14DC189E`；patch_ids=[]。

待root按formal_target原字节放域后，本人另报cmp、完整bytes／SHA核同并冻结；本候选已交不等于正式域本人冻结已完成。
