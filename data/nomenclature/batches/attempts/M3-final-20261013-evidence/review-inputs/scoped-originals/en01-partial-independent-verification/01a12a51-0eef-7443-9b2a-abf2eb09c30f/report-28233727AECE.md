# EN01 部分表示：独立机械核验

**结论：** `PASS_WITH_REPRODUCIBILITY_ORDER_VARIANCE`。这是冻结候选表示的机械复核，不是文学 C/A、正式合并、收据或接受。

## 锁与复现

- 受审 handoff：`build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-01/build/candidate-preparation/handoff.md`，SHA-256 `9C38751740277F6760026B60048E2BA49CE6B3B1EC01363D5FA5809BC3BEFBD0`。
- 锁清单：`build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-01/build/candidate-preparation/handoff-locks.json`，SHA-256 `B6B20DC07CEBF0B4B3C7E8CD31378732914F0712DC4D1E386A6ADC612BA1428A`。105/105 输入锁和30/30输出锁均匹配字节数与 SHA-256；清单含实际 P/C/A 输入、B571/D82B 见证及 30 个输出锁。
- 在本 job 的 `replay/prepare_stream.py` 运行锁定脚本的隔离副本。只调整仓库根、脚本来源和输出目录解析；读入仓库锁定文件，所有复现产物写入本 job 的 `replay/candidate-preparation/`。源任务目录未运行脚本、未写入。
- 29 个复现载荷中 27 个字节完全相同。`manifest.json` 与 `verification.json` 的解析后值相同，只有 `gap_counts_by_package` 的 JSON 键顺序不同；脚本按 Python `set` 的迭代顺序建该映射。复现生成的锁表因此只在这两个子文件的哈希上不同。源 handoff 与源锁表均未改，且源端所有锁均通过。

## 核验范围与结果

| 检查 | 结果 |
|---|---|
| handoff_lock_file_sha256 | PASS |
| handoff_sha256 | PASS |
| all_105_input_locks | PASS |
| all_30_locked_source_outputs | PASS |
| isolated_replay_payloads | PASS |
| replay_lock_inventory_paths | PASS |
| replay_lock_child_hash_differences | PASS |
| ED03_selection_and_gap_counts | PASS |
| six_rejected_exact_rows_remain_history | PASS |
| three_multi_expression_holds_and_one_reuse | PASS |
| NOM1452_root_ED03_rendering_rows | PASS |
| 0080_exact_252_NAME_projection | PASS |
| organization_46_choices_and_37_reserved_objects | PASS |
| organization_1239_routes_and_five_span_after | PASS |
| organization_N2_source_values_preserved | PASS |
| Daomo_260_spans_and_18_combinations | PASS |
| title_interface_operations_bindings_routes | PASS |
| residual_title_carriers | PASS |
| title_425_P_C_A_and_source_witness_joins | PASS |
| 0080_487_P_C_A_use_routes_and_553_coverage | PASS |
| owner_projection_blanks_and_new_org_owner_state | PASS |
| validator_and_version_limits_retained | PASS |

主要核对值：ED03 1,033 选中项、636 缺口（126/188/321/1），其中 632 局部表示、3 条多表达保留、NOM-001452 复用 REND-004264。六条被拒同形 REND 仍只作历史；REND-003252/3253 状态不变。

组织裁定为46条：37个对象、7个不新增对象接口、2个有界用法；对象只占用预留 NOM-003359–003395。实际用途 after 为1,239路由；五 span 收敛成四个完整单位，401P25 两 span 共消费一次。666P46保留 Xu 的“my good friend”与 Qian 的“my old friend”不同表达。37项 N2 投影保留65条来源关联、124个 URL 及取用日期，19个注册源匹配；引用实际来源行，不只保留路径索引。

Daomo 260 span 按215通常采用、2条源依赖、39排除、4条有界未决核对；18个组合逐项保留。源依赖处不补 Heavenly。标题接口核对25项 P/C/A 操作、110条绑定、287条用法路由；残余载体核对4项操作、3条实际用法。

旧标题增量425条均有 A/P/C 记录连接，包括 Nie 175、DaSi 106；320个上下文由303个锁定 B571 段落记录和17个章标题锚组成。17个标题锚的 P/C span、表面与源行哈希均核对通过。两条 Nie 用法上下文本身没有段落 span/hash 字段，因为章标题不在段落流中；其 P/C 用法记录仍保留 `天尊涅` 和 `[7,10]`，同锚 `heading_heads` P 记录保留源哈希。两个哈希与锁定 B571 `zh-critical.txt` 第116674、117043行以及 N4 用法图第9661、9662行一致，没有重建标题行。逐条详情见 `verification.json` 的 `heading_anchor_evidence`。

0080 范围内为280个对象 ID、469条 ED03 NAME 表记录；锁定生产者实际有252条 NAME 投影，交付的252条逐一匹配 P 记录、现有 NAME 行与 C 项审意见，没有复制整组469行。487条实际用法与 C 审意见逐条对应，553条覆盖记录原样保留。

## 状态边界

ED03 已报的18个 nomenclature 与29个 termbase validator findings仍在；本核验没有重跑或清除它们。389条既有空 owner（组织72、人物97、标题220）仍空；37个新对象也未推断 owner。三个多表达项、四条 Daomo 有界疑形、两条源依赖及最终字段/正式编号/当前版本后继仍未完成。

本任务入口给定 M1 D9A4 已安装、M2 stale；旧裁定仍附 B571/D82B，不绑定到未来后继。本产物不更改任何接受状态。

## 运行身份

当前工具上下文没有宿主 `thread.started` 身份记录，所以报告不填 task_id、不借 owner 或继承 ID代签，也未写 receipt。
