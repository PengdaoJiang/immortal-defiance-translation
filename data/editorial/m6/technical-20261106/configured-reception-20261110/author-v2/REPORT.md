# 配置化接收候选 v2：仅修正组合保护声明

供原独立审查者增量复核。v1及其8组、独立32项和原报告/BLOCKER全部未改、未重跑。

唯一改动：census 的 preserved 表达式在 `note_replacements > 0` 且 `title_changes > 0` 时，改用 `unselected_unit_titles_and_notes_source_bindings_presentation_draft_status_preserved`。无题的旧整注替换仍保留原 key，其余分支、配置、presence/双hash/完整值逆恢复、计数和全部preflight/QA/install均不改。测试逐字断言 v2 等于 v1 仅替换此表达式，源码增加111B，无新增算法或操作类型。

- v1：44,151B，SHA256 `22a64296c37a1c743b4b77b69f37afbdee21adfb647d356e4a8f1d91ea1d8ab4`。
- 本目录唯一v2源码：44,262B，SHA256 `d257ef7069c238aaa2955a146fd85f1083b69185aadcce80c6ee868d6fea6536`。
- `LABEL.patch`：1,057B，SHA256 `07f36da935cff3a03e5fa783850014f84ada9e14691a41dbdf0a598cd012111a`，只含一行替换。

只新增一个内存合成组合：16单元/58段，1题替换、1完整既有注替换、1en替换、0注新增。完整census逆恢复通过；新proof只声明未选题/注保全，其他所有proof值与v1完全相同。两个原present注分成1替换/1保留，56缺键保留；en/题/新增注/替换注独立计数。

实测测试显式读2份源码共88,413B，耗时0.028815秒。另已读取独立BLOCKER和限定源码行以定位问题；该交互查看不冒充上述测试I/O。合成执行期间文件I/O被禁止，不导入项目模块。真实unit/源/P/C/A读取和真实reader/prepare/QA/install/native/cold/Git调用均为0。

复现使用 `python -B -X pycache_prefix=[historical staging path omitted]独有从未存在路径 test_title_note_label.py --baseline ../configured-reception-20261110/receive_rolling_slices.py --candidate receive_rolling_slices.py --output [historical staging path omitted]独有结果.json`。未改正式库、文学正文、冻结原件、Git/index/remote；未把任何新配置当文学接受。域最终仅留小patch及必要证据，不另复制完整源码。
