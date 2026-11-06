# 本次最终A的实际阅读范围

任务 `01a1ae91-4d6a-7912-bb24-c7ffff2f6984`，TR-V05内SU391—396最终A。身份由本job宿主stdout.jsonl第一条thread.started取得；P/C各自同类事件也已只读核对，三身份不同。本文件仅记录阅读与核验事实；具体文学处分见adjudication.md。

## 全段双语及独立英语顺读

| 单元 | 全部段范围 | 本次双语实际显示区间 | 段数 | 题名中文／英文 |
|---|---|---|---:|---|
| SU-000391 | P0001—P0067 | 1—34；35—67 | 67 | 惊变／A Shocking Turn |
| SU-000392 | P0001—P0080 | 1—25；26—80 | 80 | 天道来临／The Heavenly Dao Descends |
| SU-000393 | P0001—P0074 | 1—38；39—74 | 74 | 天意弄人／Heaven's Will Toys with Us |
| SU-000394 | P0001—P0070 | 1—12；13—50；51—70 | 70 | 道心／Dao-Heart |
| SU-000395 | P0001—P0074 | 1—35；36—74 | 74 | 婴变（一）／Primordial-Infant Transformation (I) |
| SU-000396 | P0001—P0076 | 1—20；21—76 | 76 | 故人／An Old Acquaintance |
| 合计 | 完整有序、无缺段 | 13连续区间，九次双语显示 | 441 | 六题全读 |

本人在上述逐段对照时实际阅读每个生成中文段和候选英文，包括独立音响段、回忆引语、解释段及抒情段。正文显示没有截断。范围按稳定paragraph_id选择，不按中文显示章号或source_line索引JSONL。

全部双语阅读完成后，另以391＋392、393＋394、395＋396三次只显示英语的连续阅读，完成全441段和六题的顺读，均无截断。五项after在内存按segment ID和exact before加入，其他英文仍为指定基底；未保存全章镜像。P32始终为原句，未将C比较句偷加为候选。

六个完整source-unit记录实际读至末字段：源题、单元身份、critical hash、边界、flags及patch_ids等均可见。六件target unit.notes完整读取，全部指向同一领域原件 `data/editorial/m5/local-20261028/v05-391-398/production-notes.md`；该件全文实读。441个segment完整字段检查，只有target_segment_id、source_paragraph_ids、en，无单独note字段；六源单元patch_ids均空。原notes与无须新增脚注的旧A限制保留，不以无segment注释冒无notes。

## 必要邻接：不计本片覆盖

- SU-000390-P0058—P0078，21段完整双语：虎是否离去、带伤取果返回、果之用途与王林出现，核391开头回叙及人物关系。
- SU-000397-P0001—P0008，8段完整双语：曾祖、祖宅、遭掳儿童、家传先祖之物与生死疑问，核396末逃难场景的信息上限。

共29段，不是390／397全章审裁。相邻题名和notes指针随显示可见，不增本次六题分母。397P5的已存最低语境处理只继承，不新增中文修补或替邻片接受。436P19是旧有效载体后证，另行列于下节，不并入29或441。

## 直接原件与真实读取边界

所有路径相对于仓库根，bytes／SHA256见input-locks.json。以下不重嵌另一份完整旧链或全表。

1. **本次P与C。** `data/editorial/m6/v05/read-391-396-20261106/job-01/`四件producer-reading.md、changes.json、input-locks.json、output-locks.json全文；`data/editorial/m6/v05/counter-391-396-20261106/job-01/`四件counter-review.md、reading-scope.md、input-locks.json、output-locks.json全文。所有输出与锁逐件验证。早期合并工具显示超过预算的说明输出未作为完整阅读依据，相关风格／品味、P报告／changes和C报告后来分别完整取回；正文与英语顺读从未靠截断显示计完成。
2. **本职规则。** 根AGENTS.md全文；translation-production.md L1—101（职责、上下文、卷级及M6合同）；translation-style-guide.md、taste-profile.md全文。当前AGENTS与P/C锁相同，无更新差分；未全文读continuation，不接其他角色待办或M7实施。宿主request仅只读观察gpt-6-astra／xhigh启动配置，stdout仅取thread.started身份，不把可变宿主日志冻结为领域输入。
3. **源与基底。** paragraphs-BFB1F7BD9B4C.jsonl实际读上述441＋29选定zh_critical原段；source-units-8E0A7047DCB2.jsonl完整六条元数据；zh-critical-B180D6461297.txt只核字节身份，未声称另读全书。六target文件实际全读且逐字等于指定Git edb8cca217b424e02b647f79716cbddfaba9e7fc；390／397 target仅上述邻段。
4. **M5责任和notes。** v05-391-398/production-notes.md全文，包含397—398旧作者说明，但不将读说明计作那两章正文阅读。v05-455-457/volume-producer-dossier.md L1—60，读卷范围、真实责任、源身份、旧生产分区与连续性入口；未接全卷史。volume-input-manifest.json仅顶层结构和完整inputs身份列表，未重新核67份卷正文。data/nomenclature/manifest.json与data/termbase/corpus-manifest.json全文，作为身份背景，不跟随退役build地址。
5. **391旧有效链。** `data/editorial/m5/local-20261028/v05-391-398/local-issues-01/` 下producer/producer.md、producer/proposals.jsonl、producer/producer-p2.md、producer/proposals-p2.jsonl、counter-review/counter-review.md、adjudication/adjudication.md六件全文。实际核旧原P30及P2P36完整target_en与候选一致；旧原P36只作为替代差异历史阅读，未恢复。材质／储寿机制／树关系／献魂及不加新注等限度随原A继承。未打开其中历史外链或递归其全部上游，未另签旧词名接受。
6. **TITLES现行准确记录。** 现有scripts/judgment_references.py全文读其只读接口并实际调用read_judgment_view。选择 `data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022.producer.reading.json`，明确Git 340d9c4e502b9ae3a60f0f9593f50b4d82941674原件同前缀.producer.json（4662757 B，SHA 8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D），验证完整展开相等；文学实读只到完整/item_records/159、/169。对应cultural-20261022-adjudication/adjudication.json的/item_adjudications/159、/169也全部字段实读。完整展开验证不冒全包文学重读。
7. **TITLES既准实际用法与C/A。** 同attempts前缀的M3-titles-20261007-local-issues/original-evidence/01a1148f-9ada-7e61-858b-cb220212e74a/producer.md L102、114、120、140和259—262完整行；M3-titles-20261011-delegated-final/item-adjudication.tsv表头及L25、102完整行，含C意见与A限定；同目录adjudication.md责任／版本开头至L45及完整AH07 L53—58，已包含完整AH03。其他组随定位可见不算新称谓审裁。旧行内build仅是历史原址，实际读取领域保留原件；空actual_uses不是免读准用理由。
8. **436P19后证。** `data/editorial/m5/local-20261028/v05-431-438/` 的production-notes.md，定向读取436完整节L64—75、P3回接L46／48及相关定位行；local-issues-01/producer/producer-p3.md与proposals-p3.jsonl全文（含其完整中英载体）；adjudication/adjudication.md输入身份／有效组合L1—42、完整§2.6 L78—85及registered-disciple旧根定位行。未读436全章，不重开七项八载体，其余组随定位出现不扩大本人范围。旧C反馈在P3及A中的记录只按原已裁责任继承，未冒称本人重读该包完整C或重新审裁旧A。

旧英语选项、整表及完整载体仅引用准确原件。此处的字段和行数是实际读取定位，不是另一套接受层，也不要求逐条重签不变旧稿。未用全局hash搜索、旧build恢复或新的定位服务。

## 核验与处分对应

本次核了44件直接文件的bytes／SHA（C输入所列40件加C自身四件）。P/C锁自身hash均与派单相等，各输出与各锁相符。六基底字节匹配指定Git；六source critical hash相符；67＋80＋74＋70＋74＋76＝441个有序唯一非空一对一映射；五个before、source段SHA及after非空差异均核合；旧原P30＋P2P36仍精确一致。宿主三条thread.started和配置只作观察身份，不因日志增长引入输入漂移。

这些窄核没有代替新阅读。A的实际新增判断在adjudication.md：五改采用、P强诊断收窄、P32不采新句及全片未变场景的具体理由。P32是已处置的不采建议，不是未决待办。尚存的源数字／时间／叶级等张力、文化用法限制、声源和三处末卷源疑均保原限度；无新增必修／hold，不关闭别处mandatory notes。

仅写本job四指定文件，按apply_patch落盘；没有正式译文、源、表、收据、Git、安装、上传、派生或全库QA／阶段freeze。本片最终A完成后停止，卷级合成和正式接受仍归根任务。
