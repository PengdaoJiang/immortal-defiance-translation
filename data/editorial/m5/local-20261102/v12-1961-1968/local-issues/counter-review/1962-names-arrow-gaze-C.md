# SU1962 两姓名、箭／剑与按／目：四完整联合独立 C

C task_id：`/root/adjudicate_1913_1914_joints`。
P task_id：`/root/resume_1331_1338_drafts`。两者不同，本 C 未参与 P。
日期：2026-11-03。
拟正式地址：`data/editorial/m5/local-20261102/v12-1961-1968/local-issues/counter-review/1962-names-arrow-gaze-C.md`。
状态：支持四个现有完整联合，待不同身份 A 独立裁定；不是全章签署。

## 逐项结论

1. P16：支持 153 B EN＋明确无 notes 键。Li Yun／Li Shan 的分姓形式有本地姓名结构支持，命令仍是寻找是否有祖弓气息，不是宣布已经找到。
2. P51：支持 400 B EN＋明确无 notes 键。重复 Li Shan 与两人的分工保留；不把未明写的发话者补成 Li Yun。天尊判断和灾祸预感均限于受惊人物，不变旁白定论。
3. P42：支持 157 B EN＋257 B 必需整注。it 取同一领先箭影的回指，保先后两箭均消散；整注必须保留剑字实际存在、英语损失及未改中文。
4. P53：支持 262 B EN＋239 B 必需整注。fixed his gaze on 在当前完整视线链中较有根据，但 press 的字面施力竞争不能被判不存在；整注保持这一未决。

四项均支持原字节，不提出隐含小修后自动通过。P42/P53 不得拆掉整注后只使用正文，也不据此改中文、patch 或清除源面差异。

## 精确输入与实际阅读

完整实读正式 P：`data/editorial/m5/local-20261102/v12-1961-1968/local-issues/producer/1962-names-arrow-gaze-P.md`，10909 B，SHA-256 `4731BEBADDBB1B066512B8F0DF69D80D40EF8756B48F26646FF4FECE583183D8`。其全部取舍、四个完整中英及两个完整注均已读，不以标题或摘要代读。

原生 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 本轮读 SU1962 P6–17、P35–58，共 36 个完整中文段。P44–48 是为 P51 血影和分工补读的直接前件，不是扩查整章。另读本单元完整 unit 记录：显示1971／occurrence1，《李府！》，60段，源行119793–119853；unit critical `3DEACC37C046A00DBC49369ED8BD122270BCCE0762E40684B4248F12E52EEE11`，anchor `CB23307A07A6F810B26702998F51AA556F1E1A8F6B67A76B632DA34C0F3DF917`。

以标准入口 `from scripts import novel_pipeline as p; _,_,_,_,corpus,_ = p._current_corpus_for_assembly()` 对四项核当前 native：paragraph_id、source_line、critical、完整中文及逐段 patch_ids 均相符；四段 patch_ids 各为 []。P 展示中文省略的段首缩进只在对照时排除，不改原生源文。各 EN 和实有整注按文本本身计算 UTF-8 bytes／SHA，与 P 所标完全一致；Markdown 分隔换行不是英文内容。

P16/P51 的 absent 是 P 明确提交的完整无注选择，不等于 notes 空串或 JSON null；本 C 支持这个缺键状态，不冒称检查了未分派整章英文的实际装配。

## 姓名与直接有效根

### Li Yun／Li Shan：本地结构，不靠检索阴性发许可

本轮有界检查两份明确现行 reader 的完整 document/item_records 字串：`data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json` 与 `M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json`，李云／李山均未命中。仅报告这两个材料范围，不升级为全史无准，也不以“未命中”证明任何人物身份。

正面依据是本章的李府／李家语境、P16 两个平行人名受令、P17 两处阁楼飞出两人、P51 明述李山与我分开并分别监视／擒伴。李＋云、李＋山作为共同姓氏与单字给名的结构，比把两者当不可分昵称更有本地支持。Li Yun／Li Shan 分写可用，不因李府便认定二人是亲兄弟、府主儿子或李广后裔。源未给云／山释名行为，Cloud／Mountain 虽保字义，却会更强地把他们写成意义绰号；Liyun／Lishan 并写则遮掉有依据的同姓结构。当前不需要以释名注补原未展开的意义。

也不把此李山与别处可能同名者机械合一，不回搜全书来造同一人。这里是这两个本锚人物的命名使用责任，仍待 A。

### 晚期 Heavenly Venerable，不借早期姜氏同形

新读 TITLES.cultural-20261022 reader 的 current120／NOM-001497／TERM-0746／REND-005300 完整记录与对应 current C/A，并沿明确原件 `M3-N2N4-20261011-TITLES.final-20261013.producer.json` 读其 selection、全部候选、name-analysis 和 precedent；原件 SHA `EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C`。current38／NOM-000537 的同形早期敬号在定位时亦已辨明，但不借其 owner 批准本晚期类位。

直接旧 AY producer 为 `data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md` L339，旧 C 的 `01a115c3-0f74-7f70-af99-79e0ecbfbb49/item-review.tsv` NOM-001497 完整条本轮读；其待协调限制不能被旧 Celestial 主形掩掉。AY08／C01 协调及 `M3-titles-20261011-delegated-final/adjudication.md` 完整有效 A 沿本人此前实读，A SHA `7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6`。现行选式为 Heavenly Venerable，旧 Celestial 不恢复。

有效限制：晚期正式战力／称号类位，个人战力与根本修为不必恒等；不从此称号机械认证空劫圆满，更不把大天尊、跃天尊子串吞并。本 P51 的 must be 又明确属于说话者惊恐推断，恰须保这层声源。

### House of Li：权势家门，不是建筑采取行动

新读 PLACES current178／NOM-001418／ENT-0679／REND-005260，由 reader 的明确引用读 `data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json` 中完整 item_records/178（全文件 SHA `C7CB673C39D4D91A5441E290A7F29361AD65BDAA70F1224D27D31A45FA4EAC6A`），及 cultural current C/A 对应完整项。

直接 AY 根 `M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` L477 与相邻限定已读；CC 同域 `01a11617-3144-7942-ac64-85f15ffa55a8/counter-review.md` G1–G8 完整共享判断、`additional-uses.md` L54–55 已读。A 为 `M3-places-20261011-delegated-final/adjudication.md`（22621 B；`4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93`），本轮读其开头责任／采用范围、A01–A04 及 A10–A11 完整节；不把局部旧退件当作整包有效 A。

House of Li 指宗族权势，Li Residence 指宅第，题牌可用 Li Residence；不是另建两个 owner。P51 以家门的举动招祸，采用权势头合适；所有格 House of Li's 在这里作专称领属，it 回指该家门，不指房屋遭物理坍塌。

旧 AY 的1961北／1962东冲突及其最低省方位建议都仍有原范围。此次四个完整英语没有方位承诺；当前所读1962源明确是东城，不据旧地名说明改源、抹掉差异或将李府与孟府合并。完整地点根也不能自动给所有李姓人物作谱系证明。

Wang Lin 整名沿本人此前 current WANGLIN0／NOM-000005 的完整直接 P/C/A 实读。P 所述 Li Guang's bow、blood-transit art 旧根在旁段有其范围，但本四个 EN 未新增这两个专称；此 C 不以旁段继承声明代签其全句。未访问外部小说文本、现成英译或平台目录，也未为普通姓名转写和本地源面竞争杜撰文化出处。

## P16：两人受令与尚待探察

支持现有完整句。Li Yun 与 Li Shan 是两个被呼者，follow that arrow 承刚飞出的同一箭，不把二人说成射箭者；see whether you can detect 保探查与是否的开放性。the ancestor's bow 不等于宣告已经找到实体弓，P15 的惊疑和弓架反应也没有被改成鉴定结果。

the old man commanded at once 与 his eyes flashing 保立刻喝令和目光一闪；不是他立即发射第二箭，也没有加怒气、父子关系或官位。短名在急令中清楚、两人可区分。无 notes 键合理：此处没有释名、源冲突或额外机制需要读者停顿；这不是命名在所有未来用法一律无注的承诺。

## P51：保两次李山、恐惧判断与家门将祸

完整英文的开头 He… 留断续；修为与身份是两个不同惊问。I must report 把此事需禀告落到发话者的急迫义务，未说已经禀告。He must be a Heavenly Venerable 及 certainly no ordinary one 是这个逃走者的判断，不借当前术语根变成旁白授衔。

Li Shan split off from me、I watched this man、while Li Shan went to seize his companion 保分开后的两项任务；第二次 Li Shan 不删，this man／his companion 关系没有换位。当前说话者虽可以由两人分工推测，源并未直书 Li Yun，故仍 the bloody figure，不把推断姓名填进叙述。

血色身影承 P45 吐血后化红影、P46 血影远去及 P50 再吐血。bloody figure 有沾血感较强的英语色彩，但此处与实际吐血相容，也仍是同一逃遁人物；不凭形容词认证独立血灵或新身体。神色大变、vague sense 及 about to bring disaster 保恐惧预兆而不是李家已灭；it 与 House of Li 同指，不转成此人个人死亡。无注可接受，主体、认识层级及分工都由正文承担。

## P42：支持回指释读，同时保剑字竞争及整注

连续源给出清楚的两条运动线：P38 在身影前有紫箭，P39 另幻弓射箭，P40 一前一后；P41 王林一指，P42 先紫箭影崩，紧接另一箭消散。英文先主句 collapsed，再 Immediately afterward／even the arrow following behind it，保住两个对象及先后，不把后箭省成领先箭的重复描写，也不把幻弓认定为老祖实体弓。

源第二称确为剑影。字面 sword-image 并非不可能：玄幻场面可有额外像或瞬时转化，未预叙不能证明绝无此物。然而此处没有独立剑的进入或转化事件，“那”加后的一箭正落在此前已明确的前后两箭位置，回指领先箭影更有连续动作依据。it 并未把剑词义完整带入英语，其收益是保存当前动作的同指链而不造第三条未明运动线；损失必须明示，不能叫普通无损代词化。

完整257 B注实际说先 arrow-image、后 sword-image，说明英语取同一领先箭影，并直承 This loses the sword wording；最后明确中文未改。支持这套整注，不把其叙述提升为“剑必定错字”。正文 quivered／dissolved into nothing 兼保颤抖、烟消云散的消失，不增真正烟雾、燃烧或物体爆炸。

此处支持的是整句＋整注。若去注、改成注说“纠正了错字”、或直接将中文剑改箭，均超出本结论。

## P53：支持目光连续释读，不消灭按／press

本段先抬头看，低头欲离，再猛然抬头、眼有奇芒，末接按着宫殿。P54 紧接“他的目光”似可穿透并看见三楼熟人，P56 凝目，P57 尚欲进入而转看远处，P58 才闪身离开。这条完整链支持将末动作处理成继续聚焦的 gaze，而不是凭“按”孤字新增一次独立手掌或无形力压宫殿的事件。

字面施力仍是真竞争：修士未必须近身、露手才按物，后续观看也不逻辑排除先按。所以本 C 不采用“没有建筑反应便不可能按”的强论证，不认源已校。fixed his gaze 比单纯 looked 更有停驻感，代价是静定语势稍强；本地重新抬头、眼中奇芒及下一段的观看为这种聚焦提供足够支点。

完整 EN 的 first palace-like building 保最初“如宫殿一般”这一比拟，后称 palace 是同一建筑的源内复称，不另建实际皇宫或造移动。beneath his hat、低头欲离及突然再抬头都保留；a strange light 不指定金色、束光攻击或神识扫描。

239 B整注明确末动词 an 为 press 而非 look，说明英语沿两段视线链，并保 A literal pressing action remains a competing reading；结尾否认中文已改。它披露的是译者取舍而非把 press 从词义中抹去。支持整个正文及整注，不容只留下较顺的 gaze 后丢弃提示。

## 精确联合身份

| 源锚／源行 | EN UTF-8 B／SHA-256 | 注态及身份 | 结论 |
|---|---|---|---|
| SU-001962-P0016／119809 | 153／`C378C5794E75D376628284BF9E2CBCF627C2ED493C4F7F8A006178F8F22E624E` | absent，明确不含 notes 键 | 支持完整联合 |
| SU-001962-P0051／119844 | 400／`23404AFC2332409F01308F9CC097B62328262CD04FE5A6814BE34FCEFEFD343E` | absent，明确不含 notes 键 | 支持完整联合 |
| SU-001962-P0042／119835 | 157／`8B1D1CF16874DAADB5A4917220B4EE218597247CAC5D72C7DD0BC36307AFD05A` | 必需257 B／`B5F2CF6FA7E806ADD77692A9B1FF4580BF7625E9DB7D5E9AF8B738A36F748B80` | 支持 EN＋整注，不拆 |
| SU-001962-P0053／119846 | 262／`5C129251C2E5371A4F35AA490F0C481459DB37868B2D25AB152C128E4720BD9A` | 必需239 B／`CE4F9B609DF48EEFE113E9884513E08259571B19C00324FE5B907D6CAB944BE7` | 支持 EN＋整注，不拆 |

四个完整中文、英文、整注精确引用已锁 P，不再复制一套母稿。source critical：

- P16：`11504175865F0EF34791B8E8D4EE1A9AA7CDB47A0C658A813F278DBE0D3EFDF6`。
- P51：`0CFC63F43473889BEC67B60A496FB8EB110234B865320FE1643EC802B59C3409`。
- P42：`B34C906585B3DC5BD750A62752DC2AD2451C03ADFFD51D8BFB7F0D25734787C5`。
- P53：`96A9D17B7C4C05A0D2D670AD46C2AA1B340EACDC31A21C34487F41D035EED82D`。

以上逐项 patch_ids 皆 []。无注两项与实有注两项是不同交付状态，不在装配时统一成空串。

## 交接范围

候选仅写仓库外，由 root 唯一正式接收；未改正式稿、源文或 patch，未提交 Git、未分派助手。支持四项不等全60段已审，不接替1961原独立链，也不向1963预发许可。需另一真实 A 对完整有效 P/C 与必要源作最终独立处分，所有词义损失、源差异与声源限制随本支持保留。
