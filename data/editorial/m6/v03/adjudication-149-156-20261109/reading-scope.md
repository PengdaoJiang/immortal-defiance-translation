# SU149—156 本A实际阅读与版本边界

真实A为 `/root/integrate_optimized_mainline/adjudicate_v03_149_156`，2026-11-09（UTC）。本文件只记本人实际工作，不承借P/C或旧A的第一人称阅读声明。

## 两轮全文和接口

| SU | critical中文＋最终候选英语逐段对读 | 完成全部双语后另轮纯英语顺读 | 题／完整unit notes |
|---|---|---|---|
| 149 | P1—100，100段 | P1—100，100段 | 已读并保留 |
| 150 | P1—45，45段 | P1—45，45段 | 已读并保留 |
| 151 | P1—50，50段 | P1—50，50段 | 已读并保留 |
| 152 | P1—52，52段 | P1—52，52段 | 已读并保留 |
| 153 | P1—99，99段 | P1—99，99段 | 已读并保留 |
| 154 | P1—52，52段 | P1—52，52段 | 已读并保留 |
| 155 | P1—95，95段 | P1—95，95段 | 已读并保留 |
| 156 | P1—44，44段 | P1—44，44段 | 已读并保留 |

两轮均为同一个含17完整after的最终对象，不先审13条再推算补四条。第一轮同时展示全部unit字段、八题和notes，逐段检查全部537个segment.notes缺键；第二轮在第一轮全部结束后按源序以英语连续阅读。一次双语输出截断的149P93—150P4已另行逐段补全；所有后续展示截断的必要命名字段和旧包内容亦按原路径／字段／行域补读，没有将截断当全文。两轮537各一次不计1074个不同源段。

另外完整双语读148P35—49（15）及157P1—12（12），合27。后者未含冰风罩推断；157P48只在旧命名完整载体中读过，单独声明不混接口计数。接口阅读不批准邻章；随原件读到的其它范围外载体也不算本片源文覆盖。题／注的全部保留理由及连续场景处分在adjudication.md。

## 实际reader与历史版本的区别

1. 派工固定本轮来源基底为 `2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`，不以其他并行任务推进的HEAD换输入。八unit及两个接口的当前保留域原件都逐件量bytes／SHA，与P的 `/inputs/25—34` 准确相同。
2. P原锁把这些unit指向 `edb8cca217b424e02b647f79716cbddfaba9e7fc`。本轮尝试读取该旧revision下148路径失败；随后按现行授权读取同路径同字节领域原件。**目标正文及接口实际reader为current-retained-domain-file，不声称实际读到旧edb Git对象。** 旧revision仅保存P版本出处，未检出旧树、造镜像或全局搜hash。
3. `/inputs/35,38,41,49,52,59,65,68,71,74,77,80,83,86` 的命名P实际以各记录明确指定的 `340d9c4e502b9ae3a60f0f9593f50b4d82941674:path` 读取，bytes／SHA全部吻合；这是实际读取历史Git对象，与上一类不同。
4. 其余被选现有说明、命名C/A及行域原件都在P所指当前领域路径读取，逐件bytes／SHA吻合。上述97条非源、非AGENTS原件均直接验证相同；身份核验不等于每个大文件全文文学新读，准确选读见下文。
5. AGENTS是现行11-09授权规则，完整读取的是21510B／E78235DC258605D853C6C0E6C9FA4F289B791F0875D4FDDF561693028A2826F9，不冒作P输入0旧17784B同字节规则。production、style、taste三个正文全部读，且与P输入1—3同字节。
6. 生成源从固定Snapshot经已有scoped_source.read按稳定unit ID有界取得。认证索引SHA为9F66429F65707362A264A8958255D9AB15A64EE0939BA8EFC5A4701690B2A0CA；索引只作本机可再生读取工具，不把本机绝对路径列为持久依赖。持久来源仍为data/source/history的两个原件，身份详input-locks。一次取十个unit的范围数据为495689B、678段，文学实读只声称上述537＋27；取到而未展示阅读的其余记录不冒作已读。source_line是源锚属性，不是JSONL物理行。没有重建源或重哈希整源当全文阅读。

## 当前P/C与完整生产说明

当前P域 `data/editorial/m6/v03/read-149-156-20261106/job-01/` 的producer-reading.md、changes.json、input-locks.json、output-locks.json全文实际读；C域 `data/editorial/m6/v03/counter-149-156-20261106/job-01/` 的counter-review.md、reading-scope.md、input-locks.json、output-locks.json亦全文读。八件精确身份独立列在本input的current_P_C_chain。P/C各三输出与其输出锁也已逐件核同。

以下均为P input-locks.json的零基inputs索引；原表有准确路径／bytes／SHA，本文只记实际读域，不复刻100条全表。

- 1—3：translation-production、translation-style-guide、taste-profile全文。AGENTS按上述现行版本另列。
- 4—9：两组production-notes、SU152／SU154／SU156原production与volume-root-alignment全文。SU156实际读已保留data领域原件，不恢复注内旧build路径。
- 10—13：Yin-Yang School局部producer、完整proposals、C、A全文。
- 14—17：Tianzhu局部同四件全文，含文化证据、India等竞争方案与实际声源。
- 18—22：寄生蛟蛇等local-issues-02的producer、完整proposals、C、A及P2全文。全部20行／18不同载体随原件读过；P2只撤回祖魔旧理由错误，不改载体。范围外内容不被本A重签。
- 23—24：按稳定ID读上述源记录与八unit题头／绑定／patch字段，不通读全源历史。
- 25—34：八unit全体字段及两个指定接口。实际读取方式区别如上。
- 87—95：Icewind Cover、Celestial Dipper Country、Realm of Tranquil Extinction三套指定英语P、C、A全文，包含所有完整载体、竞争理由、来源层级、不同角色实际访问与未决。不是只查本片出现的一行。

## 必要命名字段、准根与文化证据

P大包仅读被指明的有效文学字段：item的中文义界、selected rendering的完整文学评估／构式／限制、selection、必要owner及当前N3／N4、相关NAME、有效原P解释。对应C/A的完整item记录已读。没有新读所有旧候选、全体外源表、全书actual-use展开或纯hash清单；未变有效判断与用途通过准确链继承，不能把旧字段的historical candidate字样覆盖当前A。原件内历史地址只作为出处，不成为需复活的运行依赖。

| P／C／A索引 | 对应零基条目 | 实际依赖 |
|---|---|---|
| 35／36／37 | 0、8 | Primordial Infant实体／Stage，必要所选及完整C/A |
| 38／39／40 | 25、32 | original spirit、yin and yang；当前N4大小写／索引与正文关系 |
| 41／42／43 | 4、14、17、18、22 | Drawing、Divine Way衍生法、Five-Element Passage、Earth-Passage、Reverse-Flow |
| 49／50／51 | 7、140、141 | Corpse Yin School、School of Baleful Demons、Tiangang School |
| 52／53／54 | 111 | Yezizai整体名，NAME结构未定与披露 |
| 59／60／61 | 10、139、145、146、148、17 | 许／徐／赵／汪／孟／古，本名和短称／称号。148完整n3当前原P解释、后继优先及原责任已读，不以旧后出条款压早称号 |
| 65／66／67 | 5、67 | Giant Demon Clan、primal beast |
| 68／69／70 | 10、38 | ancient teleportation formation与五行阵不同实例；当前原P操作 |
| 71／72／73 | 14、15、16、17、24、223、228 | 国／星、Fireburn、修魔海、水镜门、碎星乱、域外战场；国名与水镜门的完整当前N4关系及Fireburn操作 |
| 74／75／76 | 11、12、13、74 | 三丹及supreme-grade spirit stone，药物功效条件与品质 |
| 77／78／79 | 2、5、6、18、27、34 | 袋、简、符、防御玉符、舟及后见青龙玉简全名边界 |
| 80／81／82 | 10 | Duanmu Ji复姓和八极号。C为/root/m3_final_four_repairs_c_20261018，A为01a14c2f-00e7-77b3-969e-a51349dc7796，不因字段名称不同把责任记null |
| 83／84／85 | 128、145、11、12、15、17 | 六欲、天地老人、国级99／100／137／161 |
| 86／96／97 | 3、4、5 | 三个当前完整item_records和完整C/A，包括n2／n3／n4、原链、actual_uses引用与限度；不声称引用已全递归展开 |

以下按准确原件行域实际读，行号是这些文本文件的一基物理行，不与source_line混同：

| P索引 | 实读行域 |
|---|---|
| 44 | 35—41、61 |
| 45 | 161、172—173 |
| 46 | 160 |
| 47 | 20—22、83 |
| 48 | 6、16、19—20、24、376、587 |
| 55 | 27、42—61、71—76、101—105 |
| 56 | 60—79、131—139 |
| 57 | 315、487—496 |
| 58 | 17—21、49—56 |
| 62 | 140—151 |
| 63 | 76—80 |
| 64 | 12 |
| 98 | 1—15、29—33 |
| 99 | 1—8、39—44 |

必要来源的用途和竞争实际在adjudication.md处分。没有重新联网；MOE、Benn、Pregadio、Merriam-Webster、DILA等证据的原URL、访问日、普通／专业资格及失败访问限度仍归原作者，不冒成新外访。TP022/E27/R03等未变中文责任沿准确有效链承接，不新建旧研究镜像。未使用已有小说英译或平台目录。

## 窄核、回读与未执行项

直接核97条非源／非AGENTS输入精确身份；现行AGENTS另锁，两个源身份由已认证索引及固定Snapshot读取协议绑定。核537个target/source稳定ID一对一、critical文本hash及八unit source hash、17处before／pointer／源字段一致；非en字段及notes缺键保留。仅在内存应用17个after，没有写整章镜像。源内10个有patch段按既有生成值保留，本input记录实际patch IDs；本A未新增patch。

参考v12/adjudication-1789-1792-20261106的直接证据结构，不复制文学理由；冻结前按父任务给定combined-final-adjudication/v1记录唯一真实P/C的original17组件，不造第二链。direct_P_C_inputs仅列已实读的当前规则／生产／局部命名选边和C的四个P原件，历史必要读域仍沿P精确原表与实际reader选择。新写的adjudication.md、reading-scope.md、input-locks.json均须本人完整实际回读确认后才首次写output-locks；其author_confirmation记录该实际确认。manifest不递归锁自身，单独报告自身bytes／SHA。

没有读整页continuation、全库QA／测试／cold／freeze-stage，没有源重建、安装、状态／收据写入、Git索引／ref／commit／push或旧CLI联系，没有派生助手或互投。只写本域四件。后续正式检查不是本A已完成事项，整卷及全M6结论不由本片代签；M6结束停止，不启M7。
