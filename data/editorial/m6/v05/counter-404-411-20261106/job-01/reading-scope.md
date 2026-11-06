# TR-V05 SU404—411：C 实际阅读范围

2026-11-06；独立 C `01a1aef0-555e-7171-bc6c-8e9312c07796`。身份来自本 job 的首个 thread.started，不取 owner 或环境身份。所有路径相对仓库根；完整判断在同目录 counter-review.md。本件记录已做的阅读及其边界，不是待办或新接受层。

## 准确版本与全文覆盖

P 域：`data/editorial/m6/v05/read-404-411-20261106/job-01/`。四件完整实读，P 三件内容锁及 manifest 本身的准确身份见本 C input-locks.json。原 P 为 `01a1aed5-8f30-7b00-ba61-87138c88336e`；其 thread.started 与本 C 已分别核对。

八单元读取明确 Git `edb8cca217b424e02b647f79716cbddfaba9e7fc` 原字节，不以正在变化的工作树替代基底。候选在内存中仅将 P changes.json 的33个 en before 精确替换为 after。所有33项完整 before、after、理由均读，再将整章候选与生成的中文 critical 文逐段对读，最后按源序独立顺读八章完整候选英语。未落地另一份候选正文或链镜像。

|单元|完整双语源段|源单元记录／标题|候选英语顺读|全部注释|
|---|---:|---|---|---|
|SU-000404|P1—67，67段|完整；The Second Vermilion Bird? Situ Nan?|完整67段|完整|
|SU-000405|P1—62，62段|完整；Qian Feng|完整62段|完整，含 P23 不可拆 P2 注|
|SU-000406|P1—60，60段|完整；Primordial-Infant Transformation (Final)|完整60段|完整|
|SU-000407|P1—60，60段|完整；The Vermilion Bird Master|完整60段|完整，P46/P60 两 segment notes|
|SU-000408|P1—74，74段|完整；None Wiser Than an Emperor|完整74段，P54 也实读|完整，P40 segment note；P54 无注事实已核|
|SU-000409|P1—69，69段|完整；Situ Nan|完整69段|完整，P50 segment note|
|SU-000410|P1—68，68段|完整；The Boy|完整68段|完整，P41 segment note|
|SU-000411|P1—60，60段|完整；The Cultivation-Star Crystal|完整60段|完整|

合计520段、八题；八单元的 unit notes 均读，其指向的两份完整累计 production-notes 也已读。五份完整 segment notes 原文及其有效后继已读、逐字核对，未只读注释摘要。英文二次顺读按404/405、406/407、408/409、410/411顺序完成，未以术名检索替代。早先有截断的 P/旧链工具输出已分段补齐，截断内容未算作已读。

源输入按 P input-locks.json#/source_inputs 两个准确域原件读取：paragraphs-BFB1F7BD9B4C.jsonl 仅取所派 paragraph_id 对应的 zh_critical；source-units-8E0A7047DCB2.jsonl 实际读取八条完整记录。source_line 不当 JSONL 行号；整文件摘要只确认内容身份，绝不等于读完全书。critical corpus SHA256 为 B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0。

## 七个独立接口

前接403P69—72完整中英，使用当前已装 SU-000403.json（21728 B，A9CE4223BA60747086812F61EAE07BBC44063ED27F4153BC6038E83897BB6E5C），没有恢复旧403。后接412P1—3完整中英，SU-000412.json（19506 B，0AEEC5A526C666D82E9BB0F61A8F030E6CB7AB16462F19FAD06EB5DF5A05B59F）。只核入场承诺/授幡讲述以及棺木位置/出尸衔接；七段另计，不并入520，也不新增邻章生产或接受。

## 职责与有效 M5 链

根 AGENTS.md、本职 translation-production.md、translation-style-guide.md、taste-profile.md 全读；准确身份在 P input-locks.json#/governing_documents，当前内容已核同版。只消费派工摘入的现行状态/暂停边界；未读整份 continuation、别角色 backlog 或历史流水。继承 M5 accepted 676cd0d2361d45efea7d6967ba5e46fd247fc569，无 M7/远端/效率研究授权。

以下数字为 P input-locks.json#/m5_domain_originals 的零基索引，仅复用它的路径/bytes/SHA，不复制全表；各文件均从其领域原件实际读取。

|原件索引与链|实际阅读及本片消费|
|---|---|
|0 · v05-399-406/production-notes.md|完整178行，含全部适用后继；P23 的 Required complete P2 note · inseparable from P23（L146—148）全文联合消费。L152 把405P11后退者摘要成王林，不采为事实。|
|1 · v05-407-414/production-notes.md|完整累计文件，包括末尾完成后继、五源注及 local-issues-02 限度；其中片外摘要只作既准上下文。|
|2 · v05-455-457/volume-producer-dossier.md|只读 L1—29、L85—90、L150—176 的职责、相关接口/场景及注释条件；不重审455—457或全卷。|
|3—6 · five-local-names P/P2/C/A|四件全读，含颜色理由 P2 和全部六载体；本片新审405P25、406P12/P13，另三载体及引述邻文只为旧链证据。|
|7—10 · banner-host P/P2/C/A|四件全读；完整405P23与索引0的P2整注不可拆。保源“魂幡”、亿级魂群、十二主魂及主/分幡条件，不按旧P1唯一字面解继续推导。|
|11—15 · 五源 P1/P2/P3/C/A|五件全读及全部五个有效全文/整注。P2有效407P46、408P40；P1有效407P60、409P50；P3有效410P41。不得把该链覆盖延伸至408P54。|
|16—19 · local-issues-02 P/P2/C/A|四件全读，五称面八载体及全部未决；本片实际409P21、411P49与连续司马复指。片外六载体仅为锁链阅读，不算新覆盖。|

所有旧有效判断按其完整条件和实际身份继承；旧格式/责任记录未被新角色标签代签。全书三处源疑、沈姓源面、食者/资/可以的限度、声源、数目和不明动机不因继承或本次技术核验而自动释疑。原 Tusi 后继保持。

## 当前术名准根的实际读取

路径、原字节版本、明确 Git 与对应 A 均直接引用 P input-locks.json#/nomenclature_existing_readers 的0—5项。用既有 scripts/judgment_references.py::read_judgment_view 读取 declared reader，并由其明确 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 提供所需原版本；脚本完整读过。未复活 build 地址、未搜全局哈希、未把 reader 物理缓存变化当文学改动。下表 item 下标为零基；所有列示 item 对应的 A item 均完整读。

|reader 索引／包|确切 item|实际读取的 P 范围与用途|
|---|---|---|
|0 · TITLES|15|完整 exact_current_projection；country/rank 普通类别与专名区分。|
|1 · OTHER|8；4|8完整 exact_current_projection；4的 item/selection/promotion。主魂统摄类与两处普通神通类的实际用法分别审。|
|2 · ARTIFACTS|2|item/selection/promotion；八个 pouch 实际载体。|
|3 · 0079|9、10、18、20、29、32、81|item/selection；婴变连字符与相邻元婴/问鼎及 Extreme/Dao/Origin 三境分层。未把 P 的额外 item31 初查算本 C 阅读。|
|4 · CULTURE|8、18|item/selection；five elements 与 Dao of Heaven 的已准合法路线。|
|5 · SPECIES|19、56|item/selection；轮回树/祖灵树，仍受完整 M5 当地未决和非等同条件约束。|

另实际读 P input-locks.json#/nomenclature_relevant_retained_originals 的必要部分：

|零基索引|实读范围|
|---|---|
|0|TITLES 原 producer L49—58，完整 AH country/rank 段。|
|1|delegated-final item-adjudication.tsv L7，适用条及真实职责。|
|2|相应 adjudication.md L29—32，AH01。|
|3|OTHER literary.md L163 与 L191，完整两行。|
|4|OTHER 原 adjudication.md L1—42，含完整魂系统和普通术类理由。|
|5|ARTIFACTS 原 artifact-naming.md L489，完整储物袋条。|
|6|相应 adjudication.md L45，完整适用段。|
|7|0079 remaining adjudication.md L19—35，相关境阶讨论；未用其中旧候选替代现行选择。|
|8|CULTURE P-CU-item-index.tsv L10 与 L20，分别完整五行、天道条；L10是本 C 明示增加的相关读取。|
|9|CULTURE 原 adjudication.md L17，完整适用段。|

不据外部词的宗教关联、bag 的可理解性或同字命中自动判错，也不借当前准根授权全局替换。FORMATIONS 的阵眼无命中搜索是 P 做的有限工作，本 C 未重复，不能升级为全史否证。旧文化研究只继承被指明且实读的有效判断，没有声称本次新外部查证。

## 本职核验与未决

窄范围机械核验：54个选定直接域文件内容身份（P前三件、源两件、职责四件、M5二十件、邻章两件、保留原件十件、六个reader与其A共十二件、既有reader脚本一件），另核 P manifest 自身和八个明确 Git 基底；54不包括未读的 P 有限搜索输入，不代表54件全文文学覆盖。

已核33个唯一 en 指针的完整 before；520源段ID、逐段内容摘要、八单元段数及记录；所有非en字段/题注未变；八候选逻辑摘要均等于 P 输出锁；五个有效源接口的完整en/notes相等。P的 scoped validator结果仅继承为技术证据，本 C 没有重跑全量QA或novel_pipeline转换，也未生成正式目标。

处置计数：33修改段支持；486其他未改且非依赖段支持；408P54一段实读且保留源面/注释限制。共520。该限制不扩大到针眼有直接源支持的408P55，也不阻塞其余33修改。未来新P54载体需准确版本的独立检查和最终A；本 C 不提供替代正文/英文注。

未写源、正式目标、收据、旧锁或 Git；未读全书/全历史，未找现成英译或平台资料，未派生辅助。本人确认上述阅读确已完成，成果仅在当前授权 C job 四件中；冻结前三件并交根后停止。完成 C 不能自动接受候选。

