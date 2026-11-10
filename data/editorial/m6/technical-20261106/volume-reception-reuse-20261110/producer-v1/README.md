# 可复用整卷 M6 接收助手候选

状态：候选，待独立技术审查和父集成。不是任何卷的真实 prepare、QA、receipt 分配、安装或文学批准。

唯一入口：`receive_volume.py`。它参数化复用已实际安装 V01 的 `../v01-formal-reception-script/receive_v01.py` 算法，原脚本不改。支持同一已观察协议的 V02/V03/V05，一个真实整卷 P/C 组件和独立最终 A；未知格式明确停止。默认 `prepare`，`apply` 必须由唯一正式父 `/root/continue_m6_translation` 显式调用，且携带独立保留的候选 manifest SHA256。

## 外置输入合同

`--contract` 是父在最终 P/C/A 就绪后制作的、位于 R 外的准确 JSON。父独立 pin 其 SHA256，传 `--contract-sha256`；实际代码也须外部 pin 并传 `--script-sha256`。不提供真实卷的预填合同，不猜 HEAD、代码或文学身份。

根字段必须恰为：

- `format`: `m6-whole-volume-reception-input/v1`。
- `formal_writer_task_id`: 上述唯一正式父。
- `head`: 本次准确稳定的完整小写 commit ID。
- `pipeline_code`: `scripts_tree`、`source_files`、`source_bytes`，来自父独立确认的实际当前 pipeline 身份。没有硬编码旧 scripts tree；若父集成合法新技术代码，父对新代码审查后提供新 pin。
- `scope`: 恰含 `scope_id`、`kind: volume`、`volume_id`、准确有序 `source_unit_ids`。当前对应卷的 volume-plan 范围和计数必须同时匹配，合同本身不能扩卷。
- `counts`: 恰含 `units`、`paragraphs`、`changed_en`、`changed_unit_files`、`present_segment_notes`、`missing_segment_notes`、`retained_installed_afters`。必须是严格整数，不接受 bool。V02 SU57–125/69/3541/21 notes 和 V03 SU126–185/60/4164/2 notes 只是已知基础，最终候选合同仍由父给定。
- `base_subject_sha256`、`final_subject_sha256`: 大写准确 subject。P 根的 current/candidate 声明必须一致，且调用现有 `translation_work_package_subject_sha256` 重新绑定整卷当前与候选。root status 不计文学 subject，不能拿生命周期批准迫使邻卷同字节文学稿重签。
- `roles`: 按 P、C、A 顺序的三个对象，各恰含 `task_id`、`output_lock`、`input_lock`。每个 lock row 恰含项目相对 `path`、严格正整数 `bytes`、小写 `sha256` 和 `git_blob`。三个真实身份和根路径不同。input/output 在同一实际 role 目录；各 input 必须恰是该根冻结的一个输出。实际 root 的 first-freeze 时间、作用域、handoff 输出及 combined 组件一并校验。
- `receipt_ids`: 父已分配的三个真实、未使用的 canonical IDs，按 P/C/A 顺序。助手不分配 IDs。
- `created_at`: 真实 aware UTC 时间，不早于三份 first freeze。
- `contexts`: 三个实际上下文，分别为现有 `full-context`、`isolated-context` 或 `blind-review` 值。无默认捏造。
- `stage_notes`: 父准确保留结论、继承边界和限制的 m6 notes 文本。
- `receipt_notes`: 三条实际 P/C/A notes；不含 TSV 分隔符或换行。
- `retained_selection`: 恰含 `role_input_index`（0=P、1=C、2=A）和 `pointer`。该 pointer 必须选到所给 exact frozen role input 中已经存在的 installed-after 证据列表，不复制整个历史链。
- `superseded_afters`: 通常 `[]`。若真实最终 A 明确处分新的文学后继落在旧 installed after 上，见下文。

所有必填 pin、三身份、subject、时间、上下文、准确批准范围及文学 notes 均由真实最终父输入负责，不能由助手猜测。输出 manifest 保存合同、脚本、实际 pipeline、QA、payload 和 prestate guard 身份；apply 必须使用同一个合同和代码，不能换代码复用旧 QA。

## 已装 after 的有界选择

仅支持两个观察到的列表项协议，每项仍需准确 `path/bytes/sha256`，若带 `git_blob` 则一并核对：

1. V01 风格：`verified_installed_after_count`，选择该原 delta 的完整根数组或 `/changes` 数组。
2. V03 风格：`array_locator` 恰为 `root` 或 `/changes`，以及明确 `selected_array_indices`。用于既有正确后继排除了旧 predecessor 的历史选择；不会把原 delta 全部条目重新视为 current。

after 地址只读现有常见 path、pointer、TID 和 source-ID 别名，冲突拒绝。`field: en` 是字段类型，不误作 JSON pointer。观察到的 original V03 `paragraph_id`+pointer 可从准确当前 source-bound segment 派生其不变 TID；`target` git-show descriptor 只保历史来源，不读旧 Git 对象。这里核对准确已装 after 和当前目标锚，不重新审读旧 P/C 文学或把历史 source/target descriptor 变成 current 依赖。

每个选择先核当前基线仍是旧 exact after。若候选改变它，还须满足：

- 当前 combined A plan 正好批准同一地址的 exact before/after replacement。
- 父在 `superseded_afters` 明确选 `{delta_path, change_index, a_output_path, excerpt}`。
- `a_output_path` 是该实际最终 A 自有冻结可读输出，不能是 input-lock；准确非空 `excerpt` 存在于该原件。
- 所有例外都实际使用，没有额外例外。

摘录的文学含义仍是实际 A 与父负责的明确处置；代码只验证来源与准确字节，不替代文学判断。未知保全列表格式停止，不能擅自生成新接受层或全链镜像。

## 接收流程与保护

prepare 读取 Snapshot + 已认证 index/scoped_source，以现有 `prepare_combined_adjudication` 绑定真实最终 P/C/A。支持已有明确 `retained_scope` 零改协议和准确 A 选定的正常 existing-en replacements；不扩 note/title/source/presentation 写能力。整卷反向比较保护全部非选中 en、title、所有 notes 值及 missing/null/empty presence、TID/source/order/其他键；只在最终层改变 unit root `status`。

正式 payload 恰为本卷所有 unit、全局 alignment 的仅本卷 status 改动、workpackages 的仅本卷 m6、以及追加三条实际 receipts。保持所有其他 alignment 行字节、旧 receipt 前缀字节、其他卷/本卷 M5/控制顶层和原 notes 完整值。当前整卷尚未批准状态必须符合 V01 已用入口（unit/alignment draft、对应 m6 not-started）；不猜测改用未知生命周期入口。

在 R 外生成最终 approved units 和 selected status，实际调用一次现有 final-approved scoped QA，进行 selected-task-receipt/artifact 验证。apply 只复用这份 QA 对应准确 payload，不重跑 QA，不重新对已安装文本应用原 delta。

apply 使用现有 `_prepare_install_evidence_handoff(bindings=None)` 与 `_install_with_evidence_handoff` → `_atomic_replace_file_set`，不装 alias 或证据副本。writer 仅承诺其现有普通 Exception 进程内验证回滚；不声称崩溃级多文件事务，也未另造 writer。安装后准确字节、scope subject、旧 receipt 前缀、selected chain、guards、当前 HEAD 和代码再次校验。

全局 workpackages/registry/alignment 以本次当前文件为 reception 基线并保全其他项，不自动变成别卷文学 freeze 依赖。若冻结 A 的真实 current direct edge 自己 pin 了已变化全局文件，现有 combined reader 仍明确拒绝；助手不删边、不降检查、不重签旧角色。窄处理是由尚未冻结的实际最终 A 准确区分历史 control observation 与当前实际 selected dependencies；已冻结真实冲突则报告父，不猜测可忽略。

源 index 固定 539241B/SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`，现有 source reader 继续认证已准入 basis。source_line 保持底本原行，不换成 JSONL 行。

## 启动方式

从 H 运行，每次 project import 前先执行当前只读 legacy-pyc precheck；为每个 Python process 选新的、绝对且从不存在的外置 prefix，运行前确认不存在。助手另在 project import 前自行核对 guard 和完整实际 scripts Python 源身份。不会删缓存或更改全局缓存设置。

```
sh "$H/H/three-slice-reception-independent-review/reject_legacy_pyc.sh" "$R"
test ! -e [historical staging path omitted]
python -B -X pycache_prefix=[historical staging path omitted] \
  "$H/volume-reception-reuse-20261110/receive_volume.py" \
  --repo "$R" --out "$FRESH_EXTERNAL_PREPARATION" \
  --contract "$PARENT_EXACT_INPUT_JSON" --contract-sha256 "$INDEPENDENT_INPUT_SHA" \
  --script-sha256 "$REVIEWED_HELPER_SHA"
```

以上变量/大写值都是待父准确填入的说明，不是可直接运行的真实文学合同。显式 apply 另加 `--mode apply --formal-writer-task-id /root/continue_m6_translation --manifest-sha256 "$INDEPENDENT_PREPARED_MANIFEST_SHA"`，其余参数必须是同一准备和 pin。HEAD/输入/实际代码/prestate 任何漂移都停止并由父重新确认，不能仅重算 hash 冒认证。

## 本次测试与未做事项

`test_receive_volume.py` 只测新增参数化与拒绝边界，用虚构 prose、mock Snapshot 和 mock code-tree，不导入真实 project modules，不伪造真实文学 A。最终 21 tests 通过，包含实际无安全 pycache prefix 的 subprocess 失败退出（预期 returncode 1）及众多 expected RuntimeError 拒绝分支。日志与 hash 在本目录。

没有运行任何真实卷的 prepare/approved QA/apply，没有分配 receipt、改 R/scripts、源/target/旧锁/status/registry/Git/remote/native。没有 M7/cold/fullQA/全源重建、历史清退或效率实验。既有 V01 writer、receipt 和 subject算法的历史测试只引用，不复跑或冒称本次真实整卷实证。

准确已装 after 地址必须来自最终链所选 domain 原件。本次早期草稿观察曾提示 V03 其中一个地址需核实；随后已直接核对当前正式冻结 input（55233B，SHA256 `d09dd90753584d51a1cad78b54b52c9e6fa8fb322a95e4b4d1afb46887bb2172`）和 P root（7461B，SHA256 `297b06cd45a2d59ccb0e6b16617fcfbb7c271f021b29e52ea21d96be81498660`），其 selected_installed_changes/6 原件地址确为 `read-149-156-20261106/job-01/changes.json`。此草稿提示已核销，不是当前 blocker，也不构成冻结 P 错误或新的接收门。
