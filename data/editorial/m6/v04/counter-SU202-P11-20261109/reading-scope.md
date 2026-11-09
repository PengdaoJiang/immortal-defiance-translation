# SU202P11 局部 C：实际阅读范围

真实任务：`/root/integrate_optimized_mainline/review_v04_202_revision`。本件是新P后继的独立局部C，非原整片C。固定正式稿基底为`2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`；新P与整片C在初读时未Git提交，按领域冻结原件读取；首次冻结前相同字节已由父任务保存进本地a364，非本C Git写入。

## 文学范围

本次完整双语对读：SU201P43–52（10段，尸体到召本尊的接口）及SU202P1–20（20段，合体到收魂离院）。合计30段，其中唯一新审修订为SU202P11。随后另轮完整连续英语回读SU202P1–20，使用新P唯一after，其余段取准确当前稿。没有全文新审SU201/202两章，没有重新读524段，也没有继承别人的阅读计数。

当前201/202 unit非segments字段、完整notes字符串和段ID均读到；机械检查其segment.notes键状态。SU202全31段均缺键，P21–31除旧P30 delta完整核读外未作本次正文文学审查。P28声眼条目虽作为保留证据读到，不计为本次完整段双语阅读。

## 领域原件

- 新P四件：producer-revision.md、changes.json、input-locks.json、output-locks.json全部全文读完；manifest三输出各自bytes/SHA核合。其输入清单只是选择器来源，我另读下面所列实际原件。
- 既有整片C：counter-review L1–23完整具体异议、L54–59完整SU202处分及L103–113继承边界；output-locks与reading-scope完整；input-locks的顶层契约、mandatory_revision、source_reader、provenance、decision及限制完整字段。导航时显示其他章处分不计为本次重审。三输出均核锁。
- 旧整片P：output-locks完整；producer-reading L1–25、L69–80、L202–末；changes全部16个path/target/pointer元组和SU202P30完整delta。其余changes及input-locks仅机械身份核验，不宣称全文文学阅读。旧16归原P及既有整片C，不由我重新签署。
- AGENTS、translation-style-guide、taste-profile全文；translation-production的责任、上下文、卷级/M6和继承合同；optimized-translation全文。一次合并显示截断后，已另取production前118行和taste尾段补齐本职规则。未读continuation或他线backlog。
- SU201现存领域production-notes完整。SU202所在production-notes L1–68、L346–372；voice-gaze-repair L1–22、L159–179、L215–末，均读完整选域。
- species producer-inherited L113–117完整，特别是L115“此兽／魂能”；同目录adjudication全文；当前species cultural adjudication `/item_adjudications/9`完整。未展开全species链或重审整包名称；邻段后续剧情只供限定，不前移正文。

所有载体的精确路径、bytes、SHA和选择器见input-locks。文件整体hash只标识载体，不等于全文阅读声明。

## 源读取与身份

使用现有scoped_source.read及Snapshot显式基底，按SU201/SU202认证已有source history范围。source_line是稳定源定位，不用作JSONL行号。实际源文学取用为上述30段，source_unit记录用于身份/边界。

已准入index为539241 bytes / `9F66429F65707362A264A8958255D9AB15A64EE0939BA8EFC5A4701690B2A0CA`；单次两unit认证读取60979字节，所认证范围含83段。这不表示文学读了83段，也不是所有调用总I/O。完整source文件身份从既有认证继承，不重新读取80MB源或重建critical。

持久定位指向`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`与`data/source/history/source-units-8E0A7047DCB2.jsonl`的准确项目路径、hash、Git blob及稳定ID。机器本地index路径不是领域依赖。

## 交接界限

支持唯一新after，旧16＋本条组合仍等全新不同身份整片A。没有安装、接受、正式问题关闭或整卷/整片重签。原r2/声眼、206P35 A、207–208局部链和源疑限度继续继承；本C未读其所有原链，绝不冒称已读。

只写本目录四件。前三件从准确路径逐件全文回读后才首次写output-locks；输出锁自身不自哈希，四件实际身份交接另报。没有旧冻结修改、Git写入、上传、源修改、全库QA/cold、旧树恢复、既有英文版、平台目录或外部输入。

冻结前主线并行推进到`a3647648e17a722303bce183f55e62bc76b8159d`。补查确认本修订正文/source和原冻结输入未变，唯一规则载体变化为optimized-translation.md新增组合reader段；该有限差异另读并另锁，原先实际阅读的旧规则仍绑定2dc，不把历史身份改成当前。V04 source_anchors仍在新文档明确拒绝范围，本C不绕过技术限制或代作安装。
