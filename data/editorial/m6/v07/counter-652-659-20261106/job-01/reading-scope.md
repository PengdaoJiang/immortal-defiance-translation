# V07 SU652–659：本C实际读域

counter_reviewer_task_id: 01a1af16-3de4-7921-ab71-7182c7e2135a
producer_task_id: 01a1af04-da74-7be2-ab1b-c6d36d283861
scope: 468段；八题；全部适用notes

## 两轮正文与前接口

本人第一轮依652、653、654、655、656、657、658、659顺序，完整显示并对读各单元全部zh_critical和准确候选en，分母64／56／47／59／63／62／60／57，共468。源对象从data/source/history/paragraphs-BFB1F7BD9B4C.jsonl按paragraph_id选取；单元标题及完整单元对象从data/source/history/source-units-8E0A7047DCB2.jsonl按source_unit_id取。source_line只作锚点，不当JSONL行号。whole Chinese文本仅核身份，文学阅读通过指定paragraph对象完成。

英文准确输入是Git edb8cca217b424e02b647f79716cbddfaba9e7fc:translation/en/units/SU-000652.json至SU-000659.json，加data/editorial/m6/v07/read-652-659-20261106/job-01/changes.json的六个完整en。只在进程内组装，逐before、source、target数组和pointer断言，未保存整章镜像或改写对象格式。

第二轮在命名原件核读后，另行连续读全体准确英语、八题和八个unit notes引用，按652–653、654–655、656–657、658–659四次完整输出至各末段。这轮不是第一轮的英文读数复用，不是差分抽样。各segment只有target_segment_id、source_paragraph_ids、en；检查了全体字段，没有segment notes。共同notes原件完整读174行；一次工具中段截断另补L86–125，覆盖原显示遗漏，含神通后继、653最终闭合等，不把截断部分冒已读。659P54整注实际全文读，并在原P／旧C／旧A链中核其不可分条件。

前接口仅当前translation/en/units/SU-000651.json之P51–55及header中英：20018 B，SHA256 388600E6ECF0378757330D7248F902442A6AF8DB79777BBC1EC5672586A15CE2。丹药效力、修为试探及二十万仙玉，接652换视角后回修炼成立。651的其他notes仅看到header链接，未将该全notes原件或其余50段记成新读。没有读取660正文或给予邻章接受。

## 已实际读的锁定P与旧链

data/editorial/m6/v07/read-652-659-20261106/job-01/下producer-reading.md、changes.json、input-locks.json、output-locks.json全部完整读。首次联合显示中截断的changes与input另行完整重取；不以解析成功代阅读。

根AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md均完整读。当前状态／权限采用派工摘录，未读整执行入口或他职待办。

data/editorial/m5/local-20261029/v07-652-659/production-notes.md完整至Batch completion boundary；同域local-issues/producer/下carefree-title-surfaces.md、carefree-title-surfaces-p2.md、palm-thunder.md、palm-thunder-p2.md、659-enmity-phrase.md、659-enmity-phrase-p2.md六件完整；local-issues/counter-review/counter-review.md及adjudication/adjudication.md完整。五个有效英语载体与候选逐字核同，原完整必注两位置核同。旧C/A的实际外部访问仅继承，不转署为本C访问。

data/editorial/m5/local-20261029/v07-860-867/volume-producer-dossier.md完整阅读其责任、组装与条件说明；其中别批／别卷正文输入未展开，不将dossier作者的读域记成本人正文阅读，也未执行其中旧待办或重做卷审。

## 必要命名消费范围

以下均为data/nomenclature/batches/attempts/内准确原件。完整byte/SHA沿P input-locks.json的/references所列原锁，通过本C input-locks.json准确引用；此处列本人真正读到的选择，不镜像其整表。

| 原件 | 完整选读位置 |
|---|---|
| M3-N2N4-20261011-ABILITIES.cultural-20261022.producer.reading.json | reader原件metadata；/document/item_records/1、/44全部字段 |
| 同ABILITIES stem的-counter/counter-review.json；-adjudication/adjudication.json | /item_reviews/1、/44；/item_adjudications/1、/44完整 |
| M3-N2N4-20261011-ABILITIES.rework-02-20261015.producer.json | /item_records/1/exact_current_projection/item及/44对应item完整 |
| M3-N2N4-20261011-CULTURE.cultural-20261022.producer.reading.json | reader metadata；/document/item_records/11完整 |
| 同CULTURE stem的-counter/counter-review.json；-adjudication/adjudication.json | /item_reviews/11；/item_adjudications/11完整 |
| M3-N2N4-20261011-CULTURE.final-20261013.producer.json | /item_records/11/exact_current_projection/item完整 |
| M3-N2N4-20261011-MATERIALS.cultural-20261022.producer.reading.json | reader metadata；/document/item_records/62完整 |
| 同MATERIALS stem的-counter/counter-review.json；-adjudication/adjudication.json | /item_reviews/62；/item_adjudications/62完整 |
| M3-N2N4-20261011-MATERIALS.final-20261013.producer.json | /item_records/62/exact_current_projection/item完整 |
| M3-N2N4-20261011-TECHNIQUES.cultural-20261022.producer.reading.json | reader metadata；/document/item_records/58、/61、/247完整 |
| 同TECHNIQUES stem的-counter/counter-review.json；-adjudication/adjudication.json | /item_reviews/58、/61、/247；/item_adjudications/58、/61、/247完整 |
| M3-N2N4-20261011-TECHNIQUES.final-20261013.producer.json | /item_records/58/exact_current_projection/item及/61对应item完整；/247 item本身在reader已有全文 |
| M3-N2N4-M5-NEW16-20261024.producer.json、.counter-review.json、.adjudication.json | /item_records/3、/item_reviews/3、/item_adjudications/3全部字段 |
| M3-cultural-20261011-complete/P-BZ-producer.md | L54–68完整 |
| 同目录P-BZ-use-decisions.md | L204–215、L266完整 |
| M3-abilities-20261007-complete/producer-inherited.md | L85–101、L390–397、L650–659完整 |
| 同目录counter-item-review.md | L5–10、L49–53完整 |
| 同目录adjudication.md | L1–17全文 |
| M3-materials-20261007-complete/producer-choices.md | L68–74完整 |

两个明定必要历史用法文件按固定Git 340d9c4e502b9ae3a60f0f9593f50b4d82941674读准确字节，仅显示指定完整对象：

- data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022/current-assets/M3-N2N4-20261011-CULTURE.final-20261013/actual-use-current.jsonl：L19、225。
- data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.cultural-20261022/current-assets/M3-N2N4-20261011-TECHNIQUES.final-20261013/actual-use-current.jsonl：L59、518。

未复原旧树、旧build或按hash全局寻找。reader内的其它原件边按本份明确范围继承，没有为存储整理递归追读整个M1–M5。原先pending用法是历史记录，当前接受仍依准确当前P/C/A。各外源URL、访问日及未获原页限制保留于这些原件；本C未新作外部考据。

## 实际用法与窄检

本片所有命名实际用法在完整双语范围内读到。重点相互核验了十三supernatural用法、653两称面及657–659同人简称、655–657因果／轮回扩形、653／654怀璧、658心意五行诀／金诀和658–659寂灭指／矿脉。人物称谓、地名、境阶、术法、器物、度量及相关notes并未因无新词头而省读；未变上游全史未重新研究。

检查仅本片：源单元hash、468个源段hash及连续唯一ID、对应target ID、数量64／56／47／59／63／62／60／57、八题、notes原引用、六完整before及pointer、candidate byte/SHA、五有效旧载体和完整必注。53项P共享输入和三件P锁稿的原始B/SHA均复核相符；P输出锁本身另锁。中文原件不改，source不重建，不跑全库QA。

这些机械检查证明准确对象与覆盖，不证明文学接受。正文与旧链的判断由counter-review.md独立说明。原三全书源疑不在本轮全书重审范围；其既有边界仍有效。仅冻结本job三个本人产物，交根后停止，待不同真实A。
