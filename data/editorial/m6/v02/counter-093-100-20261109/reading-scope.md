# SU93—100 独立 C：本人真实读域

C：`/root/integrate_optimized_mainline/review_v02_093_100`；P：`/root/integrate_optimized_mainline/produce_v02_093_100`。固定读取Git `8acbd5722740863b41cbbbd63eaa164c318d49dc`。本件记实际阅读，不把加载、hash核验、P自报或元数据里的所有指针当文学实读。

## 1. 完整新P链与候选构成

完整读 `data/editorial/m6/v02/read-093-100-20261109/` 的 producer-reading.md、changes.json、input-locks.json、output-locks.json。所有八项完整before／after、before/after SHA、source_anchors、理由、题注状态、八章保留判断、文化边界及原依赖读域均读；早期显示截断的报告末段／输入中段已另补。四件准确身份与对应P task_id已验证，未改一字。

八份目标base与P所用1121830d的完整bytes／SHA／blob相同。唯一候选是当前八base加P的八个完整after，不是另一个临时润色稿；本文引用的竞争措辞只用于判断，不进入候选。

## 2. 全274段双语与另轮连续英语

| 单元 | 完整双语段域 | 另轮仅英语连续阅读 | P改／C支持改 | P留／C支持留 |
|---|---|---|---:|---:|
| SU93 | P1—28 | P1—28 | 0 | 28 |
| SU94 | P1—32 | P1—32 | 0 | 32 |
| SU95 | P1—37 | P1—37 | 1 | 36 |
| SU96 | P1—34 | P1—34 | 5 | 29 |
| SU97 | P1—29 | P1—29 | 1 | 28 |
| SU98 | P1—39 | P1—39 | 1 | 38 |
| SU99 | P1—40 | P1—40 | 0 | 40 |
| SU100 | P1—35 | P1—35 | 0 | 35 |

合计274。第一轮按93/94、95/96、97/98、99/100完整段落显示中文critical和唯一组合英语，逐段对回；之后另轮按同一连续次序完整读英语，不夹中文核对。每轮都有所有八题；全注在双语时逐段检查，96P22整注在英语轮亦完整重读。八个delta另与P before/after及原能力实用限制核读，不凭术语命中代整段判断。

八条unit.notes完整字段已读。273个segment.notes缺键、一条96P22非空整注、零null、零空串；本C不归一化。两实题An Old Acquaintance／Liu Mei及六空题保留。源单元题头、missing-title、完整source/target IDs与hash作为定位读过；旧draft status不替代新的文学处分。

## 3. 真正必要接口与源读取能力

- SU92：已安装现稿P35—46共12段完整双语，另读完整题／unit.notes字段；其余正文未读。
- SU101：当前draft P1—12共12段完整双语，另读完整题／unit.notes字段；其余正文未读。
- 直接生成源实读298唯一段。API按十单元返回350段，返回但未显示／未读的52段不计覆盖。源读取字节247616，索引539241字节；数值是机械读量，不是文学覆盖。
- 实际调用 `Snapshot(repo,8acbd...,index,index_sha)` 与 `scoped_source.read(snapshot,index_path,index_sha,[SU92…SU101])`；认证项目history原件的所选byte ranges。source_line只作元数据，不当物理行数。未调用build、cold admission、全源重建或全库QA。
- 旧准件内完整引用70P32及220P81已见，属于继承材料的引文，未另用scoped_source取这两章，不加算直接源读域。

## 4. 必要继承材料的实读范围

所有准确文件bytes／SHA／Git blob和下列局部定位记入input-locks，不复制整条旧史。

1. AGENTS、translation-style-guide、taste-profile、translation-unit schema全文。Snapshot L38—78接口／实现、scoped_source当前所显示完整实现与judgment reader L87—末尾定义用于准确读取，不给技术代码文学批准。
2. 85—92 installation全文、最终A adjudication全文、该A output-locks全文。只继承已安装左接口、四整注及既有条件；没有重新读其417正文、原16件链或再裁87P27。原A input-locks未打开，不把P引用它的读记转署本人。
3. M5 SU93、SU94及SU97—100六份独立production说明全文。v02-095-108 production按开头及SU096段读取；命令实际显示L1—94，也见到其中102／103／108／107的说明，但这些不是本C的新目标文学读域，不消费其远章结论。96P22所依local-issues A全文实读，只继承该锚英文＋整注的有效范围。
4. ABILITIES reading表示由实际`read_judgment_view`验证与固定Git340d9c4原件等值；展开后完整实读 `/item_records/5,7`，并读当前C `/item_reviews/5,7`、A `/item_adjudications/5,7`。原能力P L179—200、L398、L400；原C L7—14；原A全文。其元数据里的其它对象、远章或证据地址未递归重读。97P3确在原P L199，是容器／液体关系和当时较短表达的真实边，不只读一个英文词头。
5. Purple Palace：SU220完整draft production L7—20及P81/Purple Palace命中上下两行作指向；`su220-purple-palace/english/producer/producer-en.md`、唯一english-proposals.jsonl、英语C、英语A及中文A五件全文。只继承根、单称方法、原证据层级和未知，96P34新句由本次P/C判断，旧220接受不自动搬移。未读SU220正式unit、未回溯217或BL/DD全史、未新访网页。
6. ALLUSIONS reading表示经同一API与固定Git340d9c4原件验证；完整读 `/item_records/125`、当前C/A对应125，以及actual-use-current L126、L300两条完整记录。包含U087明确99P4条件／将来，继承原有效根、实际用法、出处及限制，不改署早期P/C/A，不把该次技术展开当全包文学阅读。
7. 独立有限文化定位：items.tsv、TP4-materials-v2.md及5DDC input-dispositions仅检索物竞天择、弱肉强食、不共戴天、97P21及100P19准确串。完整读5DDC `/dispositions/105`、原r1 C L127及原r1 A全文；它们实际仅限定凡人界的泛文化挂接，不能证明两成句的源流已审。无命中不是全历史缺审／无来源证明，未做全史负证或新外源结论。

本C未打开dossiers.tsv、rendering-candidates.tsv或manifest.json；这些虽在P完整input-locks里出现，不能据元数据声明本人读过。未读整篇continuation、其它待办或平台目录／既有英译。

## 5. 反审与冻结边界

counter-review.md对八个准确after逐项支持，也对所有266保留段按连续场景明示处分。97P21、Purple Palace、96P22整注及100P35源方向有单独理由；无新增必修不等于未知已关闭。输入锁和机械检查只确认审查对象准确，不代文学意见。

本人完成报告、本文与input-locks全部回读，确认准确读域和边界后才首次签output-locks。C不是最终A，不授正式安装、unit.status升级、整卷接受或M7。父为唯一正式出口；本目录以外无文学／源／状态／台账／收据／continuation／Git／Drive写入，无派生助手或联系其它helper。
