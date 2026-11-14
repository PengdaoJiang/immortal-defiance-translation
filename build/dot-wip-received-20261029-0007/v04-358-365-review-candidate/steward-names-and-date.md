# M5 独立 C：360／365 管事显名、Redhair 与“明天六月”

实际 C：`/root/review_v02_bounded_names`。实际 P：`/root/draft_su270_277_scenes`。2026-10-28。本件正式意向：`data/editorial/m5/local-20261028/v04-358-365/local-issues/counter-review/steward-names-and-date.md`。只审下列七个完整载体及姓名、日期两项不可删联合注；不是358—365全章批准，不是最终 A，不改中文、不写正式台账。

## 一、结论与有效版本

**七载体可按有效 P1＋P2、连同原 P 两项完整必注交不同 A；本 C 的两项必要返修已由真实原作者 P2 闭合，无其余必修。** 支持分别保 Chang Dawei／Liu Fulin、四处 Redhair，以及有界日期表达 the coming sixth month。姓名连续性和“明天六月”的源文本问题仍未解决，不能把本件当成中文校订、别名认证或精确日历裁定。

有效原件均在 `data/editorial/m5/local-20261028/v04-358-365/local-issues/producer/`：

- `steward-names-and-date.md`，8482 B，SHA256 `F51EAA23EA4A092D491E8B49EE30FB90ACDCC8B2C9E480740C2C23C37B04E4CD`。本人完整读其论证、七段中英、候选比较及两个完整注。
- `steward-names-and-date-p2.md`，3043 B，SHA256 `56D08BF8F1168323F0FD178092C405DB3011DCCBAE4B467FD1AE1F8D93814C37`。本人完整读并核两个后继载体：365P2仅 `the two men beside him` → `the two beside him`；360P65仅 `there are certainly no few` → `there are certainly more than a few`。其余五载体及两注沿上述原件，不复抄整包。P2中原 P1 的带 `-P1` 标签以其准确字节身份指向上述正式原件，不另造版本。

两项返修不是词头替换检查：365P2源只说身边两人，必要邻接也未在此确定二人性别，撤去 men 才不新增男性；360P65原有“虽说不多，但也绝对不少”的两面说法，more than a few 修复原 no few 的僵硬搭配，保留说话人的强调而不作人数统计。P2完整语句的动作、时间、称呼和条件均未随修辞改动。

## 二、本人实际读取的源与必要接口

源为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。这是本连续审读中已核对生成临界文本的留存源；本次按稳定段 ID 实读，不从 P 的引文反推已读原源。七段均无应用 patch。源行号指原源行，不是 JSONL 行号。

|载体|原源行|源段 SHA256|有效英文所在|
|---|---:|---|---|
|SU-000360-P0052|23017|36A0AC8FDC116FF29D2802D03B297FA28D8AF360F123DACC3D191228904E2A35|P1 同名完整载体|
|SU-000360-P0053|23018|DA4154C86B78CBB169946E916EC3F85926172BE57BD26464A4AA01B4931CC3AC|P1 同名完整载体|
|SU-000360-P0055|23020|988BE65213AD378A116B499D9B4A6CFDF3386E222A37EABABD5B4FC956E84D5A|P1 同名完整载体|
|SU-000360-P0063|23028|BA1AB0892515A035475DEFCAB424C8894CEBB4DC03FD3BB64A7FF67471F03140|P1 同名完整载体|
|SU-000360-P0065|23030|26188BDEC51119C6B150A7803E0F7FF9E6FAD9588E74339A56FD0F22C05C78BA|P2 后继完整英文|
|SU-000365-P0002|23319|EA25E934802BD95FEFA4D875BC4F76A29316AC3770CBFAED8AA28DE1F86B9187|P2 后继完整英文|
|SU-000365-P0003|23320|680EBEF776DC7C35A937F0BC0A2F465D544004A390605EA328A0FC684DCE41D5|P1 同名完整载体|

必要实际邻读包括360P48—68、365P1—8、364P68—79（飞出三人与翌段的两同伴），359P41—45、361P43—48及P56—64、363P16—20及P34—45（冬季、旧年末日、春日与几个月后的大比）。同一轮另包的实际邻读363P21—33、364P1—9及P25—31也提供了这位管事的贪念、行动和死亡回指，支持辨认连续性冲突；这些段不因此成为本件新英文审裁范围。日期不用任意推算年龄或年表填空。

以下未变接口实际读其必要 current P/A 选择与限制，不把术语旧许可当作这七句旧已裁定。下列路径前缀为 `data/nomenclature/batches/attempts/`：

1. Soul-Refining School：`M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.reading.json`（SHA `088D433E8207FB4D9980D3C61DB4848F6E7F05EFEF355FBD90C972A44FA04C95`）`/document/item_records/11` 的必要选择；同 stem `-adjudication/adjudication.json`（SHA `F493DE97C01BD7896F498EB209C224E9F8D8505AB2FF4783E591301F25B6354E`）`/item_adjudications/11`；原 `M3-organizations-20261007-complete/item-opinions.tsv` 第13行（SHA `91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6`）。承接 NOM-000189／ENT-0058 的宗名及不混别项限制。
2. Qingmu：`M3-N2N4-20261011-WANGLIN.final-m2-promotion-20261018.producer.json`（SHA `C9E7D5B878D13866AC2AE0090700EE3B596586063D06AD5E1E29BEFEBDF82D6B`）`/item_records/3` 的选择、姓名结构及理由；相应 `...-adjudication/adjudication.json`（SHA `B045A0D8838E541570D4139D74DE22CC5ED6F429BE07E590D95D5C5798A4297E`）`/item_adjudications/3`。沿完整别号，不拆姓青名木，不使该管事公开王林真名。P所述另一个旧 choices.md 版本不是本人本次另行实读原件，故不冒称读取；当前明确 A 已提供此必要约束。
3. Foundation Establishment：`M3-N2N4-20261011-0079.cultural-20261022.producer.reading.json`（SHA `B59816EC81BBB5354E60A10D539052B3E2A0F6831F914A37E275CDEAEB5CB745`）`/document/item_records/3` 的必要选择；对应 `...-adjudication/adjudication.json`（SHA `485A43C101921E58CCE3E09941E9F477160824601B32E34DE677650C840C7203`）`/item_adjudications/3`。只继承境阶，不重审全部 realm。

以上读取范围不包括无关全表、每条机械链接或全书阴性证明；显示过的超长机制链没有据此宣称全文实读。

## 三、独立命名与文化判断

### 1. 两个显名保留，冲突不能被英文“整理”掉

常大伟和刘福林在当地都处在完整叫名／旁白指认的位置。常＋大伟、刘＋福林作为姓前、双字名后的个人名结构，比 Changdawei／Liufulin 整体拼连更合本处语法与姓名习惯；准用 Chang Dawei、Liu Fulin。但这不是源已经明说“姓常名大伟／姓刘名福林”，更不是家谱发现。Mr. Chang／Mr. Liu会不必要地抹掉双字名并加社交称谓，换成单个统一姓名则直接越过校源权限。

360P52是红发老者喊人，P53是另一个中年男子应答；Chang Dawei不能误认成 Redhair 的实名。365P3明确说刘福林“就是”此前起贪念者，英文应保同一回指，而非把两个不同显名解释为两个管事。另一方面，这句也不足以解决常／刘两名究竟是异名还是笔误。必须让读者／后续工程保有冲突信息，不能只有英文统一的人物表而丢中文问题。

### 2. Redhair 可取，但不靠抹掉真实文化义来论证

本人2026-10-28实际打开教育部《重编国语辞典修订本》[“紅毛”](https://dict.revised.moe.edu.tw/dictView.jsp?ID=86907&la=0&powerMode=0)及[“毛子”](https://dict.revised.moe.edu.tw/dictView.jsp?ID=29312&la=0&powerMode=0)完整词条。前者有旧时荷兰人及扩大至欧洲人的用法；后者除毛发义外也记旧时针对西洋人／俄人的贬称。这是真实背景，不能以小说虚构便说这些文化义不存在，也不能反过来据词典把本段老者定成欧洲人或俄人。

本地选择依靠正面的指称证据：邻源先描红发老者，中年男子以随便熟稔口气回应，他又笑着回话并有来往邀约；四处所指都可由刚描出的发色识别。Redhair保这一可见特征和可反复呼喊的外号感，既不硬译成族称，也不译“红毛孩子”。Redhead同样是可理解的自然备选，但在本四处的名式呼称中，Redhair没有必须换掉的语感或语义问题；Hongmaozi会隐藏即时可见的颜色联结。此取舍没有认证作者直接借某个历史典故，没有最早出处结论，也不是全书一切“红毛”只能如此翻译。

P65短称“红毛”与前三处“红毛子”同声源、同人回指；沿 Redhair 不另造角色。普通叙述“红发老者”仍可保描述，不强迫全章升级为专名。懒洋洋／懒散的口气与侧眼动作保留了熟人之间的随意，不能把 Redhair 解释为恭敬正式头衔。

### 3. 日期是带不可删注的有界推读，不是校勘结论

“明天六月”本身的日／月搭接不协调。实际邻源的冬季、入宗后一月、旧年最后一天、春意初生与“几个月后的大比”，能支持未来一个六月的比赛，而不能唯一锁定源字应改“年”。the coming sixth month保将来与月序，是较克制的正文平整；它确实不再逐词显示 tomorrow，此损失必须正面保留在联合注里。

“Tomorrow, in the sixth month”若无解释，会把明显源问题转化成英语似乎精确的日历陈述；“next year, in the sixth month”会多做字级修复裁定；June又无证引入地球公历月份名称。P当前正文加原完整注优于这三种无注替换。本 C 只支持此有界方案，不声称它在所有文本处理政策下都是唯一解；更不能从旁白多个时段反推一个已定历法年份。后续采用不得只抽走顺滑的 coming sixth month，而丢掉源串与未决说明。

## 四、逐完整载体处分

- **360P52：支持。** He的指称由刚落地的老者清楚给出；landed→called out保持先落下后呼名，不把呼名者和被喊出的中年人合并。Chang Dawei仅记录当前显名。
- **360P53：支持。** “Coming, Redhair. What's all the shouting?”把应声与随便反问接在一起，没有编造争吵；声先从房舍传出、随后人物走出次序保留。A languid voice及多年未梳洗般的乱发比喻保留懒散外观，不断言真实多年未洗；middle-aged man不误成“子”所指少年。
- **360P55：支持。** yawn、sidelong glance和he drawled各有源动作／口气支撑。Wang Lin behind the old man保持跟随方位；“If you say so ... how could I refuse?”是原反问式应允，未加效忠、上下级身份或真正不能拒绝的强制。
- **360P63：支持。** 完整单句的问物和受物者不变。“What did you give Redhair?”不预断是钱、贿赂或真实交换条件；前后疑问链足以识别本段说者为中年管事，不新增声源标签。
- **360P65：仅以 P2＋日期整注支持。** may have reached在此是让步式承认已有筑基，不是否认其修为；not all that many／certainly more than a few保原数量两面而不量化。Qingmu、境阶、宗名沿准根。比赛定位仅为带注的将来第六月；“If you're capable enough ... might”保若有本事／说不定，不能承诺转入内门或把outer／inner／core三者抹平。结尾摇头入房的人仍是说话管事。没有因修英语搭配而删去整段其余条件。
- **365P2：仅以 P2＋姓名整注支持。** Where is仍是呼问所在；long wait、without an answer、frowned与随后飞入山峰连续，未解释无回应的原因，更未把旁白所知死亡说给老人。the two beside him保确切两位同伴，但不赋性别。飞入the mountain是在这座山峰场景内的自然表述，不虚构洞口、地下穿越或新目的地。
- **365P3：支持并与姓名整注不可拆。** “was the middle-aged man who had earlier grown greedy”保旁白明确回指和此前贪念，不改成另一位中年人；greedy不扩展成另一种恶行或新长期品格史。这句的明确同一性与P52不同显名并存，正是必须留注而不能静校之处。

## 五、联合条件、未决与交付边界

以下不是另拟较短摘要，而是原 P 两个完整联合注；正文采用时必须保留其完整限制，不把英文正文单独放行：

> SU-000360-P0052原显名为“常大伟”，随后P53中年男子应声出屋；SU-000365-P0002原显名为“刘福林”，P3又明说他是此前起贪念的中年男子。本文分别保Chang Dawei／Liu Fulin及各自回指，不把此差异裁成已证别名、两人或应改哪字。该姓名连续性问题仍留作源文本限制，中文未改。

> SU-000360-P0065原文为“明天六月”。英文the coming sixth month依据邻近冬季、其后旧年最后一日及春季“几个月后的大比”作有界前瞻表达，不等于原文已经校为“明年六月”，也不保有tomorrow逐词含义；具体日历年份和哪一字有误未裁。中文原样保留，本注不得从该段采用中删除。

本 C 新判断是七段英语及其联合注的上述有界支持、两项真实返修的闭合，以及红毛历史文化背景在当前场景的限用；未变旧称名仅承接明确原件。没有证明全史无别名旧案，没有消掉未决源字，也没有把本件提升成全章／全书人物、历法或民族判断。本人只将此准确候选交唯一正式写入者；正式域准确字节须经本人核验后冻结，再由真正不同 A 独立处置。
