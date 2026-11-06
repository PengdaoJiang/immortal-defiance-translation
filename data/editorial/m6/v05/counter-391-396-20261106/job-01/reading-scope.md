# 独立C实际阅读范围与输入定位

任务：`01a1ae73-3235-77a2-babf-5cedf453f5c9`。本 job 唯一 `thread.started.thread_id` 为身份来源。职责只到既有 TR-V05 内 SU-000391—SU-000396 的完整独立反审；本表记阅读事实，不设逐章接受链。

## 完整正文、题名与notes

| 单元 | 完整源段范围 | 双语实读分段 | 段数 | 章题：中文／候选英文 | C处分 |
|---|---|---|---:|---|---|
| SU-000391 | P0001—P0067 | 1—34；35—67 | 67 | 惊变／A Shocking Turn | 支持P37改动，其余保留 |
| SU-000392 | P0001—P0080 | 1—25；26—80 | 80 | 天道来临／The Heavenly Dao Descends | 支持P16改动，其余保留 |
| SU-000393 | P0001—P0074 | 1—38；39—74 | 74 | 天意弄人／Heaven's Will Toys with Us | 完整保留 |
| SU-000394 | P0001—P0070 | 1—12；13—50；51—70 | 70 | 道心／Dao-Heart | 支持P30/P34/P50改动；P32非阻断建议；当前其余字节保留 |
| SU-000395 | P0001—P0074 | 1—35；36—74 | 74 | 婴变（一）／Primordial-Infant Transformation (I) | 完整保留 |
| SU-000396 | P0001—P0076 | 1—40；41—76 | 76 | 故人／An Old Acquaintance | 完整保留 |
| 合计 | 无遗漏、无重复计数 | 13个连续显示区间 | 441 | 六题全读 | 五改支持，非A接受 |

以上13个区间按391至396顺序逐段显示并实际对照中文、候选英文，正文显示均未截断。每个英文segment与唯一稳定paragraph ID对应，不以总字数推覆盖。中文来自 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的zh_critical；六个metadata完整记录来自 `data/source/history/source-units-8E0A7047DCB2.jsonl`。各自source_line仅作源锚信息。

在全片双语核读完成后，再以**391＋392、393＋394、395＋396**三次连续显示完成全部441段候选英语和六题的顺读；这三次也无截断。没有省略重复呼声、回忆引语、战斗音响段或说明段。该顺读检验实际候选的声音与承接，不把五项after孤立当作全文。

六题各有当地功能：391兼顾献身破封与关系变化，不窄作战争题；392保当时“天道”认知，不倒灌393怀疑；393与人物“天意弄人”呼声相接；394保修道与留心的双重回响；395保(I)而不提前认证晋阶；396以王卓旧识为入口，不偷填后段家族信息。均支持保留。

六个unit的notes字段完整检查，均为同一准确领域 `data/editorial/m5/local-20261028/v05-391-398/production-notes.md`，该文件已全文实际读。441个segment只有target_segment_id、source_paragraph_ids、en三个字段，无另附segment note；六个source unit无patch。保留原notes载体及SU391旧A无需新脚注的决定，未删除或关闭其他mandatory notes。

## 另外实读的邻接，不计441

- SU-000390-P0058—P0078，21完整中英段：病中呼虎、让其选择离开、带伤取果归来、王林识果，给391开头的回叙与威胁提供接口。
- SU-000397-P0001—P0008，8完整中英段：逃难夫妇谈曾祖、祖宅、血启遗物与家传先祖，给396末的悬念与传闻声源提供接口。

合计29邻段；不是390或397整章覆盖。邻章题名／notes指针随视图可见不计新增题名反审；397P5的源表层及已存最低语境处理只作邻接继承，不新增中文校改或接受。

## 实际有效局部链与字段

本节所有路径均相对于仓库根。准确bytes／SHA256在本 job input-locks.json，不复制旧整表或整链负载。

1. **本次P**：`data/editorial/m6/v05/read-391-396-20261106/job-01/` 内producer-reading.md、changes.json、input-locks.json、output-locks.json全部完整实读；三实际P输出与派单给出的hash及P冻结锁相合。六件基底逐字等于指定Git `edb8cca217b424e02b647f79716cbddfaba9e7fc`；五before全部精确命中。组合只在内存，不输出整章文件。
2. **M5作者与卷责任**：v05-391-398/production-notes.md全文，包括其中397—398说明，但不把读作者说明算作读对应正文；v05-455-457/volume-producer-dossier.md只取开头1—60行的真实责任、源身份、范围限度和391开场入口，不递归其余卷史。volume-input-manifest.json只核本件身份、顶层schema及inputs中的源／命名／风格身份；不检查67件全卷文件、不把旧政策hash当作当前指令。
3. **SU391寿符／仙遗树**：完整读 `data/editorial/m5/local-20261028/v05-391-398/local-issues-01/` 下producer/producer.md、producer/proposals.jsonl、producer/producer-p2.md、producer/proposals-p2.jsonl、counter-review/counter-review.md、adjudication/adjudication.md六件。完整有效集为原P30＋P2P36，候选实际使用已逐字核等。旧P36作为必要差异历史阅读，不能恢复。有关材质、储寿、树体谱系、献魂机制和不加注的限制完整保留；未继续访问其中旧外链或重读其全部上游。
4. **TITLES准确reader**：`data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022.producer.reading.json` 经现有 `scripts.judgment_references.read_judgment_view` 只读验证。显式原件为同前缀.producer.json，Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`，4662757 B，SHA `8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D`。验证完整展开与原件相等；本人文学实读限完整/item_records/159与/169，不声称全包实读。对应cultural-20261022-adjudication/adjudication.json的/item_adjudications/159、/169完整实读。
5. **TITLES必要旧用法**：共同前缀 `data/nomenclature/batches/attempts/`。原 `M3-titles-20261007-local-issues/original-evidence/01a1148f-9ada-7e61-858b-cb220212e74a/producer.md` L102、114、120、140及259—262完整行；`M3-titles-20261011-delegated-final/item-adjudication.tsv`表头与L25、L102完整行，含真实C意见及A限度；同域adjudication.md开头责任／有效版本说明与完整AH03、AH07。定位输出另带少量其他共享组文字，不计为新命名审裁覆盖。没有因旧表含build路径而恢复该地址；实际消费上列保留领域原件。
6. **SU436同师承后证**：`data/editorial/m5/local-20261028/v05-431-438/production-notes.md`的436章节、P3回接与registered-disciple相关说明；其 `local-issues-01/producer/producer-p3.md`、唯一proposals-p3.jsonl载体完整实读；adjudication/adjudication.md的输入身份／有效组合及完整§2.6，必要记名准根指针。原注释、相邻标题等随定位显示，不能算本次完整434—438阅读。未读436全章，未重审其七项八载体，不声称旧A审过394P50新句。
7. **本职规则**：根AGENTS.md全文；translation-production.md本职责任、上下文及M6合同；translation-style-guide.md与taste-profile.md全文。没有全文读continuation或接续其他任务待办。data/nomenclature/manifest.json及data/termbase/corpus-manifest.json完整读取只作现行身份与范围背景，不跟随退役build依赖。zh-critical文本仅核文件身份，实际中文阅读在paragraph JSONL，不冒称另读全书txt。judgment_references.py读现有只读reader接口并实际调用，不另建定位系统。

早期联合显示的说明／旧链输出曾有截断，所需政策条款、P可读稿和436 §2.6随后定点重新取回；没有把截断计作完整阅读。完整文学正文及英语顺读均按上述可见区间实读。所有未改命名仍继承其原作者的真实准用及现行限制；除了列明的两个TITLES记录和SU391／436局部依赖，没有声称重新读命名全库。

## 窄核、未决与停止点

实际核验：P锁列36件直接输入的bytes／SHA均吻合；P三件输出及output-lock身份吻合；六基底与指定Git相同；六单元共441个非空有序一对一映射、六题、source critical hash一致；五项source段hash与zh_critical字节一致，before精确命中、after非空且不同；原P30＋P2P36不变。当前根规则与P记录相同，无需重开全文或历史。

仅394P32有非阻断句法建议，范围与比较句见counter-review.md，未加入候选。五改及其他正文的独立理由在该报告，不由本表布尔值代替。没有源修建议或新增hold；三处末卷未决及其他mandatory notes保持原限度，未由本片闭合。

输出只为本 job 四指定文件，以apply_patch写入。未写正式译文、源文、台账、收据、旧冻结件或Git；未派生、未发消息给其他辅助、未上传、未运行全库QA／阶段freeze。本人确认记录准确后以output-locks冻结三件输出；后续只交主任务安排不同真实A。本片完成即停止。

