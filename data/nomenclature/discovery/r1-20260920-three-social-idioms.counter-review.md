# 三项社会惯语中文 N1 独立反审

2026-09-20。实际 counter-reviewer：`/root/r1_n1_seven_counter`；受审 producer：`/root/r1_n0_530_541_counter`。`context_policy=full-context`：本人有本组旧 N0 第三裁及其他词项研究背景，本次可见新 P 论证，不宣称 fresh、blind 或隔离反审。旧 N0 的接受并不使本次 N1 自动通过；本稿也不承担其第三裁。

结论：三完整 N1、七个限定 item 字段、九条限定 claim、两项 source 候选均为 **ready-for-adjudication**，未发现须返工的实质中文判断。精确史源未证、词典转引层、人物话语层及生产时状态须随载荷保留。这里的 ready 不是 accepted、正式写入或 M2 放行。下文另披露一个集合锁指向和一个操作性快照变化，不把它们隐藏为“全部元数据无歧义”。

## 1. 锁定对象与验证边界

受审同前缀 `r1-20260920-three-social-idioms` 两文件：

| 文件 | bytes | SHA256 |
| --- | ---: | --- |
| `.producer.md` | 9293 | `2E43410D12A87F8641640654511C95F6C0A2BE534F693A131441DA7C6B416C91` |
| `.producer.json` | 77514 | `B659B91C10DD564FBCEF7246D2ED84CF6349EC0A5AD730AB331DE632A98E3575` |

完整 JSON 载荷与 MD 均已读，不以标题或摘要代审。以下 C 均为 UTF-8、`ensure_ascii=False, sort_keys=True, separators=(',',':')` 的规范 JSON SHA256：

| 受审集合 | 数量 | C |
| --- | ---: | --- |
| `/payload` | 21 个新增／后继组件 | `F0E3BC1E6FA7C6270BE7588FCF7F7114A0772CDAAA6F91A5F0C420861FFE090B` |
| `n1_proposals` | 3 | `A010C233E0C00300CBFE0A3556ABAB83417E7B408DB38E74D4B9E6F52A63C33F` |
| `item_field_deltas` | 7 | `F7522A6C75647ED931D215B591226993EB14AACCB46A35D704EC7575E8CA44C9` |
| `claim_proposals` | 9 | `C81D7AC3AB7D934BE32580C19F93233C5F1C0FE9B76B0D9B6D53F4841EB26FD7` |
| `source_proposals` | 2 | `60DFF6953A40CF331EA8BC6DEEAA792DAF82F1E0D9515212AEFF2BB54F418D1D` |

三项 `form_decisions` 只说明不新增小说形式；`form_proposals=[]`，不是另批三条 FORM。完整输入锁沿受审 JSON `/input_manifest`，C `8088BB2B83AA9DA46417973F3C4E29BD240854FFEEBD7BBFE1239F3A7BA3692B`；其中24文件数组 C `C8239B35ED6397DDCC868516FB417375873669D8FFC446146898124102FE27F7`、19关键段数组 C `554A892C017D276177C32E7961DEC8B21848557075D89FC924FDD67BB78C2673`。均重新核验，未改上游。这里只集中回指这些具体锁，不另造平行输入清单。

本人在内存复现旧 N0 原载荷及五字段 amendment，得到有效 C `6745463BDA4327D493229AE7020C0B89D38378B9804A9050DFA03D2B84C6DB05`。旧最终裁定 `r1-20260919-n0-971-982-rework.adjudication.md` 为16146 bytes、SHA `A18ABA4696C182E1A493AABE9EFBE56C264FBF9BB250FC236D1E3D6690D0AEB6`；三原候选（10／13／14）不受旧五字段补正改变。其完整记录数组 C `A0F39B0E06254B47F96AA72F17B98FF8F8EE0966AB1F51678F66396E45206BB1` 已对照，不改署旧作者。

复验还包括七个 old/new 值逐一应用后与三 proposed item 完整相等、其他 item 字段不变、两既有 source 行未变、19锚的源行／全文／当前与底本摘要／patch_ids 一致、16组全书字串及题头召回、六张现行表的精确词形查重。程序只验证这些身份、对应与差分；本稿的语义结论来自后述实读。

### 两项必须明示的锁解释

1. `original_forms_for_these_candidates` 的值确为 `[]`；旁边 `original_forms_array_sha256=C675B78E2EF50E6790815C7B261B22D4D5E698928BEB73537666633945B893A3` 实际对应**应用旧 amendment 后的全部十条 N0 form 数组**，不是这个空子集。本人已复得该值。空数组 C 是 `4F53CDA18C2BAA0C0354BB5F9A3ECBE5ED12AB4D8E11BA873C2F11161202B945`。这处键名未直接写出集合范围，读取时不能把十条旧 form 带入三项新 N1 的批准对象，也不能误判空子集的内容被替换。本次只承接三候选无独立 form 的事实；建议第三裁把这一对象解释写清，不需为此重做三项文学稿。
2. `/context_snapshots` 中续作入口是生产时操作快照：旧14644 bytes、SHA `5A970D7403E22DF9B979E7B37194FF4369141F3D54463B83745936375D1429CB`；本次核验时已是15978 bytes、SHA `A631A5601D0B0B4358F44CCE7A06CA0D536C72C57C2D34C50DC8EDEBD10E4A90`。另外三个 context 快照未变，24项实质文件锁无漂移。本人没有改写或以新续作正文重释 P；旧快照仍是历史事实，不能宣称它等于现行入口。它不是本组三词的中文证据或载荷变更，不据此重开文学结论。

## 2. 本人实际阅读与来源层次

重新打开 current critical：976 P1–16、P43–52；977 P1–15；979 P34–51；980 P15–35，合计 **80 个唯一段落**，并查看979、980两题头。不是通读本轮979／980全 scope，也不是新增全书覆盖；此前本人确读的场景在此重新核证，不借 P 或其他任务读量。阅读投影 `{paragraph_id,source_line,critical_sha256}` 的 C 为 `BF787AAF3CE7D6F6B14B3C0F884DA0E5DF141FF99C918C7AAF68DA6AC06192E1`。三个完整词形全文各一段一次、无题头命中；四字近水楼台及生米／熟饭只在本次完整句内。繁体、假凤虚凰、做式及去成式的零命中只是受控中文检索结果，不是外部不存在的证明。

现行正文 SHA `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`；段落清单 SHA `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C`；source units SHA `49FD153FA8C0647812DC5FE9B2306990DAD344F9F32B5DA8DAD8A2C6831455AE`。底本 SHA `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`、现补丁 SHA `D12ACAF61DE97180FD5F20DA21E71BAD45176F95C025B7D6D05B23EE68312FBE` 均未动。

本人完整读适用 PDF 两份技能，先取原文页，再以本地 Poppler 渲染并查看，未把网页工具返回的截图引用占位当作已经看清图像。实际中文外源访问日均为 **2026-09-20**：

| 来源与实际读界 | 本次可用层次 |
| --- | --- |
| [教育部台语辞典「龍鳳」](https://sutian.moe.edu.tw/zh-hant/su/12116/)，完整短词条 | 台语词目中文释义中的夫妻比喻背景；不证明普通话精确四字前例或本书方言归属。 |
| [修订本「近水樓臺」](https://dict.revised.moe.edu.tw/dictView.jsp?ID=94678&la=0&powerMode=0)，完整词条 | 机构释义及其引述《清夜录》的故事层；并非本人亲见《清夜录》原版。 |
| [修订本「生米煮成熟飯」](https://dict.revised.moe.edu.tw/dictView.jsp?ID=132296&la=0&powerMode=0)，完整词条 | 精确煮式通行义。 |
| [修订本「生米做成熟飯」](https://dict.revised.moe.edu.tw/dictView.jsp?ID=132297&la=0&powerMode=0)，完整词条 | 相关做式及辞典转引《三元记》《红楼梦》，不提升为精确煮式古籍直接书证。 |
| [胡晓真〈祕密花園〉原 PDF](https://teric.naer.edu.tw/wSite/PDFReader?fileName=1480541119039&format=pdf&xmlId=1895092)，印刷279题名摘要、282作者语境、308–314完整相关页（PDF零基0、3、29–35） | 学术书章的受限文化比较，不是小说四字直接典源；未读整本专书、所引弹词原版或末页英文摘要。 |

该 PDF 37页，下载原件574611 bytes、SHA `03CA8DCCD43FEAF3869298EDB71EF6649CE07A7A1C30A064918F1FDCB3965A5C`。原页把胡晓真研究者身份与《笔生花》邱心如、《金鱼缘》孙德英、《再生缘》陈端生等作品作者分开；相关讨论中的假凤虚凰与角色安排，不是《仙逆》假龙假凤的精确前例。此处只作比较，不移植那些小说情节。数字存取平台不冒充原出版者，未核的出版年不补造。

另作限定机构站点的假龙假凤／假龙假凤繁体／假凤虚凰词源检索，没有取得可用精确前例。搜索结果不作外源查尽声明，未打开或采用外部《仙逆》、英译、平台目录。已有 `SRC-LOCAL-CRITICAL`、`SRC-MOE-REVISED` 只沿原身份，不将新来源塞入旧 source 身份。

## 3. 逐项反证与处置

### SSI-N1-FALSEDRAGON：假龙假凤

完整组件 C `BA71EBEB3B67B15A833D8196323B8B365A92FD76FC33191E5A0BE86DEDAD16A5`；承接 `N11982-C-FALSEDRAGON`，首锚979P41。五文学字段、搜索范围及拟 item 一并审查。**ready-for-adjudication**。

979P41–43并非旁白直接呈示女子行为，而是司徒南回忆凤栾往事。看见、继续看、神识刻录与其后来抱怨追杀连成自我辩解的话语。本地“几个婆娘”与成对角色比拟，足以排除龙凤物种和术法义，支持具有同性亲密性意味的解读；却不足以确定具体行为、正式夫妻、固定性取向或各女子永久担任何种性别角色。P 将“假”保留为说话人的粗鄙框定，没有把它变成编辑对关系真假的裁判，这是必要而非多余的限定。

反例检验：司徒南自称不在意，不是被看者许可；其口述自利，也不能据此断定事件全属捏造。980两女另属当前话题，不与凤栾几名女子并为一组。台语龙凤的夫妻比喻支持修辞背景，但不证明此处真实婚姻；胡晓真书章讨论的是另一个措辞及其他作品，不能把扮装或假夫妻具体情节反套本书。

同意 depth C→B：本项风险不只透明构词，而关乎文化比拟、人物贬抑口吻及叙述可信层。现有机构背景与学术比较，加上受控本地义，足以支持这份**不主张精确取材路径**的 B 级研究。不可倒读为已查明四字直接典源，也不签 local-authorial-recombination、作者首创或无上游。精确史源、作者是否取用某文本仍未知，但本稿未据此造事实或更改中文，故不是以“待查”掩盖当前误释。

### SSI-N1-NEARMOON：近水楼台先得月

完整组件 C `A7941008D594B964FE0E3F2F092CB7949D86DA740AF4C66EFA95AC1756AFE0CB`；承接 `N11982-C-NEARMOON`，首锚980P18。**ready-for-adjudication**。

980P15–19由司徒南把“王林已经先到”拿来打趣亲近两女，并引出掳走提议。976P47已有妖灵之地目的线，P51及977P13属司徒南自身索人；980P20王林明确否认道侣缘分。因而“先得”是接近便利的调笑，不是王林真实目的、成功保证或女子已经归他。979P39夜空明月只是邻近实景，不能把下一章惯语拆成月景、月族或新法术。

机构辞典支持近便容易得机会的通行义，并把诗句联系到苏麟求荐故事；P 已把这一层写成**词典转引**，没有伪称亲读宋代原典或确认最早年代。本场没有迁入求荐制度或原故事人物。保留 allusion／B／single 与本地一次完整七字相容。四字短形只在整句中，不能为了辞典有短词目便新增独立小说 form 或第四项 N1。

### SSI-N1-RICE：生米煮成熟饭

完整组件 C `36FCC833E731A33A1CEDE3B826C05DA4748E367362657619C5C780872866E531`；承接 `N11982-C-RICE`，首锚980P19。**ready-for-adjudication**。

P18“要是老子”与掳走提议，接P19“到时候”和“不愿意也得愿意”，构成未然的强迫性既成关系方案。P 的本书义没有将其美化为自愿，也没有补成怀孕、婚礼、已经完成的性行为。其后朱雀子时期的自夸另属过去时；P20王林认为司徒南会这样做，不能使对当前两女的设想变成已发生。P23意在朋友走出悲伤，可以解释人物动机，不能消除先前强迫口吻。

词界生米／煮成／熟饭成立，不切成熟。精确煮式辞典给一般不可挽回的结果义，性与强迫意味由小说上下文产生，不能推广为该词唯一通用义。相关做式另有辞典转引的旧书证；做与煮不相同，既不证明煮式最早典源，也不能据其校字或新增本地 form。保留 B／allusion／single 可用，源流限度随行。

## 4. 逐组件建议与正式后继边界

九 claim 均 **ready-for-adjudication**，只能按完整 claim 连同 notes 所限的对象读取：

| claim 键 | 支持及排除 |
| --- | --- |
| `SSI-CL-FD-LOCAL` | 本地性情境及人物口吻；`lineage=uncertain` 不补成历史结论。 |
| `SSI-CL-FD-PAIR` | 台语词典的龙凤夫妻比喻背景；不认证精确四字或本场婚姻。 |
| `SSI-CL-FD-COMPARE` | `historical-sense/other-external-upstream` 只承载假凤虚凰的历史文化比较；不得抽掉限定后当作假龙假凤的直接祖形。 |
| `SSI-CL-NM-LOCAL` | 调笑抢先接近之便，非王林意图或结果保证。 |
| `SSI-CL-NM-SENSE` | 机构通行义；本场性别关系不能反过来限制一般词义。 |
| `SSI-CL-NM-ALLUSION` | 清夜录故事经辞典转引，非已核古籍版本或最早词源。 |
| `SSI-CL-RI-LOCAL` | 未来强迫方案与过去自夸分开，无自愿或已完成断言。 |
| `SSI-CL-RI-SENSE` | 精确煮式一般结果义，本地强迫含义另有语境。 |
| `SSI-CL-RI-HISTORY` | 做式旧书证经辞典转引；不替换煮字或提升为精确煮式出处。 |

七字段 `SSI-FIELD-1-depth`、`SSI-FIELD-1-research_status`、`SSI-FIELD-1-notes`、`SSI-FIELD-2-research_status`、`SSI-FIELD-2-notes`、`SSI-FIELD-3-research_status`、`SSI-FIELD-3-notes` 均 **ready-for-adjudication**。前三组 notes 与 N1、claim 相容；depth 单改 C→B 已述理由。三项 `zh-researching` 是 producer 当时尚待独立链的真实状态，不擅将冻结 P 改成已接受；将来经过不同 A 后，状态如何进入正式层须另有受控后继，不能让本 C 替签。

`SSI-SRC-MOE-TAIGI`、`SSI-SRC-HU-GARDEN` 两 source 候选均 **ready-for-adjudication**。前者是台语词目中文释义，非普通话定式前例；后者按所属学术专书类别记录，但实际使用单篇书章，不冒称通读专书或已验证匿名同行评审，原出版者与出版年月未查明不填造。这种使用限度与各自 allowed_use、notes 一致，不靠 source 数量充当典源成立。

三条不增 form 的决定可继承：近水楼台短式无独立本地命中，做式及假凤虚凰是外部比较而非小说异名，繁体辞典写法不额外登记成小说形式。其余原 item 字段与原候选责任不新署、不重批；三项之外的余候选不在本链。

## 5. 交付与停止

没有集中返工单；明确留疑是已在 P 中如实界定的精确史源、取材路径和未亲核原典版本，不把缺证补成断言。需要下一位真实不同任务第三裁同时审 P 与本 C，尤其判断假龙假凤的背景证据足以支持何种有限结论，并保留第1节的形式集合锁对象说明。第三裁可不采本建议，本稿不抢签 accepted。

979P38及相邻已裁未实施 M1 仍沿原链保留，当前中文未改；本次不是完整979／980 N0、全批或 M1 复审。仅新增本档案，不分配 NOM／FORM／ZHOR／source 稳定号，不写任何正式或候选表、source、补丁、issues、receipt、registry、代码、信箱、continuation，不进行装配。冻结后停止扩组。
