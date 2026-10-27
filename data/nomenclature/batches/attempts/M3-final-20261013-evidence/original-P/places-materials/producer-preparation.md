# 六组 M3 生产准备：确切表示与有效继承

2026-10-13。实际生产任务为 `/root/m3_p_places_materials`，即本原生任务的公开 canonical task path；不以共享环境 UUID、调度者或旧作者身份代签。本稿只冻结此次准备决定，**不是未来最终组合的确认，不声明 subject，不签收据或接受**。最终唯一组合回交后，仍须由本任务核对并冻结真实最终 P 字节；新的表示决定随后交独立 C/A。

## 范围和版本

负责 formations 78、materials 146、measures 18、places 369、wanglin 15、0078 18，共 644 个 active 成员。逐项范围、锁 P/A 指针和实际用法载荷地址见 `member-inheritance.jsonl`，不是另造一套 644 项文学选择。FB 为固定 ID/当前主选基底；FN01 六组 members 保留原 P/A、声源、条件及实际载荷；EY04 为本次 326 项 owner 表示依据；FN02 及已完成独立实值核验支持有界纠错。FD 全树核验按其实际范围复用，没有重跑或夸称本任务重审了全部历史。

当前中文以正式 `data/nomenclature/items.tsv`、`forms.tsv` 及 D9A4 生成文本为准。派单给定且当前执行入口确认的 M2 captured snapshot 为 `423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53`，中文 projection 为 `9D29250026697D6A70FAA04C7E468490841B2E78A156FCAACAB6E89C8222B9EC`。旧 A、EY、FB、FN 中“待 M2”及 B571 是历史版本说明，不能反盖现状，也不为历史改写日期或哈希。本稿不重做 M1/M2 接受、不改中文或正式表。

## 326 项 owner：本次确实确认什么

确认 EY04 的 175 个 place entity、110 个 material term、36 个 formation term、2 个 measure term、3 个 time-expression term。`owner-confirmations.jsonl` 给逐行 FB before、确切 after、现行中文结构及来源；类别来自已裁中文所指，不从所选英文反推。实例建筑/空间承 place；药物、制宝物质与可取得气血资源承 material；布置并运行的阵势承 formation。药丸可含用而非必吞，血与气有条件用途，不因特殊功效改回器物/能力。量劫是周期计量、雷晶是制度化贡献计值，均保 measure，不为表迁移变回 cultivation-concept 或 material；三项有界时段保 time-expression。

我核读全部 326 个中文表层、类别、英语承载及普通转写值，定点核对当前中文解释与构形和 44 条旧同形 owner 对照。确认 283 个 FA 普通无调转写以及 43 个已有转写的精确值；不把音节空格当中文分词、姓界或英语拼写规则，不统一改写既有大小写/连写，不把“紫月腾”改成藤。FA 的全包人物异读说明属于别项，未由本路重新确定。普通转写不是英语命名先例。

44 条同形旧 owner 不无条件复用：43 条与当前类别不合，另一条 NOM-002849 周武大陆指向另一 NOM 的 ENT-0076，不并 NOM-000244。前者的同字转写可作为转写依据，却不足以把旧器物、机构或能力 owner 搬成当前材料、地点或计值项。本稿继承 FB 已分配的 326 个 provisional ID，不分新 ID、不重排或将旧 owner 的现行历史状态偷偷改写。其原生命周期清理仍只可在唯一组合出口按适用既裁提案处置。

315 个原非空 owner 英语中无新改名；11 个旧 hold 用下节 9 个已有裁定恢复及吴/孙两项新表示提案填入。准备表中“没有确证拼音”“仍 hold”等旧过程注记在本 after 行改成真实的本轮状态说明；旧原件和其证据不动。

## 已裁值的准确继承，不再挑名

`localized-after-delta.jsonl` 对下列对象给 FB before 和本准备 after，并附 FN02 原 record/source key。FD/FN02 的独立核验已覆盖对象位置，不由同一 P 行首个英文猜关联。

| 对象 | 确认采用的有效值 | 必须随行的边界 |
|---|---|---|
| NOM-000909 昆虚之境 | the Realm of Kunxu | FORM487 昆虚圣地的 sacred grounds 仍属其表层；不并昆虚星域；Kunxu 仅所指已明时短用。 |
| NOM-001674 罗天南域 | Luotian's Southern Region | 精确继承带属格的已裁字节；North 仍属 1673。South Luotian 仅当地短式。 |
| NOM-002566 土关 | the Earth Trial | 2565 仍 the Metal Trial，不能因共享行抹五行分支。 |
| NOM-002792 恒岳派后山 | the Hengyue Sect's Rear Mountain | 仅当地对象明确时 the Rear Mountain；2036 独立保留。 |
| NOM-003078 木妖郡 | Wood Yao Commandery | 883 仍 Wind Yao Commandery。 |
| NOM-003081 第四座仙府 | the fourth immortal abode | 3079 仍 the fifth immortal abode。 |
| NOM-003084 云妖塔 | Cloud Yao Tower | 3083 仍 Cloud Yao Commandery，塔不变郡。 |
| NOM-003289 苏山寺 | Mount Su Temple | 3290 仍 Mount Su，不从寺名添僧团制度或苏道神格。 |
| NOM-003314 宾谷丛林 | Bingu Forest | 继承 BS 及 places A 的 bin+gu 拼法，不能回退 Binggu。 |
| NOM-000690 帝山国 | the Dishan Empire | Dishan 只在政治所指已明时短用，689 帝山不被合并。 |
| NOM-000716 横云山 | Mount Cloudspan | 713 横云峰保 Cloudspan Peak；峰式及已建立所指后的 on Cloudspan 按当地原条件。 |

这些是旧有效 P/A 的继承和错接修复，不是我产生一套竞争英文。NOM-003126 当前正确的全名连同冠词保持，不参与上述改值。

## 四个多构式：明确词头，不伪造斜线主名

现有 `english_main` / `en_preferred` 可作检索代表，既有 conditional 字段可承载实际构式；两者须共同消费。下面四项是我对最终表示提出的确切 P 决定，不把 FN02 的机械空栏当已完成文学选择，也不声称旧 A 已审本次词头投影。其真实值和各条件见差分；不新增验收层或改标准 schema。

### NOM-000175 血海：`sea of blood`

主字段采用小写、去冠词的检索词头 `sea of blood`。这是可反复查询的描述性名词短语，不是批准英语句子裸放无冠词的可数 sea，也不将其立为大写专有海域。实际新引入/未定指用 `a sea of blood`；所指已建立或当地限定已足用 `the sea of blood`。初现不机械等于不定冠词，源句“整个清水国的血海”自带限定，原 P 的冠词条件必须按实际句法处理。

SU-000090-P0016–0022 的完整邻接叙述表明：此项是清水国覆灭后储君复仇所生、在国土上汇聚并被发动的血海，不是直接把人物清水的一切杀戮挂进来。它保从血染全国的惨烈意象到可沸腾杀敌的超自然实况；来源叙述的上古事例、神秘失踪和渡劫猜测不因此变全知确定。此词头不收入尸山血海/血海深仇成语全部命中，不并 NOM-000298 的既有 Blood Sea，也不吞其它术法或心理比喻血海。小写承的是原 P/A 的有界读法，不是把 place 类别改成普通抽象概念。

### NOM-001327 炎脉峰：`Flamevein Peak`

主字段对应现行 canonical 中文炎脉峰，采用 `Flamevein Peak`；FORM-000483 炎脉山的实际表层用 `Mount Flamevein`。Peak 与 Mount 不按随机风格轮换，而按规范形/FORM 表层消费。两式共享炎脉名根与同一山，不因山峰毁损、王林选择为洞府或换主人再造实体；不写 Volcano，也不混炎栾人名。主选有中心语，三组读拍及 on/at 自然；较旧 owner 的 Flame-Vein Peak 不能反盖有效 P 的 Flamevein。

### NOM-003296 吴国：`the state of Wu`

完整政治体构式作检索主形；国别已明确时 `Wu` 为有条件短形，可以依当地句法 in/from/across Wu。SU-001596-P0012–0013 明写皇宫、吴皇、禁军和离去；state 足以表达政域，不因出现皇帝强判 Empire 或 Kingdom，不把现实吴国历史写入。选择长形不是声称原每次都要重复 state。

### NOM-003297 孙国：`the state of Sun`

该项以 P 行第二对象和 SU-001596-P0014 自身所指为准，不沿共享行的 Wu。`the state of Sun` 用于首名或需明示政治体的场合；国别已确立后 `Sun` 可短用。孙保拼音国号，首名 state 降低英语太阳误读；不得写 sun、Grandson 或 Gongsun，也不与早期公孙国尾部子串合并。与吴国同一框式可以保持游历段的节奏，但两国仍是两个对象。

四项在所有当前消费者中均应解除单字段 hold；旧 raw 斜线串留在来源历史，不再作为当前可执行主名。实际用途不能全局字串替换；最终标准 ID 仅由 FS/job-01 唯一出口分配，本稿不预填。

## 绿魔跨包接口：只决定本路两项

NOM-001335 继续 `Green Demon Province`；NOM-003126 继续 `the Temple of the Green Demon Scorpion`，仅已明确同一庙的当地语境可用 `the Green Demon Temple` 或原 P 容许的 `the temple`。冠词不回滚，庙体与所封供之魂不合物，洲、庙、使者也不合 owner。

这不是全局 Devil/Demon 查替。AY P:423 已以地域整体、视觉名根及避免 Satan 强联想明确选 Demon，P:441 又明选全庙名并保 Scorpion，places A: A01–A04/A10 采用其边界。SU-001866-P0033–0039 的眼前声源是天牛；绿魔之吼在 P0037 是敌修回忆比较。SU-001867-P0003–0006 则连续写四使者从绿魔洲选入绿魔蝎庙、侍奉绿魔，并于 P0006 明说其意志传承来自被镇压的绿魔蝎魂。本路这两个地点的既裁 Demon 根与该同段关系相容，无需改值。

因此我提供的接口事实是：当地侍奉/承意志对象与蝎魂相联；Province 是所属地，Temple 是相关庙体；保实际天牛声音与昔日绿魔声音的比较时态。title 1340/3336、ability 3125 和 other 1362 的各自完整英语仍由其 P 及独立链决定，我不代选、不代签，也不从本路地名倒推其它所有魔字。

## 未变旧 A 与实际用法的继承方式

formations 的 AF→AX 完整链及 BC→BG 局部终裁一同继承：1508 的战争变化不是阵名，1649 带大的改序式不得吞 Great，第三辆射神车第二封不并611，1274双向/彼端/自启、人数及审核惩罚仍随用法。materials 的 AC→AN、AX→BD 局部和 BG→BI 意志单句终裁依次覆盖：茶的预定与实饮分开、同场珠露同源不泛合灵液、意志阻挡王林吸气而非意志被吞、单次失败不永禁吸收、pill不必吞服。measures 的 AA→AJ、AQ→AX、BB→BF 精确后继保实际范围/轴/第九息/不定巨量以及986条件 would；现行已装中文版本只重新绑定其真字节，不在本稿重造整句译文。wanglin 的 AA→AL、AX→BD、BG→BI 继承身体链、他人分身观察者、角色声源及恩公施受方向，五处旧未决不机械强定。

上述旧 A 身份均保 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`；places 整包有效 A 保 `01a12964-d550-7660-88e7-66f7479b1ea4`；各 P/C 原身份保在完整 A 及成员引用。这里不是由我补签那些旧 A，亦不是把旧 rework-required 的整体原稿当净稿：采用的是它们明确支持的未改部分加已裁后继的唯一有效组合。places 的1389/1390、1518P10、1537P30依现有 EX/FN01 后继继续，175用法的98/77分配、首次不自动缩短、两处 partly 不等半不合作及报告声源全部保留。

0078 继承其现存文学表示 A 的18主项、2040主项用法加1条1080接口、115处置、四未决、八题名和14场景；不提前展开短称、不把称呼添客观亲暖。旧生成器两引用失配、生成时源码缺存档仍是历史限制；新机械复现只能证明新复现，不能补造旧成功或抹平旧限度。

本次新回源只为上面四多构式与绿魔具体接口，读取段和哈希在 `selected-anchors.jsonl`。我未新读全部实际用法、全书排除池或所有外部来源；没有新外访，没有把旧作者的阅读计数转记为本人。旧材料 URL、access date、正文/索引/页版、失败和未读限制随原锁继承。

## 可消费交接及边界

- `localized-after-delta.jsonl`：15 个对象级主字段/构式决定；其中11个精确继承 FN02 已裁值，4个为本次明确的词头表示提案。每项含 FB 当前字段 before、after、旧 owner before/after、原 P/A 与 FN02 对应，不分配 REND。
- `owner-confirmations.jsonl`：326 个 EY04 owner 的全字段 before/after及当前中文。其类别/中文/拼音不变，11个英语空栏据上述决定填入，notes只更新准备状态与证据定位。不是正式导入命令。
- `member-inheritance.jsonl`：644成员的完整输入行哈希、直接 P/A 指针、当前主选和用法载荷定位；未把聚合数量当唯一用法数。
- `selected-anchors.jsonl`、`input-locks.json`、`output-locks.json`：此次确切输入与输出锁。`prepare.py` 只在本目录生成/验证准备投影；冻结后只读核验，不代正式 pipeline 或文学判断。

组合方消费时须保持一个出口：同步当前主选面、相应 owner 和 rendering，以及条件载荷；旧原始 source records 原样保留。若最终组合字节与此准备存在有意义偏差，回本任务确认，不让机械组合者代选。仍需最终 P、独立 C/A 与正常 QA；无本轮中间接受层，无M4/TP5、试译或全文翻译授权。
