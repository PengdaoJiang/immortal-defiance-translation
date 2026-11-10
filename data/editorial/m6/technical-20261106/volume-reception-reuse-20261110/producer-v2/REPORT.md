# v2：仅修正冻结 role 自有 input 成员的归属比较

状态：候选，待独立复核；不是真实 prepare、QA、receipt 分配或安装。

## 独立确认的 blocker

实际正式冻结 V03 P output root 为7461B/SHA256 297b06cd45a2d59ccb0e6b16617fcfbb7c271f021b29e52ea21d96be81498660。其自有 input-locks 输出行只有 path/bytes/sha256，没有 git_blob。v1 prepare 将该成员行与必须带 blob 的外置合同用 same_row 比较，必然误拒。该事实通过直接只读冻结 root 和55233B/d09dd907…bb2172 input核对，不调用项目代码或 Git。

## 最小变更

新增 same_frozen_input_member，仅供 root.outputs/files 的 input-lock 成员归属判断，比较 path/bytes/sha256；根成员若声明 git_blob，必须与外置合同一致。只替换该一个调用点。

同一入口此前仍先分别 verify_row(actual output root) 和 verify_row(external input row)。外部 contract 的 git_blob 仍强制存在，且必须与独立 Snapshot.ref 相同，当前工作 bytes 仍须与准确 snapshot bytes 相同。根省略 blob 不会补给、替代或绕过外部认证。

所有其他 same_row 调用仍为原先的强 Git-blob 比较。same_row、verify_row、check_row、configure 的 AST 与原 v1 完全一致。冻结文学原件未修改，未更改任何其他候选行为。

## 实际测试

只运行新边界的7项测试，0.042s，全部通过。未重复整套旧测，也不把v1旧21项日志冒称v2重新执行。

- 当前实际冻结 V03 P 无blob成员行与准确外置内容行可匹配，同时独立 verify_row 确认外部 blob。
- 错path/bytes/hash及缺字段拒绝。
- 根自带blob时准确值可匹配，冲突/null/空串均拒绝。
- 外部blob仍为必填，空/无/坏格式拒绝。
- 即使根省略blob允许内容归属匹配，错外部blob仍被 verify_row 独立拒绝。
- 其他same_row严格行为及四个原函数AST保持原样。
- 重复两个准确成员不满足唯一归属。

最后启动遵循 H/H/three-slice-reception-independent-review/reject_legacy_pyc.sh，使用 python -B -X pycache_prefix=[historical staging path omitted]。该prefix在启动前和退出后均不存在，无缓存删除或全局设置变更。

## 精确候选与限制

- receive_volume.py：54049B，SHA256 f79f0f417c1dea3e262663363fb11b13480611827bb26c42d29aa429394d05c8。
- test_role_member_binding.py：6281B，SHA256 df179f68128205eeb2e1c0dbdfaede013b37435f688990814c987dcc75176340。
- tests.log：1175B，SHA256 2c8d72896931010829133641d3ec412c7cf48a44a5c57113dd2ae4057893e49a。
- change.diff 给出完整最小差异。原v1代码/测试/日志/README/REPORT的原ARTIFACTS.sha256逐项复核全部OK，未修改。

v1 README 的合同/运行限制继续适用，但生产使用若获准必须外部pin本v2源，不得用v1脚本SHA。未导入实际pipeline modules，未真实prepare/QA/apply，未写正式source/target/旧锁/status/receipt/Git/remote/native，未分配receipt、M7/cold/fullQA/全源重建。其余独立审查仍由父协调，不声称当前已无其他发现。
