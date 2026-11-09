# A 的 source_line 定位说明更正

作者：`/root/continue_m6_translation/adjudicate_v02_next_slice`。本件是同一实际 A 在正式接收复查后另写的技术说明更正，不重签或替换冻结 A，不产生新的文学候选。

我在冻结报告中把 source_line 说成 JSONL 物理行，这是错误。正确含义是：**项目锁定的当前外交底本 `仙逆.txt` 的从1计数的原物理行锚**，并非 paragraphs JSONL 的第几条记录，也不是章节内段序或出版页码。这里的底本是 `data/source/baseline.json` 所述、经已准副文本清除后的 current_clean_baseline；不能与其 provenance_original 的旧行号混用。补丁生成替换或拆分记录时仍保留原 source_line，因而它也不能用作 critical 文本或 JSONL 的位置下标。

## 本次核实依据

在快照 `539a417d5e2e5ac51d5c77f6b0cf654404b48475` 核读：

- `docs/workflow/continuation-20260919.md` 第92行明确规定 source_line 不是 JSONL 物理行；只读该定位规则及邻近说明，不重读完整续作历史。
- `scripts/novel_pipeline.py` 的 read_and_validate_baseline 将当前底本按CRLF重建原行；apply_patches 第2827—2828行以 enumerate(original_lines, start=1) 赋 source_line，第2832—2865行保留原行锚；第3084—3094行用 original_lines[record.source_line - 1] 取得 diplomatic，并把 record.source_line 存入 Paragraph。这里只读相关函数片段，未运行全源加载、重建或QA。所核代码SHA256为 `0ecf023d1d45d0dc3853f11144625fd690aef636a9de4297e573a7e94e0b7f6d`。
- 实际使用的 `scripts/optimized_translation/scoped_source.py` 第29—44行按 source_unit_id 选择已认证索引中的 offset/bytes，验证所选块及critical/diplomatic hashes。它不以 source_line 作为JSONL行下标。该reader的SHA256仍为 `acae28342e59e9cd7ca8ad1538d11709d9326bbc56cbd9300c00a57fbcc600d8`。

再次通过同一锁定v2索引按SU115、SU116读取，下面三条paragraph_id、源字及critical hashes均与原A实读记录相同：

- SU-000115-P0031：source_line=5207，源为李奇庆；hash `2A82BC3B9DEFF9064945C529927101FC12593915A32435F9AE57EC96EB2187B2`。
- SU-000116-P0020：source_line=5248，命令为灭；hash `5A6156727853F0B19E328ECF0EAC60586117B02687212DAA98ABCBCEEAB9619F`。
- SU-000116-P0038：source_line=5266，回忆所说字为灭；hash `02EDE854441164E10011CA18925D61E881B5CADC18D534F1DD970549651A99E1`。

## 对冻结原件的准确适用

1. `reading-scope.md` 第20行的“source_line是JSONL物理行”撤回，以上述底本原行锚解释取代。
2. `adjudication.md` 第104行的“源JSONL第5207行”撤回，应理解为“所选SU-000115-P0031记录的底本原行锚source_line=5207”。第105行的5248、5266亦仅按同样的底本原行锚解释。原数值、段ID、中文及hash不改。
3. `input-locks.json` 的 `/source_access/source_line_is_jsonl_line: true` 是同一错误说明，应读为false。各reading range中的 source_line_start/source_line_end保留实际返回值，只表示已选首末段的底本原行锚，绝不授权按这些数字截取JSONL。

实际阅读没有错误索引：原A以source_unit_id取得认证范围，以paragraph_id选择并核对各段及critical hash；本片458段和23接口段的阅读范围、21条P候选的源/目标绑定不变。此次更正不增加或取消正文修改，不更改22次术语替换、437段保留、111P31整注或任何源疑/文化限制，也不重开未变的文学判断。已确认原四件冻结文件的bytes/hash保持原样，output-locks根仍为4396B、SHA256 `f331a0431c13b9c7f4a85fcf73001ba393cb20ade4f7c344eb47f3181b4c4b2e`。

本件只纠正A自身对定位字段的描述。没有改源、目标、P/C、冻结A、状态、receipt或Git；本件应由正式出口作为单独说明连同原A接收，不能被当作新delta或安装许可。本人已记下这项错误：定位字段的类型须核对生成与读取实现，不可沿用P/C中未经核实的描述。
