未来真实独立 C 在自己的同一次执行内完成意见、标准格式和本人准确字节确认。此处没有 C 身份、recommendation、reason 或默认 accepted；P receipt 字段仅绑定既有预留，不发行收据。

先完整阅读对应 reading-index、全部 read-chunk、有效链和实际关系，写自己的完整可读意见。复制该包 C-format-predecessor.json 到自己任务中的新草稿，按实际意见填 counter_reviewer_task_id、status=completed、总体 recommendation、report 和逐项 recommendation／reason。每项必须明确处分本项结论与实际用法；未变有效判断和完整理由可以准确继承并指明适用条件，不能由整理程序替本人生成。三种 recommendation 为 accepted／rework-required／unresolved，它们是 C 建议，不是本工具的采用决定。

字段、item subject、signed P hash、subject、manifest、现有 P reservation 及 inherited_records_asset 保持准确绑定。完整意见可以原文保留在 --report 文件，格式入口同时嵌入全文并锁其哈希；不会用摘要替换。格式入口只接收 C 实际写出的 schema JSON，不从旧 A 处分推导新意见。C 无需另写读取、拼装或登记脚本。

在该 C 自己的 build 任务目录运行，所有参数使用绝对路径。CLI C 使用自己 stdout.jsonl 的首条 thread.started；native C 以 --native-task-id 替代 --c-log，填写其真实运行身份，不预设作者、不把 owner 映射成当前 CLI 身份。

```powershell
python -B ./build/cli-construction/m3-0080-wanglin-reading-sol-20261015/job-01/format_review.py --scope 0080 --format-existing-review <C本人意见schema.json> --signed-producer ./build/native-construction/m3-p-names-titles-20261013/final-standard-0080-rework-01-20261015/producer.json --c-log <该C自己的stdout.jsonl> --report <该C完整意见.md> --out-dir <该C当前工作目录内的全新子目录>
```

WANGLIN 使用 --scope WANGLIN，signed-producer 换为 `./build/native-construction/m3-p-places-materials-20261013/final-standard-wanglin-v22-20261015/producer.json`。native 调用只将身份参数替换为 `--native-task-id <真实native任务ID>`。不要复制整条示例中的占位符作为实际值。

输出 counter-review.candidate.json 与 format-qa.json。原先可读意见、逐项真实意见和完整继承关联都能在同次执行中接成标准稿；格式成功仍不代本人审读或确认。C 随后实际核读该 candidate，对照自己的完整意见，自己写确认文本并明确 candidate SHA256；确认文本必须来自同一 C，工具不会合成“本人已读”或采用声明。

```powershell
python -B ./build/cli-construction/m3-0080-wanglin-reading-sol-20261015/job-01/format_review.py --scope 0080 --freeze-candidate <刚才输出子目录> --c-log <同一C自己的stdout.jsonl> --confirmation <C本人写出的准确字节确认.md> --expected-sha256 <C实际核准的candidate哈希>
```

WANGLIN 与 native 同样替换 scope／身份参数。冻结命令只锁已格式化且哈希相同的 candidate、真实 C 提供的确认及格式 QA；生成 actual-C-confirmation.json、output-locks.json，保持 candidate 原字节。它不发行正式 receipt、不裁定接受、不代 C 写确认、不越过后续独立 A。主任务仍是唯一正式归档者。若需改文，保留已冻版本并在该 C 授权范围内另用新目录；旧签名不能通过新字节。

实现复用已冻 prepare_titles_format.py 的 format_review 函数及 novel_pipeline.py 的 required_keys／item 集校验，仅适配两个准确签 P、通用真实身份参数和执行中本人冻结。没有默认意见、预设 C 作者、新收据编号或正式写入。
