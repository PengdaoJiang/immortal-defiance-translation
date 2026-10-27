# SU222 三点局部包：独立反审

counter_review_task_id: `/root/review_su222_local_issues`

producer_task_id: `/root/complete_su220_draft`

formal_output_path: `data/editorial/m5/local-20261028/su222-224/local-issues/counter-review/counter-review.md`

## 结论

**两个称形均建议采用；P79“确定事件入正文、残缺信息入同段注”的处置建议采用。现有完整载体仍需一次局部修订，不能将整个 P 原样放行。** 必修仅为 P55、P59 的声态遗漏，P78 的惊怔反应，以及 P93 对成语的误实化；详见下表。P55 属于两条提议，修订后仍须保持两份完整载体完全一致。

这是三点小包的 C 意见，不是终裁、整章 M6 或全书命名许可。没有重开 M1–M4，也不处置本包以外的普通比喻或词族。

## 准确输入与 actual-read scope

- 完整 P：`data/editorial/m5/local-20261028/su222-224/local-issues/producer/proposals.jsonl`；SHA-256 `B5B812B7DD3C9A93B86264702DCE6895D6766273B03D4F6E29400BCA94C4ECE3`；14,778 字节、3 条完整 JSONL records。已读全部理由、条件、未知项、未选方案及 15 条载体记录（P55 重复，实际 14 个不同源段）。不是只审三个英文词形。
- 准确生成源：`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`；文件 SHA-256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。逐项核对 P 中所有中文全文、段号、物理行号和段 hash，全部相符；P55 两记录对象完全相同。
- SU-000222 单元 hash：`791281F9135FADD463B84F2FF0E9B5E965D0E43B6998023EB897DDA7842D38DE`。核对 `data/source/history/source-units-8E0A7047DCB2.jsonl` 中该单元记录；该文件 SHA-256 `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。
- 完成中文连续核读的本职/邻窗：SU-000222-P0051–P0062、P0070–P0094。前窗核师兄弟关系、人物判断及决断；后窗核阵法传灵机制、人物连续回指、三波死伤、雷球与屈服转态。全文英文核读仅为本 P 的全部实际载体，不声称审过整章英文。
- P79 另直接核读 `仙逆.txt` 第 13718 行，与生成源同字；baseline 实测 SHA-256 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`。生成源该段 `patch_ids=[]`；对 `data/editorial/patches.json` 定点检索未见该行/残句修字。没有任何据此可用的已接受补字。
- 阅读 `AGENTS.md`、`data/governance/schema.md`；完整阅读 `schemas/translation-unit.schema.json`，并核 `scripts/novel_pipeline.py` 的 `TRANSLATION_SEGMENT_KEYS` 与 segment notes 类型校验。
- 名称背景只定点读 `data/nomenclature/items.tsv` 的 NOM-000350、`rendering-candidates.tsv` 的同项记录、`english-precedents.tsv` 的 ENPR-000429–000431、`data/research/sources.tsv` 的 SRC-M3-IEP-YINYANG；另有限访问下述 IEP 原页。没有查《仙逆》既有英译或平台目录，没有全书人物合并研究。

## 逐项实质意见

### SU222-LOCAL-01：阴阳老人／阴阳老者 → Old Man Yin-Yang

**称形本身支持，完整载体有下列必修。** “阴阳”在此是称号构件，不应凭两个字拆姓氏、名；“老人／老者”保存年长人物的称形，不应自动变成宗门 Elder 职位。Old Man 的确较朴直，也可能在直接称呼中显随意，但这里十三处都是叙述者称名，首字母标出专称，没有把旁白变成轻侮性呼喊。Old Master 会额外强化宗师/师承意味；整串音译会丢掉可读的老人义。P 的取舍合适。

Yin-Yang 不是为了避开文化意义而使用的空音译：它保有现成英语阴阳构件。IEP 的专业条目标题和正文确有 yinyang / yin-yang 用法，可支持构件形式与文化联想，而不能证明这个虚构人物的教义、功法、真实身份或作者直接借典。[Robin R. Wang, “Yinyang (Yin-yang),” IEP](https://iep.utm.edu/yinyang/)（访问 2026-10-27；沿用项目源 ID SRC-M3-IEP-YINYANG，仅用标题及开篇界定）。既有 NOM-000350 指炼丹时机中的阴阳变化，其当前批准形式不是本人物的既成许可；本次是另一个有边界的称号组形判断。

P51 的 **foremost patriarch** 可以保留。P53 的师妹与 P57/P60 的男子称他大师兄/师兄，支持当前人物群中的首位尊长；不能说同场三人都已实际开口如此称呼。源段没有充分建立“第一代创派祖师”的历史身份。foremost 保第一的首位意味，patriarch 保宗门祖辈尊称，既不把“老人”本身制度化，也不补一个 founding 或 first-generation。此局部解释不能反向清除别处“始祖”的具体历史义。

P78、P91 的阴阳老者与阴阳老人在连续场景中同指，统一专称有据；普通的 the old man、he 无须机械替换。P55 的境界推测、P58 对藤化元的自忖、P61 对朴南子和塔中人的期待均仍是人物话语，不得升级为叙述者认证。P93 由 Fellow Daoist 改口 Senior 的权力转态要保留。

### SU222-LOCAL-02：黄大山 → Huang Dashan

**称形支持，P55 声态必修与 LOCAL-01 共用。** “天道门的黄大山＋元婴初期＋被杀经过”在这里是个人指称；按通常黄姓、大山双字给名排作 Huang Dashan，是稳妥而不多加寓意的局部姓名分析。没有证据需要把“大山”做 Big Mountain 绰号，也不能把这次分析冒称为已有全书结构裁定。采用姓前、双字名连写，不等于认定家谱，更不等于与任何未点名天道门死者全书合并。

“仅一眼即死”和“化神期都可能说低了”均保留在阴阳老人的引语中。现译 might even be an understatement 保其估量而非作者界定，未误把死者黄大山的元婴初期与那魔修的推测境界合并。门派及境界既有称形不在本次另行裁名。

### SU222-LOCAL-03：七窍留下倒地身亡

**支持 P 的处置原则与现有段注；不支持补血或改中文。** “七窍”是确定的部位信息，“留下”之后却没有可确定的完整内容，不能据小说惯例任选流血、流液或另一个身体动作。P82 的口喷鲜血与 P86 的血雾属于后续不同批次，不足以修复 P79。

正文的倒地死亡、死亡时光圈一亮、旋即暗淡消失均明确；残句不能阻止翻译这些已经确定的事件。P 的 note 明说原字七窍留下、seven orifices、缺少可确定动作，并否认补血补液和中文修订，因而没有把残缺当作作者有意的文学省略。将孤悬的“their seven orifices…”硬嵌正文反而可能伪造作者句法。

但须准确表述保真程度：**部位信息从叙事正文移入同段编辑注，属于显式保存不确定性，不是残句已经恢复，也不是正文自身包含了全部源信息。** 注必须随对应段保存，不能只留在本次提议/审查文档后丢弃。此判断适用于带段注的 M5 草稿，不预先批准以后删除段注的纯英文输出。

接口已核实：正式 segment 允许 `notes: string`，不允许任意额外字段。制作时将提议的 `target_segment_notes` 内容放入含 `SU-000222-P0079` 的那个 segment 的 `notes`；不是把 `target_segment_notes` 原字段名复制进正式 segment。无需修改 schema、validator 或平台。本反审未运行整章 QA，也不把字段可容冒称为文学接受。

## 全部实际载体对回与修订要求

以下 P 均指 SU-000222 的段号；完整中英文以准确 P 原件为准，不重复制造一套载体原文。

| 段 | 中文与现译关键对回 | C 处置 |
| --- | --- | --- |
| P51 | 第一始祖、阴沉、背手踱步、犹豫不定 → foremost patriarch / grim / hands clasped behind his back / pacing / torn | 可保。两句舒展合宜；首位尊长不等于创派首代。 |
| P55（两记录共用） | 轻哼、停步、**沉声说道** → quiet snort / stopped pacing，随后直接引语 | **必修：恢复沉声的发声态度。** quiet snort 只对应轻哼，不承担随后沉声说话；可接 `Then he said gravely,` 或同义自然措辞。内容、称名、人物推测可保，不必重写全段。 |
| P58 | 揉眉心、摇头、彻底得罪、通神、同为元婴后期、自知不敌 → 对应动作及引语 | 可保。extraordinary heights 没把通神硬升格为另一个境界；own limits 保委婉自忖。 |
| P59 | 安静、眼闪、决断、**声音阴沉／缓缓说道**、报复顾虑、开启全阵 → 主要内容均在；声态与节奏未承接 | **必修：恢复缓说与阴沉声态。** `He spoke slowly, his voice grim.` 可紧接 He had decided。粗厉引语不等于已经翻译声音和速度；其余条件句、师弟指令及亲自主阵可保。 |
| P61 | 阴沉地笑、不要小瞧、必出手、即便不足、塔中那位 → grim smile、引语及反问 | 可保。未揭塔中人物身份；确定/假设的层次俱在。 |
| P76 | 同人揭示、眉更紧、听话后立刻高声、道友 → none other than / furrowed more deeply / immediately called out / Fellow Daoist | 可保。疑问是人物装作询问来意，不需替他改成认错或求饶。 |
| P78 | 神识化红闪电、阵纹丝不动、**立刻一怔** → bolt / did not even tremble / `Old Man Yin-Yang stared.` | **必修：补回猝然惊怔，而非只给注视动作。** 可用 `Old Man Yin-Yang was momentarily taken aback.` 或等效简洁措辞；stared 单独不足以落实此反应。 |
| P79 | 十几个、惨哼一声、残句、倒地死、光圈亮而暗灭 → more than a dozen / cries of agony / fell dead / flared、dimmed、vanished，并有显式段注 | 残句处理可保。**非阻断润色**：`a dozen or so` 较 more than a dozen 更不硬化粗略数量；`groaned in agony` 较 cries of agony 更贴惨哼的声态。不要借润色添加身体损伤动作。 |
| P81 | 冷笑不语 → merely sneered | 可保。merely 将反应限制为冷笑，结合下一次追问，不误读为已答允。 |
| P84 | 开不开、平淡看一眼 → Will you open it? / looking impassively | 可保。短问保施压，impassively 保冷静，不加怒吼。 |
| P85 | 阴沉、盘坐、全身灵力入阵、一语不发、三人咬牙同坐 → 相应动作与 without a word | 可保。循行再入阵的动作未倒置；不把三修士另作一群。 |
| P88 | 喷血、面色青红不定、内心挣扎、一男二女歪身受伤 → spat blood / flushing and paling / struggled within / swayed, wounded | 可保。这里鲜血有明文，不应与 P79 不补血的限制混为一谈。颜色以脸色涨落译出，不必机械蓝红。 |
| P91 | 骇然、一生首次见元婴如药丸、雷球降落、立即求停并弃藤家之事 → 全部有对应 | 可保。Primordial Infants 保此人物的惊骇概括，不拿 P89 的精华叙述替换他的声源；Fellow Daoist 尚未抢先升级 Senior。 |
| P93 | **捏了一把汗**、打开后想开、忙恭敬、前辈、藤家人齐全 → **wiped away his sweat** / come to terms / respect / Senior / not one missing | **必修：删除无据的擦汗动作。** 此处成语写惊险后的惊惧/余悸，不写手擦汗；可译 `Old Man Yin-Yang had been on tenterhooks.`，再接现有开阵后想开的句子，或用同样不添动作的自然措辞。不能改成 exhaled、wiped his brow 等另一新增身体动作。其余屈服和改称可保。 |

建议措辞只展示修复所需语义，不剥夺 P 的组句责任。四处必修均是本包已经提交的完整载体内部问题，未扩展到整章一般风格重修。P79 的两处措辞优化明确不作新阻断项。

## 交终裁的条件与未决界限

1. A 应明确分别裁定两个称形、三点的条件与上述四处必修；不能以名称可用代替对完整英文载体的处置。
2. P 的更新须保留原 P 证据，不覆盖本次所审字节。修订后的 P55 两份载体需同步；其余未变文字和判断不要求扩成全包新研究。
3. 本名、称号来由、真实教派与功法、确切年龄、黄大山的族谱及跨章身份均仍未获证，不由本次称形推导。没有取得旧许可不等于已证明全书无旧证。
4. P79 的确切缺字仍未解决；任何后续中文见证或独立接受的修字，应只更新受影响段及相应注记。当前三点包不授予补字权，也不假称源义已完整复原。

