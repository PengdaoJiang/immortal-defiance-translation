TITLES343 原生身份入口兼容完成；仅机械格式工具，无文学签名、收据或接受。本人真实整理 task_id 取本 job 宿主首条 thread.started：`01a13ea8-7cf8-7600-96aa-fd4a07e440f9`。本交付仅在本 job 写入，未读真实 C 的进行中草稿、未运行真实 C 写入。

`prepare_titles_format.py` 从已冻结的 `build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01/prepare_titles_format.py`（SHA256 `447209FC15B9802E9BB3D4B91FDE4F91656F026CD52CD2CE57EEAB993991384A`）复制。最小差分见 `titles-native-compatibility.diff`。CLI `--c-log` 保留原行为；新增 `--native-c-task-id`，两者必须且只能选一个。原生仅允许 `/root/m3_titles_final_counter`，JSON 的 `counter_reviewer_task_id` 必须相等，输出只允许授权 C 根目录的全新直接子目录。

身份来源是本次主任务派单明确报告的实际 `collaboration.spawn_agent` 返回 canonical task_name；本工具既不独立证明其存在，也不将原生任务称作 CLI 或制造 thread.started。原生 QA 的 `actual_C_event` 为 null，单列来源及尚需确认事项。真实存在与交付由主任务公开 spawn 返回和该原生 C 实际交付确认；实际 C 须确认最后 `counter-review.json` 的准确字节，主任务核真实身份后归档登记。

在仓库根目录使用以下命令；只需把尖括号中的输入替换为**由该真实 C 完整意见整理的现有 schema JSON**。所列输出目录必须尚不存在；存在时换成另一个全新直接子目录。本交付没有执行此命令。

```powershell
python -B ./build/cli-construction/m3-titles-native-format-sol-20261015/job-01/prepare_titles_format.py --format-existing-review '<真实C意见整理的现有schema JSON绝对路径>' --signed-producer ./data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json --native-c-task-id /root/m3_titles_final_counter --out-dir ./build/native-construction/m3-titles-final-counter-20261015/standard-format-native-20261015-01
```

CLI 模式仍用 `--c-log <该真实CLI C自己的stdout.jsonl绝对路径>`，不同时给原生参数；其首条必须为实际 thread.started，并与 C JSON 身份一致。原生 C 没有此日志，不适用该模式。

准确签 P SHA256 为 `EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C`；subject 为 `9C1717A02BED2166B0C2CA4DAD0A73C1B2FD187251083B9B15CB397D3C35633E`。343 item subjects、前19附件和准确第20确认均沿冻结校验；第20确认 SHA256 `5161BAE8C180763CBB99F14D3763CE3BD75B03D601D2863EA06DBE4CE07F3733`、8034字节。未删确认、未转 unsigned。

标准 JSON 沿 `m3-n2-n4-naming-counter-review`、schema_version=1、stage=M3、原 batch_id/subject 和上述签 P hash，准确覆盖343项及其 item_subject_sha256。前件直达 `./build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-02/counter-review.predecessor.json`；其全部既有历史字段及共同全文保持原检查，缺省时准确承入。新意见及逐项 recommendation 必须来自真实 C；本工具不预填 accepted、不从历史自动采用、不代署或写收据。输出仍为 `counter-review.candidate.json` 和 `format-qa.json`，格式成功不构成 C 确认或接受；最后文件须由真实 C 确认同一准确字节。

`check_titles_native_format.py` 的24项检查复用原8项；CLI candidate/QA 与旧冻结 fixture 同字节，另核互斥、错误 native ID、与受审 P/整理身份冲突、C JSON 身份、原生目录边界及原有文学/历史校验。原生成功路径仅内存捕获，无原生 review 或日志落盘。磁盘测试材料均在 `UNACCEPTED-titles-fixtures/`，虚构 CLI 标记只是原有 fixture，不是真实身份。测试不证明原生任务存在，不构成文学审读。

`titles-native-input-locks.json` 锁定旧31输入、旧12输出及其锁和本次派单；`titles-native-output-locks.json` 冻结自身脚本、差分、测试、说明与所有 fixture。冻结后执行 `python -B ./build/cli-construction/m3-titles-native-format-sol-20261015/job-01/check_titles_native_format.py` 只核输入/输出锁、零写入。M3仍未接受；本交付无需改动旧 Sol 的 PLACES 工作。
