结论：冻结 writer 与指定 reader 的**这段新增差异可在下表固定 exporter 组合下技术放行**。范围内未发现阻断缺陷。审查途中 exporter 已出现新版本，因此此结论**不能直接用于当前工作树的新 exporter 组合**。本件不改变既有 en 审批、正式写入权限、事务或文学结论，不构成最终 QA、MASTER 或 M7 接受。

审查任务真实身份为 `01a1d7f6-ec1f-72c0-b09f-068649288b46`，直接取自本 job 宿主维护的 `stdout.jsonl` 第一条 `{"type":"thread.started","thread_id":"01a1d7f6-ec1f-72c0-b09f-068649288b46"}`；未使用 owner 或环境继承 ID。已读仓库 `AGENTS.md`，SHA256 为 `E78235DC258605D853C6C0E6C9FA4F289B791F0875D4FDDF561693028A2826F9`。只处理本份技术差异，未读整页执行流水、派工、联网或提交。

本次实际审查与首轮测试所用 SHA256 如下。三份 exporter 的准确原件也可直接从 Git `9b1ea5dcdcf13c21bb1c6986fb6a6508597be4b8:<path>` 读取；已逐一验证这些 Git 字节与首轮实读 SHA 相同，未复制或回退正式 tree。

| 对象 | 项目相对路径 | SHA256 |
| --- | --- | --- |
| 冻结 writer | `data/editorial/m7/technical/final-reception/write_steps.py` | `1F7C0BEA5C849B68EA13754D44DF93FDD2696F04BC13B477DEEFAD3EFBF2EB0D` |
| 指定 reader | `data/editorial/m7/technical/final-reception/check_current.py` | `29C51279304D05751CE5B46940BF98D10069A56CB9E2F10A7CF003668EE5C4E9` |
| exporter | `scripts/novel_pipeline.py` | `1A2BB912AEA78DCC677B859BF5576114D9C3A6DBAAF60629F7B2732F06780DC2` |
| 共用文字协议 | `scripts/master_note_text.py` | `61C9BE28A7FAF62206FCE94E6D378939F3E6C3429AE0326B95ADC5869F521AB2` |
| 离线 reader | `scripts/read_master_chapter.py` | `7D2B7CFC9FB7D1E495130FA63528BC0F705444C61320C74A7C20C27076250F20` |
| 指定六项新窄测 | `data/editorial/m7/technical/final-reception/test_render_witness.py` | `0C4C6D1DE98D2A653B2805E48F7872F8AABF884E8891D4EBACB631C45E636750` |
| 既存真实样例 | `tests/test_m7_master_domain_witness.py` | `067F13ABE69EFCF2D07E57885CB6402056E7CB542CE85CC028F22754C851DEF5` |

使用 `git --no-optional-locks diff b6274baa8 -- data/editorial/m7/technical/final-reception/check_current.py` 实际比较旧新代码；旧原件准确提交为 `b6274baa8a0c25eac04be39ba23bd4e95a2490ce`，SHA256 为 `BBF945CFA93544B517469EEBA6042D296BC8CD65A86C290CC9C552DFDB805049`。AST 比较确认只有 `watch_selection_origins`、`prepare_current` 两函数改变，没有增删函数，其他顶层 AST 相同；writer 与该提交中的字节完全相同。

`watch_selection_origins` 保留旧单 `source` 路径；有 `parts` 时要求至少两件，每件严格只有 `source/reader_sha256` 且摘要语法有效，再对每件调用实际 exporter 的 `_master_validate_note_source` 与真实 `ReadGuard.add(path, expected_sha)`。没有只取首件、占位来源或失败后改用假值的分支。同一文件重复出现仍逐次核对其声明的整文件 SHA；去重保留文件身份，不跳过冲突摘要。来源域、路径、pointer 和 UTF-8 区间的语法沿用 exporter 的检查。`prepare_current` 仅额外监听两个共用脚本；重复监听同一未变文件可通过原 guard，有变更则拒绝，不增加文学或用户授权门。

监听器不负责证明选文和定位已获文学裁定，也不自行解析每个 pointer 的文字摘要。实际 exporter 的 `_master_external_text` 缓存整文件原字节及解码对象，每次另行遍历本件 pointer、切取范围、核对本件文字摘要；组合还核紧凑 UTF-8 JSON 有序文字列表的摘要。reader 使用同一 `note_parts/note_digest`，组合按段显示，不为原文补标点。正式 writer 仍在事务内调用完整选择验证及 exporter，不能把单独监听成功当作选文或文本验证完成。

已执行指定的六项 `test_render_witness.RenderWitnessTests`，**6/6 通过**；测试临时目录限定在本 job，未写系统临时目录或正式 tree。六项分别覆盖单来源、全部分件、后件文件摘要错误、非法分件形状、无原锚注号时不改写行、共用脚本漂移。其有效性限于来源监听，夹具中的示意正文摘要不被当作真实导出通过证据。

补充检查见本 job 的 `reviewer_checks.py`，首轮实际通过；它调用上述准确 SHA 的既存真实样例及实际 exporter/reader，全部导出只存在于内存。共计两个局部试排、15 个投放项、21 条实际来源边：

- 旧单来源：`SU-000457-T0020` 直接读取 `data/editorial/m5/local-20261028/v05-455-457/production-notes.md` 的 `[19341,19850)`，准确 509 字节，整文件摘要 `1e926468fcd25a9532497715af20233c9fab3d41689574a8995efd749c17d96b`，选文字摘要 `d1ca0ff9dc669525af2ef8698d9e611c8b90edf197c5fde01c90b5e8fd78f0ac`。`SU-001999-H` 的 `/notes` 解码字段 `[95,420)` 只提取题注，章末出现，未泄出前面的制作记录；未选的 `SU-000417-T0058` 无附加注。
- 真实组合及卷后披露：读取 `data/editorial/m7/reader-notes/v06-v08/producer/job-01/selection.json` 的冻结原件，锁原件 SHA 为 `c2656d736345deefbf74432882f946e2527864f878f7561bc6a96a59cefe2e96`，选文文件的准确 SHA 由该锁读取并实核。九项在 `SU-001122-T0068` 后按原锚顺序释放；五条组合是 `SU-000979-T0004` 及 `SU-000572-T0071`、`SU-000573-T0036`、`SU-000574-T0052`、`SU-000753-T0015`。逐件来源、完整有序摘要、纯文、JSONL、离线章节及主动查询均由既存样例实际断言。四处外部组合的随段位置只作技术试排，不改既有 P/C/A 处置。
- 同文件不同 pointer：`translation/en/units/SU-000923.json`，整文件 SHA `b6465de7ba81a154c9d0a63bba5202446cbf260a4fc76f71539be9e83289c6c4`；`/segments/8/notes` 的文字 SHA 为 `d2d2af8400f276d038744a3a7b8a89fcd5a36b4e182347c2176e85a7e573e5d5`，`/segments/18/notes` 为 `5ced64342eb9b8b3adb2c3ba3885e3b41989b3eb966568071a0c7d38c33665f1`。共用一个真实文件缓存时两段分别正确；把后者 pointer 换成前者，或改后者声明的文件 SHA，均实际拒绝。
- 负例：真实组合的后件文件 SHA 错误、后件文字 SHA 错误、组合列表 SHA 错误、颠倒分件但保留原摘要，均在各自责任层拒绝。监听可通过语法正确但文字摘要错误的行，而真实 exporter 随即拒绝，未以监听代替验证。`scripts/` 错域与 `../` 越根来源也均拒绝。零摘要只用于应被拒绝的变异输入，未用于任何成功样例。

未经裁定 en 组、错根和“空全书”边界仍沿用原实现。直接负测确认空 en 组选取、缺真实三角色锁均拒绝；完整的 `bind_en_role_locks`、`verify_approved_en_successors` 与全部 writer 函数未经改动。writer 第 87 行仍比对实际调用者、请求与现行唯一正式写手；第 454–455 行仍要求 `whole-book` 且 `selection_evidence` 为非空真实原件列表。不能用 `coverage:whole-book` 加空文学证据绕过它。空 `placements` 本身不等于空全书，因为还可能从 `segments` 选注；监听空数组不会宣告全书完备。本件没有借伪造的“已通过准备”运行正式写入，也不重做先前已独审的 en/权限/事务结论。原 `apply_transaction`、独立 P/C/A 检查、回读/回滚和 QA/MASTER 分离均未改动。

当前输入缺口必须保留：首轮完成后，工作树 HEAD 已从 `9b1ea5dcdcf13c21bb1c6986fb6a6508597be4b8` 前进到观察时的 `88c0ca8ba240cdd363c475d46ca289a136731ea6`；`novel_pipeline.py` 观察到新 SHA `7921A49A6A530A468D49E13B68A36C7C02ADB17423AEC594F8E0074CB36DF0EC`，`read_master_chapter.py` 为 `6CF32A81DC0695F24B3188832223BBCB8053D6A061454F7FA0950641A81008F3`。补充检查复跑在输入 SHA 断言即停止，未将新版记作通过。窄读 Git 工作差异可见新的 `_master_placement_inputs` 与可选 `original` 来源；指定 reader `29C512…` 只遍历单 `source` 或 `parts`，不包含这个新增来源。故本件不能证明新版来源已被完整监听，更不能把旧放行迁移过去。未扩大审查、修补该新协议或回退他人代码。

放行条件仅是本报告所列准确组合与既有完整 exporter、独立文学选文及正式写入责任继续成立；不要求新授权、重审未变文学或另建控制。当前新版缺口由其改动原有职责处理，本报告不替它作结论。本件只新增本 job 的检查与报告/输出锁，未运行全库准备、历史重放、全书导出、正式安装或最终接受。
