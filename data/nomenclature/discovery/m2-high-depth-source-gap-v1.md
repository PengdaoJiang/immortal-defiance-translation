# M2 高深度中文源流缺口审计 v1

> 层级：discovery / 审计输入，不是正式TSV、receipt或gate。本文不生成任何英文译名、拼音方案或目标语候选。

## 结论

对输入快照中的 **463** 个 A/B 项已逐项分类。原深度为 A=97、B=366；审计后建议 A=82、B=86、C=268、D=27。

| disposition | 项数 | 对正式生产的含义 |
|---|---:|---|
| 既有合格上游（core31） | 32 | 可继承核心源流包的具体claim与有限断言。 |
| 本轮新增合格上游 | 3 | 本轮已实读具体权威辞书页，可作为qualified source。 |
| 仍需外部中文具体来源 | 131 | 可先建source-required row；不得标N1 resolved或通过M2 gate。 |
| 本书内部构词，降C/D | 292 | 正式化前按建议降C/D；不再为整词伪造上游。 |
| 先做global结构/M1修订 | 5 | 当前global记录不可直接正式化，先修词界/kind/锚/M1。 |

- A→C/D：15 项；B→C/D：280 项。
- qualified 记录：35 项（核心31词形因“道”有两个独立sense，故为32条item；另新增3项）；去重后的具体来源claim：43 条。
- still-required：131 项，其中本轮实际执行过词头/网页检索 104 项，尚未完成外部具体页检索 27 项；后者在JSONL中逐条明确标注，未把“将检索”写成完成。

## 判定边界

1. A/B 由文化源流风险和需要投入的中文上游研究决定，不由高频、翻译重要性、专名性或“看起来玄妙”决定。
2. 纯本书人物、地点、组织、等级、法术、物件与章题构词通常降C；透明、一次性且低风险者可降D。降深不取消词界、姓名结构、身份关系、叙事义界或文学分析。
3. 整词是本书构造但含传统构件时，整词降C/D，构件另挂共享dossier；不得用构件来源冒充整词来源。尤其禁止把单字“道”按子串扩散到所有含“道”的构词。
4. 典故、原句、宗教/哲学概念、历史度量、历法、天文与历史同形专名保留A/B，直到中文原典、权威辞书或专业研究的具体页、locator与有限断言齐全。
5. 搜索结果页、摘要、泛库首页、候选词头与访问失败页都不是claim。

## 立即阻断当前global记录的5项

- **射神车**（M2G-ITEM-000430，建议C）：全局反审已指出“射神车”现有证据受题头形影响；须先补正文命名证据或收窄表面形，不能在错误词界上做源流结论。
- **道果**（M2G-ITEM-000540，建议B）：全局反审要求把修证义与可持有、可服用的实体果实义拆开；未拆义前任何单一源流结论都会混合两个概念。
- **襦慕之情**（M2G-ITEM-000703，建议B）：首形绑定未解决的M1异文 ISSUE-M1-FOR-F037C；疑似与“孺慕/濡慕”相关，但不得以术语判断替代原文校勘。
- **森白苍芒**（M2G-ITEM-000828，建议C）：首形绑定未解决的M1异文 ISSUE-M1-CAND-0021；须先确定critical字形与词界，方可判断是否为作者构词。
- **五花八门**（M2G-ITEM-001308，建议C）：全局反审认定正文生态位是阵法名，不是纯文化概念；须先改kind与义界，再把成语来源仅作为命名层证据。

此外，全局counter已另报“乾坤道”kind、“杀戮剑”漏召回、若干错锚及竞争surface矛盾；这些不属于本快照463条A/B item的一对一记录，须在global producer rework中处理。

## 本轮新增的3项合格来源

- **轮回** — 教育部《重编国语辞典修订本》2021：轮回，词目「輪迴」；释义2，访问日期 2026-08-10。词条把「轮回」释为佛教用语：未证解脱的众生因业力关系在六道中转化不休。 限界：证明整词及佛教义类已有中文上游；不主张该页给出最早词例，也不把本书的轮回机制等同于辞书全部义项。 具体页：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4>。
- **因果** — 教育部《重编国语辞典修订本》2021：因果，词目「因果」；释义1—2，访问日期 2026-08-10。词条既列原因—结果的一般关系，也列佛教所说行为之因与生命形态、遭遇之果的相对关系。 限界：证明整词具有一般义与佛教义双层上游；本书具体因果法则仍须由正文义界裁定。 具体页：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=156160&q=1&word=%E5%9B%A0%E6%9E%9C>。
- **魂魄** — 教育部《重编国语辞典修订本》2021：魂魄，词目「魂魄」；正文释义，访问日期 2026-08-10。词条把「魂魄」释为附于人体的精神灵气，并列《汉书》等书证。 限界：证明整词与传统精神构成观念相接；不据此预断本书魂、魄的数量、分工或可操作机制。 具体页：<https://dict.revised.moe.edu.tw/dictView.jsp?ID=86056&q=1&word=%E9%AD%82%E9%AD%84>。

这三页均在教育部站点限流前完成具体词条正文回读。其余教育部词头ID只留在 `search_record.candidate_urls`：有的具体页请求返回HTTP 200空正文，有的尚未打开，均未升级为qualified。中国哲学书电子化计划的若干原典候选页直接回读返回403，中文维基文库接口又返回Too Many Requests；检索摘要一律未写入claim。

## 仍需外部中文具体来源的131项

- **ability（3）**：剑意、第二元神、虚火境界
- **allusion（34）**：相忘于江湖、血光之灾、太极、朝生夕死、闻道者，朝生夕死、鸠占鹊巢、道不同、紫气东来、扭转乾坤、灯火阑珊、一鸣惊人、尘归尘、土归土、彭祖、风声鹤唳草木皆兵、牧童遥指杏花村、大漠孤烟、紫气西来、每临大事有静气、伤人者，人恒伤之、回眸一笑、虽千万人吾往矣、只手遮天、九宫八卦、惊弓之鸟、浮生若梦、螳螂捕蝉、老冉冉其将至兮、螳臂挡车、落叶寻根、隔墙有耳、金蝉脱壳、瞒天过海、蓦然回首、冲冠一怒
- **artifact（3）**：开天斧、李广之弓、李广之箭
- **cultural-concept（45）**：修心、五行、黄泉、修罗、炉鼎、灵魂、天道、道心、渡劫、悟道、识海、禅、怨气、乾坤、天劫、佛、祭天、阴阳、血祭、浩然之气、顿悟、化凡、飞升、转世、造化、闻道、天命、孺慕、香火、道统、命魂、祭祀、菩提、濡慕、八卦、道念、天威、元气、虚、真阳、涅槃、量劫、彼岸、红尘、空灭
- **measure（11）**：里、刻、丈、时辰、尺、炷香、息、寸、甲子、两、斤
- **other（2）**：七魄、三魂七魄
- **person-name（3）**：道一、计都、司南
- **place（2）**：赵国、罗睺郡
- **poetic-compound（13）**：道在人为、米粒之光、风云变色、风卷残云、天道无情、天意弄人、言出法随、仙风轻拂，树欲不静、鱼儿与飞鸟、业火魂中起、叱咤界内、曲终人散空愁暮、一百零八灵
- **realm（1）**：空门
- **scripture-or-text（1）**：道经
- **species（3）**：仙人、精魂、魔头
- **technique（3）**：缩地成寸、天荒地老、诅术
- **time-expression（1）**：纪元
- **title（6）**：天尊、大尊、大天尊、青牛真人、青牛老祖、金尊

这些项目的 `blocks_formal_production=true` 只阻止把N1来源状态写成已解决，以及阻止M2 gate通过；不阻止formal producer先创建明确标记为 `source-required` 的行。

## 降C/D的292项

| kind | 项数 |
|---|---:|
| realm | 58 |
| poetic-compound | 47 |
| person-name | 36 |
| title | 35 |
| cultural-concept | 19 |
| technique | 18 |
| organization | 14 |
| place | 14 |
| artifact | 13 |
| other | 13 |
| formation | 6 |
| ability | 5 |
| alias | 3 |
| nickname | 3 |
| species | 3 |
| epithet | 2 |
| material | 1 |
| scripture-or-text | 1 |
| time-expression | 1 |

代表性治理结论：元婴/凝气/筑基等核心词本身保留已核来源，但“元婴初期”“凝气十四层”等本书分级派生项降C并链接核心构件；人物本名、化名、道号与称号若无独立文化上游降C，但仍必须完成中文姓名结构和身份边界；本书章题与诗性句式若无可核原句降C/D，而不是因文学重要性上提。

## 正式producer消费规则

- `qualified-upstream-present` / `qualified-upstream-added`：可继承 `qualified_sources`，但只能采用其中的有限断言。
- `external-source-still-required`：建立未决source row；补到具体URL、locator、访问日期、claim与bounded note前不得resolved。
- `downgrade-novel-construct`：正式化前采用 `recommended_depth`；`shared_component_forms` 只建立构件链接，不可冒充整词来源。
- `global-structure-rework-blocker`：停止消费当前item，等global rework后用新hash重跑本审计对应项。

## 输入与自检

- 输入：`m2-global-items-v1.jsonl`，SHA-256 `6BC90713A59A32227114F91B76DBBE1FA67F339FBF45887210A6985C5C989F72`，1494 items；本审计只取其中A/B 463项。
- 证据接口：A/B/C producer-counter产物、seed N1 counter、核心31中文源流包、M1 issue链接及critical语义锚。
- JSONL：463条；item_id与audit_id均唯一；每条都有disposition、建议depth、实际search findings或明确未检索声明。
- qualified source全部具备具体URL、locator、access date、中文claim与有限断言；候选与claim分栏。
- 未生成英文候选、拼音候选、正式TSV、receipt或gate。
