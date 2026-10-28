# TR-META：23项完整 M5 英文初稿与作者论证

task_id: /root/draft_m5_metadata  
role: producer  
stage: M5  
scope_id: TR-META  
context_policy: full-context  
input_sha256: F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA  
subject_sha256: 2EAC5F9D38BD7E9C3759AF4F03197CD2651BC795161143BDDD496DE79BFAC8B2  
formal_target: data/editorial/m5/local-20261028/metadata/production-notes.md  
producer_disposition: completed draft production; not independent approval

## 交付与实际责任

本人完成10项前置文本及13卷题的全部中文逐项对回、完整英语撰写／既准题名的准确应用、连续英文顺读。23个源项均一对一进入23个非空segment，状态仅为`draft`。正式目标是`translation/en/metadata.json`，SHA `C0F0E0B1392EB2495494113312504F29AE6C5BF6FD6F0F9DE986DC4D8BD2F517`，5163B；源metadata总锁为`E9B94EB1FFF5D5F5206A9360D5989966943240B22326CE91B5A07378054415B8`。本件是现有`TR-META`的一份M5 producer dossier，不建立23套P/C/A，不分配收据、不装表、不宣布metadata已独立批准，也不宣布全书M5完成。

唯一输入清单为`data/editorial/m5/local-20261028/metadata/input-manifest.json`，包含现有标准函数直接生成的23项源清单（逐项稳定ID、源行、完整中文和hash）、已读的必要输入版本及只读QA实际返回。中文由`novel_pipeline._current_corpus_for_assembly()`／`build_metadata_source()`生成，critical hash为`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`，与既留`data/source/history/zh-critical-B180D6461297.txt`准确一致。没有改基线、补丁或源字，也未恢复旧build树。生成与QA仅核内容、覆盖和结构，不代替本人的文学判断。

领域相对引用在此固定；根仅需将本次确认的准确bytes放入上述目标及同目录input-manifest，分配真实producer收据并按现行入口登记。机械复制不产生新文学作者。任何文字变更须回本人重新确认；完全一致的复制不要求再做一次全稿比较。临时脚本不是正式交付或长期依赖。

## 实际命名依赖与局部边界

本轮先确认没有既存metadata译稿；已安装M4后继只承接`data/editorial/history/m5-local-successors-20261025/dot-next-locals-m4-install-20261028.json`的准确有效状态。根说明未发现metadata特有额外hold，本人仍逐项判实际依赖，不把这句话当全书解除hold。

- **书名、作者**：当前ALLUSIONS P reading的`/document/item_records/0`与当前A `/item_adjudications/0`选择`Immortal Defiance`；PERSONS同位置选择`Ergen`。本人亦读ALLUSIONS原逐项A的NOM-000001及全部相应用法、PERSONS `M3-persons-20261007-complete/inherited-decisions.md:11`的完整名形理由。作者笔名整体连写，既非Er Gen姓—名切分，也非Ear Root直译。`project.json`中旧pending字段与ENT-0004旧working备注不是当前命名结论；不因此改动它们。Author一行只译受控中文署名，没有增生真实姓名、版权、授权、出版者或版本事实。
- **仙路／仙途／开篇警句**：ALLUSIONS当前P的NOM-000003/004/007/009/010及当前A相同项，按现存`actual-use-current.jsonl`第175—180行中的完整有效N3/N4消费。两次简介保road/path，不将其做成两境；The Way is made by human effort是求道路喻，不断言人造宇宙。顺逆成仙保警句力度但非机制保证；相忘保彼此、江湖水域意象、愿望，不写已失忆或早期法宝。
- **修道／修仙／修真／修心**：CULTURE当前P `/item_records/1,2,3,5`与当前A对应项继承有效根。实际文学原件`M3-cultural-20261011-complete/P-BZ-producer.md:87–105`的最终“修行总称六项”覆盖早期working；`P-BZ-use-decisions.md`的PT7及三目标段保当地对照。采用`cultivating the Dao / cultivating immortality / cultivating reality`，不把三个目标磨成cultivation三次，也不复活已撤`cultivating the true`。P5是析问，因此也保reality；不预填后文天运子解释或现实教义。`P-BL-producer.md:25–33`与`P-CU-producer.md`修心有效承接保`cultivation of the heart`及原引号，不写心脏治疗或道德净化。
- **神通／道法／仙法／夺基／古神／修真界**：分别消费当前ABILITIES /0–1、TECHNIQUES /0–1、SPECIES /0、PLACES /0的选择及当前A的accepted继承。必要原件读`M3-abilities-20261007-complete/counter-item-review.md:7–8`、`M3-techniques-20261011-delegated-final/dispositions.tsv:2–3`、`M3-species-20261007-complete/decisions-inherited.md:11`及PLACES W原producer的修真界整行。supernatural powers、Dao arts、immortal methods是并列类别；foundation seizure不变夺舍或自行升级完整具名大法；Ancient Gods沿批准可数复数，不添星数／传承秘密；world of cultivation为修士社会而非新独立空间。“秘宗、战场、杀人”是本简介普通概举，按secret sects、battlefields、killing自然译，不为普通修辞新设名称审查层。
- **十三卷题**：十二项是已有完整题名对象：NOM-000021/118/245/311/519/640/799/943/1191/1238/1462/581；第五卷是NOM-000376既准器物名。本人读ALLUSIONS当前P/A各项，原`item-adjudication.md`、G01/G02/G03/G05的适用理由，及当前actual-use载体第181、182、189、191、202、205、210、222、231、263、267、282行的全部相关N3/N4。V05还读ARTIFACTS当前P/A /42与`m3-artifact-naming-20261007/resumed-natural-producers/artifact-naming.md:314`完整一项：保Cultivation-Star Crystal，不添命魂秘密或改Star-Cultivation Crystal。
- **初入天运的实际接口**：NOM-000519是完整已准题名`First Steps into Tianyun`，不需要临时创造短称。ALLUSIONS当前载体第28行明确V06#heading同一`78B9E134…`源hash，第202行给出完整已裁N3/N4用法；原N3保“初入星／宗环境的双重指向”，N4 U021明确卷题与章题均用此主选，A沿G05采用。PLACES W原producer第179行的天运星本名Heavenly Fortune Planet／条件短形Heavenly Fortune属于单一星体对象；本题已裁双向压缩不强行补planet/sect，也不将天运子纳入。未从任何天盾星错源校天运，未自行重命名现有题目。

命名文件的完整路径、hash、当前reading视图所指的原始路径及明确Git版本均在input-manifest，未复制整包审裁原文或递归归档。这里的`/item_records`序号指原producer document；reading视图外包`document`。读取selected条目和完整适用语句不冒称本任务新审了该命名包全部项；旧P/C/A责任与保留限制不变。尚无本23项必须暂停的实际名称／源义依赖；这个结论仅限本稿。

## 全部23项逐源对照与处置

下列英文与提交JSON的`en`值逐项相同。原段首空格保存在输入源清单；不将排版缩进当正文语义。每项源hash在同一输入清单，不用新编号替代既有ID。

| 源ID | 完整中文 | 本次英文 | 作者判断 |
|---|---|---|---|
| PT-000001-P0001 | 书名：仙逆 | Title: Immortal Defiance | 保书名标签和既准整体标题；Immortal不许诺主人公已不死。 |
| PT-000001-P0002 | 作者：耳根 | Author: Ergen | 只作原署名翻译；整体笔名Ergen，不造姓名、传记或权利事实。 |
| PT-000001-P0003 | 内容简介： | Synopsis: | 保简介独立标签，无额外推销文案。 |
| PT-000001-P0004 | 　　道在人为！少年王林几经转折，以平庸的资质踏入仙途，历经坎坷，凭着其聪睿的心智，艰难的迈向崎岖仙路。 | The Way is made by human effort! After many twists and turns, young Wang Lin sets foot on the path of immortal cultivation despite his unremarkable aptitude. Beset by hardship, he relies on his keen mind as he struggles onward along the rugged road to immortality. | 几经转折、平庸资质、坎坷、聪睿、艰难与崎岖全部留存；两句重组汉语逗号链，keen mind不误成天资出众。 |
| PT-000001-P0005 | 　　顺为凡，逆则仙，只在心中一念间……修真，到底是修的什么？ | Yield, and remain mortal; defy, and become immortal. The difference lies in a single thought… Cultivating reality—what, in the end, is it that one cultivates? | 顺逆／凡仙两分句、心中一念、停顿与开放疑问均保；thought已含心理位置，未实体化心脏，未答所修到底为何。 |
| PT-000001-P0006 | 　　不如相忘于江湖！ | Better to forget one another amid rivers and lakes! | 沿已准完整卷首句；Better to保不如的取舍，感叹不抹成事实。 |
| PT-000001-P0007 | 　　修道，修仙，修真。神通，道法，仙法。 | Cultivating the Dao, cultivating immortality, cultivating reality. Supernatural powers, Dao arts, immortal methods. | 保两组三项和两句节奏；三修的目标差别与后三类并列不合并，不强立三教派或固定阶序。 |
| PT-000001-P0008 | 　　且看平凡一少年，几经转折，以平庸的资质踏入仙途，历经坎坷，凭着其坚韧的心智，迈向崎岖仙路。 | Watch an ordinary boy, after many twists and turns, set foot on the path of immortal cultivation despite his unremarkable aptitude. Through hardship, he relies on his tenacity to press on along the rugged road to immortality. | 保且看的邀读与普通少年；重复P4的经历结构不删，坚韧用tenacity区别P4聪睿，未擅添第二次艰难一词。 |
| PT-000001-P0009 | 　　夺基、杀人、秘宗、战场、古神……如何一步一步走向巅峰，凭一己之力，扬名修真界的故事。 | Foundation seizure, killing, secret sects, battlefields, Ancient Gods… This is the story of how he climbs to the summit, step by step, and makes his name in the world of cultivation by his own strength. | 五个列举项和省略号均保；一步一步、巅峰、独力扬名与修真世界完整，不漂白杀人、不补秘宗名称。 |
| PT-000001-P0010 | 　　此书乃修真界的一代风云人物奋斗史，是一部“修心”的名人传！ | This book chronicles the struggles of one of the great figures of his age in the world of cultivation—a biography centered on the “cultivation of the heart”! | 保奋斗历程、当代风云声望与名人传体裁；引号内修心照准词，不写正史认证或人物道德圣化。 |
| V01-H | 第一卷 平庸少年 | Volume One: An Ordinary Boy | 沿整体题名An Ordinary Boy；不写命定天才，保第一卷。 |
| V02-H | 第二卷 修真血影 | Volume Two: Blood Shadows on the Cultivator's Path | 沿完整题名；Blood Shadows保氛围，不造血影角色或术名。 |
| V03-H | 第三卷 扬名修魔海 | Volume Three: A Name Made on the Sea of Demonic Cultivation | 沿完整题名及既准Sea of Demonic Cultivation根；名声不是施术，不据地名认定全体邪恶。 |
| V04-H | 第四卷 风卷残云 | Volume Four: Wind Sweeps the Last Clouds Away | 沿题名动态意象；不把散云名物化成术。 |
| V05-H | 第五卷 修星之晶 | Volume Five: Cultivation-Star Crystal | 沿器物现行名，标题省冠词，不泄控制机制。 |
| V06-H | 第六卷 初入天运 | Volume Six: First Steps into Tianyun | 沿V06已裁完整题名和星／宗双指；不擅补Planet或School。 |
| V07-H | 第七卷 名震罗天 | Volume Seven: A Name That Shakes Luotian | 沿完整题名，Shakes是声名而非物理震域。 |
| V08-H | 第八卷 联盟隐秘 | Volume Eight: Secrets of the Alliance | 沿完整题名，复数Secrets不锁唯一文件，也非Secret Alliance组织改名。 |
| V09-H | 第九卷 云海之巅 | Volume Nine: At the Summit of the Cloud Sea | 沿完整题名，留地域与登高叠义，不造实体山顶。 |
| V10-H | 第十卷 叱咤界内 | Volume Ten: A Voice That Shakes the Inner Realm | 沿完整题名，Inner Realm是地域而非个人境界；声势非一次喊叫或统治全宇宙。 |
| V11-H | 第十一卷 远古谜团 | Volume Eleven: Mysteries of the Distant Past | 沿完整题名，复数谜团不提前给答案、人物或第三魂身份。 |
| V12-H | 第十二卷 仙罡第十阳 | Volume Twelve: The Tenth Sun of Xiangang | 沿完整题名，Tenth Sun保称誉序列而非第十颗天体；不加王林姓名或把后文传闻提前认证。 |
| V13-H | 第十三卷 灯火阑珊 | Volume Thirteen: Where the Lamplight Fades | 沿完整题名，Lamplight Fades不改全暗或璀璨；不补找寻者、重逢或具体结局。 |

## 完整英语回读与有价值的取舍

2026-10-28本人以整段中文对照读完上述23项，再脱离中文顺读全部目标文本。简介的声音由宣言、人物梗概、警句／问句、水域相忘、术理排比，再回到人物旅程和传奇预告；这段副文本本身有P4/P8近复，不能为英语紧凑删成一段。两段保相同道路回声，并以keen mind对tenacity保聪睿／坚韧的差别。常态小说过去时不强压此处宣传性概述；这里用现在时使叙述、邀读和预告连贯。

P4把逗号链分成进入道路／艰难前行两句，比堆叠一个超长分词句自然；没有把平庸 aptitude写成愚笨，也没有用聪慧抵消资质限制。P8保Watch的邀请而不再点名王林，照中文的平凡少年回叙；重写成另一段新情节或合并P4都会损失原貌。P5用cultivating reality保当前已裁析真路线；只写“Cultivation—what is it?”更轻却删掉所修对象与真字回声。英语reality有哲学陌生感，是受控选择，不借后文解释替它定唯一教义。

P6不将江湖泛化为the world，保河湖的舒展尾音；也不补“let us”强定说者群体。P7三次cultivating在英文中有真正平行作用，后三个名词组承类别而非具体招式。P9保杀人直白及五项急列，不用“adventures and battles”概括替代。P10采用a biography centered on来传达“修心”的名人传主题，保源文高昂的感叹，不加“true story”“official biography”或现实史料资格。

十三卷连续读来，从ordinary boy到blood shadows、name、wind、crystal、new steps、renown、secrets、summit、voice、mysteries、tenth sun，最后收于lamplight。此处继承既准标题的声势变化，不为制造统一句型重写名。所有卷序以Volume +英文数词+冒号实现，十三项顺序与数值一一相等；没有额外章目、卷简介、英文版通行标题或目录来源。

## 实际QA与冻结边界

实际调用现成`validate_metadata_translation`，显式指向本候选文件并消费准确生成的metadata source：valid=true，present=true，status=draft，23/23源项覆盖，0空英文，0 errors，0 warnings。另以现行JSON Schema检查通过，直接核一对一ID序列、逐项source hash、源metadata总hash及subject投影；全部清单直接输入hash在交付前再次匹配当前bytes；标准`translation_work_package_subject_sha256(milestone_id="M5", scope=TR-META既有成员, documents=[本JSON])`得到本件唯一subject值。QA是结构／覆盖证据，不声称全书translation-qa或PROJECT门槛已通过。

这是本人新生产和完整自读，不是独立双语counter-review或adjudication。M5只需本包真实producer责任；将来若另获M6授权，其完整独立链仍须真实执行。未改正式表、状态账、工作包控制、源文、project.json、既冻案卷；无外部英文版／平台目录、网络研究、Git、上传或发布。input-manifest与metadata准确候选bytes在本件提交时由本人确认；下游仅消费其正式领域原件及本文明确引用的现存证据。
