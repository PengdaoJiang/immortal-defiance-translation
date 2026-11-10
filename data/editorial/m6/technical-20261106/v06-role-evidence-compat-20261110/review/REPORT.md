# V06 role-group 有界兼容独立技术审查

结论：请求两处窄返修，当前候选尚不批准。实际已冻 A 的显式选边充分，未发现从“全读”文字虚构依赖或绕过实际 payload 身份的路径。两处问题都是额外声明的 Git blob pin 被静默忽略，不是已经证明的文学/译文/源文错误。本审查不重做文学裁决。

## 精确审查对象

- 唯一正式出口：`/root/continue_m6_reading`。
- 固定 Git scope：`28f42ddb54a393a685d18bd22b137ce43982ad97`。其他工作推进 HEAD 不改变本审查的读取对象。
- 原作者候选：`../v06-role-evidence-compat-20261110/combined_adjudication.py`，47533 bytes，SHA256 `7c92cb3bc9ef072da339c5042b2644bcc6be68895c8a16bbe6e3dc99d9ccd8c7`。
- 基底：该固定提交的 `scripts/optimized_translation/combined_adjudication.py`，38169 bytes，SHA256 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`。
- 实际 A：`data/editorial/m6/v06/adjudication-538-553-continuation-20261110/output-locks.json`，10296 bytes，SHA256 `67ab010d3bfe652e8dcf0109b16491f3b3a6875a2eaa7d72b7c058d5e2db4b9b`，Git blob `bb7a5ceaabe9d625c546605592efc65924e33ed4`。
- AGENTS 已读。未派生 helper、未联系同级、未改候选或任何 checkout 文件，未 commit/upload。

## 发现 1：历史显式 git_blob 只检查语法，未绑定它所声称的原件

位置：候选 `_role_group_edges`，171–178 行。

历史 descriptor 必须带 `commit` 和 `git_blob`，但代码只要求两者是合法 40hex。随后匹配 selected current reading view 时，仅比较 path/bytes/SHA256 与 source_git_commit，不比较或认证 git_blob。因此把历史 descriptor 的 git_blob 换成另一个合法 40hex，保留 path/bytes/SHA256/commit/pointers，重新封好纯合成角色链后，prepare 仍成功。

独立复现：`independent_role_tests.py` 的 `test_12_historical_valid_but_conflicting_blob_pin_must_reject`。测试期望 `Rejected`，实际没有拒绝。此 fixture 的历史原件不在内存 snapshot 内，任何历史 payload 读取均被禁止；所以也证明当前实现没有通过读取旧 payload 来核验该字段。

最小修复：在现有显式历史 commit/path 上核对精确 Git blob 元数据，并保留 path/mode/blob 类型校验；例如通过现有 Snapshot.git 做每个已选 descriptor 一次精确 `ls-tree -z <commit> -- <path>`。仅核该已冻路径，不枚举全旧树、不读历史 payload、不把历史 descriptor 升为 plan 当前 direct_inputs。不需要重签原 A/P/C 或文学补充。

真实当前 view 顶层原件声明只有 path/bytes/SHA256，没有 git_blob。本审查没有核对四个旧 commit/path 的实际 git_blob，不能声称已验证它们。若选择别的受信原件绑定方式，也必须能拒绝一个与该原件冲突、但语法有效的显式 Git blob pin。

## 发现 2：locked_manifest 附带 git_blob 可与当前原件冲突而被忽略

位置：候选 `same_manifest`，134–137 行；被依赖选择与 authenticated ranges 两个引用共用。

该 helper 接受包含 path/bytes/SHA256 的字典，对其额外 git_blob 字段没有任何检查。给 `existing_exact_dependency_index.locked_manifest` 附带一个错误但合法的 git_blob，同时保持实际当前 P manifest 内容与全部主身份不变，候选仍成功。该引用并非经 `_rows` 验证，所以没有触发旧有 optional Git identity 保护。

独立复现：`independent_role_tests.py` 的 `test_13_locked_manifest_optional_conflicting_blob_pin_must_reject`。期望 `Rejected`，实际没有拒绝。

最小修复：`same_manifest` 中如出现 git_blob，要求其为有效 OID 且等于该已绑定当前 P input manifest 的 Snapshot.ref；一个 helper 修改即可覆盖两个调用处。实际 A 的这两个 locked_manifest 没有 git_blob，该保护不会改变它们的已冻字节或当前兼容语义。

## 严重性与没有证明的事情

两处均为 P2 级严格身份契约缺口：不得把冲突的显式 pin 当作无事发生。没有证明能绕过 path/bytes/SHA256 身份、读入未选依赖、修改 after-value、放松源锚或偷渡安装。历史 git_blob 目前是冗余且未消费的字段；其错误不会改变本候选实际用于 payload 的当前字节。返修应保持这条边界，不要为修冗余 pin 升级成历史全文核验。

## 实际 A 原选择充分性

独立脚本 `audit_actual_selection.py` 只从固定提交读取六个 P/C/A root/input metadata 和四个明确已选 current reading views。未调用实际 prepare，未重新打开 59 项依赖 payload，未读历史原件 payload 或源文。

核对结果见 `ACTUAL_SELECTION_EVIDENCE.json`：

- 实际 A 仅一个组件 `v06-538-553-original-10`，明确接受原 P `/changes/0` 至 `/changes/9`。
- A 的两 role groups 分别是实际 producer / counter-reviewer，每组 task、root 和全部三 children 与各自真实已冻 output lock/input manifest 对应。不是由 actual_reading 字符串推出来的。
- A 已明确选其 exact P input manifest 的 current 0–58 及 historical 0–3；C 的 manifest/hash 与全部对应 selectors 相同。
- P/A 明确 source inputs 2、target bases 16、interfaces 2 和 source guards 2 相符；C 的 16 target、2 interface、source/guard/range selector 均存在。A 的 authenticated range reader 也明确指向该 exact P manifest。
- current indices 23–26 的四个 reading views 分别绑定四历史原件的 path/bytes/SHA256/固定 commit。其 item_records 长度为 94、343、106、206，明确已选 pointers 分别为 `[4,5]`、`[197,307]`、`[5]`、`[121]`，全部在界内。
- 当前 view 的 bytes/SHA256/Git blob 已与所选当前行独立核对。历史 git_blob 没有在该审查中得到独立认证，限制如上。
- 总计该脚本读取 10 个明确对象、8691428 bytes。没有把读取整个 current view 容器等同于文学阅读全部 records，也没有把原 A 的 actual_reading_scope 当作新授权选边。

因此无需补造选择、重开 P/C/A 或补文学裁决；技术返修仅处理显式冗余 pin 的拒绝保护。

## 独立有界测试与原保护

新写 `independent_role_tests.py`，没有导入/复跑作者测试。13 个 test methods 中 11 个通过，2 个严格 pin 用例失败如上；`INDEPENDENT_TEST_OUTPUT.txt` 保留完整真实输出。

通过的范围包括：完整正例及整份目标对象保留；roles 重排；actual_reading 文字不能增选未选边；旧基底正例负控拒绝；旧 component 形状的完整 plan/payload 与基底等价（只剔除耗时/读字节计数）；缺失/重复/混合 role、root、children、identity；A selectors 缺失、空、子集、乱序、重复、bool/float、越界；C selectors 缺失及 P own output 缺失；当前 bytes/hash/blob 陈旧；target/source/interface/guard 对应；历史 reader/content/commit、pointer 语法/重复/界限；未完成 A、作者确认缺失、hold/pending、before/source/accepted-pointer 的原拒绝。

全部均为纯合成内存 prepare。source admission 与 source read 被 mock；QA 明确禁止，历史 payload 与未选旧链读取明确禁止，外部持久化未调用。它们不是实际 A 的第二次 construction，也不是 formal prepare/QA。

`audit_minimal_diff.py` 独立 AST/source 对比确认：原 13 个函数中 12 个 source 完全相同，唯一改动的旧函数为 prepare_combined_adjudication，唯一新增函数为 _role_group_edges。两处原 title patch_ids 所在的 `_title_delta` 与 `_title_operation` 均逐 source 字节相同。

## 不变性、并发与交付限制

所有写入均位于本新建 review 目录。项目 Python 每次运行前用 shell 检查全新 `[historical staging path omitted]` prefix 不存在，然后 `python -B -X pycache_prefix=...`，脚本入口再次检查，未删除任何 cache。

作者已有一次真实 A 内存 construction 报告本审查看过，但没有重复执行或把作者自报结果冒充本审查的实际运行。没有 formal QA、entry/tree/install、plan/payload persistence、Git object/index/ref 写入或全套/100/全史测试。

结束时并行主任务 HEAD 已推进到 `547226bdcc55e6d7a8bf4f040d1f28e5e427518a`，且有其他 V04/V07 未跟踪文件。因此不声称 checkout 全局始终 clean，也不把那些并发变更归因于此审查；所有正式证据始终从固定 28f42dd 读取。原作者候选在本审查末仍为精确 47533B/7c92cb3…。

下一步：由正式主任务把以上两个复现与最小修复交原技术作者；返回新精确候选 pin 后，仅审返修差分并重新跑对应独立有界测试。不要由审查者修改候选。
