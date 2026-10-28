# SU274—275 Sangmi与玄武视觉比拟独立终裁

adjudicator_task_id: `/root/adjudicate_m5_local_names`  
producer_task_id: `/root/draft_su270_277_scenes`  
counter_reviewer_task_id: `/root/review_m5_local_names`  
role: independent final literary adjudication  
正式留存目标：`data/editorial/m5/local-20261028/su270-277/local-issues/adjudication/sangmi-xuanwu.md`  
范围：Sangmi、两处玄武视觉比较与274P14／274P36／275P1三个完整载体；不覆盖同域此前「幽」裁定。

**裁定：接受Sangmi及P2三完整目标段；两处比较采用resembled the Black Tortoise，275P1采用as though its voice could…保“好似可以”。C1两类必修由P2闭合。另接受C2对自身事实错误的撤回：274P13前行者、P14被老人追上者是小道士，不是王林；原英语him并无此错，不改正确正文。无剩余必修。**

P、C、A为互异真实任务身份。本A未生产或反审此包，未派辅助、未与P/C互投论证。本文为本人完成的最终裁定，本人确认最终交付字节并授权root依交付锁原样正式保存、冻结。root核同落域即完成本职冻结，无需再次cmp索签；仅内容修改或版本冲突须再确认，不冒称未发生的安装已完成。

## 一、完整有效链与准确锁

四件P/C均全文实读，三旧／新目标段与三必要邻段源英均完整阅读，不以C2摘要代独立判断。各文件字节／SHA由本A重算：

| 项目相对地址 | 字节 | SHA-256 |
|---|---:|---|
| `data/editorial/m5/local-20261028/su270-277/local-issues/producer/sangmi-xuanwu.md` | 7575 | `BA3A2E7DF767F3712AF71A5461DADF7E26795006D3A946BAAF6CEFD92AF4E329` |
| `data/editorial/m5/local-20261028/su270-277/local-issues/counter-review/sangmi-xuanwu.md` | 9287 | `999DFEB3AF53528A65472B3F06DAB25FA59D814B26AE8CC62BE7068CEF392AC2` |
| `data/editorial/m5/local-20261028/su270-277/local-issues/producer/sangmi-xuanwu-p2.md` | 7124 | `55B6DFAB4797CA423722CA78BB6EEE13CCBD1742BBAC9204B71A8412CE7DB488` |
| `data/editorial/m5/local-20261028/su270-277/local-issues/counter-review/sangmi-xuanwu-p2.md` | 4221 | `3279A6B3019210105C10316B3F1ABBB10F50292BD5CD46C9397E02322DCC8DCB` |

独立按完整目标段比对：274P14逐字未变；274P36仅将the Black Warrior替为the Black Tortoise；275P1除同名替换外，仅把its voice powerful enough to pierce clouds and split stone改为as though its voice could pierce clouds and split stone。未以新版MD篇幅差当成正文差，也未把作者修订说明误称完整文件只改三个词组。

## 二、真实源读域与准确组件

直接从`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`提取并实读274P10—15、P35—37、P49及275P1，共11个不同完整源段。前三载体及35／37／49邻文与P所给中文相符，段首全角空格展示省略不计改文；P10—15只为独立核清追赶者／受追者，未扩读整章。11段无补丁，关键三载体critical SHA如下：

| carrier | critical SHA-256 |
|---|---|
| 274P14 | `BE0B3659CFAAA8DFF0E5A90EF027FAED942E75ED19023905DED3C2A74F577388` |
| 274P36 | `472E04FA209608E9BE50AC48C08BC3DDC549B61CD14F9AADAA643E2255BAE45A` |
| 275P1 | `45674DB86F1EB00F7552A303B5BDCC4AD4C1FB851B813CFA5907E0B69019D233` |

源原件80836528字节、SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`已由本A本轮亲算；文件散列不是全书实读。AGENTS此前完整实读，续任务复核17742字节／`DEF9D54BB3FFEC04549C8B76CC3F1CD36DAA5EDAFBAA85C2BA4B05D9944B7E93`未变。本A未继承P全两章或C更宽检索的阅读数量。

本次准确旧边读取如下；全件SHA仅证明所取原件身份，不表示全文重审：

| 项目相对地址 | 实际读取 | 内容身份 |
|---|---|---|
| `data/nomenclature/rendering-candidates.tsv` | REND-006183／NOM-002513完整行，当次第5559行；approved的后期Four Sacred Awakenings载体 | 单行含换行540字节／`4167BF341DD6C7612D82953D68EEC0EB83726C5F77F5392F49CF68487E93243A`；不锁整表其它行 |
| `data/nomenclature/batches/attempts/M3-species-20261007-complete/producer.md` | 55、65、67行完整；65为274比拟／啼兽界限，67为wailing beast依据 | 48814字节／`255F004B32CFEE16D723A1C519B2563B5FA4DAC5A4479F22C7F098F5AF9A32E7` |
| `data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/use-review.md` | 132—134、153—155、229—231行；碎星整体／环带／入口层次 | 150236字节／`C4F6AFC44A94F82CDCBAD9AC9F37DE137ABEC9AFE9FC8DB787684464444F8A9B` |
| `data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` | 94—96、397—399行；同域ring of shattered rock实际省形 | 118937字节／`0B7B4B91B6DCFDEFA6101F369B640BC3F27FB629CCC9A7051EA9CE80C83BF78A` |

上述锁由本A亲核。没有全书扫描、106 species重审、外源新访问、既有英文小说或目录接触；未把selected row的旧准局部用途冒成本三段已经获准。

## 三、Sangmi及274P14：接受，纠正C的错误人名归属

Sangmi保存桑／米完整地名根，非姓—名，不新增现实对应或词源。国是当地政治地点类别，英语all eight great sects of Sangmi可以自然承担宗派的地域来源，不必机械加Country；也不能反向把Sangmi登记为宗门或人名。未冻结草稿Sanmi不是可继承变体，保标准Sangmi。

完整P14保惋惜、追上、手中不知何时已有大把令牌，继而从八派令牌吹嘘到掌门牌与防身效果。all eight和I guarantee都在老人的销售话语内，既不由旁白鉴真，也不保证对方真会闻风丧胆。Fine things for protecting yourself保夸售口气，中文“利器”在此无需硬写实体兵刃。

C1两次把前行者说成王林，**明确不予继承**。本A亲见P10小道士斥老人、P11老人指天空飞过的王林、P12小道士再斥、P13承他推开老人向前走；P15还明说王林不知道此幕。因此老人P14追的是小道士。接受P2指出错误、C2本人撤回错误的处置；旧C1原字节保史，下游不得继续消费“王林前行”的两处说明。

**原target的hurried after him并无点名王林**，在连续正确前文中准确回指小道士；不应为了改审查说明而返工正确英语或源字。Sangmi与P14完整段原样接受，不把另两段的比拟问题连坐此段。

## 四、两处玄武：接受Black Tortoise局部选择，不撤Black Warrior全局许可

P1保同一已准名根的用意可理解，且the Black Warrior确实出现在已准后期觉醒语句；不是凭空选词。但那一行批准的实际用法不是本场陌生坐骑的外貌比拟，不能单凭既准字符串替新的视觉任务完成判断。

本场从红云中的陌生兽转到背可骑人、无背刺、单曲角的描绘，后续同一啼兽张巨口。读者此时需要把握整体动物轮廓。Black Warrior在缺少兽形桥梁的当处容易先给出人形武者联想；Black Tortoise作为命名比较对象能立即提供可用的动物方向，不另插解释句。因此本A采纳C1、P2的局部改选，认为其收益确实超过在两种不同用法间机械保持根字串的整齐；并非认定Black Warrior在其它位置不成立。

**两个resembled必须保留。** 这仍是称为wailing beast的坐骑貌似玄武，不是对其真种、神祇化身、氏族归属或后期觉醒对象的鉴定。旧species“似玄武不借Black Tortoise做种名”的限制允许严格比拟用法，并不等于这个比较名称禁用。P2的两个完整段落守住了这一点。

不因Tortoise再补壳、蛇、方位、神职或图像学说明；不以通常图像反改“背无利刺”，也不据这句宣称所有传统玄武必有背刺。源本就让整体相似与局部差异并存，译文应保差异而非修成完全一致的动物。P36一根曲角及乌光不加第二角、不改成真实黑色材质。

此裁定**仅适用274P36、275P1的实际比拟及以后确证的同一局部用法**；不撤NOM-002513／REND-006183后期Black Warrior，不修改其它玄武owner或全书替换名根。也不因现在选择Black Tortoise就另立玄武兽种。

## 五、275P1声音模态与三完整载体终裁

源写其音“好似可以”穿云裂石，并未报告已裂石或直接鉴定无条件能力。P1的powerful enough将这种能力更直接地作陈述；在可发生真实破坏的仙侠场景中，不能只靠英语读者把它当夸张来保原模态。C1这项独立必修成立，与比较名取舍互不替代。

P2的as though its voice could…明确恢复声势比拟及能力距离，仍用穿云裂石保持强烈效果，不弱化成轻叫。C2闭合结论由本A独立接受；不把这句话解为当场已穿云或已裂石。

| carrier | 独立终裁 |
|---|---|
| 274P14 | **接受P2原段（与P1相同）。** Sangmi、极力夸售、追小道士、令牌真伪／效能不鉴定全部保；C说明主体纠错不要求正文变动。 |
| 274P36 | **接受P2原段。** resembled the Black Tortoise保持比较，no sharp spikes／single curved horn／dark light完整承外形差异；rose from its head是可读空间表达，不添实际新生长事件。 |
| 275P1 | **接受P2原段。** 老人拍啼兽、兽即张口、向碎石环咆哮及声音强势齐全；比较名与as though共同保认知距离，wailing beast仍是源当处实际称形，不变真正玄武。 |

P35／37／49必要邻段只用于陌生兽、巨体、骑者与啼兽的连续，不预签这些段的正文接受，也不提前给老人后名。Shattered-Star Chaos与ring of shattered rock按既准证据保同域整体／外环尺度，**不因“不合并”一语把它们另断为无关地点**；同样不把每一尺度与入口强作同物。当前目标用ring of shattered rock成立，无需重开地名。

## 六、完整处置与接回

本A接受P2全部主张及三最终载体，接受C2对两类必修闭合与自身两处人名误归的纠正；C1其余有效名称、作用、实体和披露限制继承。P1两处旧Black Warrior目标及去模态的声音表达不用于本次接回，历史原件不覆盖；局部不采用它们不等于全局撤销已准词根。

只按所锁`producer/sangmi-xuanwu-p2.md`三个完整英语目标段逐字接回274P14／P36及275P1。无源修、无新增owner或真种判定、无全书替换；普通妖兽上下文和其它正文不在本命名包。root为唯一正式出口，核本件交付字节同域保存即冻结；不覆盖同域「幽」A或本轮Hurricane A。

本文完成这一个局部包，不把M5 draft升为approved，不代全章正文C/A、其它段落接受或自动QA。无剩余阻断，不要求为已解决的C说明错误扩查全书。
