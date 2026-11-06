# TR-V04 首片 C：实际阅读范围

C task_id：`01a1ae73-0a29-70d1-a73f-3827bacd287a`，本job唯一thread.started。P task_id：`01a1ae5a-ea2f-7f33-bc75-04f417840f64`。A未由本任务分配或代行。配置核对依据为本job宿主request的Astra/xhigh启动参数。

本次新完成537个不同源段的完整中英对读、六章题与全部适用notes阅读，再顺序完成同537段候选英语的连续阅读。下表是覆盖记录，不是逐章另建接受链；责任仍属于既有TR-V04卷包。完整文学理由见同目录counter-review.md。

| 单元 | 完整源段范围 | 段数 | 实际中英题名 | 当前P修改数 |
|---|---|---:|---|---:|
| SU-000186 | P0001—P0048 | 48 | 二百年 / Two Hundred Years | 0 |
| SU-000187 | P0001—P0067 | 67 | 杀人灭口 / Silencing a Witness | 0 |
| SU-000188 | P0001—P0053 | 53 | 麒麟兽城 / The Qilin Beast City | 2 |
| SU-000189 | P0001—P0109 | 109 | 古镜与禁幡 / The Ancient Mirror and the Restriction Banner | 0 |
| SU-000190 | P0001—P0106 | 106 | 归息中的元婴 / Primordial Infants in Inward Dormancy | 3 |
| SU-000191 | P0001—P0154 | 154 | 天劫 / Heavenly Tribulation | 6 |
| 合计 | 无缺段、无重复源ID | 537 | 六题完整 | 11 |

源实际来自 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的paragraph_id/zh_critical；单元hash、题名与分母来自 `data/source/history/source-units-8E0A7047DCB2.jsonl`。source_line仅是源位置，不作JSONL行号。没有读仙逆.txt作额外见证、编辑中文或引入外部小说文本。

目标基底为P input-locks中六个准确正式unit；只在内存根据changes.json的pointer、exact before、target/source ID组合after。所有未改字段、题名和notes均沿基底。没有整章镜像，没有把P的读域计作本C的覆盖。

双语显示分批为186全、187全、188全、189P1—60、189P61—109接190P1—35、190P36—106、191P1—54、P55—110、P111—154。各批实际输出无正文截断。英语连续顺读依次为186—188全、189全、190全、191全，各批实际输出完整。11条before/after及论证均从P changes全文读到，并在双语与顺读中实际读了所在完整段和相邻场景。

## 邻读（不计537）

- SU185P0080—P0097，18段中英：复制法宝、神识试验、两个分身及转试重组身体，接186P1。只读相应目标段，不宣称185整章审查。
- SU192P0001—P0008，8段中英：白发老人变化离去、玄武出行、王林感危机及收幡失败，接191结尾。只作边界阅读，不放行192。
- 此外没有新读其他小说源窗。旧局部P/C/A引用的177/178或193等证据属于旧责任；阅读其论证不记成本次那些源章的实读。

## 规则、作者说明及notes的实际消费

根AGENTS全文读取一次，核锁未变后未重复全文；本职translation-production全文、translation-style-guide全文、taste-profile全文均已读。没有全文读取continuation入口，也没有读取其他角色待办。当前授权/停止边界按派工摘录承接。

六个unit的完整顶层notes都已读。186、187、189、191指向 `data/editorial/m5/local-20261028/v04-186-195/production-notes.md`：读取开头、Effective source and method，以及这四个完整章节，包括其中命名适用、源张力和作者范围；不把它的其他四章当本次交付。188、190 notes中的旧build字符串保历史，实际读取P锁明的两个 retained original production-notes 全文；188另读two-span-correction全文。未恢复旧目录，未为消除历史路径改旧字节。

卷级registration全文已读；volume-producer-dossier只读必要卷界/责任、作者组及188/190指针、186—218承接概括、§9的保留notes与三项末卷未决，以及最终生产确认。准确读取行段为1—17、37—53、108—120、160—165、202—214、234—251；检索返回的其他标题/片段仅用于定位，不冒称读完其他章节或全卷。

## 有效局部链与术语条件的实际消费

以下仅列读域，完整文件身份由同目录input-locks.json记录；哈希整文件不等于全文审理该容器。

1. Heavenly Demon Cave：当前P的完整/item_records/7（含N2/N3/N4、exact projection、effective original chain、confirmation、actual_uses）；actual-use-current.jsonl第138—139行完整；当前C的/item_reviews/7与md NOM3419完整处分；当前A的/item_adjudications/7与md NOM-003419完整论证及角色字段。P初次较宽显示的exact projection/n4部分发生截断，后来按精确字段完整补读；未以截断输出算已读。两整段英文和源文本已逐字核同。
2. Duomu：local-issues三角色原件的开头角色/范围、P完整Duomu理由与两载体、C/A完整Duomu分项、C/A输入/读域说明、整体处分与冻结边界。只处置本片189P28/P31，不接该旧包其他三组任务。原件两整段与当前候选一致。
3. Lingering-Cloud Fruit／191P24：producer-en全文；唯一english-proposals行的全部公共字段和actual_uses/0；C全文；A全文。公共论证与C/A也讨论193，但本次未提取actual_uses/1作为受审正文、未新读193源或目标。191P24整段同当前候选一致。名称损益、实际饮者、酒/果属性、地域和礼貌等条件未被缩减成一个词头。
4. 圈带：places use-review第39行；储物袋：resumed-natural-producers/artifact-naming第489行；禁幡：three-natural-packages/artifact-naming第298、300、343行，均完整。
5. 归息：techniques原selections表头及第245完整行，最终dispositions表头及第245完整行；use-rules第15—49行已读，实际使用共同句法、禁制/动作和移动边界，非重审该术语包。最终disposition与本片190P106／191P1—6相符。

原件路径都取P锁的明确领域位置，无全局hash搜索，无递归旧链读库。中文及命名已准责任按本片实际使用继承；对旧文件中的真实历史角色标识不改写为自己身份。没有外访词典、既有英译、平台目录或调用外部研究代理；旧来源URL与访问日保原归属。

## 窄核与交审

核同P四件给定hash及其39项直接输入，共43个本C必要规则/文学输入；六unit与源单元hash相合，段ID顺序与完整分母537/537相等；六标题非空；11项before、pointer及ID准确且不重复；五个旧准整段逐字保持；SU188两跨度后继保持。六unit均无segment层note字段，顶层notes全部消费。这些是本C对准确审稿对象的窄机械核验，没有跑项目或全书QA、安装或freeze-stage。

两个宿主WARN分别是PowerShell shell snapshot不支持、一个无关MCP启动程序缺失；没有模型降级记录，也未影响本任务文件读取。宿主文件只读不改。身份锁记录thread.started第一行的77字节/hash，不对会继续追加的stdout全文件作不稳定锁。

未变段落、旧P/C/A及整表留在原处，本次四产物不包含全链镜像。本人确认本读域真实完整，与counter-review.md的支持结论及未决限度一致；冻结后交主任务安排不同A，本片完成即停止。

