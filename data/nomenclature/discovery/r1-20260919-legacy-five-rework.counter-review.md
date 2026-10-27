# R1：五条旧 N1 返工新稿的独立反审

- counter-reviewer：`/root/r1_n0_530_541_counter`；实际 canonical task_id，不另造审读者身份。
- producer：`/root/r1_v06_rework_producer`；后续 adjudicator：`/root`。本稿不代行裁定。
- context_policy：`full-context`。保有此前其他范围反审及旧十二条裁定的历史，不是新建盲审，不声称隔离。本次没有继承生产者会话；直接审查其已锁定的新输出。此前十二条裁定不含这五条；root 的旧十七条反审是本次待验证的异议输入，不是本稿结论的替代品。
- 日期／本地证据访问日期：2026-09-19。小说证据源：`SRC-LOCAL-CRITICAL`。
- 结论：五条完整 N1 `revised_record` **5/5 ready-for-adjudication**；相应 `items_notes_delta.revised_notes` **5/5 ready-for-adjudication**；中文姓名提案 **2/2 ready-for-adjudication**；双子本书义 successor **1/1 ready-for-adjudication**。本轮没有要求返工的字段。
- 仅表示这些锁定提案可以交第三任务裁定，不表示正式 subject 已成立、receipt 已签收、全批 accepted 或任何 gate 已通过。NOM-003009 仍只在关联待核队列，未获同人、别名或合并认可。

## 1. 受审对象与锁

下列文件及记录均按当前字节／仓库 canonical payload 算法复核。本稿只新增这一反审文件，没有覆盖生产稿或历史论证。

| 对象 | SHA-256 |
| --- | --- |
| `r1-20260919-legacy-five-rework.producer.md` 文件 | `B4630B9F1CC2332FD0380A542F4B271AE761EBC72E64DBF7CB7AF2C83EC406B5` |
| 同前缀 `.producer.json` 文件 | `692F1CF1FC489BBD4114518B5C37F7AD4CF63E2F05CEE691621DEEBAA4B52F40` |
| JSON `payload` canonical | `1D40F892BEE8A6834E6A06BD9E6CEA490C5955D7589C524F1BECB219B68BCC6E` |
| JSON `input_manifest` canonical | `02166E852AEBC37E31CAFC50EFDD202AA71824BB0FB29B263EA397268A2913BD` |
| 五条新 N1 `revised_record` 按提案顺序组成的数组 canonical | `D728BB9582B9609AEE543EACF3115D50974063399AD19A6394C0BE6A93A2DB59` |
| 上游 `r1-20260919-legacy-seventeen.counter-review.md` 文件 | `D462D278D988453220F7918FBCCD54D7C218213BFC76862B678DEC8659DD5399` |
| 上游 `m2-n1-final-producer-literary-ledger.jsonl` 文件 | `E64BF1F2423844B1D038F3DC4167D4D2675EEDB7DC5A0E44C4478BA118DF1E98` |

以上文件均在 `data/nomenclature/discovery/`。上游旧反审全文已在紧邻的前一有界任务完整阅读，本次复核其五条异议、旧五条文学记录与锁定旧包记录，再检查新稿是否真的纠正了事实和推理。旧记录只是错误来源及可继承部分的历史，不冒充新稿的接受链。

| 本次局部 proposal key／既有批次 | 旧文学 ledger record canonical | 新 N1 record canonical |
| --- | --- | --- |
| `LEGACY5-000876`／M2-N1-0044 | `7546C3BE7884D13D4D8BC5886BDD9408A30CE0D0A4847D60CC4033BFE5463FB0` | `FB45577648AF0198718EDD2199A47291C470DF8A60BAB6448C1D263F8DBB8B72` |
| `LEGACY5-001142`／M2-N1-0058 | `34B4D55A0E14EE0D6E4537F0DCA2CA8A29493165E7429507A3A3AA8B31B13FD1` | `C10821EA1D19FC4F6E1BA14428A0AE40E6CD0302D680CDC859C373AA9C9B6A45` |
| `LEGACY5-001384`／M2-N1-0070 | `16EA6C68BCEE97AB58853375CAC12901E8AC99CE4E578359BC6CADC91873E272` | `2066BCC2C1AF0E027385A250B082CBE6BF86F4375B1137B1814376881F94B68A` |
| `LEGACY5-001447`／M2-N1-0073 | `6B4B93F3C77761BB4CDD1894D0309C5F3AA33DA698FAD53B8CFFCA6B59F878E7` | `F5DAC1F18F98D38B612A668AE59A2D0DD216E82DE3325AAD5D0EF57ADF304D8D` |
| `LEGACY5-001481`／M2-N1-0074 | `C304FACE51D80046B236FFE860121F8B83A8A07511A0F527D68A7276C11E8CAD` | `39838F8959DAA2BB940FB5A8FABF5036A4ABBA5C384A68A8B6BB30E4FB86FAED` |

新 N1 位于 JSON `payload.n1_replacements`；这里的 record hash 不是改动后正式生产包的 `item_subject_sha256`。旧包 full record、历史 subject、原 items 行和关联 M2 行集的锁均仍由上述输入清单封存，不可把旧 subject 带到新包。

## 2. 实读边界与源锁

本轮实际展示并阅读的是当前 critical 的 **408 个不重复正文段，另 2 个题名**，不是照抄生产者的 397 段阅读量。两个完整单元为 SU-001997 的 56 段、SU-002032 的 57 段。其余按下述窗口及骗道命中逐段读；没有声称通读全书或全部“双子大天尊”“宋致”命中。

下表中 `976:P16–24` 等统一展开为 `SU-000976-P0016–P0024`，不以纸面章号替换稳定源 ID。

| 条目 | 实读正文范围 | 去重段数 |
| --- | --- | ---: |
| 尸卫 | 976:P16–24 | 9 |
| 骗道 | 1380:P29–45；1933:P37–48；1934:P28–37；1935:P12–26；1939:P45–56；1940:P1–14；2069:P51–57；再加下列全部 48 个“骗道”命中段 | 115 |
| 双子大天尊及限量关联 | 1532:P3–8；1908:P15–22；1912:P22–31；1982:P43–54；1985:P20–42；1991:P10–17；2039:P16–21、P30；2057:P37–44、P52；2073:P49–51；2075:P38 | 87 |
| 宋致 | 1996:P45–63；1997:P1–56；2014:P23–32；2032:P1–57；2033:P1–11、P43–44；2045:P33–39；2075:P53–63 | 173 |
| 王石 | 2058:P38–61 | 24 |

骗道 48 个正文命中逐段实读清单：1380:P33、42、44；1381:P5、8、15、44；1415:P29；1417:P14；1530:P50；1599:P25、37；1603:P6；1604:P15；1623:P36–40；1667:P16；1916:P4；1931:P14；1932:P55–56；1933:P4、6、37、41、43–44、46–48；1934:P1、9、21、31–32、35；1935:P14、17、19、42；1939:P52–53；1940:P10；1992:P23；2069:P55。另读 `SU-001380#heading`、`SU-001996#heading`。408 段 ID 排序数组的 canonical hash 为 `E762F0E95A5088C6FD582F6C11443A14E4FB107912C0B935E899C2D094B9109E`；这只是阅读范围校验，不是文学通过证明。

| 中文源／规则输入 | 文件 SHA-256 |
| --- | --- |
| `仙逆.txt`（只读基线） | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| `build/zh-critical.txt` | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| `build/manifests/paragraphs.jsonl` | `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C` |
| `build/manifests/source-units.jsonl` | `49FD153FA8C0647812DC5FE9B2306990DAD344F9F32B5DA8DAD8A2C6831455AE` |
| `data/editorial/patches.json` | `D12ACAF61DE97180FD5F20DA21E71BAD45176F95C025B7D6D05B23EE68312FBE` |
| `AGENTS.md` | `1C8D9751F271246599209BAAAA296D7B91587C703DC548882500949A85947DA4` |
| `docs/editorial/codex-governance.md` | `6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242` |
| `docs/workflow/route-revision-20260919.md` | `3F74A9FA42EA9517182B0B7467465B0404CBCF0E9C08AA5A73F1F07C732139F5` |
| `data/governance/schema.md` | `B4ACD1D60C2894F486653622486276CF27E973E7D3BE1BCF7FC5BF57E4F82440` |
| `data/nomenclature/schema.md` | `3986359D71B47A58E52297E5F009717E61EA768500C394F596AB7B24280C0AC6` |

治理、路线及 AGENTS 已完整阅读；本次另完整读两份 schema，以核实 C 类条目的局部小说义处置和新旧责任边界。没有访问外部英译、平台目录、英语候选或外部源流材料。

## 3. 逐项挑战与结论

### NOM-000876 尸卫 — ready-for-adjudication

我检验的不只是“材料灭绝”四字，而是它与后续炼化女尸动作能否同时成立。976:P19 先引玉简之术，随后把不能炼成直接系于找不到材料；P20–24 的复杂控制、处理女尸及银色印记，是实际施用控制法的结果。后文有“炼化”动作，仍不足以推翻 P19 的“炼不出”，不能由动作词相似补成已经完成完整尸卫炼法。因此新稿把术名、产物同称与当场借用控制法三者分开，有必要且有据。

旧异议“缺材不是失传”成立；新稿进一步撤去“只懂控制”的知识量断言，也不是过度让步。P19 的无痛、可崩溃护主可以保留，所需材料名单、全流程、全部能力却没有在该段穷尽。新 `novel_sense`、`counterexamples`、`uncertainty_confidence` 及 notes 均守住这一界线，没有把读者所知不全改写成世界内知识失传。**完整 N1 与 notes 各 ready-for-adjudication。**

有据余疑：眼前女尸不据此另获“完整尸卫成品”身份；材料清单和未展示的操作仍不补写。这不是要求生产者编出缺失事实的返工项。

### NOM-001142 骗道 — ready-for-adjudication

我先把早论、修为自认、被揭破、转世扩说和实际效用分别检查。1380:P32 的确以“别人→自己→再别人”回环，P34–37 另有自欺失真的危险；P42–44 的三千之外说带条件。1933:P37 王林曾判断其第二步大成，但 P44–46 木牌之事又揭破自欺；1934:P31–32 保留“曾以为圆满”与真正经历轮回后重新理解的距离。这些前后不能用一张恒定的能力等级表消平。

新稿没有只恢复早期三层而忽略后文。1935:P14 已把天地、轮回、岁月相信放进第二步，P19–20 的第三步“别人”又包容这些对象；P17–18 仍写欲成为三千之一。两层对象相叠是文本事实，不应为求整齐把“天地也信”机械移作唯一第三层，亦不能固定成已被三千大道排除。

另作反向挑战：既然刘金彪会夸口，是否可以把所有效用都降为喜剧？不能。1939:P52 是他的解释，P53 是王林的理解，P54 是王林实际过关；1940:P10 再明称王林以骗道之术避检。更早的 1381:P44、1415:P29 和 1599–1604、1623:P36–40 也不能忽略；梦道学习、借用和局部“化作”的叙事，不自动等于词条身份合并。新稿没有否认这些效果，也没有从个别成功推出无条件欺骗天地的普遍终极能力。2069:P55 仍“追寻”终极，保留未竟状态恰当。**完整 N1 与 notes 各 ready-for-adjudication。**

有据余疑：刘金彪的广泛理论仍有自述性质；大道正式目录、终极完成度与完全不重叠的第二／第三步定义均未获本稿认证。新稿明确保留这些边界，不必为消灭余疑另造体系。

### NOM-001384 双子大天尊 — ready-for-adjudication

1908:P17–22 的五大天尊介绍把它放在一席尊号中，不是两个无关大天尊的合并。1912:P27 的转生魂裂和“此生再无法恢复”出自赤发老者；我不把人物当时的断言当作能排除后续发展的全知规则。

决定性的时序反证是 1982:P44–49：两女孩借紫阳化为一女时，仙祖双目尚在对手的攻击中发挥作用。因此祖眼绝非第一次合体的先决条件。1985:P24 明示一女本体，P38 的新方案是在现有消耗固定紫阳的方式之外，求扭转意外、随时分合；1991:P14 是入关融眼及出关时“将”有的效果，不能拿未来句充作完成验收。2039:P19 的“齐齐飞出”保留复数动作，2057:P41 又明确两女孩如今融合为女子；2073:P49 当场用单数，也没有“此后永久不分”的保证。新稿的形态连续与阶段区别成立。

我也检验“转生魂裂”是否被过度当作名称的原始命名因果。当前 `morphology` 可以解释本书当前成对形态，`morphology_rationale` 及本书义没有宣称这尊号必在事故之后才被创造；不能再向外推原始取号年代。普通血缘双胞胎、两席大天尊和合体后第三个人，均缺乏本次证据。

**完整 N1、notes 及 `LEGACY5-ORIGIN-TWINS` 各 ready-for-adjudication。** 该 successor 以 `claim_type=novel-sense`、`lineage=uncertain` 修正旧 ZHOR-005511 的“双生”歧义，既补祖眼时序，也没有冒称外部词源认证。

关联余疑单独保留：1532:P3–8 中疯子说的是“双子仙尊”，现已由 NOM-003009 覆盖；单凭 P5 不能在本次将两称并项或更改完整称号首见。`LEGACY5-QUEUE-TWIN-TITLES` 的 queued-not-proposed-for-merge 边界合理，但“队列可保留”不等于身份关系获准。

### NOM-001447 宋致 — ready-for-adjudication

选妃施事以完整前后关系判定：1996:P46 是烨海奉皇命，P50 是选女行程，P60–61 是计都命请宋致随团，P62–63 王林才注视；1997:P9 尚允诺落选送回，P10–11 是她接令随行，P15 还有不愿被选中的心理。这组顺序同时否定“王林选中”和“随团便已封妃”，新稿并未只是替换一个人名。

姓界方面，1997:P6 自报宋致、P7 直接问姓宋、P8 计都确认宋家远支，强于惯常汉式切词推测。P5 的名字／“精致如画”照应可以记为叙述效果，不能据此认定父母以精致为取名意图。新 N1 和中文姓名提案在这里都没有越界。

我另检验“独立主体”“无损回城”是否掩盖她承魂时受过的损害。2014:P28 已辨明不是婉儿本人；2032:P20、26 是宋致意识到对方所见为另一魂，P29 是不稳的身魂，P35–37 的死亡恐惧是人物推想，不是死亡事实。P53、56 以及 2033:P4–6 则区分先前融合导致的记忆错乱、强行抽魂会致死的反事实和缓慢分离所保全的生机。新稿明确承认记忆损害，因此“无损回城”应读作这次分魂保全她的结果，并未声称整段经历毫无伤害。2033:P7–10、2045:P35–36 是后续守护，2075:P58–59 是衰老寿限；不能倒灌为初场选妃的施事，更不能把宋致并成婉儿。2045 附近另现宋玉也不构成同名同人的许可。

**完整 N1、notes 及 `LEGACY5-NAME-SONG-ZHI` 各 ready-for-adjudication。** 姓名提案把 1996 的全名、1997 的姓界／支系、后来承魂和分离分别披露，证据先后正确。历史 NAME-000317 已是失效行，不应通过本次“新增中文证据”把旧英语命名意见一并复活。

有据余疑：具体父母、近支家谱和取名者仍无本次明证；不因此降低已经有直接问答证据的宋／致结构。

### NOM-001481 王石 — ready-for-adjudication

2058:P41 的“石头的石”在叙述层，不是人物自我介绍；P42 的孤儿、不知父母与 P55–56 的问名／本人自取并不冲突。我据连续问答确认旧稿“父母为何这样取名未说明”的前提错误，而非仅把置信度调低。自觉应姓王提供自选姓界，不提供生父母王姓的血缘证明。

P58 的背影相合还处在王林辨认过程，P60 点额、P61 跪称“十三拜见师尊”才完成前世身份的明揭。新稿同时有概括人物关系和分时披露约束，不要求首次出名便揭破十三。P38–39 的性情与行动即便可令人联想“坚硬”，也没有把它升格成石字命名动机的权利。新记录及姓名提案均拒绝这一推导。

**完整 N1、notes 及 `LEGACY5-NAME-WANG-SHI` 各 ready-for-adjudication。** “由老道养大”与孤儿被拾入宗门长大相合，不改写其生父母身份；真正未解的是“石”的具体命名用意。NAME-000329 只保留为历史参考，不覆盖或复活旧行。

## 4. 附带字段逐一锁定

五个 notes 的语义已经分别对照上述源文，不是因为程序只改了一个字段便自动通过。内存候选 items 行的机械差异确实各限于 `notes`，既有 NOM、batch、owner、kind、首见与 context 未变；这也不表示候选行中的其他历史状态字段被本稿重新接受。

| 受审 notes delta | 仅改 notes 后候选 items 整行 canonical SHA-256 | 结论 |
| --- | --- | --- |
| NOM-000876 | `7BEC9B588EF955AA2D43EB93EDEA9BD41D40540E3E35FB5B70E346A97721FAA6` | ready-for-adjudication |
| NOM-001142 | `14F7A3EA7F0B07BBF96C17C503F4BE336D115D2C5137AD445FF36AD4642619D4` | ready-for-adjudication |
| NOM-001384 | `C0A740E2FD60CB12380EEB13CCC2039945DE5ADBCE0284E3F91EAEB7D5782BFB` | ready-for-adjudication |
| NOM-001447 | `84EC74D4BF2559F5AF747F9B5F60EF8D10E823EDC7449312A18955FCCBFB2A47` | ready-for-adjudication |
| NOM-001481 | `CA6AEE3809F3D4A147802C8AB76DDD6F927FD4D819891CDCA1718C60EDCCF87E` | ready-for-adjudication |

| 局部 successor／姓名 key | 新 `revised_record` canonical SHA-256 | 锁定历史行 canonical SHA-256 |
| --- | --- | --- |
| `LEGACY5-NAME-SONG-ZHI` | `7330C8AFFECB1E234EE11ED12CD16FCB95BA67AA1B1521E84AD5A0C317705A44` | NAME-000317：`3AD2DB0136BF0430860C857164E792D7B45CCB5B2D82DFF11B6BFEBE217553CA` |
| `LEGACY5-NAME-WANG-SHI` | `59C48BB3DF0B4AEA4DB69946ADEDB134D6EF921B0D503BB78A452F9BE63D5872` | NAME-000329：`6F25B6F20A84DAB9C00F72C6DA2B3A0BD4917F5FAAAA22631EA10DB7E6966DC0` |
| `LEGACY5-ORIGIN-TWINS` | `2D4517E74BCDE4CFBBD1C8D83370115317F52D2327E20B684D2D7B9B5796CB7C` | ZHOR-005511：`FA0DD6C83CD96E794219C1B9FC1A90F5623F494C7480BE6E2C303D638EC1B31C` |

三个新增记录仍是局部 proposal key，没有由本稿分配正式 NAME／ZHOR ID。双子 successor 的 supersedes 关系只有在裁定后才成立；姓名提案不改历史作者。没有 forms delta，也没有 NOM-003009 的写入 delta。

## 5. 确定性核查与送裁边界

本轮对生产 JSON 输入清单的 **23/23 文件**核验字节数与 SHA；对 **63/63 锚锁**核验正文段或题名单元的 canonical record 与 text hash。五旧 ledger 行、五旧包行及历史 subject、五 items 原行与原 notes、关联 M2 行集、两历史姓名行和旧本书义 claim 均匹配。五新 N1、五 notes-only 候选行、两新姓名记录、一新本书义记录及总 payload 的 canonical hash 均匹配。`original_notes_sha256` 按 JSON 字符串 canonical 计算；关联 dossiers 行集按生产清单定义限于 M2，不混入 M3 历史行。

另复核六个字面检索的计数及首末：尸卫 1、骗道 48、双子大天尊 85、双子 130、宋致 77、王石 11。除已明确逐段阅读的骗道 48 段外，计数本身只是定位和覆盖检查，不增加本稿实读分子，更不代替上述文学判断。

五条均为现有 C 深度，当前 source_status 为 clean。保留 `local-authorial-recombination` 的依据限于 schema 允许的局部小说用法；新稿明说未检索外部源流，不证明作者首创或没有前例。本轮没有从 A／B 降级，也不将历史 `rendering-review` 一类状态视作已重新核准英语阶段。

可以送裁的是本稿精确锁定的 **5 条 N1＋5 个 notes＋2 条中文姓名证据＋1 条本书义 successor**。可保留的余疑是材料／操作未尽、骗道理论范围、双子修复完成时点与跨称号身份、宋致取名及具体家谱、王石石字用意；它们没有被伪造为已解决，也不妨碍有直接证据的局部更正送裁。**rework-required 字段数为 0，但正式 subject、接受状态和治理链仍待第三任务裁定与后续装配重算。**

未改 `仙逆.txt`、中文补丁、生产提案、正式表、旧 ledger、旧包、历史姓名／源义行、receipts 或 gate；未运行全局刷新脚本。锁定本稿后如发现新问题，应另立 amendment，不覆盖本轮受审对象或这份反审。
