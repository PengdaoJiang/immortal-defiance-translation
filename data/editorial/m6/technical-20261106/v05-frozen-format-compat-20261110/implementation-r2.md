# V05 format compatibility r2: selector-only correction

实际实施者：`/root/continue_m6_reading/support_v05_frozen_format`。
状态：仅交付新候选，等待同一独立技术审阅者复核。未应用、commit、push、prepare、正式QA或install。

## B1修复与边界

接受独立审阅B1证据：r1把普通author_confirmation、first_freeze、frozen_at_utc及单个nested subject字段当成共享接口全局格式标记，误拒8个旧合法表示。r1及其失败/审阅证据完全保留。

r2对governance的唯一代码改动是selector，见`r1-to-r2-selector.diff`。不再以通用字段单独选新方言。识别依据为：

- 精确新status，加已观察whole-volume role或V05 producer/scope/明确实际作者身份上下文；或
- 完整nested current/proposed subject对，加实际V05 producer、明确实际作者身份，或whole-volume role与V05 scope组合；或
- 原新P明确实际作者身份首句，其自身已指定这次V05实际Producer，不能被普通author元数据替代。

特定status、producer、author及whole-volume role读取raw pairs，不能通过重复后置声明静默降级。受控新形状一旦被识别，仍进入r1原严格验证段；缺字段、错误身份、错误范围、冲突alias、重复key及伪冻结均失败，无canonical回退。r1的subject/冻结/outputs验证段、旧协议分支、receiver代码均未改。

这不是证明所有未知文档都采用新协议。无受控新方言上下文的普通canonical metadata按旧契约读取。完全移除所有可识别控制上下文后，输入只能按其剩下的既有协议判断，parser不臆测被删除的历史；真实receiver另有exact role、selected root hash和外部subject pins。

## 实际已测字节与结果

最终r2 source：

- `candidate/scripts/pipeline_governance.py`
  SHA256 `b9296ceba84bdf8f2d699cd485d0ee5bec267abe94e40b241d40c415e8c8e4a4`
- 新receiver原件与r1逐字节相等：
  `candidate/receive_takeover_volume_v05_successor_20261110.py`
  SHA256 `d056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14`
- 永久共享parser窄回归测试：
  `candidate/tests/test_pipeline_governance_v05_selector.py`
  SHA256 `52ea82cc8b6ffba27475b011dce368d0e5f2152e15fd915310e342ab305a4b95`
- 同域纯V05/receiver-helper证据测试：
  `candidate/tests/test_v05_frozen_format.py`
  SHA256 `3b80fde8c39c7380528bb9fe7871f52b09bbd8308cf1da9ba1f15e3c3b83be2f`

实际新跑：

1. `focused-test-results.txt`：最终显式路径runner执行16/16通过，耗时0.077秒。包括5项新selector测试、修正后的11项V05/receiver-helper测试。
2. `selector-regression-results.txt`：对独立审阅原10例逐例比较准确原governance与r2，10/10结果一致，原8项误拒全部消失。比较脚本使用显式baseline/candidate参数，不改输入。
3. 新selector测试除上述10例外，还覆盖5种旧shape的110个普通元数据组合、12个仅V05 scope的canonical组合、10个受控新形状缺失/身份变化无回退例、8个raw控制标记重复降级例。实际V01/V02/V03原根仍正确读取，真实V05及其四件成员hash再次检查通过。
4. r1有效的原始39项和r1最终50项记录按源hash复用；r2没有无意义重跑那整套50项，也不将历史50项说成r2新跑50项。未改的receiver静态/安装边界审阅复用原独立报告，未重开文学判断。
5. 每次project import都以`-B`及新唯一外部`pycache_prefix`启动，前后检查该路径不存在。未删除cache。最终两次prefix分别留在`test-pycache-prefix.txt`、`differential-pycache-prefix.txt`。
6. `pipeline-governance.patch`仅对外部保留原件执行dry-run，通过。未应用到R。

## 可恢复交付，不增加H运行依赖

建议正式保留的最小集合：governance patch、永久窄测试或其patch、最终日志、相关review、必要provenance和新receiver原件。无需保留本目录`originals/`或r1整树作为未来运行依赖；它们只用于此次差分/patch dry-run。

`test_pipeline_governance_v05_selector.py`可直接放入R/tests：默认root由其所在repo的tests/父目录求得，不引用H、不导入receiver、不读取原代码镜像。父任务应用已审阅代码并放置测试后，可在任意恢复checkout运行：

    P=[historical staging path omitted](date +%s%N)-$$
    test ! -e "$P"
    python -B -X pycache_prefix="$P" -m unittest tests.test_pipeline_governance_v05_selector -v
    test ! -e "$P"

以上永久置入后的标准命令尚未执行，因为此次禁止修改R；实际已执行的是明确指定相同测试字节和repo/candidate路径的外部runner。

外部证据runner亦无H层级假定，保留到任意technical同域后运行时显式提供：

    P=[historical staging path omitted](date +%s%N)-$$
    test ! -e "$P"
    python -B -X pycache_prefix="$P" /retained/run_focused_tests.py \
      --repo /restored/repo \
      --governance /reviewed/pipeline_governance.py \
      --selector-tests /retained/test_pipeline_governance_v05_selector.py \
      --v05-tests /retained/test_v05_frozen_format.py \
      --receiver /retained/receive_takeover_volume_v05_successor_20261110.py
    test ! -e "$P"

若只测共享parser，可省略--v05-tests及--receiver。上述路径是占位参数，不是新持久依赖。runner在执行测试前把明确repo传给测试模块；无固定H、latest-main名称或父目录层数要求。

`check_selector_regression.py`是一次性差分审计工具，不是运行依赖。需要再次比较时可从`baseline-git-provenance.txt`的精确Git revision/blob恢复原source到临时文件，核对SHA后作为--baseline-governance传入；无需保留整份旧代码镜像。正式部署以新代码和永久测试为准。

## 保全与未覆盖

- `r1-preservation-before/after.txt`相同，r1全部28份manifest项逐项校验通过，r1及原失败证据未修改。
- `protected-sha256-before/after.txt`相同：R governance及两个原测试、H旧receiver、历史锁定receiver、真实V05 P五件全部原字节未动。
- 无Git写入、安装、原件重签、子代理或联系其他角色。
- 未构造真实/伪造C/A、未分配receipt、未prepare实际候选、未跑正式QA、未install，也未声称已有最终C/A的end-to-end接收结果。subject读取仍非文学接受。

请同一reviewer复核r1→r2 selector及新回归；旧receiver增量无需重做同样审阅。父任务再按精确source SHA与当前原件状态决定应用。全部交付hash见`SHA256SUMS`。
