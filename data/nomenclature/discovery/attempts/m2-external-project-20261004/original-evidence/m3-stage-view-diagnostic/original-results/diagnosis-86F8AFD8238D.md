# M2/M3 阶段视图诊断

**本次真实 task_id（取自 job 的 `thread.started`）：** `01a1061c-0d0c-79c2-962b-b125dac2e585`  
**结论：** 确认存在阶段视图串用缺陷；已在本 job 生成最小候选补丁，未实施到仓库。

## 证据与因果

- 冻结输入 `scripts/novel_pipeline.py` 的实测 SHA-256 为 `65A396810D91DA96EEA6533D3044BE4FEBDBF4741CA45C7E0E412A9B2C7D0084`，与任务声明一致。[冻结前副本](candidate/before/novel_pipeline.py)
- 在 `validate_nomenclature` 中，合法的当前 M2 接受链和 gate 锁会令 `_m2_external_english_permission` 放行英语历史；默认视图随后令 `v2_english_history` 为 false，从而纳入英语表和 M3 dossier（`scripts/novel_pipeline.py:6611`, `:7790`）。中文完成状态由整份 `errors` 决定（`:9064`）；若存在 PROJECT 行级回执，末尾还会因同一整份 `errors` 再把中文状态清零（`:9327` 起）。
- `run_build` 把默认全阶段报告存入 `audit.nomenclature`，并将它用于 M2 snapshot；M3 snapshot 也用该报告（`:13068`, `:13111` 起）。snapshot 验证要求输入报告的 `chinese_research_complete` 为真（`:9461` 起）。里程碑计算也从 `audit.nomenclature` 同时取 M2 与 M3 状态（`:12533`, `:12610` 起）。因此，一条无效的英语/M3记录可同时令全阶段报告无效、M2 snapshot 不完整、M2机器检查失败；M3继续由英语错误阻断是正确的。
- 当前 `root-m2-project-pc-receipted-20261004-r` 的只读 manifest 元数据为 v2 profile、`chinese_research_complete=true`、`english_naming_complete=false`；manifest SHA-256 为 `67190F42CE67818068B6D5BA9FFD55078C0EB7D5E4FDC5A1148C9E92A8885533`。其中 `english-precedents.tsv` 与 `rendering-candidates.tsv` 的文件哈希分别为 `B66591E90649C03F2C84DC4CFB71D2BE6BE654D16989A7A172FD982DD846B424` 和 `8985BB0B40B2CA38FA0DED49E22AF106DE4513D964E7B9EA0F11B55CABB0FF00`，与管线登记的历史值相同。我只读了哈希、文件结构和 manifest 的状态字段，没有读取英语名称候选正文。按宿主提供的入口，当前 PROJECT A 仍在另一 job 运行；所以这里确认的是实际管线的错接和其接受后触发条件，不声称当前正式 M2 已接受或真实英语表已报错。

## 候选改动

[候选补丁](candidate.patch) 针对冻结输入生成，候选脚本 SHA-256 为 `E214F603601CCC9F3A00EB50C7FE05EA1B2CAB1655C58D6284CD2AC73FDBAAC6`。

- `run_build` 保留全阶段 `audit.nomenclature` 给 M3 使用，同时重新调用既有 `validate_nomenclature(..., _chinese_only=True)` 并记录为 `audit.m2_nomenclature`；M2 snapshot 和中文 N1 seed 模板消费该中文视图。
- M2 milestone 的有效性、完成度、route profile 和 coverage 读取中文视图；M3 milestone 与 M3 snapshot 仍消费全阶段视图。因此 M3 英语研究和定名验证不变。
- audit/nomenclature 报告中的中文完成字段、gate 机器事实与 run manifest 的中文状态取 M2 视图；全阶段数据契约和英语状态仍由全阶段报告给出。缺少新 audit 字段时回退原报告；v1 没有 v2 中文视图分支，路径保持原有结果。
- 没有更改 validator 的接受规则、PROJECT receipt、M1/M2 hash 与 staleness 检查，也没有引入缓存、captured 标志捷径或新验收层。

## 定向测试

[隔离测试脚本](test_stage_view_diagnostic.py) 从现有 `ExternalFixture` 类抽取合成夹具代码，没有导入其会在仓库测试目录建目录的模块顶层代码。全部临时 manifest、表、snapshot 和合成 receipt 都写入本 job 的 `test-work` 目录；合成身份不进入正式文件。

运行 `python -B test_stage_view_diagnostic.py`：2 项通过。

1. 在 synthetic accepted M2 snapshot/PROJECT P-C-A 链和 gate 通过视图下，`_m2_external_english_permission` 返回 true。加入只有合成 ID 与无效状态、没有英语候选文本的 precedent 后：全阶段报告变为 invalid 且其中文完成位被清零；真实 `_chinese_only=True` 视图仍 valid、中文完成且中文投影哈希相同。合成中文 claim 绑定 PROJECT producer receipt，覆盖 `project_row_receipts` 路径。全阶段报告不能验证 M2 snapshot，中文视图可以；原 milestone 逻辑下 M2 未达到 accepted，候选逻辑恢复 M2 accepted，而 M3 全阶段 ledger 检查仍失败且 M3 未 accepted。
2. 通过真实 `require_m2_external_acceptance_for_m3` 检查合成 M2 receipt 链、snapshot 和当前中文投影；随后分别模拟 M1 对齐检查失败、中文锚点正文变化、M2 adjudicator receipt 不再 accepted，以及 snapshot 中文投影哈希漂移，四种情况均拒绝 M3。M1 对齐结果和 gate 决策/锁在该隔离测试中用 mock 设定；中文内容、M2 task receipt、snapshot 哈希及其余相应检查由管线函数实际执行。

`python -B -m py_compile candidate/after/novel_pipeline.py` 通过。候选前后副本和差分均在本 job；诊断期间两次核验仓库根 `scripts/novel_pipeline.py` 哈希均为原值 `65A396…D0084`。

## 范围与限制

没有在真实构建上运行 `run_build`：它会读取受禁用的英语候选正文并写入仓库 `build/`。当前实际英语表只作哈希与结构诊断；其行内容和错误状态未读取，因此不推断这些表现在是否有错误。合成测试验证的是：一旦 M2 正式接受后全阶段英语校验产生错误，当前 M2/M3 共用报告的代码确会污染 M2；以及候选分别传递报告后，M2 中文验收仍保留原验证、M3 仍检查完整英语阶段。合成 receipt 不是实际文学审裁，也没有写入正式 receipts。

候选仅供主任务在其 M2 文学接受后另行独立技术反审与裁定；本诊断没有实施候选或改变任何正式状态。
