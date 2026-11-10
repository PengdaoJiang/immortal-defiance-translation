# V04 status followup：独立窄技术审阅

- 审阅任务：`/root/advance_translation_m6/review_v04_status_followup`。唯一正式接收、安装和 Git 出口仍为父任务 `/root/advance_translation_m6`。
- 结论：**后继元数据保真 PASS；当前 whole-volume receiver 直接接收该文件名 FAIL。暂不可把此后继作为现有 H 合同的 A 根直接运行。** 这不是文学否决，不改原 A，也不扩大复审。

## 已核得的 PASS

1. 新根 `output-locks-reception-status-followup.json` 的 status 精确为 `completed-final-literary-adjudication; exact selected candidate accepted; not installed`，命中现有 `combined_adjudication.py:18–21` 的 FINAL_STATUSES。旧值多 `whole-volume `，不命中；原拒绝点是第498行。
2. 原根24字段无删除；仅 status 和 first_frozen_at_utc 变化；其余22字段逐层完整值相等，不是摘要或计数比较：`format`, `adjudicator_task_id`, `role`, `stage`, `scope_id`, `context_policy`, `fixed_git_revision`, `author_confirmation`, `outputs`, `candidate`, `current_installed_subject_sha256`, `accepted_candidate_subject_sha256`, `subject_method`, `disposition`, `retained_selection`, `retained_selection_role_input`, `superseded_afters`, `interfaces`, `limits`, `local_draft_structure_check`, `manifest_self_hash_policy`, `handoff`。因此 candidate 各组件、全部36个指针、author_confirmation、context、superseded_afters 的完整旧/新正文摘录及既有边界都未改。
3. 唯一新增字段 reception_status_metadata_followup 明确这是不可变元数据后继，actual_author 与原 A 身份相同，钉住旧根精确路径/字节/SHA。原冻结时间 `2026-11-10T17:39:31.833745+00:00` 保留；本后继冻结为 `2026-11-10T17:42:34.844129+00:00`。原 author_confirmation 的第一冻结声明被明确限于原文学 A，没有伪称新阅读、重裁或第二次原件首冻。
4. 新根 outputs 与原根完整相等，恰为原三子件；没有复制三大件，没有把旧根混作新增文学输出。原 input-locks.json 的全部内容逐字不变，包括 direct_P_C_inputs 的1项完整有效输入与全部候选/继承/替代关系。三个 JSON（旧根、新根、原 input）均经递归重复键拒绝解析。
5. 原四件与指定提交 `f4cc7fda8359c0ff4dcd8a793d3c799648601dd8` 的四个精确 blob 逐字相同。只调用四次只读 `git cat-file blob <commit>:<path>`；没有扫历史或改 Git。

## 当前接收器的具体阻塞

`H = integration-latest-mainline-v42/volume-scope-candidate-20261110/receive_volume.py`：

- configure 第201–211行对三个 roles 的 output_lock/input_lock 统一作地址校验；第208行要求 output_lock.path.endswith('/output-locks.json')。
- 新根文件名不满足，故即使合同的 bytes、sha256、git_blob 全正确，仍在第208–209行报 `exact supported role lock address`。main 第1121行先 configure，早于第1124行项目模块导入和第1125行 prepare。
- 这与 combined reader 不同：combined 第496行直接按入参读取 A 根，没有 A 根 basename 限制；第513–522行从未变的 outputs 选择唯一 `/input-locks.json`。combined 第97行的 `/output-locks.json` 限制属于 P/C `_role`，不是 A。
- 原 input-locks.json 符合 H 第208行输入文件名及第210行同目录要求。H 第785–790、796–807行会分别验证/读取合同指定的原 input 并调用 combined；此部分元数据不需要换名或重签。
- 因此 status 修正确实解除 combined 的既有枚举拒绝，但不能声称已解除 H 的文件名合同拒绝。不得覆写原 output-locks.json、不得用旧根 hash 冒充新根。当前审阅不选择或实施接收器改法。

## 精确文件身份

以下五件均在 `data/editorial/m6/v04/volume-adjudication-20261110/`：

- 新根 output-locks-reception-status-followup.json：14395 B；SHA256 `b98efdc7090a9549f409395f9d2420036b4fbef36103d5621edcca1f10161b75`。
- 旧根 output-locks.json：12698 B；SHA256 `ac966cc2fc2d936b789921bc2757c253e3b08c85fb2f42205e35f011811f8b44`。
- adjudication.md：27722 B；SHA256 `3a736e1bf51527a9632e53271e911fc56ec3d7e50804f1e374e2b0637dc9b3cd`。
- reading-scope.md：12602 B；SHA256 `c694a6356f8c7cc6f622b6affd60f7efd6917d1389967d0126f1644bc6f33adc`。
- input-locks.json：160955 B；SHA256 `cfaf0e2485e3a4808e25349c5e81d8ac474aa67cd96b5acab8a026c1709c5a9b`。

代码快照（只读）：

- scripts/optimized_translation/combined_adjudication.py：67058 B；SHA256 `7047663dc71ce57a0bce1ff59e0db5a70b1c8fa1ea5b7d760ea33879f16bb3b7`。
- H/receive_volume.py：67274 B；SHA256 `12be9a167e6724c7b363adea0b6eae647efe687d5b8c61b98ff790f3b5b4788c`。

## 实际成本与未执行边界

- 五件唯一工作树内容228372 B；含前后重复确认，实际工作树内容读取456211 B；四个指定 Git blob 213977 B。
- 两个代码文件各读2次，共268664 B，只输出必要路径片段；AGENTS.md 21510 B读2次，共43020 B。已列项目内容读入总计981872 B（不计 stdlib/工具内部 I/O、Git 压缩对象内部 I/O及本报告回读）。另读软件工程 skill；仅检查指定祖先/作用域 AGENTS 路径是否存在，无全库遍历。
- 运行4次 stdlib-only Python `-B`，每次先确认独立外部 PYTHONPYCACHEPREFIX 从未存在；没有导入或执行项目模块。字符串地址谓词在内存核对，未运行 configure/prepare。
- prepare=0、QA=0、安装=0、native=0、正文写入=0、代码修改=0、Git写入=0、第三方传输=0。未读源/目标正文或全历史，未重做文学判断，未修 checker，未建立新框架，未 spawn 或同级通信。
- 唯一新文件为本报告。此审阅不证明后续完整 prepare/QA 已通过；明确剩余阻塞仅为本次直接核得的 H 文件名要求，后续尚未执行的正常接收步骤不作通过声明。
