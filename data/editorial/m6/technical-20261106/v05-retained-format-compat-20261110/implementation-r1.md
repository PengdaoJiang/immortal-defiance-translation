# V05 原已装 after 冻结表示兼容：待独立审核的新接收器

作者：`/root/continue_m6_reading/support_v05_retained_format`。只在本外置目录写入；正式仓库 R、旧 d056 留件、原 P/C/A、Git/index 均未修改，未提交或上传。此为技术格式读取交付，不是文学裁定、正式接收或安装。须由主写安排独立审核后决定应用。

## 最终交付身份

- `receive_volume.py`，67355 B，SHA256 `1e488329e277bf8b338721adb0811edf409e3430be21785189a4f8295347193e`。
- `receiver-successor.diff`，16075 B，SHA256 `e8d5ebba29308d6e7b3cc7ce045fc9188954280ad64f82b3ff9b3edc1f22f401`。只新增三个定向 helper，并修改 `verify_retained_afters`；其他原函数、类和模块级语句经 AST 对比逐一不变。
- `test_retained_format.py`，24680 B，SHA256 `32362c2aa7c78eabfd0cfd33f099a65b1337d572ff797b42633ddc6ae86f3f6e`。
- `actual-a-successor-excerpts.json`，8748 B，SHA256 `307058161a10c863539219eeeaaaf121812468730507993236cc65837e3e673f`。仅抽取真实冻结 A 的四节事实引用，不是新 A、主接收合同或新批准。
- `test-results-final.txt`，4068 B，SHA256 `3f8809c0acde44e7217426cd49f31e6d54b713c5191642ebbaf5bb1053597db3`。
- `test-launch-final.txt`，137 B，SHA256 `05879080fb02f7b6b58cbff0feb4cd865f76d92858e6d9350da92dc49fbdde58`。

基线仍为 R 内 `data/editorial/m6/technical-20261106/v05-frozen-format-compat-20261110/receive_volume.py`，SHA256 `d056016f0dc28441783cea881a7ba2588b752c67ed25e859be12330adb81da14`，最后再次核对未变。

## 读取边界与不变保护

1. 新分支只支持 `V05`、A 的第 2 号角色输入及准确 `/installed_delta_preservation_checks`。直接读取原嵌套 `delta_file`，继续 `Snapshot.verify` 原文件身份；不复制、规范化、重签锁件，不增加通用 registry。
2. 要求完整且唯一的标准 `/changes/N` selector；严格整数 count 拒绝 bool/float。selected、retained、superseded 必须完整不相交分区；所有选中旧完整 after 仍须等于当前 baseline。保留原唯一目标地址 census 和禁止多余/未用主合同 supersession。
3. 四个后继同时绑定旧路径/index、旧完整 after/hash、新实际 P 的 before/after 及两项 UTF-8 hash、相同 TID/source/pointer、实际 A component 的 accepted pointer、实际计划中的 delta_path/delta_pointer，以及主合同选定的真实 A 自有正文输出和准确完整章节。
4. 408P54 联合对象另验原 `retain en` 与 `add notes` 语义、完整路径/TID/source/pointer、完整英语及完整注、730 B/注 SHA 和 baseline/candidate 的 notes 存在性；不加入 changed-en census，并与英语地址去重。A 根计数与 exact_manifest 交叉核对；遗漏整个联合行也拒绝。
5. 旧 flat 分支未增加新 schema 条件。真实 V02 的 complete-count、V03 的 root-array 原输入，原接收器与新接收器均通过且返回路径一致。
6. 独立 P/C/A、实际原件身份、source bootstrap、候选精确 census、once-QA、正式写入及原原子/回滚保护均未改动。没有执行实际 prepare、QA 或 install；测试未生成接收合同、receipts、假 P/C/A 或任何正式候选文件。

## 主合同四项 excerpt 的准确选取

引用源为 `data/editorial/m6/v05/volume-adjudication-20261110/adjudication.md`，26779 B，SHA256 `003a47860c2a7082056e7ed0627c8335443f4e16b4f76867aadecab68371c00d`。

从唯一准确 `<a id="ANCHOR"></a>` 开始，至其后最先出现的下一 `<a id="` 或换行加 `## ` 二级标题之前；若均无则至 EOF。对这一连续子串使用 `.strip()`。必须保留完整 anchor、标题、源文、旧 after、新 after、裁定；不能只摘裁定段。接收器要求主合同 excerpt 与此完整子串精确相等。

四个实际字符串全部在 `actual-a-successor-excerpts.json` 的 `quotes[].excerpt` 中。主写仍自行据真实 A 分配正式 `superseded_afters`，无需改变原合同 schema。

- s424p19：旧 read-420-427 `/changes/7` → 新 `/changes/40`；excerpt 1855 B；SHA256 `cf335fd9512a61aa78ec06daef71e4b5525fafa7f4721c42b279313dcd3d4e6a`。
- s424p35：旧 read-420-427 `/changes/12` → 新 `/changes/41`；1500 B；SHA256 `134a4a64a24b48549f0c332e4d1a3cf1209bf146adac9bd30c091474f057b7fe`。
- s427p22：旧 read-420-427 `/changes/13` → 新 `/changes/48`；1083 B；SHA256 `e78c07e3d20fea5f96de312c3687254361fa06832bb5a8b3d36ee0a893c38f4f`。
- s449p14：旧 read-436-451-continuation `/changes/12` → 新 `/changes/64`；1441 B；SHA256 `5e847f4ac69e3bd18f61042f485222623a4b9d4da73fe40735da8032b84db5c4`。

四节共用 A 正文路径如上；新 P 路径均为 `data/editorial/m6/v05/volume-producer-20261110/changes.json`。小 JSON 保留每项完整路径与 index，避免仅凭此处简称取址。

## 最终定向实测

最终测试显式快照：`def0024430c390576bc17c7c42bbb85d4d9910bc`。项目 import 前先运行原 source-authentication bootstrap，确认 scripts_tree `27bedb90f2e8f0338699c17183c6e5a59a96cc15`，76 个 Python 源、3111377 B。V07 兼容后的新代码身份已如实记录，没有继续冒称旧 scripts_tree。

项目 import 前确认从未创建的唯一外部 prefix `[historical staging path omitted]`，以 `python -B -X pycache_prefix=该路径` 启动，结束确认路径仍未创建；不读取项目旧字节码、不清缓存。使用真实 `mainline_bridge.Snapshot`、原 `scoped_source` 和 H 原索引 SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`，仅选择 V05 67 单元/4267 源段，scoped source 实读 2757850 B；Snapshot 实读 2303741 B。未 cold-admit/重建全书。

最终 19 组 unittest 全通过，0 fail/0 error，1.508 s。覆盖真实全部 12 行和逐行 helper、89＝85＋4、联合原件、完整四节、25 个 P/C/A 与旧 delta 工作原件对 Snapshot 原字节一致，以及字段缺失/额外、selector/count 冲突或重复、非标准 pointer、错身份/hash、错误 accepted pointer、当前 after 丢失、注缺失/截断/改值、整行联合证据遗漏、错误或不完整 A excerpt。真实 V02 105 旧 after 与 V03 86 旧 after 各自使用其原 manifest 明确 fixed_git_revision 的 Snapshot，双接收器同结果通过；不是构造替代 C/A。

旧接收器对真实 V05 嵌套行的 `retained exact delta row` 原拒绝也已在测试中复现，避免把未复现问题冒称修复。

历史尝试日志原样保留：r1/r2 是 harness 初始化/旧 scope 取址及错误预期修正；r3 对早版 helper 通过；r4 在 V07 代码更新后被 bootstrap 正确拒绝，项目 import 未继续；r5 通过；r6 仅 harness 固定保护文件数误写 24（实际 25，逐文件一致断言均已通过），更正后 r7 通过；最终版本又增加完整节严格相等测试，以上最终 19 组全部通过。仅 `test-results-final.txt` 对应此次最终 receiver SHA，不把早版通过或失败日志当作本版证据。

## 审核与应用状态

当前仅技术 helper 测试通过，尚无本新 SHA 的独立审核，尚未正式应用。未跑实际 prepare/正式 QA/install；这些仍由唯一正式主写在独立审核后，基于其分配并核实的主合同进行。
