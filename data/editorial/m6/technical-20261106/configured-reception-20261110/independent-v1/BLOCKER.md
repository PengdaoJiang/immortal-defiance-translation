# 输出声明准确性补充：待一处小修

按父任务最新决定，本补充覆盖 REPORT.md 中“当前无阻断/未来再修”的状态判断；已有32项测试、RESULTS.json及原报告封定，不重跑。

候选 SHA256 `22a64296c37a1c743b4b77b69f37afbdee21adfb647d356e4a8f1d91ea1d8ab4` 的 `receive_rolling_slices.py:285`，`census` 保护声明选择行，在 `note_replacements > 0` 时无条件输出 `unit_titles_unselected_full_notes_source_bindings_presentation_draft_status_preserved`。

新配置实际允许已支持的 title replace 与整注 replace 同时登记。该组合能准确计数并完整逆恢复，但上述 key 声称 unit_titles 全部保全，比实际“未选题保全”宽。因此正式采用前需修正声明，不能仅以未来未用为由带入。

最小修复：只调整这一条 preserved 条件选择。在 note_replacements 且 title_changes 的组合使用 `unselected_unit_titles_and_notes_source_bindings_presentation_draft_status_preserved`；没有 title_changes 的旧整注替换仍保留原 key。其余分支、完整值/hash/presence、逆恢复、计数、prepare/QA/install及真实文学边界全部不动。

仅需新增1个内存合成组合：显式配置1个 title replace、1个整注 replace，可加1个 en，确保准确分账、完整逆恢复通过，且 proof 仅声明未选题/注保全。作者修后独立审查只核新差分/新源码身份及这1个受影响组合，不重跑32项，不扩框架。

本次为取得精确行号另完整读取候选44,151B；应用层内容读取累计由526,723B增至570,874B。没有新真实链或 Git 操作。
