# SU-001610 P1/P21/P32/P44：四完整载体与不可拆注——独立C

实际C：`/root/review_1610_surfaces`。2026-11-01 UTC。实际P：`/root/resume_1315_1322_drafts`，两身份不同。本稿拟正式置于 `data/editorial/m5/local-20261031/v11-1604-1611/local-surfaces-06/counter-review/1610-four-surfaces-C.md`；root是唯一正式写口。当前为供放域的C候选，正式原字节放妥后由本人cmp确认；scratch不是冻结依赖。未充任A、未审整章，未子派。

## 结论先行

**支持P所交四个原完整英文分别连其完整必注，均无强制返修；建议交不同A独立裁定。** 这不是用准根或另章A替本章源面签收，更不是认定这些中文字必误。每项接受建议均包括所舍的现字关系、英语所加的连接和注对节奏的负担，不可只消费“支持”二字。

- P1：允许本处以实叙的昔今对照及Cloud Sea裂口定位承接；若的条件框架、做/给的独立义没有全部保住。P对条件备选的排除理由须收窄，见C1。
- P21：允许以修士类别承气势，但真正三步气势不等于王林已实得修为；此限制正文已承担，不能仅靠注兜底。
- P32：允许处字取压力扩散显出的时间触发；空间落处读法仍有成立余地，不裁处必为出。
- P44：允许将第二资格接到反复轰门；确实牺牲却的逆接。yet不必然等于作者判其鲁莽，这条竞争不得被P的评价推断排掉。

不修改中文、命名主根或完整注；不把本C扩展为四词全书替换规则。P47另案独立，本C不预签它；同章其他段/后章不因此连带获得接受。

## 直接对象与版本核实

正式前缀 `data/editorial/m5/local-20261031/v11-1604-1611/`。已完整实际阅读：

|原件|字节|SHA-256|
|---|---:|---|
|`local-surfaces-06/producer/1610-four-surfaces-P.md`|15217|`7E7D5B97D235DCC6D6AB5235BE8D37917B9048B88334B2956B40DA215DF106BA`|
|`local-surfaces-06/producer/carriers.jsonl`|2931|`63AFB1C6AB2F54EF9C9E44777EB93EB3F10AE28A9CE2AD19D6CA72A3CE7474E5`|

以上长度/锁实算与交办一致；逐载体`en`/`notes`再独立UTF-8计数、哈希，全与P记载一致。完整对象保留于上述唯一carrier，不在本稿再造一份英文镜像：

|源锚|正文B/SHA-256|必注B/SHA-256|
|---|---|---|
|P0001|353 / `BB7A5BAE73EC56A2515FA8F2E25457CD7D451A71AAAA28189679692DC43CD50B`|287 / `43C2EC1D11CD276E208CD56F1003F4130FFE2A54939211A5E8DA3DE38E7D7542`|
|P0021|156 / `6CE7ED005B27AC20048F97ACA761D7279CBFD80EBB3FD0D87A9DC5BEAEC0C5C6`|227 / `9587FA89FBDC9A83E018CCCB0FE8E9094CC8DCFB49E850498236425FD6E803C3`|
|P0032|301 / `7B745574A69ECA8BF8651D20261E9DD8286E989BA12D466CEF4190033F8AFA5E`|224 / `E29752BFACB855F35CD3AFE1E56D53B2F8B02C39D38681ABE14BB57B28B2B3EB`|
|P0044|383 / `F6BC7E0CEE2D96E993DC1B9EBE8F34907CAD7774DF2CE8108622A4F01D95C0CF`|272 / `7B4EC30145AC5C1C7EBABB39798B6DAA4CDE30F5FDE0E993F2C8CF76682B3508`|

准源 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；units原件 `data/source/history/source-units-8E0A7047DCB2.jsonl` 1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`，两锁本人实算。SU1610实际显示第1620章《雷门一开惊人鸣》，60段，unit critical `99451894A9EC183B19374F94963E516763D6EF46B603B368F2FC0948A83F64FB`。

本人实际读源范围为P1–6、18–23、28–34、40–50；不是声称通读60段。四锚source_line分别99040、99060、99071、99083，critical分别`E73D972746457013C55361230B2CD62635346746EE76DA676D00FF28B461AB09`、`476B4CD15ABE92430BB89FF0225BBED92B09D2C27DA3A476FD06A834CD317616`、`BFB2EFF8878B02218CBA7BE98644789774FAB29AC35CA538648C884B593E5765`、`367B8B676357178628F9573F76B25A90696D24DF34B46E9E2A73C6ED6BBD87E1`，与carrier一致，四锚patch_ids均空。旧P的1609及全章双核读责不转署本C。

## 必要准根：实际读入与继承边界

下列均以`data/nomenclature/batches/attempts/`为共同前缀；current producer读取通过各自 `.producer.reading.json` 所明指的Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 原字节，调用标准 `scripts/judgment_references.py:read_judgment_view` 验证完整展开等于锁定原件，再读本案必要完整条目。展示时机械source_key_sha256s数组未铺进上下文，不据其数量判文学；无跳过文学字段。一次聚合显示截断的1055候选和1120头部、PLACES129候选均另行补读。未遍历无关全包或全史。

1. FORMATIONS current `M3-N2N4-20261011-FORMATIONS.cultural-20261022` item27/NOM897完整记录，P 1382977 B/`4B966005B42AFFB5C3AA978A81526D11F53FECA07288B95F30979192F8F0602B`；同stem `-counter/counter-review.json`和`-adjudication/adjudication.json`的897完整项，C `C7F72F51E03A47C775DB053CB7908921D29B1E80BA7F8B69839E1917C92AB019`，A `2AA405828C394150451AD3754369D95A66C30424BA7D554526FAF7D812BFD409`。另实读旧`M3-formations-20261007-complete/adjudication.md`全文、producer-handoff关于897阶段/短形的段落、counter-review R1及item-review897/form013。Great有“大”；局部破口不等终毁；1502异字和1508战争不能推广到本处。
2. 0079 current `M3-N2N4-20261011-0079.cultural-20261022` item51/55/87即1055空涅、1120空门、2974第三步的完整有效条目及对应C/A项；P 2480558 B/`A8FB247C0A65C171992640A70AF2271A1B2372702AF3D19B1AFFDF54E43A088B`，C 29314 B/`B0D8EC64301C8052D90C766EBD696B501769D27E0D56C05760F43D7B4B02DC56`，A 70502 B/`485A43C101921E58CCE3E09941E9F477160824601B32E34DE677650C840C7203`。旧`M3-N2N4-0079-20261011-remaining/adjudication.md`全文实际读，锁`66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC`。Third-Step cultivator属已裁人物构式，门与境非一物；现1055明确1610–11先气势/潜能、1612后实吸收，不能把旧Void形式或早已晋阶倒灌。
3. PLACES current item120/NOM930与129/NOM1006完整记录和C/A对应项。P 5476192 B/`2B5F8B7C89F4FDCD027ABCC1C99642CD795CEB5C74C3AD76EB6A167C2D5DDDCD`，C 93187 B/`B3A7FFB171DF74CD1463E5AA26AC5072F4BC0B59396096AE2E93DF5ABC387FC8`，A 258349 B/`08F7F6E7EA0B4FA00451AD6FDBAD33327E58A9F2DCD24119BE523A776787E8BA`。条目保留W569/AY125完整原P行已实际读；另读`M3-places-20261011-delegated-final/adjudication.md`责任/优先序及A01–A05、item-form-adjudication930/1006/FORM20。Cloud Sea短名在星域语境成立，不误作水妖郡局地；Outer/Inner对举适用，Primordial Starfield不是单星，也不把界内四域吞入其内部。
4. WANGLIN `M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018` item10/NOM1204完整P及C/A项（连所内嵌有效旧C/A完整项）实际读。P 408379 B/`C9E7D5B878D13866AC2AE0090700EE3B596586063D06AD5E1E29BEFEBDF82D6B`，C 121587 B/`65BFF78AFFE59EAC7EA0346334F48F501BAFEBDEC54AD7549B84D61BCD85B364`，A 108504 B/`B045A0D8838E541570D4139D74DE22CC5ED6F429BE07E590D95D5C5798A4297E`。旧`M3-wanglin-20261007-complete/adjudication.md`全文及counter-review1204实读。Sealed-Realm Venerable保封界职责，不是另立境阶；当前1610声明身份不借后期放弃回改，也不签永久现职。
5. 六Origins非本次重命名：实读`M3-abilities-20261007-complete/producer-continuation.md`L1901–2180对应完整判断、counter-use-review本源及该两组、counter-item-review1060/61/62/1076，旧A全文；A `EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD`。当前ABILITIES对应C/A项接续此边；本C不声称新读六源全书实际用例。本段只用已明六源的类称，full attainment不能变“全已融合”，源P46恰说想融合。

以上是必要名称/用法接口实际消费，不把旧准根的接受变成本四完整新句已有A。文化词根与外部来源限度继承其旧有效责任；本C无新增外部宗教/历史断言、无新外访，不把P或旧A的访问记成本人。

## C1｜P1：条件与时序、裂口与传播

**建议支持原353 B正文+287 B注。** 源开头的“界内界外”在英文被收入between the Inner and Outer Realms，读者未失两域关系；完整大阵→难互通→如今裂口→王林召唤传出是本段清楚的因果骨架。大阵是曾经完整，不是英文宣称它现在完整又同时全毁。Outer Realm作撕裂施事保源的集体转喻，不添某新人物名。

“若在做往昔”有真实条件性。与P不同，我不认为“If this had been in former days”必须使昔日完整大阵本身变成虚构：它可以只是把当下事件放入往日条件的反事实设问，实际往日依然可真。因此，P所言把过去置反事实范围只能说明叙述观察点不同，不能排除这个备选。选择In former days仍可支持，是因后半明确“但在此时/已然/如此一来”，且被比较的正是同一阵的旧阻隔与今缺口；直接昔今更利于以长啸跨界开启本章。它略增加历史陈述的确定性，丢若的设想步态，也不保做的动作可能；这些是许可的局部解释成本，而非本C宣称原若/做无义。

“从给云海的缺口”里，P2/P4明确雷奔云海裂口、再由其冲入界内。与本段召唤从内向外相反但同接口，故breach in the Cloud Sea是合理定位，不凭给字造赠与裂口或单向通往云海的目的地。in比原含混串更定地点，不能称原文已具英语介词。through保穿裂口传播，into保到界外；原无声召唤与后文轰鸣并不冲突，不能据后文雷响删soundless。

singular可指特别/不寻常，不必等于唯一一次；这里修饰summons，与soundless构成奇异召唤，不增加次数制度。long cry保长啸，不拟电磁或心灵传音机制。完整正文在三句中保源因果，未拿流畅性吞地域、施事或当前时刻。

整注把两个原串都完整亮出，明确舍做/给，未声称“已校正错字”。它没有逐词释若，故不会向英语单语读者完整展示条件竞争；收益是使不整来源和解释读法可见，而不是一注抵消全部语义损失。我接受此整注作为本处必带的一部分，不要求把P研究中的所有备选灌成更长读者注，也不同意删注后沿本C无条件发布正文。

## C2｜P21：人物类别与真实气势，不是已成修为

**建议支持原156 B正文+227 B注。** P20“修为暴增”到P21“并非…实质修为”、P22“若想…只要吸收…可以”的先扬后辨必须连着读；不先替P20改圆。本段第一句Yet/not actual cultivation明确撤销对实修的误认。后面的aura of a true Third-Step cultivator说明该气势确达何种类别，不把he与cultivator作直接同位语。因而正文自身已经挡住“王林现在实际晋阶”，注只是额外明确，不是正文先误断再让注撤回。

修饰的装点/修饰义在现字层真实存在，“bearing the marks of…”也能给出表征而非人称，不能因正文讨论修炼便宣布修饰只能错写修士。主选的收益是“真正的第三步，空涅初期…的气势”的所属结构自然且气势真切；代价是直接增出cultivator类别并损饰义。adorned with可能引出外加装饰甚至虚包装，但并不必然虚假；本C不凭该联想排死备选。当地气势能随吸收成为实修而尚未吸收，使类别化的“那种修士之气势”比美化表象更切上下文。

at the early stage of the Emptiness-Nirvana Realm保初期和现行境名，未把第三步当第五境、未吞第三步的宏观层级。true修饰类别气势的本真，不等无条件真实成就。现在时was承叙述视角；注has yet attained不预言未来必成。

注对修饰/修士的文字差异和cultivator局部取义都明说，不写“原本应该是”。它长于原短解释，减弱源一声叹号的迫切，但仍保短正文反转及叹号。整对象可接受；不把修饰→cultivator提升成通用替字规则。

## C3｜P32：时间触发的选择与空间竞争

**建议支持原301 B正文+224 B注。** 首段扫袖、漩涡急转、威压比先前强数倍、从内扩散、星空裂响，各动作与强度均在；without restraint并未译作已把所有门力永久排空。left by the shattered gate弱于所化的直接转化措辞，却保门碎后形成该漩涡的结果关系，不另外创造一个此前独立的旋涡。

“这威压一处”可沿处的地点义读成威压所到之处、压力所在之处开裂。它与上文扩散有良好空间衔接，不以词序不整即可排除。主选As that pressure emerged选择显出时即触发的连贯动作，支持来自前文明确“扩散出来”和后文“便”；它不保压力触及每一处的分布关系。相比“at one point”，没有无依据指定唯一压力点；相比“under that pressure”，更保骤起但也更接近出义。这里判的是完整动作链的可取解释，不判原字已经等同出。

sky itself was breaking apart令裂声不被误作只有声音，原“星空…直接出现碎裂”支持实际空间破裂；进行时并未说整个宇宙已彻底毁灭。cracking sounds压缩咔咔的拟声形状但保听觉与破裂因果。句间重提pressure保持所指明确，非为避重改成不同能量实体。

整注完整揭“一处”并释place/emerge，直说读为从漩涡扩散的发生，不称校字。时间化的损失不能由注神奇追回，却已被公开，现场动作支持足以承担；保原注、不同锚不自动套用。

## C4｜P44：三重宣告、资格平行与逆接损失

**建议支持原383 B正文+272 B注。** He was Wang Lin / He was the Sealed-Realm Venerable / He was a man whose six Origins…三击分句再接no one in all the ages，既保身份宣告和自信来源，也没有把旁白强断弱化成“他以为”。原六道本源大成与P46欲融合不同，full attainment不应被安装说明再概括成已全融；本句英文没有那一新增结果。

“有资格去自信，有资格，却做…”若保yet，可说既有资格却仍去做前人未敢之事；有资格不必取消危险或意外。P担心yet带“鲁莽越界评价”不是必然：转折也可只突出超常行动，不对勇气作负面评判。所以本C保留该强备选，不以它“会谴责王林”来排除。

主选every right…every right to attempt让第二资格明确以轰门为范围，合三重身份→从未有人如此→足以自信和施行的上升节奏；P45“不故意如此”及P46需更多门力说明行为必要性，增加这种读法的支持，却不证明却无义。英文比原更顺理成章，丢了却所能产生的意外逆接。本处这项损失可以接受，条件是A确实裁原完整正文连注，不把它降为标点整理或去/却的校勘事实。

attempt不保证每次轰门成功，again and again保连续反复，不把本段已做次数精确化为六座；前文第二门显现和后文继续出手均相容。every right在此是有底气/足以担当，不是法律资格；寒光用icy light仍为眼中意象，未加激光攻击。段落多短句使誓态更硬，长尾再收束到反复碎门，保源蓄力而不扩写外界赞美。

整注明确引有资格，却做、承认不复现yet并标interpretive choice，正对应此案关键损失。它不能成为任何转折都可删的免责条款；本句由整段内证承担，注只使读法透明。不可把注删去而仍称沿用本C整对象。

## 交接与未决

已完成：两直接输入的全读/锁核，四完整正文与注双语核，必要源邻段及上述准根实际阅读、各项独立处分。未发现需新中文patch、主根变更或P强制返修的具体阻塞。

仍待：root将本C原字节放拟正式地址、本C本人cmp冻结；其后另一真实A对四原完整联合对象及本C的收窄理由作独立处分。A若不接受某一项，只持该项/本章真实依赖，不由本C自动牵连P47或全批。未写正式域、receipt、translation或Git；未用现成英文版，未启动M6/M7。
