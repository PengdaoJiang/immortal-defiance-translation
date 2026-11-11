# V13 完整 nested source/base 兼容：独立技术 P 候选

- 真实 producer task：`/root/resume_m6_and_backup/support_v13_nested_base`。
- 责任边界：只交付技术候选，不裁定或安装文学成果。sole formal writer为`/root/resume_m6_and_backup`；旧任务/旧端保持停止，完成M6即停，未启M7/远端上传/权限变更/清退/效率研究。
- 最小变更：`combined_adjudication.py` 新增一个局部 `_nested_base_view` 和accepted-change入口一处调用，共58行插入；没有更改旧V04/V12/anchors逻辑、source guard、before/after操作或认证source实现。patch另附278行tiny测试，不引入框架/新依赖。

## 实际兼容边界

仅 `base_target` 显式出现时进入新分支。要求完整的 path、source_paragraph_ids、source_line、source_critical_sha256、source_patch_ids、target_segment_id、base_git_revision、base_target；base_target必须且只能有 commit/path/git_blob/bytes/sha256五键。ID列表恰好一个非空str，TID非空str；line为正整数，bytes为非负整数且bool拒绝；hash为64hex、commit/blob为现有OID规则；patch列表只能唯一非空str，允许空列表。

nested commit与change revision及delta revision三者必须一致；nested path必须与change path一致，且change仍只能落A明确target allowlist。revision只为完整、相符的历史出处，不要求等于当前HEAD，不读旧Git对象。所有base_*未知字段、flat base别名（即使一致）、patch_ids、source_anchors及旧source/target/ID别名混入nested形状均拒绝。没有把任意base_target当普通描述信息或全局忽略revision。

通过结构与类型检查后，只返回一个新的内存dict，映射base_git_blob/base_file_bytes/base_file_sha256/patch_ids，原delta/document对象、P/C/A bytes与delta path/pointer不变。原完整flat分支仍照常检查，并在实际认证选区读完后检查：nested bytes/SHA等于A真实current base row，blob等于snapshot.ref(path)；paragraph/TID/unit对应关系、source line、paragraph critical hash及patch列表等于原认证source的选中行。nested源hash只接受paragraph hash，不借V07 unit-hash宽容，因为nested不能混source_anchors。

source_critical_zh、source_diplomatic_sha256、source_unit_anchor_sha256等原文档性材料没有成为新源权威。仍由原认证index/guard以及具体selected line/hash/patch/TID负责。包含notes的内存视图继续走既有typed presence/add/replace/remove规则；实际22条仅en replace。未知nested shape不会猜测降级为legacy。

## 已实际核对的冻结原件

P根：`data/editorial/m6/v13/read-2028-2043-resumed-20261111/output-locks.json`，2578B，SHA256 `ca838babee5d947f515656a9acf5e902adadb3c4d326f61f2f3ae038600e32e9`。

P delta：`data/editorial/m6/v13/read-2028-2043-resumed-20261111/changes.json`，51017B，SHA256 `ac21de83c4c41a36c32d1036a6a6fb4ccf3705e08ec8a7d588f2c87fd3e1fc20`，与P根声明一致。只读这份小型原件及P根，确认22条同形完整嵌套元数据，commit=`08a8ebdef68f5f936ffe63fa6a29b3bcc7f42c6d`。没有修改/重新冻结/重签P/C/A。这是形状与冻结身份核对，不是22条真实认证source/BASE接收已通过的声明。

## exact patch与候选身份

- base reader：68065B，SHA256 `865e3028179aa896917cc81f5eb1c0c5447b2ff412a1a50d2f971b31cd4cdd94`。
- candidate reader：71422B，SHA256 `034d082084643d3ab3b967cba16923eee886dd244ee8eef554f74f3e9f9445c2`。
- exact compat.patch：19632B，SHA256 `a2ab1c06e3ebb3134ab43d097c876bd056b4748552ff333f84845b1535c7238a`。
- 新tiny test：14885B，SHA256 `a94f2e0deb54e94f296e0f7c967715e207a02fa8d0282ba3ef0d7672eadb500e`。
- 最终只读HEAD为`ddcf222796d34daa797b5c1cc62cfffc7849f38d`，期间root继续其它合法工作；code原件SHA未变。本任务没有改HEAD/index/refs或受控code/正文。

## 实际验证

- 19项新tiny synthetic测试全部通过，覆盖完整正例、原artifact字节/真实角色/指针/输出不变、缺字段/错commit/path/blob/bytes/SHA/source_patch_ids、bool与其它类型、unknown/mixed/flat冲突别名、错误source line/hash/paragraph/TID/patch拒绝、before/op/presence、notes missing-add、历史commit不打开旧对象、完整flat保留且partial仍拒绝、documentary text不能补救错误hash。
- 17项定向旧测试通过，覆盖V03/V04/V07与旧alias/partial边界、notes presence、未知index/选区破坏/guard错配，以及source guard禁止全文read/hash或退回无认证源读取。
- 两轮早期失败仅synthetic fixture构造与断言边界，均已修正；候选reader从首次编写起未改。最终19+17通过，不把初次失败隐藏成首试pass。详情见commands.md及两个简短首试摘要。
- 内存syntax compile与git apply --check通过；git diff targeted正式code为空。测试只外置candidate+仓库现有fixture，未复制工程。

## 未运行及下游责任

未运行真实869段/V13 reader、真实QA、全测试、全库QA、cold admission、native rebuild/query、全文source读取/散列、旧文学/英文重读，也未安装正文、分配ID、提交Git或新增文学批准。真实A13 prepare与唯一一次scoped QA留root；若实际source/base不符仍应由同一严格reader拒绝。

root须先按base reader SHA核精确patch，并另派独立技术C检查候选后再接受；本候选不能代替C。若code base SHA发生变化，不盲目apply或重新签旧文学链。候选code只在R.parent外置目录，领域producer仅保报告/锁/patch/tests和小日志。
