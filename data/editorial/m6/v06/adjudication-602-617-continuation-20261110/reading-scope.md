# SU602–617：最终A的实际阅读与操作范围

唯一作者 `/root/advance_translation_m6/adjudicate_v06_602_617`。实际P/C分别为 `/root/advance_translation_m6/produce_v06_602_617`、`/root/advance_translation_m6/review_v06_602_617`。这是本人阅读记录，其他角色原件中的已读、外访及QA声明不转为本人的工作。

## 两轮完整文学阅读

第一轮按稳定SU及P顺序，亲读602–617所有912个critical中文完整段、当前英文完整段、逐字段应用唯一P操作后的完整候选段。每个单元同时完整读题名、unit.notes的实际值及全部存在的segment.notes；没有只看命中句。随后独立另轮连续读602–617的912段候选英语，含原有和新加整注，不把首次双语展示的英语再计成另一轮。

各单元实际段数：602=58，603=54，604=63，605=52，606=57，607=53，608=57，609=54；610=56，611=60，612=77，613=45，614=52，615=55，616=58，617=61。前八448、后八464，总912。前六合计337；早期口头进度的347为计数笔误，不进入覆盖记录。

16题名和16完整unit.notes原字不变。unit.notes分别指向两份M5 production-notes，二者全文另已亲读，不把读一个路径字符串冒称读完文件。既有6条整注为610P21、614P2、615P20、615P53、617P2、617P10；候选新增完整注为602P33、602P53，均全文读且与原P/production-notes逐字核同。基底有906处缺键，新增2后剩904；没有空串/null，也未以机械缺键清点替代文学审阅。

直接双语接口只有601P43–54的12段和618P1–10的10段，共22个不同段。读取器认证了整个601/618容器范围，但未把未显示余段计入文学通读，更未批准两邻章完整英语。源范围读取18单元共1024行、698654B，是机械访问量，不是1024段文学接受；本职接受仍16单元912段。

## 完整有效P/C与直接原件

完整读当前P的producer-reading.md、changes.json、input-locks.json、output-locks.json及当前C的counter-review.md、reading-scope.md、input-locks.json、output-locks.json，共8件。各自作者、原始锁和真实责任保持原样；C锁定准确P根。P全部15项连完整before/after、整注、源锚、理由均读；工具输出截断处以分段重取补齐后才作全读声明。

本片两份M5 production-notes全文实读。15份有效本地原件全文实读：
- 602–609/local-issues：三份producer（blood-sigil-surface、reported-capital及02），三份counter（counter-review、reported-capital-counter-review及02）和最终adjudication，共7份。
- 610–617/local-issues：source-proposals.jsonl及p2、counter-review及p2、最终adjudication，共5份。
- 610–617/local-issues-02：五记录proposals.jsonl、完整counter-review、完整adjudication，共3份。

这15份包含实际所有竞争、原损失、C异议、旧A必修及真实后继，未只读最终支持结论。602P53有效正文取P2、必注取P1；615P20同样取P2正文及原整注。源损和命名注必须保持整条，不缩成issue标签。

另全文读两份已有效局部A：v06-498-505/local-issues-02的阴阳虚实二意表达/方向界线，v06-538-545/local-issues-01的Exalted Beast/Dragon path披露界线。此次只继承与615/608/612实际使用有关的限制，不声称旧82/236源段由本人重读。此前586–601最终A的根、完整adjudication及installation三件全文读，未扩为前片979段复审。

## 三个改动命名根的原文阅读

全部精确文件行与字段、当前身份及P原锁行见自身input-locks.json；没有另抄全表/整历史链。三个当前reading记录完整展开：ARTIFACTS item2、ORGANIZATIONS item30、CULTURE item51，分别为storage pouch、Tianyun School、immortal power。每个都直接跟到保留final producer的完整rendering_candidates数组，读全部备选与条件，再读对应current A完整条目，非以original_record_ref代替原文。

三份有效包A（M3-artifacts-20261007-complete、M3-organizations-20261007-complete、M3-cultural-20261011-complete的adjudication.md）均全文读，但只为本片具体根与使用边界，不重裁原316/211/206全包。原实质选择另读：
- AY artifact-naming.md 483–500整行，含489 storage pouch完整比较及语法/实际使用限制。
- organizations producer-inherited.md 215–241整行，含226 Tianyun School完整比较；item-opinions.tsv表头与32完整行。
- culture P-BZ-producer.md 12–32十三气/力完整选择块；C-DD-item-review.md 62完整行；P-CU-item-index.tsv表头与53完整行。索引只是定位，未替代BZ实质选择。

三根18份文件的明确字段/行范围构成实际命名阅读，没有读完整大型JSON包的虚称，也未把包A引用的外部文化网页当本人重访。602及其它保留称形的真正局部裁决由上述完整原件承载；未遇新文化用途需要另造名称。

## 源版本与有限技术核对

阅读snapshot为 `b6d3c98a28c6991db00bd6eeb019f57cf542dcab`；后来的有限相关身份核对在 `35ddc7b7b51174f677f76faf4262302c5845f353` 完成。选定文学输入未变；新unit-note技术扩展的准确规范/脚本差分已读，与本片segment操作无冲突，不因此重读文学。外部已认证索引 `../pinned-source-index-v2.json` 为539241B、SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。源容器使用既有scoped_source范围读取；两source guard仅取Git身份，未读取整部中文/补丁blob。critical源仍B180D646…基准，没有重建源。

最终选定71条显式当前路径身份，其中69条非源容器工作树内容核同，P/C根及孩子共8件。direct_P_C_inputs逐项选P原manifest中63个已有准确row，C原manifest中准确P根和三个孩子共4row；历史commit/read_scope不重签，当前直接source/target/interface身份另明列。初核74条包含旧程序规范3条；它们是已读程序背景，未被提升成必须不变的文学输入。当前checker真实身份另记在root，不回改P/C。没有递归提升全部历史依赖为当前要求。

15个唯一操作各自核source ID/TID、源line/critical/diplomatic hash、patch IDs、unit hash/anchor及完整before/after。13个存在before字符串和15个after字符串hash核同；2缺键的before为null且presence=false。内存逆操作准确恢复16基底对象。16题及unit.notes、6旧注、所有未选segment字段/状态不动。此为有限身份/精确载荷检查，不是正式QA或文学接受的机器证明。

历史只读一个明确指定SU602 Git blob（M5 commit 9f9d13d94eac30731142fdc1577bb298eb5ff2b9），整文件19586B/SHA256 2b3784c4…与当前相同，两注键早已缺失；完整注在原P和累计生产说明仍在。没有把此事实说成新丢失，也没有追扫其它历史。

规范全文实读AGENTS、translation-style-guide、taste-profile、optimized-translation和combined-adjudication。check_role_draft.py全文仅供自身结构流程；结构参考740–755 A不作为内容/作者确认模板。所有项目import均使用python3 -B及唯一全新/tmp pycache_prefix。只写本域adjudication.md、reading-scope.md、input-locks.json、output-locks.json四件。

## 本人确认与首冻边界

本文及adjudication.md所述阅读与判断已由本人完成；自身三个子件的最终完整读回事实由首冻root的本人确认记录，不预签别人的阅读。首冻前只运行一次指定check_role_draft.py，范围限自身四件，结果和成本随root记录。检查不跟依赖、不读正式正文、不能证明文学接受。首次有限核对因比较P输出row额外元数据与C精确身份row时过严相等而停在只读阶段，未写产物；改为比较相同path/bytes/hash后完整核对通过。此非权限拒绝/源冲突，也不是重跑正式QA。

没有spawn、联系同伴、英文版本查找、全库扫描、prepare、正式QA、native、cold、源重建、cache删除或Git/index/remote写入。正式中文/英文、旧锁、代码与台账均未改。四件首冻之后不改；首次冻结UTC与准确bytes/SHA仅由最终root/交接报告给出。
