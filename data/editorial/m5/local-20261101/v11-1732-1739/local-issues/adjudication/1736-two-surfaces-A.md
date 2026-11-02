# SU1736 P2／P38：两组完整正文＋必注的独立终裁

task_id: /root/adjudicate_1736_two_surfaces
role: final adjudicator
stage: M5
producer_task_id: /root/resume_1307_1314_drafts
counter_reviewer_task_id: /root/review_1736_two_surfaces
scope: SU-001736-P0002 与 SU-001736-P0038；各自完整英文段落及完整 mandatory segment.notes
prepared_at_utc: 2026-11-02T05:16:23Z
formal_target: data/editorial/m5/local-20261101/v11-1732-1739/local-issues/adjudication/1736-two-surfaces-A.md
status: scoped literary adjudication complete; candidate awaiting root domain placement and this A's personal cmp-freeze; not formal installation or whole-unit acceptance

## 裁定先行

**采用锁P的两组完整正文与各自完整必注，均不改字；采用C的通过建议及其实质限制。** 本裁决为真实独立A，不把同意两位前手当成理由，也不要求root再做一次本范围文学终裁。

- **P2：321 B正文＋258 B必注一起采用。** 喘、胸口淤闷和压石比喻共同提供呼吸受阻的正面依据；不是先宣布起错为气，再翻译一个未经批准的校本。起身／开始呼吸是实际比较过的竞争，未独立表达起仍是本案损失。
- **P38：105 B正文＋260 B必注一起采用。** surroundings在这里可指与道人先前幻景相关的周围环境，不必指另一次现实造访。illusion有前后明确幻境及旧景同一事件的强证据，流畅与回指收益都胜过现句；我仍认为保住可成立的环境义、少作一项异常词形成机制的决定，有足够局部价值承受现句的笨重及必注负担。
- **不采用任何无注版本。** 不是所有粗糙源文都一律必须出注，而是这两件现有方案的局部舍取需要保留可见性。删注、缩注、换illusion、添起身／呼吸启动或气行机制，均非本裁决接受的相同字节。

本A只接受这两个文学组合，不批准全57段、其余55段、题名、工作JSON、整章QA、正式收据或M5整体。没有中文修订；环境仍环境，喘不过起来仍喘不过起来。

## 一、完整有效输入与实际阅读

本A完整读完以下三个正式域原件，并逐件复算字节与SHA256相符。锁P/C文内的awaiting为其当时过程文字；派工已明确说明二者及研究随后完成正式域本人cmp冻结，我继承这项冻结事实，不改写原件来伪造更早状态。

| 原件 | UTF-8文件字节／SHA256 | 读取与效力 |
|---|---|---|
| `data/editorial/m5/local-20261101/v11-1732-1739/local-issues/producer/1736-two-surfaces-P.md` | 24229 B / `105AA6CEC90EFD2B8636004F5C5F13BBB9255B2C5B10EE8D3CDE041499037FDF` | 完整有效P；两完整段、两完整注、所有理由、生产报告、其他对象及范围声明均读。 |
| `data/editorial/m5/local-20261101/v11-1732-1739/local-issues/counter-review/1736-two-surfaces-C.md` | 23169 B / `166C4677CD991CCF765EDF22EFF423C5407B990270940759AF190A35578F42AF` | 完整有效C；采用与限制逐项处置，不只读结论。 |
| `data/research/sources/reading-extracts/20261102-su1736-two-surfaces.md` | 4787 B / `97D36C3E74C58F9D8B9E4F1493658A38D8FC38E3E3A571B6BFAD2F0FCC40A947` | 完整实际研究及失败／未读界限；喘／环境用于本案，植物部分仅作范围处置。 |

两组受审完整字节从锁P四个text代码块直接提取复算，均按UTF-8、无末尾换行。以下唯一指向P中完整原文，不另复制整套P/C链：

| 接受对象 | 字节／SHA256 | 唯一处置 |
|---|---|---|
| P2完整正文，始于“In this illusory world”，终于“unable to draw breath.” | 321 B / `141E24A8819A398A59182BB127928E160A06EE870AE629D5A7B023ECCE1C24A8` | 原样采用，绑定下一行完整注。 |
| P2完整mandatory note | 258 B / `429E0AF3E69B276C32FA92D890ECFD38D95DF932D01935660D6EBBA3E71FC829` | 原样必留；最后的written wording unresolved不可删。 |
| P38完整正文，始于“This scene was exactly”，终于“Cloud Sea rift!” | 105 B / `CD32263BB8E17BC353383C924F664ABDD4B9F9FF12B8DB9BC0979AEFCDBA3C33` | 原样采用，绑定下一行完整注。 |
| P38完整mandatory note | 260 B / `B3AC31D15F4719DAD0F587BF46FEAA63C2BBBC02E73394FA3F39BA8293747DA9` | 原样必留；同时保written差别和邻段幻境，不成为反幻境断言。 |

我没有重读或重签P的全57英文，也没有把其自己的独立连读冒作另一个独立角色的反审。下述原生中文局部与必要有效名根是本次实际新读，不依靠P/C转述替代。

## 二、原生回源、patch及正面旧景

以项目原生 `scripts.novel_pipeline._current_corpus_for_assembly()` 回源；未建另一转写管线、未写出新校本。另直接读了完整PATCH-GLOBAL-0001对象。实际核得：

- 不可改底本 `仙逆.txt`：20375366 B / `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`。
- `data/editorial/patches.json`：200802 B / `CDF90672DFD571B45CC2343DF85C199446D38F3B8C7B49487DAFE507CA1FD08E`。
- 生成全书critical：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。
- SU-001736：V11、第1745章《七魄所属！》、occurrence 1、57段／3015字、lines106343–106400；单元anchor `3CE803FC0EF0556021CFCBD75E4E423EB5ECA657C0B6C4BDD08682A718820A08`；单元critical `69288B1DDB03136A889DCE80C1129182A59502EC79E52D88AE5B0D247F0A0606`。P的“whole critical”在其单元语境下须按这个单元hash消费，不能冒全书hash；C已正确区分，本A确认。
- P2，line106345：diplomatic＝critical `CC2DD5261B0453B75605296E3E7369AC647699DAF8563B2762D9FF2BBC4C87D6`；paragraph.patch_ids=[]，尾串确为“似整个人被一块大石压着，喘不过起来”。
- P38，line106381：diplomatic `6834A561412D082763B88B8A3C70C17EC45ABEE749A76CE3CAB52304E4DE6E07`，critical `E6A16BF49622EE13B007CDEE252D22B4DC8455FB13E48C2BF48ED451754228A6`；paragraph.patch_ids=[PATCH-GLOBAL-0001]。该patch只有“一摸一样”→“一模一样”，不触环境。unit.patch_ids=[]不能覆盖这个段级事实。

本次完整新读中文范围为1736 P1–3、P29–41（16段），1691 P16–20、P36–57与1692 P1–2（29段）。旧景这29段所见patch_ids均[]；1736所读范围只有P38有上述patch。没有借45段数量暗示全书或整章核读。

**P38的旧幻景不是虚弱反例。** 1691P20，hash `027CFA32ABB00441262E79BE12DB819C21865572A8CBD48081D05CE9459CAEFE`，王林问“这里就是七彩道人的幻境么”；随后明确看到历史完整七彩仙尊及连道非。P55，hash `305F23264BF8F1219A21054F858BE2590EAEE422F1B7AF1618665FAE9AAA9DAB`，已出现连道非被天道所吞、七彩仙尊身体崩溃；P57接当前道人沉浸幻觉的原因。1692P2，hash `1BED170A1EC128A4DC124CD28DF317AF6BA18BADE7F9CD2AFA67B5A0EBBF3780`，王林解释道人改动幻觉，使之如倒转至洞府界之战。它既加强“旧幻景”的回指，也提醒不能把观看的构造物无条件当作无操纵的历史实录。

1736P1明确前次幻中幻与当前施术入口；P31明确进入第二重；P35有“似有”漩涡；P37又现吞连道非，P39–40接崩体及魂魄散去；P41（hash `8E2D8D35077D5B1F0183790230D77377E73E9D79D000645C6A4B2E65E050429E`）明确对照前次“七彩道人幻境”与此次王林主动施展、所见更清晰。由此，我确认C对同事件回指的补读有效；不将后续较清晰误作“前后不能一样”，也不将其当作本次必然真实的全知认证。

## 三、P2独立裁判：呼吸受阻优先，不取消起的竞争

### 正面可用性与完整段落

此段不是孤立抄一个可疑惯用语：先有视觉的血色天、褐色地及似浸血，再有鼻端血腥味，随后才以许是提出暂定联系，把压力放到胸口，并落在石压全身的感受。喘已经给呼吸动作。英文“unable to draw breath”因此可由在场的感觉链成立，无须先在心中把源字改掉。它将句尾收在呼吸受阻上，和“the instant”所保的立即到来一致。

我接受C对整段的审查而不只签句尾：blood-red与brown不混色；as though保地似血浸的认识方式，perhaps不把气味认证为毒因；great stone仍受第二个as though支配，pinned down不是实写跌倒或落石。英语分句让视觉、气味、胸压依次显现，未交换叙述主体或制造气功机制。settled把徘徊的盘桓动感静化，阵阵的反复没有独立发声，这两处损失真实；但压迫持续存在的焦点与突然感知都在，不至使整段需要返修。这里的unable是当时主观呼吸受阻，不扩成永久停息或医学诊断。

### 起身与起始必须分开比较

起身读法并不全无语境：石压身体确可令人不能起来。若译“gasping, unable to get up”，读者得到可见姿态，起也有词面出口。其问题是将一串不顺文字拆成呼吸和起身两件确定动作；源没有先交代倒下，下一段是放眼看尸骸而非尝试起身。保一个字的收益，抵不过落实了一个未经明确叙述的姿态事件。我不据“未写站起”断言起必为误字，只作此局部优先序。

“unable to get his breathing started”则认真对待起来的起始作用，不需离地站起；它比把起穷尽成rise更强。但它把胸闷译成启动／恢复呼吸的失败，暗示一个从未开始或已经中断的前状态。此段的时间标记指进入场景和胸闷突然感到，不直接指呼吸系统重新启动。因而可理解却较过定。保“could not get his breath to rise”也有真实表层收益，但读者会得到有方向的体内气息图像；本段并无气沿某路上升、经脉或行功障碍作支撑。

“could not catch his breath”是好的惯用竞争，并非必然表示跑累；C强调它不必预设恢复，我采纳这个限制；P自身所说can suggest也只宜保为可能联想，不作充分排除理由。当前draw breath更简明落在压石下吸气不能顺畅，未多出恢复叙事，故仍保P。barely breathe会缓和不能的力度；felt oppressed则直接丢掉喘的具体现象。两者不是本案更稳的最小改动。

### 必注及无注净收益

此注准确提供written串、常见呼吸结构中气的比较、本译取呼吸效果和仍未决的收束。起后面的rise是一个字义提示，不是对整个起来的穷尽语法分析；“without a separate rising action”说明英语没有新增什么，不证明中文只能分析成单独起身。我认可C这项限定。完整注没有称起／气异体或认证错字，不能被下游缩成“校为气”。

无注会让这段血腥场景更连续，是明确文学优势，不该被程序式透明要求抹去。然而本案若不给注，读者看见的是完全正常的呼吸习语，而起的未处置部分没有任何可见痕迹；这不是轻微断句即可承受的表层调度。当前注虽未解释每一种起来分析，仍把问题位置和译者决定交代清楚。它不能在正文中补回起的所有可能，却足以如实保留本案取舍。因此我接受258 B完整注的中断代价，不接受删注，也不要求另塞长篇语法争论。

## 四、P38独立裁判：承认illusion更顺，仍采用可成立的surroundings

### 不是“原字正确，所以字面必好”

我把“in the Seven-Colored Daoist's illusion in the Cloud Sea rift”作为真正强竞争：它直接接P1、P41，旧景更有同一吞噬／崩体事件，虽然同样有两个in及长所有格，却把所属之物明确为幻景，回指落点更直接，场面识别的速度更好。将环境理解为幻境的意图在这里有充分理由；不能仅因一个字不同就判这条英语路线必错。

但本次没有幻的中文patch，且环境的普通空间义并非在此必然失效。一个幻景也有呈现于体验者面前的周围环境；属格可以表达与那位道人相关的先前幻景，不必表达肉身旁边的地带。“surroundings”不自带“现实而非幻觉”的断言。正文已说旧时所见，本地前后又明说幻境；保这个具体空间名词有实际含义，而非仅把字典首义粘上去。

本案净收益是把“看见怎样的周围景象”留在可读正文中，同时不在异常词处额外宣布错字成因或把普通环境词完全抹掉。代价也实在：possessive surroundings通常使人先想到某人周围，容易较幻景表达更物理、更外部；此处句子过长、地点短语重复，且与P41的回指不如illusion直接。完整注所作澄清降低但不能消灭这种首次阅读风险。我判断未严重到必须退稿，因为上下文的幻景入口已经可靠，且句中没有standing beside、real world等更硬的身体临近标记。

因此，**限制性采用C对P释义的收窄**：P所说“what he saw around the Daoist”只可作相关环境的粗释，不能消费成王林看到了道人肉身四周，不能把历史完整仙尊与后来道人凭同称合并，也不能新造一次现实云海造访。这个限制是接受内容，不是可删的审稿旁话。

### 全句与替代路线

This scene保当下辨认对象，过去完成式保先前看过；exactly承一模一样而不弱化成almost，感叹号保突见旧幕的力度。两个观察清晰度不同而场景对应相同，语义上可并立。the Seven-Colored Daoist's保明确关联，Cloud Sea rift保旧地点；rift仍普通裂缝，非新专名。本句无新人物发言、证言等级或绝对真实认证。

setting更短，也能是幻景背景；我不把它一律判成舞台布景，但此所有格下仍偏“人物设置／背景”，且不显然比具体周围环境更合适。environment更抽象、技术化；around the Daoist更强地将道人身体放到景物中央，风险反高。省为“what he had seen before in the Cloud Sea rift”最流畅，但连道人关联和环境一并删去。illusion加准确说明可以成为可审的另一组合，不能先验禁止；本A不是在未有完整P/C字节时另作其生产与接受。

### 必注、无注和“同一幻境”的边界

260 B注超过正文两倍，是本组合最明显成本；它让快速揭示暂时转为文本解释，不能假装“有注”没有阅读代价。无注surroundings可通，且严格说并未直接换源字；无注illusion则把事件框架交代得更快。这两个版本的优点都存在。

我仍不接受本案无注：无注surroundings可能使英语读者把与前后不同的名词当成作者有意区分现实环境和幻境；无注illusion则使有据的推断伪装成此处写了毫无疑义的幻字。现注将written词与明确幻景上下文放在一起，使保表层不必变成世界观二分。它既不宣称已经证明源误，也不让读者以为整个先前观看是否属幻景都未知。

注末“whether the same illusion was intended here”仅保**这个环境词是否意在以幻境指称的词项层面未决**；不是撤销旧景与今景事件对应，也不是否认P41已经明说前次幻境。源串未有常见的“中”这一压缩句法，不是本案另立中文补字依据；英语的in是组织译语，不是源patch。保留原字、普通空间可用性、真实旧景竞争和准确注合在一起，才构成采用理由，非任一项单独自动获准。

## 五、必要现行主名与原链：继承有效界限，不新判全包

以下全部从明确Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 的指定路径读出；未checkout旧树、未按hash遍搜、未恢复过期build地址。文件全字节均复算，下述阅读范围如实列出，未称整包当前P全读。当前条目里的旧被淘汰候选与空actual-use索引均不覆盖后出有效选择／实际P38。

| 精确路径与锁 | 本次实际阅读 |
|---|---|
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json` — 3574418 B / `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E` | 完整item_records/79，NOM-001188，包括当前选择、候选、M2界限、旧链指向和actual-use限度。 |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-counter/counter-review.json` — 53763 B / `F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E` | 完整review_scope及item_reviews/79。 |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-adjudication/adjudication.json` — 142149 B / `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9` | 完整adjudication_scope及item_adjudications/79。 |
| `data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md` — 33733 B / `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478` | L1–12消费次序／共界、完整L48原P。 |
| `data/nomenclature/batches/attempts/M3-persons-20261007-complete/item-review.md` — 41171 B / `B332E7CAA4A3318A6E31B4041C8DF035B224D55CC86E3747EA58D4C0A41C316D` | 开头责任及共同边界、完整L86旧C；导航显示的邻项不构成新审。 |
| `data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md` — 5883 B / `3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1` | 完整旧A；只继承本案有效主名和身份／时段边界，不重裁其余项或复活旧返工。 |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json` — 5497456 B / `D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948` | 完整item_records/120，NOM-000930，含嵌入的原P完整L569及原选择优先操作。 |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022-counter/counter-review.json` — 123083 B / `6CA67EBC9D670DCCDD7CB3A8A11109795530CE91A52836616FAEEAA2465BDBF1` | 完整review_scope及item_reviews/120。 |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022-adjudication/adjudication.json` — 305580 B / `CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10` | 完整adjudication_scope及item_adjudications/120。 |
| `data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md` — 22621 B / `4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93` | 完整旧A；继承本案当地短形、地类、梦／记忆层级及不静校边界，不新审369项。 |

**PERSONS处置：** REND-005096／ENT-0555的有效全称为the Seven-Colored Daoist，原P明确允许the Seven-Colored Daoist's。Seven-Hued是旧候选层，不倒盖当前选择；普通七彩光不据同色并人，历史完整者和后来魂分裂后的道人不据同称并身份。P38这次是回指相关旧观看情境，不以Daoist替换所有仙尊衔，也不新用短形Seven Colors。当前C/A明确继承完整旧判断，不能反读成P38整句预先通过；整句仍由本次新链负责。

**PLACES处置：** REND-004937／ENT-0418当前the Cloud Sea Star Domain及明确当地the Cloud Sea，双词，不用旧Cloudsea。完整当前条内的原P L569确实给短式；P38的云海裂缝有本地回指条件，故消费Cloud Sea可用，不把它降成Alliance内一般云雾，不将每个云海同形并址。旧A保梦境地点的认识层级也适用于此；rift只为普通外层词，没有新注册整个裂缝地名。

我接受C对较旧PLACES导航层与当前5497456 B原件的区别处理，实际直接读上述当前原件，没有继承其截断为我已读。其余P所列鬼脸帆、清水、树、魂、Xiangang等生产接口不在两句新增命名问题内；本A完整读报告但不重开或新签那些完整句。王林在P2的发感主体与源完全对应；这里没有新姓界、别称或人格合并请求。

## 六、研究与完整P/C结论的最终处置

本A没有新增外访。研究中的MOE已读定义及普通例句可支持喘含呼吸、环境有周围空间／条件义，但不证明小说错字、异体关系或作者意图。访问日期仍属于P的实际访问，不改署本A新查。既存原件已经给出相关内容，我未将引用链接等同于自己阅读全文。

研究里的iPlant／Stanford普通树名资料、未采用的纪念树历史联想、iPlant扫描未读及Kew403，均完整读到并保其界限。它们不参与这两句的因果推理，不据此新批准P29、幻想标本的科学物种或任何文化借源。既有英译／平台目录没有检索、访问或使用。

| P/C实质结论或实际用法 | 本A最终处置 |
|---|---|
| 两组完整正文与必注原样可取 | 采用，且按四对象精确字节绑定；不准只带正文。 |
| P2呼吸义来自胸压与喘，不先校字 | 采用；起身与起始保为真实未选竞争，损失不抹。 |
| P2 catch一定隐含恢复／起只能单独rise的潜在过读 | 不作采用依据；采C限定，独立比较后仍选draw breath。 |
| P2其他感官顺序、perhaps、比喻及无气行机制 | 采用；明确保阵阵未独立表达、徘徊静化的小损失。 |
| P38环境可为幻景环境 | 采用关联／场景义，不采用另一次真实造访或道人肉身近旁的硬读。 |
| illusion为邻段及旧事件共同支持的强竞争 | 采用；不宣称这条英语路线错误，也不自动替换本P。 |
| exactly与更清晰、旧景可被改动 | 采用C边界；场景相同不等清晰度相同，不保证幻景历史无误。 |
| 完整必注有必要，但不是自动补偿 | 采用；两无注路线的流畅收益实比后不选，注未穷尽语法也未校源。 |
| P2无patch、P38仅一摸→一模 | 原生实证确认；不得把unit.patch_ids空扩大到所有段。 |
| 正式域P/C冻结及旧有效根 | 继承原本人冻结事实，当前必要根及本次实际P38已核；旧责任、所有适用限度保留。 |
| P的57段生产、自校、连续英语阅读、nativeQA及workingJSON锁 | 保留为P负责的原事实，不由本A独立认证或重跑；不是整章接受。 |
| P的其他段落细修、姓名、Xiangang改正、树／魂／颜色／凌然／和及情感弧 | 读完但在本次采用对象外；不重新派工、无新增否决或接受签名，原责任与有效独立链不变。 |
| C的旧景原生补读、必要主名完整条与旧A阅读 | 实质判断经本A上述必要新读确认；C的访问／阅读日期不变，本A不冒其所有历史阅读。 |
| C对植物证据、失败页面、全章及安装边界的排除 | 采用；范围外不是已审通过，也不因此成新欠账。 |

## 七、交接与停止边界

P、C、本A的真实task_id三者不同；本A未生产这两组受审英文或反审P，不把旧命名A改署为本A。没有助手、没有联系其他helper、没有唤醒用户本机或改共享权限。唯一新写件是指定A候选；未动底本、patch、正式域、译文、收据或Drive，未作Git写操作，未启动M6/M7。

请root按唯一正式出口将本候选原字节放到formal_target后告知；本A本人比较候选与正式域内容并复算锁，再确认冻结。此时的文学裁定已明确，但scratch候选不作永久依赖，不预签尚不存在的正式域字节。交接后原P只需消费本裁决的两个精确组合与限制，不能因本A接受而重复已完成的全57自校，也不能把其余范围顺带升为approved。
