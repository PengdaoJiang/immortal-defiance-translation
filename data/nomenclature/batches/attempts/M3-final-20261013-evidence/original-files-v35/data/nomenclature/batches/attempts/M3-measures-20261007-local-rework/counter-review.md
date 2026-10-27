# 度量有界返修稿：重启后独立双语C

结论：**rework-required，19项实际英语中18项支持，唯一实质返修为R6-986的条件情态。** R5冲突字段撤销、R6仅共享谓词的修订方向、三个说明span及五处未决保留均支持；R6十行不能因九行获支持而整体净稿放行。这是本轮完整独立C交稿，不是A、accepted、未来subject或receipt的预签。冻结以本job handoff-locks.json为准。

本次真实C为`01a11549-7333-7cc1-b3fd-528494a2b4c2`，取本job stdout.jsonl首条thread.started。直接P为`01a114be-8478-7912-918c-040f29b7b2bd`。我已读完整有效判断，并对本稿整体意见负责，没有以旧C署名代签。

## 受审版本和责任链

下列路径以仓库根`.`为基准。直接P目录是`build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-01`，受审仍为这些冻结字节：

|文件|SHA-256|
|---|---|
|handoff-locks.json|63E13207456422C0D736EA3DEB42C5557E94B26D0424E1F42631ED84F0D99FA9|
|producer.md|B032056FC79CE3F9260F04A57D5D3474371C397DEF895B71A19F54E7639B188F|
|precise-delta.json|50F7D0E449B28ACF14F4C5879CDAA6A95A4D75554250ECEF8F2E937F93BE7DD5|
|source-location-corrections.md|00092D0114D94A9F7921229552B9D90149E7E75E542C9F12081913962CF663EC|

原完整P为`01a1147c-70bc-73a2-8f5c-a96def4f3ae1`（aa/job-02），原独立C为`01a114a3-3345-7a92-a236-7ffe3550cf01`（aj/job-01），原A为`01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。aa目录为`build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02`，use-map锁49A73733F7906C8CFD1289302E5BFC03CA5A6FF3422A438DA64FC27664CF3567。aj目录为`build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01`，counter-review锁CFC219A39543A35404FB39294ACFB33225894E76FC74CDDF4A6F001F57141482。原A路径`data/nomenclature/batches/attempts/M3-measures-20261007-complete/adjudication.md`，锁EBDE8B591C8C3389D6E35003532A67C6E5880C37B0329E7B279A579CE4CEF885。原链支持18主选及FORM247总体路线，但要求局部返修，不是完整包已接受。其它锁见input-verification.json。

被接续au/job-01作者为`01a114d2-279f-7a91-82e8-24f67960f7e0`，目录`build/cli-construction/m3-measures-local-counters-20261007-au/job-01`。其未冻counter-review锁380B7B948F002047EE26D25BDB7E069723F548CFF91EB490688E5D7B9CAE3FEC。已读其全文、范围和必要stdout事件；最后verify_review实际exit 0，已核29件、19项英语、3个说明span和5槽，最后意见为986返修、其余18支持，但未交冻结完整C。failed是用户停机，不是文学否定或完成。本人经过核实采纳这些判断，旧字节与署属保留，事件摘录见resume-evidence.json。

有效组合仍为aa完整表示加aq差分。消费顺序为aq精确字段／未决限制、aq有界共享修订、aa逐锚覆盖、aa其余共享／主选、未改原图。方括号中文只为他包接口，不批准这些整名，也不是完整译章句子。

## 实读、继承和完成边界

本次全文读根AGENTS、宿主现行入口、原短任务；aq producer／precise-delta／source-location；aa producer／english-sources；aj counter-review／source-checks；原A；au未冻审稿及范围。另读aa所有共享规则、受影响逐锚字段与S2刻余时项。精确原行旧值由只读校验逐项断言；仅机械访问不算文学实读。

本次完整显示并读aq局部49段，另读380P53—59、986P22—29、1952P61—63、1953P1—9，去重为**73段＝49＋24**。全文、ID和段锁见reviewed-context.jsonl／review-scope.json。au原已读82段中1952P52—60共9段只继承，不算本人实读；au82段全部与B571一致已核符。aq49段中45段与aj旧422段重叠；916P44、1214P24、1240P36、1953P5不在旧422段内，本人现已实读，不伪称aj读过。

自然批次先保存在本稿未冻版本：第一批确认旧任务界线、读完整判断链与差分；第二批完成73段及986／1953条件核读；第三批完成精确旧值、锁核验后定稿。这里以完整最终记录取代本人未交审草稿。无正文待读位置；后继仅余真正P返修及适用审裁。

未变18主选、FORM247、其它构式、小族／刻补查／题名／排除保原链与限度。6158目标行、5174英语字面组、422中文段、27题名归原aj等实际任务，不转记本人，也不叠加为全书新读数。未重访外站，未扩全书或排除负审。

## 十九项实际英语

下表JSON指针为aq precise-delta.json的0起pointer，行号为原jsonl的1起物理行。k1—k4分别为`build/cli-construction/m3-lengths-four-way-resume-20261007-k/job-01`至`job-04/use-map.jsonl`；c1为`build/cli-construction/m3-measures-uses-resume-20261007-c/job-01/use-map.jsonl`。完整选择器、行SHA、源段SHA见精确差分及本job mechanical-checks.json。

|项／差分指针／原定位|实际英语|独立意见|
|---|---|---|
|R1 /row_overrides/0；k1 L667，522P42|the axe struck the ground at the outer edge of the ten-li tract|支持。P41明说十里范围边缘，of把十里还给地块，不加阵外十里或半径。动作与沟壑因果仍可承接。|
|R2 /row_overrides/1；k1 L811，550P53|thick black fog hung in the sky over the ten-li domain|支持。承P52势力地域的上空，over不立高度下界，thick合浓雾；错误judgment／note已撤。|
|R3 /row_overrides/2；c1 L1258，1953P62|in a flash, it was the ninth breath; at the very instant it began|支持。ninth与began共落第九息起点；节奏紧促，不断言九息全过，不另算八息。|
|R4 /row_overrides/3；k3 L392，1265P20|bored to a depth of three cun|支持。1264一寸、1265只能三寸、1266递进约束总深，to a depth of准确；bored保钻入力度。|
|R5 /row_overrides/4；k3 L371，1260P55|the seven spikes on it suddenly flashed|支持。七、复指及骤闪俱留，本段没有百丈，不从1258复添尺寸。|
|R6-377 /row_overrides/5；k1 L251，377P30|his cultivation had plunged drastically|支持。王林两年前受创、此刻恢复，had保前时，修为不变声名，plunged有骤降力度。|
|R6-380 /row_overrides/6；k1 L257，380P57|their cultivation had fallen precipitously|支持。P53—56已封所有化神修士的修为并留痕，their正确，已成结果用had fallen成立。|
|R6-387 /row_overrides/7；k1 L285，387P33|[巨魔族] had fallen into steep decline|支持。到死未解封印及眼见族衰的回述，decline保族势，非个人名誉；族名只留接口。|
|R6-839 /row_overrides/8；k2 L451，839P22|if word got out, the reputation of [姚家] would plummet|支持。人物以传出后的声名后果告诫，if／would保条件，不写已灭族。源字“一扫千丈”不改。|
|R6-844 /row_overrides/9；k2 L473，844P10|[李家] fell from its former heights|支持。家族从顶峰渐没落的既往叙述，fell及former heights可读，无个体声名替代。|
|R6-916 /row_overrides/10；k2 L752，916P44|his standing fell drastically|支持。天运子地位后来下降，但仍为成员；standing准确，片段不能吞掉当地仍是成员的限制。|
|R6-986 /row_overrides/11；k2 L892，986P26|without [魂幡], his fighting strength plummeted|**返修。** 主体改战力正确，简单过去式仍把条件能力比较写成已发生下降，见下节。|
|R6-1214 /row_overrides/12；k3 L276，1214P24|their standing would plummet|支持。一旦被解散统摄转入他宗后的地位，would保条件；不能脱离保留的前项条件投影为事实。|
|R6-1240 /row_overrides/13；k3 L335，1240P36|the reputation of [寻栾宗] would plummet thereafter|支持。声名属宗派，非赵龙／冯海；would thereafter承不救后的后果，不吞冯海必须出手的对比。|
|R6-1953 /row_overrides/14；k4 L900，1953P5|fell from great renown to public scorn|支持。1952P62明确此前已被千夫所指，前半落差用fell有据；后半目的落空／持续臭名仍受“这样的话”限制，不因此全写既成事实。|
|R7 /row_overrides/15；k3 L900，1464P7|was driven back untold millions of li|支持。untold保无定巨量，millions of自然，不是精确一亿；被一吼推出的被动关系及li保持，不设新上下界。|
|R8 /row_overrides/16；c1 L1117，1726P52|[九转心轮] turns once every nine breaths; the faster the heart stirs, the faster it turns|支持。stirs保开放心动，不固定脉搏；平行faster句式适合玄奥原话。后文烦躁、身静、魂静支持撤beats但不能提前写回；九息、声源及嵌套计数仍留。|
|S1 /row_overrides/17；k1 L748，538P52|the path was roughly ten zhang in breadth|支持。约数与横向粗度保持；breadth少路面厚度联想，不定圆柱直径或断面，适合悬空游动小路。|
|S2 /base_map_overrides/0；aa /ke_followup/uses/19，204P4|less than half of the ke remained|支持。小半余时保少于半，不加a little的紧贴半值；half of the ke回指和remained自然，人物计算及赶时间仍留。|

上述意见兼顾语义、职能、声音、形态、语域及误联想。数词和量名形态可读，短动作句可承战斗节奏；本轮关键在附着、事件边界、总深、主语和条件，而非另建同义替换表。

## 唯一实质返修：986条件能力

对象NOM-000034，源`SU-000986-P0026`，段SHA C96ACB06C97D8B577E6B83E935D959F93AAD43F98C02909BDA73D9CAD5BB8953；paragraphs.jsonl L59045。受影响k2文件SHA为4FA9FFFE419D9EA837A74BE8F547B50E443CFF55E775BF60C11DE51F238E72E4；L892行SHA FE6AF8925B1DCF0277218D54321AA13DE554C70BEA83F340CBC54D68027152C0，目标`/targets/0`。

P23说明修为寄托魂幡，P25—27解释为何给欧阳华下品仙术。P26“九十九杆魂幡若是全部施展，可以问鼎一战，但若是没了魂幡，则一落千丈”比较有／无凭借时的当时能力。P22—29没有魂幡已失、战力已降的事件。without保依赖关系，却与plummeted一起仍按普通过去事件读；不能以叙述在过去为由去掉条件情态。

修复方向是保**当时战力的假设后果**，不恢复未来事业前景。最小示意可为`without [魂幡], his fighting strength would plummet`；would在此为条件情态，并不等于prospects。这仅是C的修复方向，真正P须确认并重锁最终字节；本C不代写P或预签新稿。

真正P应一致修复以下位置，避免显示栏与实际消费字段分裂：

- aq precise-delta.json `/row_overrides/11/actual_english`及`/row_overrides/11/field_changes/0/new`，后者覆盖原图`/targets/0/projection`。
- 同项`/field_changes/1/new`（原图`/targets/0/note`）及`/reason`：不得将prospects与would一起当成“未来前景”禁去，也不得以过去时为充分理由。`preserve`中的99杆齐施前项保持。
- aq producer.md物理L49的986行及L66的R6总说明：局部理由应区分叙述过去与条件情态；“条件逐行显明”的总说明须与修后字段一致。

原图old断言、原行SHA及源字不随译文改写；共享规则也不恢复为整句模板。这一问题不要求修中文、展开魂幡整名或重审其它九行。

## 覆盖、来源与五处未决

R5 `/base_map_overrides/2`确实替换aa `/overrides/10/not_replaced`，不再保护L371的虚增百丈；其余车体字段仍只限L370。aa `/overrides/9`、1258L368百丈利刺保持。`/prose_span_overrides/1`更正旧P L224把两段并称百丈利刺的记述，未抹阅读署属或调平车体尺寸张力。只读内存覆盖比较与文学判断一致。

R6 `/base_map_overrides/1`改aa `/shared_rules/3/actual_english/一落千丈`为plummet并补constraint，仅共享谓词，十行具体实现优先；`/prose_span_overrides/0`只更正旧P L62相应短组，其余成语键保持。六图已识别类10行均有精确覆盖，包括839源字“一扫千丈”；亿万界内仅1行。覆盖齐全不消除986内容缺陷，也不证明全书无其它用例。

三个说明span的物理行及完整旧行均与锁符。MIT `/prose_span_overrides/2`和source-location-corrections支持PDF8／印135、PDF21／印148，传统十二时段另在PDF20／印147；继承aj于2026-10-07实核的source-checks，锁3CB7876C8187AEE6C379A78C3244B0B3CE8047F470572FA4C973723993A2EC02。本C未新访网站。Brown仍限aj正式页公开Extract核到量名，不冒称aj／本人读了两页完整版式；原P访问归原P。来源URL、访问日和内容限度见锁文。定位更正不证明小说百刻制、刻十五分钟或时辰120分钟。

五处`/preserved_unresolved/0`至`/4`对应旧aa `/overrides/0`、`/2`、`/4`、`/5`、`/8`均核符：

|当前B571锚／源字|支持保留|仍未决|
|---|---|---|
|125P30 办个时辰|shichen单位|quantity=null，不先写半量|
|1850P52 不但一炷香|an incense-span片段|comparator_or_connector=null，不以“很快”保证不到|
|1567P29 数白丈之宽|万丈长度、宽单位zhang及wide关系|width_quantity=null，不删宽度去向|
|1859P7 数百万战场外|less than a thousand li outside the battlefield已定部分|preceding_numeral_attachment=null，不补人数或单位|
|1969P3 尽百丈|hundred、zhang词素及原片段记录|modifier=null，精度未决，不无标记净句使用|

五项均保full_phrase_english=null、clean_sentence_use=false。未通过的四字或其它中文提案不消费为已接受修字；化灵草不在本任务输入或裁定范围。874香时回指、1486八息回忆、1867轴向、1925参照省略及2027尺寸张力按原链保留，无新增研究。

## 有限核验和交接

本job verify_review.py复用au只读核验逻辑并保原作者说明，改为本人身份和实读73段，原脚本未动。20件P声明输入、8件P输出及handoff组成原29件均一致；另锁7件au保存稿／证据和原短任务，共37件。18行覆盖＋S2的19项实际英语、3个base-map修改、3个说明span、5个未决槽、源锚／短语／旧值／行SHA和选择器去重均通过。au82段与B571一致；仅73段标本人实读。结果见mechanical-checks.json、input-verification.json、review-scope.json。机械pass不代替本稿文学意见。

正式中文保持B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0；paragraphs保持4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD；M2保持D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA及中文projection绑定F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C。未改baseline、补丁、旧job、正式表、标准代码、收据或接受状态，未跑全M2/M3装配。

本次C完整交审，冻结即停。交适格A明裁；返修的实际英语由真正P完成后按适用独立审查处理。本C不等待中文链，不承诺未来新字节已通过，止于M3。
