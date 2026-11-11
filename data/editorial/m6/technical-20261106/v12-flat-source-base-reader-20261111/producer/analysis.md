# V12 平铺 source/base 接收候选：技术分析

- 技术作者：`/root/resume_m6_and_backup/repair_v12_flat_reader`。
- 唯一正式 writer：`/root/resume_m6_and_backup`。本候选没有安装权、文学判断、批准或原锁重签。
- 当前状态：**候选未应用，等待另一真实独立技术复核后由 writer 应用**。
- 实测快照：`feb1050529e5c2490b88b62e5b13a8d07982abfe`。
- 精确代码差分：本目录 `delta.patch`，仅修改 `scripts/optimized_translation/combined_adjudication.py`。
- 正式脚本原 SHA256：`ce4a0f54b5579a3e2b3a0e86f3055d4707b697ee9136719d1a57e8554707514e`。
- 候选 SHA256：`865e3028179aa896917cc81f5eb1c0c5447b2ff412a1a50d2f971b31cd4cdd94`。
- 差分 SHA256：`57e3dae9bb3ee0d11b7c31d1ebe4295f276c50071a3bf2d7a44cb8c3ca93fee0`。

## 根因与真实形状

实际最终 A 为 `data/editorial/m6/v12/adjudication-1793-1808-continuation-20261111/output-locks.json`，选择两个真实 P delta：

- `data/editorial/m6/v12/read-1793-1808-continuation-20261111/changes.json`：7项。
- `data/editorial/m6/v12/read-1793-1808-followup-zhan-20261111/changes.json`：1项。

每项都具有完整的 `base_git_revision`、`base_file_bytes`、`base_file_sha256`、`base_git_blob`，并使用平铺 `source_paragraph_ids`、`source_critical_sha256`、`source_line`、`patch_ids`、`target_segment_id`。旧预检把任何 source_anchors/base 组字段都当作必须带 `source_anchors` 的 V04；因此在读选定源范围之前拒绝。

后续正常化已有 target/source ID、段 hash、当前 Git blob 和原文 before/after 核验，但没有验证顶层 `source_line`、`patch_ids`，且 base bytes/hash 核验只位于 `source_anchors` 分支内。因此仅放开首个预检不安全。

另一个真实兼容缺口是唯一 missing-note add 的 `before_utf8_sha256: null`。旧代码仅允许同一 absence 语义的 `before_sha256: null`，会在首问题修复后再拒绝。

对候选唯一一次真实 `source.read` 的已认证返回值作独立核对：8项 `source_critical_sha256` 全部等于各自准确 paragraph hash，全部不同于 unit hash；8项 source_line/patch_ids 全等于选定 paragraph。不是按字段名称猜测语义。

## 最小候选行为

1. 保留完整 V04/V07 `source_anchors` 路径。无 `source_anchors` 而声明 base 组时，只接受本次实际完整九字段组；缺任一项继续拒绝。平铺组要求实际 `base_git_revision`，不新增 `base_commit` 单独替代平铺 revision 的协议。
2. 两种形状都保留逐条 delta revision 对应、所有显式 revision 别名一致及语法验证；当前 base bytes/hash 移到共用校验，Git blob 校验不变。历史 revision 仍只是出处，不读取旧 Git 对象。
3. 对任何显式顶层 source_line、patch_ids 逐项对准确 critical paragraph 核验；与 source_anchors 并存也检查，不能用另一个正确别名遮盖冲突。target/source ID、source/unit hash、显式 source 文本/reader、before/after hash 的既有冲突检查不变。
4. 不把平铺组视为 `source_anchor_verified`。因此 flat 的 source_critical_sha256 必须是段 hash；V07 的 unit-hash 拼写仍只在原有完整 source_anchors 已验证后成立，不扩大其边界。
5. 两种已知 before-hash 拼写，仅在 `notes` 的真正缺失 key、`add`、`before_present is False`、`before is None` 全部成立，并通过既有 typed application 后，允许 null。en、note replace/remove、任何 after hash、伪造 absence、空串或 null 已存在 key 均不获此例外。
6. 完整已核 base 组均保留 revision provenance 和 `historical_base_object_read: false`。权威 delta/原锁保持原字节，不生成替代源锚原件。

没有修改 A/C、责任身份、实际选择作用域、来源准入、源读取、entry、QA、安装、native、正文或台账的逻辑。

## 已实际运行

### 新增窄测

`focused_tests.py`：23项全过。覆盖完整两组件 en+note、九字段逐项缺失、source_line 类型/值、patch_ids 类型/值、段/unit hash 边界、全部显式源/target/revision 别名冲突、base字节/hash/Git身份、未知base字段、nested/flat并存冲突、两种null before别名的最窄例外、after hash、note replace/remove、missing/null/empty key区别、禁止binding mutation。

### 继承的相关窄套件

原脚本与候选分别运行 `test_combined_adjudication`、`test_v07_anchor_format`，各89项，均为88过、同一1项失败，**不是全绿**。失败是旧测试 `test_binding_field_operation_rejected` 的错误文案 regex 仍期望 `segment content only`，而当前正式代码本来返回 `scoped segment content or exact unit-note replacement only`。两版本均正确拒绝禁止的 binding mutation。没有为此更改正式测试或无关错误文案；新增第23项按实际现行拒绝条件验证通过。两份保留日志只保存必要失败证据，未复制两套完整逐项日志。

### 真实最终 A 的只读探针

`actual_probe.py` 首先原版复现首个拒绝，源范围读取0。然后仅将候选模块加载到独立 Python 进程，使用真实 Snapshot 和未改动的 source.read：

- 2组件、16单元、879段；7个 en replace + 1个真正缺失 note key add。
- 一次读取610314B已 pin 的选定源范围；Git 只允许 cat-file、ls-tree、rev-parse。
- 5份候选payload只在内存，全文档语义逐项对冻结delta组合核对一致；未改动字段也完整一致。
- 36个真实 P/C/A 根、子件及16份目标正文在测试前后原字节一致。
- 0历史目标对象读取，0 entry prepare，0 QA，0准备目录，0正文写，0 Git写，0 native/cold/fullbook/全源hash，0远端操作。
- reader约0.218秒，仅描述本次只读reader，不是正式prepare或跨平台性能保证。

精确机器结果见 `actual-probe-result.json`。独立补丁回放在外部临时目录只复制一个原模块，以 `patch --fuzz=0` 应用；输出字节准确等于候选，正式源模块SHA不变，见 `patch-replay-result.json`。

## 重跑方法

从仓库根运行；只物化一份代码候选到外部临时目录，不复制任何P/C/A链或源：

```sh
PRODUCER=data/editorial/m6/technical-20261106/v12-flat-source-base-reader-20261111/producer
ROOT=$(pwd)
TMP=$(mktemp -d [historical staging path omitted])
mkdir -p "$TMP/scripts/optimized_translation"
cp scripts/optimized_translation/combined_adjudication.py "$TMP/scripts/optimized_translation/combined_adjudication.py"
patch -d "$TMP" -p1 --batch --fuzz=0 -i "$ROOT/$PRODUCER/delta.patch"
CANDIDATE="$TMP/scripts/optimized_translation/combined_adjudication.py"
python -B "$PRODUCER/focused_tests.py" --repository . --candidate "$CANDIDATE"
python -B "$PRODUCER/actual_probe.py" --repository . --expected-head "$(git rev-parse HEAD)" --candidate "$CANDIDATE" --source-index ../pinned-source-index-v2.json
```

真实探针包含原版拒绝对照，供应用前复核；正式应用后原版对照不再成立，不应重跑这个原版拒绝断言来判安装成败。若正式头变化、源/目标身份变化或快照缺件，按真实拒绝报告，不放宽。

继承套件在原版运行：

```sh
(cd scripts/optimized_translation && python -B -m unittest -v test_combined_adjudication test_v07_anchor_format)
```

候选继承套件在单进程中先将候选以模块名 `combined_adjudication` 经 importlib载入 `sys.modules`，再调用 unittest加载上述两套件；只影响该进程，不改正式源码。这两次89项的实际结果均如上所述。

## 剩余边界与下一步

- 尚未运行正式entry.prepare、一次scoped QA或Git tree准备，更没有安装。真实reader通过不等于这些后续阶段已过。
- 独立技术复核、唯一writer应用后，仍须在实际当前HEAD按既有正式入口进行一次准确scope的prepare/QA；不重新准入全源、不做fullbook/cold/native回放。
- 真实note新增继续 `native_mutation_supported: false`，候选不使native支持note新增或改变其失效规则。
- 现有1项旧测试错误文案断言未在本候选中修理，已明确隔离为原有测试债；不是领域校验放宽，也不隐藏失败。
- 本次仅证明这两个真实P delta的已观察字段和上述负例。不能宣称任意未来平铺协议、全历史、全平台或完整文学流程通过。
- 除尚需独立复核和正式入口后续步骤外，本次已观察真实source/base形状没有不完整到必须放宽的实质缺口。
