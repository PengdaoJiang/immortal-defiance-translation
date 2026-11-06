# V05 SU404—411 最终A实际阅读范围

实际任务 `01a1af12-2ce1-7d42-ac61-a4f0caad0a66`，2026-11-06。本人先读根AGENTS及production/style/taste适用规范；冻结前核其准确字节未变，未重复全文读取同版AGENTS，未读整执行入口、别职待办或历史流水。派工中的当前状态/暂停边界为本次授权输入。

## 新读正文与独立英语轮

|SU|新读逐段中英|另轮完整英语|源题 / 英题|
|---|---:|---:|---|
|404|P1—67：67|67|二代朱雀？司徒南？ / The Second Vermilion Bird? Situ Nan?|
|405|P1—62：62|62|乾风 / Qian Feng|
|406|P1—60：60|60|婴变（终） / Primordial-Infant Transformation (Final)|
|407|P1—60：60|60|朱雀子 / The Vermilion Bird Master|
|408|P1—74：74|74|聪明莫若帝王 / None Wiser Than an Emperor|
|409|P1—69：69|69|司徒南 / Situ Nan|
|410|P1—68：68|68|童子 / The Boy|
|411|P1—60：60|60|修星之晶 / The Cultivation-Star Crystal|
|合计|520|520|八源题、八英题|

先按SU顺序逐段显示准确zh_critical、候选完整en及存在的完整segment notes，再在全部双语完成后另轮只按候选英语顺序404—411阅读（显示题、unit元数据和全部segment notes）。不是只读33差分，不用C的520或局部C的43冒称本人阅读。每次显示的候选都依明确Git基底＋原P33差分＋局部P P54完整注在内存组成，未写整章镜像。脚本只验证/显示原字段，不自动翻译或修辞。

中文按paragraph_id从指定history文件取zh_critical，逐段核critical SHA；source-units按source_unit_id取八记录。未把source_line当JSONL物理行。八个unit notes字段均读，并读其所指两份累计production-notes全文；六个segment notes（旧五处及408P54新增）均连同所在完整en读，两轮英语均未省略注。405P23完整P2必注位于unit note所指399—406 production-notes的146—148行，不误当segment notes键。

中文/英文两端接口另读：当前安装403P69—72共4段及412P1—3共3段。不计入520，不声称两章全读。403采用21728B/A9CE4223BA60747086812F61EAE07BBC44063ED27F4153BC6038E83897BB6E5C当前接口，未用旧Git403。

## 四角色锁链

完整读取原P的producer-reading.md、changes.json、input-locks.json、output-locks.json；完整C的counter-review.md、reading-scope.md及两锁；局部P同类四件；局部C同类四件。实际读共16件，包括全部理由、反案、未决、旧链实际用法与每个差分，非仅读摘要/锁。

四域完整路径及字节列于input-locks.json的role_inputs。原P和完整C分别保自身全片责任，局部P/C保新读43段及后续全C消费的实际范围。本人据全链作最终裁定，未给局部C添520新读署名。P54本身作为全520之一新读；局部链的解释对49/55/56/60等处的使用又在全文时序中核对。

## 必要M5原件的实际读取

以下编号为已锁原P input-locks.json的 `/m5_domain_originals` 零起下标；它存准确领域路径、bytes/SHA，本份引用该完整既有表而不再重嵌。

- [0] 399—406 production-notes.md全文，含历次有效后继、405P23完整P2注和第152行两处误记；输出有截断处已补读到末尾。
- [1] 407—414 production-notes.md全文，含累计旧注、后继及末尾；输出截断的开头已补读。
- [2] volume-producer-dossier.md实际读1—29、85—90、150—176行：责任、必要输入、相关场景/声音及继承条件。未声称整卷dossier全文或整卷文学再审。
- [3—6] 五称面P/P2/C/A完整四件；读六完整旧载体，当前范围实际使用为405P25、406P12/P13，其他旧载体只属链证据。
- [7—10] banner-host P/P2/C/A完整四件；完整消费405P23正文、P2整注、计幡真竞争及已有准边，不再另造中文问题。
- [11—15] 五源P1/P2/P3/C/A完整五件；P2覆盖407P46/408P40，P1有效407P60/409P50，P3覆盖410P41；全en和完整mandatory_segment_notes与候选核等。
- [16—19] 八载体命名P/P2/C/A完整四件；全部五记录和八旧载体及四P2后继均读。本份实际正文使用仅409P21/411P49；另六不是本A新读邻章全文。

保留旧真实P/C/A身份及接受条件，不重署旧文学作者。继承历史不是新增分派；引用旧完整载体不表示扩大本份520段范围。

## 准根与读取方式

沿原P `/nomenclature_existing_readers` 的0—5，使用现有 `scripts/judgment_references.py::read_judgment_view` 及各reading.json明确指定的原件Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。现有reader展开所需准确原字节后只阅读下述字段；没有复原旧工作树、全局按哈希搜件、复制全链或建立新搬迁表。

|包及零起item下标|实际文学读域|
|---|---|
|TITLES [15]|完整exact_current_projection及对应完整item_adjudications[15]|
|OTHER [8]|完整exact_current_projection及对应完整A item|
|OTHER [4]|exact_current_projection的item/selection/promotion（存在者）及对应完整A item|
|ARTIFACTS [2]|同上字段及对应完整A item|
|0079 [9,10,18,20,29,32,81]|同上字段及逐条完整A item；不声称原P曾导航的31也由本A读过|
|CULTURE [8,18]|同上字段及逐条完整A item|
|SPECIES [19,56]|同上字段及逐条完整A item|

原P零起下标6的FORMATIONS reader的负向导航没有由本A重做，不计本A已读对象。已有中文文化/命名结论照实际有效范围继承；本次不新做外部研究或论证作者直接借典。

另直接读原P `/nomenclature_relevant_retained_originals` 十件中的必要段/整行：

|零起下标|实际读取位置|
|---|---|
|0|TITLES原producer 49—58行，country/rank|
|1|item-adjudication.tsv第7完整行|
|2|TITLES委派A 29—32行AH01|
|3|OTHER literary第163、191完整行：chief soul、普通supernatural art/ability|
|4|OTHER A 1—42行|
|5|artifact-naming第489完整行AY489 storage pouch|
|6|ARTIFACTS A第45完整段|
|7|0079 A 19—35行|
|8|CULTURE索引第10、20完整行；本A实际比原P该条定位多读第10行五行相关行，第20行为Dao of Heaven|
|9|CULTURE A第17完整段|

这些是准确准根/限义核对，不等于重读全部命名包P/C/A。当前新P/C链则完整16件，旧必要文学局部链完整读取，二者不混称。旧M1有限导航通过局部P/C的完整记录消费，本A未新读底层M1原件、未补全史否定检索；没有宣称全史不存在P54意见。

## 窄核与限制

在输入读取后，核80个必要领域/明确Git对象的bytes/SHA，包括16件本轮P/C原件、源文件、八Git基底、两接口文件、四规范、20件旧M5领域原件、十件命名局部原件及六reader各自reader/original/A。既有reader代码另记其准确字节身份。全文件哈希不作文学阅读数。

断言33唯一指针/exact before、520唯一paragraph_id及critical摘要、八unit critical身份和段数、完整注的新增/保留操作；五源en/notes字段相等、八载体链在本份两处en相等、七候选逻辑摘要继承原P及408联合摘要相合。没有重跑novel_pipeline、全库QA或生成源；现有P/C QA按记录范围继承，不转署成本A执行。

本A与两P、两C真实身份相互不同。本job及三个CLI前角的首thread.started只作身份只读定位，不锁仍增长的宿主日志；native C按派工及冻结原件保留。无辅助派生、互投、自动化、Git写入、外传、正式文本或中文修改。输出仅本job四件；前三件个人回读后冻结，output-locks不自哈希。
