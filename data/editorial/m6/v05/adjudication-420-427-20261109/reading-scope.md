# A实际阅读范围：SU420—427

实际A：`/root/integrate_optimized_mainline/adjudicate_v05_420_427`。固定Git：`22c6afe0122125c090fdeff6ac6bd47525aed5d5`。以下是已完成阅读，不是计划；对象身份锁在input-locks.json，锁不能替代阅读。

## 完整P/C链

完整读P read-420-427-20261109四件（producer-reading.md、changes.json、input-locks.json、output-locks.json），完整读C counter-420-427-20261109四件（counter-review.md、reading-scope.md、input-locks.json、output-locks.json）。大输出被截断的C manifest部分另行分段补读；没有把截断输出算全文。接受时仍剔除P三处说明误记及C枝条／剑尖误记，详见裁定报告。

## 目标正文、八题与第二轮英语

- SU420 P1—56，source_line27148—27203：双语56段，另轮英语56段；The Giant Beneath the Corpse Yin School／尸阴宗地下的巨人。
- SU421 P1—57，27207—27263：双语57段，另轮英语57段；Cao Yidou／曹一斗。
- SU422 P1—58，27267—27324：双语58段，另轮英语58段；Save Me…／救我……。
- SU423 P1—59，27328—27386：双语59段，另轮英语59段；Lei Ji／雷吉。
- SU424 P1—40，27390—27429：双语40段，另轮英语40段；Different Daos／道不同。
- SU425 P1—61，27433—27493：双语61段，另轮英语61段；Beyond Tripod-Questioning／问鼎之上。
- SU426 P1—60，27497—27556：双语60段，另轮英语60段；The Vermilion Bird Master's Madness (I)／朱雀子的疯狂（一）。
- SU427 P1—58，27560—27617：双语58段，另轮英语58段；The Vermilion Bird Master's Madness (Conclusion)／朱雀子的疯狂（终）。

准确英语始终为当前固定八base加P14个after，没有另一个A改写候选。第一轮逐章同时展示critical与候选；第二轮按420—422、423—425、426—427连续展示英语，449段全部读完。八题中英文及11个所选source unit manifests实际读过。标题不改。449个目标segment notes逐一显示为missing；8个unit notes为非空字符串，420—422指415—422 production-notes，423—427指423—430 production-notes。没有null／空串被代为缺失。

## 接口及源API边界

双语实读416P20—24五段；已安装419P1—69全69段；当前428P1—17十七段，共91段；相应标题、notes状态亦读。用于计划／既成行动、上一场景人物称面与符纹、进入限制与名额的当地判断。不扩大成完整416／428阅读。

先验证父目录pinned-source-index-v2.json SHA `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`，实际调用mainline_bridge.Snapshot及scoped_source.read。API按416、419—428共11unit取643段、433790字节；文学实读449+91=540段，余103段未读。source_line为原源行。重复核验／展示不增加独立段数。未全源扫描、重建索引、跑cold或全库QA。

## 完整notes与必要原件

完整读AGENTS.md；完整读两份production-notes（415—422：99行；423—430：144行），包括所有源注、说明、现行后继和范围外说明。完整读423—430 local-issues原P method-and-source-surfaces.md和有效adjudication.md。425P55、426P21、426P52正文＋原完整源注＋有效A整组保留。全文读说明并不等于重读其列出的428—430或全书其他正文。

完整读412—419 installation与adjudication正文，承继已安装有效责任，不逐个递归重开其旧P/C及未选竞争包。完整读combined-adjudication流程文档；mainline_bridge.py的Snapshot／证据／基础读取契约1—100行、scoped_source.py全文、combined_adjudication.py1—290行相关精确选择与锁规则实际检查。未读整篇continuation、其他backlog或可变optimized-translation进度文档；规则实现阅读不被当作文学复审。

## 命名和文化原件的精确局部范围

显式历史Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 的三份producer.json先验完整字节／SHA，再读以下实际记录；没有恢复路径、checkout旧树或重建整包。

- PLACES item_records/228：完整当地记录、projection及适用文学责任／限制；当前A item_adjudications/228全文。原P Markdown行21—31完整，含Vermilion Bird State与outer-region battlefield设计。
- TITLES item_records/10,/11,/12,/14,/15,/17,/18,/22：完整所选n2_correspondence、n3_rendering_design、n4_system_review、effective_inherited_literary_chain及存在的effective_current_original_P_operations；exact_current_projection内item、selection、name_analysis。相应current A八记录全文。两原P Markdown分别行43—65、95—112及230—245；delegated-final A行25—32、95—100。
- 0079 item_records/33—36,/69,/85,/86：完整所选N2/N3/N4、继承链、存在的effective_current_original_P_rework与current_cultural_literary_chain、projection中item／selection／name_analysis；四个三涅记录包含完整complete_author_item。对应current A七记录全文。nirvana-three-realms原P Markdown全文8633字节。

只读上述必要字段，不声称完整阅读三份数MB包的全部记录、所有历史用例或旧链。current producer.reading.json未作为本A文学原件使用，也未声称读其全文。未读delegated-final item-adjudication.tsv，不用其锁冒称阅读。没有浏览外部宗教来源或小说既有英译；已读原P的文化根与限制是本次适用证据。

## 结论及诚实范围

本人据上述实际阅读独立接受14改＋435留，无新增必修／hold，无额外英语改写。三处当地联合源疑不被解除。未改变正式数据；本片A完成后仍需父正式接收和安装。不是整卷／M6接受，M7不启动。本人将回读报告、本scope及输入锁后首次冻结，不以文件生成时间冒称阅读完成时间。
