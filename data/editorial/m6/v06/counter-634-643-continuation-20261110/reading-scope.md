# SU634–643 本C实际阅读范围

实作者 `/root/advance_translation_m6/review_v06_634_643`；P真实任务 `/root/advance_translation_m6/produce_v06_634_649`。P根和三子件完整本人读。每个列出的段落均是完整critical中文/current+候选英语双语，另轮完整候选英语连续通读，不以差异行、数量或自动检查代替。

- SU634：P1–54，54段；完整题名、unit.notes、段注缺键；另轮54段候选英语。
- SU635：P1–35，35段；完整题名、unit.notes、段注缺键；另轮35段候选英语。
- SU636：P1–66，66段；完整题名、unit.notes、现有缺键和候选P31完整注；另轮66段候选英语。
- SU637：P1–59，59段；完整题名、unit.notes、段注缺键；另轮59段候选英语。
- SU638：P1–62，62段；完整题名、unit.notes、段注缺键；另轮62段候选英语。
- SU639：P1–69，69段；完整题名、unit.notes、段注缺键；另轮69段候选英语。
- SU640：P1–76，76段；完整题名、unit.notes、现有缺键和候选P66完整注；另轮76段候选英语。
- SU641：P1–48，48段；完整题名、unit.notes、段注缺键；另轮48段候选英语。
- SU642：P1–80，80段；完整题名、unit.notes、段注缺键；另轮80段候选英语。
- SU643：P1–63，63段；完整题名、unit.notes、P45现存整注和全部缺键；另轮63段候选英语。

总计10单元612段、10题、10个完整unit.notes字符串。基底存在段注1处、缺键611；候选整段注3处、缺键609。另轮英语612段，不是第三方读数。8个完整en after与2个整段注after全部支持，其余保持原样。第一次634–635展示因重复CURRENT/CANDIDATE而被截断，后来把相同字段只展示一次并重读完整二章，补足而非隐瞒截断。

接口完整双语：633P66–80、644P1–15，共30段。633/644整文件hash、完整单元范围加载只为身份；未据此签全章文学接受。644–649不是新增覆盖；没有读V07 production-notes。真实卷尾643的题名中End of Volume也已读。

## 直接原件

input-locks.json逐件列出39个实际直接证据及精确read_scope，不把所有被引用文档算成本人阅读。

完整文档：AGENTS、taste-profile、translation-style-guide、combined-adjudication；前片618–633 A output根和完整adjudication；634–641与642–643两份production-notes；634–641/local-issues-01六件（P1/P2两说明两提案、C、A）、local-issues-02四件（P、提案、C、A）、642–643/local-issues四件（P1、P2、C、A）；498–505/local-issues-02完整A；abilities complete完整A、artifacts complete完整A、cultural complete完整A。

定点完整字段：ABILITIES cultural producer.reading /document/item_records/1、rework-02原P exact_current_projection的item与rendering_candidates、cultural有效A /item_adjudications/1。ARTIFACTS m5-eight-source producer.reading /document/item_records/2、final原P exact_current_projection的item与rendering_candidates、有效A /item_adjudications/2。包含实际用途与有效继承状态，不只搜索词面。

定点完整行段：abilities原P385–411、C item1–14、C use1–48；artifact-naming481–492及360–377；cultural P-BZ106–111及203–209；species decisions30–37及producer165–174（171整段实际用法）。没有重读这些材料引用的所有源库、外站、历史构建；没有读species A或前片P618–633根/子件。旧裁决按作者责任继承，不冒其完整旧阅读为己有。

## 身份与成本边界

源只从固定索引的633–644范围定点读取，索引SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。24个范围496,932 bytes、753段源记录是鉴别成本，不是文学覆盖。源容器只blob/size，guards只blob，未全文hash或读guard正文。选定身份核对55非源文件9,236,381 bytes，加539,241-byte索引；精确成本和一次schema断言错误后的局部修正见input-locks。这个计量不是所有反复展示/阅读I/O的总数。

派工HEAD4d0fc88b26107ba8e9a8b240d7d21a206cf8b6bb；写input锁时观察HEAD9ae478e0178411de12a9ce16afe3adedc983d7ee。所选内容身份均匹配P冻结依赖；无关HEAD推进不触发全库重读。输入锁包含每个实际读范围、字节和hash，而非笼统“全已审”。

本人三子件最终完整读回后才作首冻作者声明。结构检查若执行，限一次本四件、0依赖；它不能证实作者阅读、命名适用性或文学接受。没有安装、正式QA、源修正、旧锁改写、Git/index/账本写、派工或上传。C仅支持当前十项候选并明确排除报告误述，等待独立A。
