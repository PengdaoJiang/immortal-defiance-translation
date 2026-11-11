# V12 平铺 source/base reader：独立技术复核

- 实际复核者：`/root/resume_m6_and_backup/review_v12_flat_reader`。
- 技术作者：`/root/resume_m6_and_backup/repair_v12_flat_reader`。复核者未参与候选实现、未互投、未派生助手。
- 唯一正式 writer：`/root/resume_m6_and_backup`。本复核未安装候选、未改正式脚本或文学记录。
- 复核日期：2026-11-11；只读快照：`feb1050529e5c2490b88b62e5b13a8d07982abfe`。
- 结论：**本精确技术候选在以下已测边界内通过独立技术复核，可由唯一 writer 应用。无本次新增阻断。** 这不是文学接受、M6接受或后续正式入口全通过。

## 精确对象与补丁回放

- 正式模块：`scripts/optimized_translation/combined_adjudication.py`，原 SHA256 `ce4a0f54b5579a3e2b3a0e86f3055d4707b697ee9136719d1a57e8554707514e`。
- 技术候选：`producer/delta.patch`，5378B，SHA256 `57e3dae9bb3ee0d11b7c31d1ebe4295f276c50071a3bf2d7a44cb8c3ca93fee0`。
- 独立回放结果：仅在外部临时目录复制该一个模块，`patch --batch --fuzz=0 -p1` 成功；结果 SHA256 `865e3028179aa896917cc81f5eb1c0c5447b2ff412a1a50d2f971b31cd4cdd94`，与作者冻结候选完全一致。未复制P/C/A链、未运行Git写命令。
- 实际最终A root：`data/editorial/m6/v12/adjudication-1793-1808-continuation-20261111/output-locks.json`，SHA256 `176d0b42d398a75f777b0ce47162073e96b3d51a7f93d7400d977e71536ffbc3`。
- 两个冻结P delta依次为：
  - `data/editorial/m6/v12/read-1793-1808-continuation-20261111/changes.json`，SHA256 `91630ab3f06d586b7b8302b625229c9080e2b31ef3e16db8dde582a7d54d5f35`。
  - `data/editorial/m6/v12/read-1793-1808-followup-zhan-20261111/changes.json`，SHA256 `fbe71a8e2c8c07b8096e55372e2deaa509391374ab98edf701621d368dd3400d`。
- 已准入外部source-index-v2 SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`，与reader的固定准入身份一致。没有重建准入、全源扫描或全源hash。

## 完整精确差分审查

已审补丁全部5个局部及其上下文，不仅修首个报错：

1. V04/V07带`source_anchors`的完整组仍按原路径验证。无该字段时，仅认可实际V12完整九字段组，九字段任缺一项均拒绝。存在`source_anchors`但值为null、空或缺字段时，不能借完整flat组绕过。flat仅有`base_commit`不能替代实际`base_git_revision`。
2. `source_paragraph_ids`与目标segment及unit对应检查保留；source_line严格为整数并等于准确paragraph行号，patch_ids严格为list并等于准确paragraph补丁身份。与nested anchor并存时，各显式断言都检查。完整flat本身不设置`source_anchor_verified`，因此unit hash不能冒充段hash；V07原有unit-hash兼容仍须完整nested paragraph anchor。
3. 当前base bytes/hash由nested分支移为共用核验，不再漏掉flat。声明这些字段即受完整组约束，移出分支不造成缺字段跳过。flat的当前Git blob必填并与精确snapshot对应；各显式revision别名均须语法正确且与delta revision一致。历史revision依旧仅为出处，不读取旧目标对象。
4. P/C/A三者身份、锁输出归属、C到P直接选边、A接受pointer集合、target allowlist、重复/重叠pointer、before内容的既有路径未改。显式source/target/hash/revision别名不能以一个正确值遮盖另一个冲突值。
5. null before-hash增加第二个已观察拼写，仅在typed content应用已经验证真正缺键、notes、add、before_present为False、before为None后成立。现存null/空串/字符串note key不能冒充缺键；replace/remove、en、错误before类型、无效presence及任何null after hash均不享此例外。normalization不把note新增标为native可变更。

## 实际运行及结果

### 自写独立边界测试：14项全部通过

`independent_checks.py`不是作者测试的复制，直接从原合成Fixture构造flat协议并独立变异。14项中含多个逐项subtest，覆盖：九字段分别缺失、完整flat加无效nested、完整nested加冲突flat、flat段/unit hash边界、源/目标/revision别名同时存在时的一处冲突、当前base身份、未知base字段、null before双别名、坏after别名、真实reader全链下现存null/empty/string note key、present-null replace、错误presence/operation、三身份与A pointer连接、禁止binding mutation和禁止递归历史读。

完整结果：`independent-tests.log`。测试未修改正式test文件。

### 作者新增测试：独立重跑23项全部通过

使用独立回放候选运行作者`focused_tests.py`，结果为23/23通过，见`producer-tests-rerun.log`。此结果补充而不替代上述独立审查及自写测试。

### 继承窄测试：原版/候选均100项，99过、同一1项既存失败

实际运行`test_combined_adjudication`、`test_v07_anchor_format`、`test_content_changes`。两版唯一失败均为`test_binding_field_operation_rejected`：测试regex期待`segment content only`，代码真实拒绝为`scoped segment content or exact unit-note replacement only`。禁止binding mutation确实被两版拒绝，自写和作者窄测试也按真实行为验证。未为消除此失败改变代码文案或正式测试。

证据：`inherited-original-100.log`、`inherited-candidate-100.log`。不能写成继承套件全绿。预读时另一次扩大导入命令因receiver测试需要`--repository/--receiver`而在执行测试前退出，未计为已跑/通过；不以该命令对receiver做结论。

### 真实最终A：独立只读reader复现通过

运行自写`independent_checks.py --actual`，加载精确候选模块，仅调用reader函数，不调用正式entry.prepare。共两次有界调用：首轮通过后，最终探针增加“工作树保护文件必须等于选定Git原字节”的断言再核一次；以下为最终探针结果：

- 2组件、16单元、879段、8项字段操作，准确为7项en replace和1项真正缺键note add。
- 每次一次已认证源范围读，610314B，两次合计1220628B；8项source hash均为各自准确段hash且非unit hash，line/patch_ids均与该段一致。
- 5份候选payload仅保存在内存。独立从冻结P delta构造预期目标，确认payload路径集合完全等于实际改动集合，并逐字段比较全部16份候选/保留目标文档，包括所有未改字段。
- 36份实际P/C/A root/child及目标正文，加正式模块，共37文件前后SHA256一致，且工作树字节均等于选定Git原字节。源/guard只核已准入Git身份，无完整内容读取。
- 最终探针Git仅调用现有对象读取verb：ls-tree 43、cat-file 40、rev-parse 2；无旧目标对象读取、递归历史读或Git写。完整保护对象hash及结果见`actual-reader-result.json`，stderr为空。
- note新增的normalization为`native_mutation_supported: false`。formal_installation/new_approval/native_pending_resolution/recursive_history_revalidation均保持false。

## 明确不适用、未跑与下一步

- **未跑**正式entry.prepare、scoped QA、candidate_tree/prepare_tree、Git安装、native/cold、全书验证、完整源hash、全史回放、远端上传。只读reader通过不证明任何这些阶段已经通过。
- 本次不重审文学、不重签旧P/C/A、不批准新的after文字，也未改变正文、entry或台账。必要独立证据仅保存在本reviewer目录，无链条镜像。
- 此结论绑定上述原模块、补丁、候选、实际冻结A及当前目标/source basis。不能推广为任意flat协议、任意未来源基准、全历史或全平台通过。material identity变化须按已有入口真实拒绝或局部重核，不放宽断言。
- 唯一writer可应用精确补丁，并在适用的真实当前HEAD继续一次既有正式scope prepare/QA。无需为本兼容修复重新全源准入、重读文学链或重跑native/cold。既存文案regex测试债仍明确未修。
