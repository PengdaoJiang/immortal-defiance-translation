# SU43—50 最终 A 实际读域

实际作者：/root/integrate_optimized_mainline/adjudicate_v01_043_050。固定读版本：0b7456ed58eb9ef3783755c3470406f0109b70ea。只写本 adjudication-043-050-20261109 域；不追后来的 HEAD，不读取整份 continuation，不派生或联系辅助者。

## 本轮实际完成的阅读

1. AGENTS.md 全文先读。P 的 producer-reading.md、changes.json、input-locks.json、output-locks.json 四件，C 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json 四件均完整实读并核 exact bytes/SHA。长显示曾截断的清单／prose分别补读完整缺失部分；不把截断输出充当全文阅读。P/C原锁原样保留，未复制它们的整套证据正文。
2. SU43—50 source critical 与 target/current candidate 全部逐段对读：39、14、19、35、36、32、41、39，共255段。由基线只替换原 changes.json 全部三条 after 生成唯一阅读候选。每段的 notes 缺键状态均显式呈现并检查；所有 source unit 元数据、中文题、八个英文题、八份完整 unit notes 已读。
3. 完成必要原件和准件核对后，又单独按43—46、47—50连续读完唯一候选英文255段，不把前一轮双语拼接或程序统计算作该独立阅读。3改、252保留的文学处分见 adjudication.md。
4. 仅接口读42P33—36、51P1—4共八对，另读这两份 unit 元数据、题名及完整 notes。API按unit区间取数不等于将42／51余下正文读审；不计进本片255段，不接受邻章。

## Source接口与身份

实际检查 Snapshot 构造和 scoped_source.read 接口后，使用 scripts/optimized_translation/scoped_source.read(Snapshot(repo,固定commit,index,index_sha),index,index_sha,unit_ids)。外部索引为 ../pinned-source-index-v2.json，539241 bytes，SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。锁中列两份原始 source/history、八unit精确区间和两接口区间；42—51去重区间合计232264 bytes。重复有界读取不另称新读域。source_line 是源记录锚，不是 JSONL物理行。未全源扫描、重建或生成别名索引。

八份目标 exact bytes/SHA、pointer、target_segment_id、source_paragraph_ids、三条完整 critical、source_line/patch_ids/source hash、before/after UTF-8 SHA均核过。当前工作区八份 bytes 与固定0b7456相同，并与P 5c2／C 668d锁内基线对应。P/C输出根各三件子输出逐件核对。一次验证脚本误把三条delta当成 source 子对象结构，报 KeyError 后按实际 source_anchors／zh_critical 字段重做并全部通过；无文件或候选因此变更，也不把失败尝试计成通过。

## 必要 current 准件与精确原选区

以下都是本人的实际读域；input-locks 给出固定版本身份及对原 P/C 输入锁的对应，不递归声称重读原包全部历史。

- style guide、taste、gate、full-draft approval、M3 snapshot、nomenclature manifest、style-freeze 全文；translation-work-packages 仅TR-V01有效记录。M3 RCP-20261027-0005/0006/0007、M4 RCP-20261027-0011/0012/0013、M5 RCP-20261104-4203/4204/4205完整receipt行。既有范围继承，不打开全部PROJECT dossier。
- patches.json /patches/205、206、434、435完整条。29—42安装报告及其A输出根全文；其 adjudication.md 仅L77—89完整排除段，不声称重新接受29—42。
- M5 local-20261022/v01 original-evidence production-notes：L1—21、209—247；v01-eight production-notes：L1—10、65—108；production-notes-SU049全文；volume-producer-reference-correction全文。初次长显示被截的notes区间已另读补齐。
- 原 artifact-naming three-natural-packages：L40—55、186—187；resumed-natural-producers：L403、415、423、496。materials producer-choices：L95—96。
- P-BL-producer：L45—49、126、252—253、294、338；P-BL-use-decisions：L130—136、165—171。P-BZ-producer：L54—68；P-BZ-use-decisions：L205（空行）、210。旧0079 adjudication.md：L1—23；P-BA-field-rationale：L3、19；P-BA-use-confirmation：L20。旧绝对文化排除不复活。
- 原ALLUSIONS item-adjudication：L1—15、126、129、131、176；usage-adjudication：L1—20、645—649、671—679、685—689、1021—1026；group-adjudication：L1—14、125—137。U128直接绑定50P24，G21声音限制实读，非平表猜测。
- current A完整所选 item_adjudications：ARTIFACTS [0,7,9,10,149,151,178]；TECHNIQUES [7,239]；0079 [0,2,9,10,73]；CULTURE [11,15,119,123]；ALLUSIONS [119,122,124,169]；MATERIALS [86,87]；PLACES [3,4,5,6,7,14,228,253,254]；TITLES [9]；0080 [4,141,166,167,168,232]。顶层实际责任与所选条完整读取；其余条不称本轮新审。
- Situ Nan 0078 producer /item_records/0 的完整 n2_correspondence、n3_rendering_design、n4_system_review、exact_current_projection/item、name_analysis、selection，以及current A /item_adjudications/0；不是整个旧用途库。NEW16 Zhangkuang producer /item_records/13、counter /item_reviews/13、A /item_adjudications/13完整，及current-use-additions.jsonl物理L44的完整/current_projection/actual_use。
- 四个明确 authenticated judgment reader：0079 record73、ARTIFACTS record9、TECHNIQUES record7完整；0080 records4、141、166、167、168、232的上述六组完整判断／投影字段。实际用 read_evidence_selection 以原path／SHA和固定current view取选区，核原Git340d9c4e502b9ae3a60f0f9593f50b4d82941674的exact bytes。原N2/N3/N4责任及引用限度保留，不把reader字段等同全部实际用途全文。
- PLACES明确现存历史 carrier，commit242df26b1efe6139c420bf3d34b7f1e602ccaccb，exact-P-scope-handoffs.jsonl物理L4、5、6、7、8、15、229、254、255，各/full_inherited_P_line完整。承载原W的L20、21、22、23、24、27、28、32、35；不重开整PLACES包。所有本轮选择的历史原Git实际可用，无替代来源或全局搜索。

辅助技术阅读：mainline_bridge的Snapshot实现、scoped_source全文、editorial_delta read_evidence_selection L7690—7870；combined-adjudication工作流与两份examples全文，以及combined_adjudication.py有关读者实现。格式样例不提供文学结论。冻结前发现工作区workflow及combined reader有并行技术修改，遂另行完整回读固定0b的协议与reader原字节；未追HEAD、未回退或采用新技术字节，正式reader的安装核验由父出口负责。不复制whole manifest去重验上游闭包；A direct_P_C_inputs只锁实际必要当前边，并逐条确认在对应角色原input-lock中存在同path/bytes/SHA。

## 明确不承接的说明及最终限度

P把M5三receipt写成20261028是说明误记，当前approval与实际完整receipt行为20261104。采用C纠正，不把错误选择当读据、不改旧锁、不造成正文hold。旧P“化神丹”和C“倾诉／出梦／两药四用途”依真实前片A排除，不重新采纳；普通文化词的合法转用及Paltry/Petty竞争不被特定选词裁定取消。

本轮没有读任何既有《仙逆》英译或平台目录，没有重跑全M2/M3、全卷、M5整本或TP实验，没有接受邻章。M5批准只为其准确冻结对象与完整notes；本片真实最终A只给出3改加252保留的准确候选，尚未正式安装。原作者身份、源疑、条件、未知、声源、披露边界与必要notes一并继承。
