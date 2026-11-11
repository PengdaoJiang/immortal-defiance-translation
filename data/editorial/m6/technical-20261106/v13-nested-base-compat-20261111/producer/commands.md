# 实际命令与结果

所有 shell 命令工作目录为交付 R。下列测试只 tiny synthetic/mocks。外置目录以 $O 表示，R 的领域 producer 目录以 $D 表示。未调用真实范围 reader/QA。

## 实际检查

- `pwd && ls -la && find .. -name AGENTS.md -print`：初次入口盘点，find 返回既有 AGENTS 路径。终止/轮询时进程已正常退出0；未读取源文件。
- 对 `/AGENTS.md` 到 R 的六个祖先 AGENTS 路径执行存在性判断和 `cat`，并 `git status --short; git log -1 --format='%H %s'`：实际仅 R/AGENTS.md 存在，确认 root 单一正式出口；初读 HEAD 为 deb88599616f86d82bbea289b858536a07956f19。
- `wc -l AGENTS.md docs/workflow/continuation-20260919.md scripts/optimized_translation/combined_adjudication.py`、`sed -n '1,65p' AGENTS.md`、相关 continuation 标题/当前69–76行、combined 345–380/500–822行、测试与 source guard 的 targeted sed/rg/find：只读当前规则、局部实现及tiny测试，确认不派生辅助、不改正式范围与暂停边界。早期 `tests/test_combined*` 路径不存在，退出2；随后正确定位 scripts/optimized_translation/test_combined_adjudication.py，没有据此触发全库QA。
- Python 只读 frozen P `changes.json`：22条、单一23键形状、五键base_target完整；22处均 en replace。没有读真实源容器或旧文学/英文版本。
- Python 比较 formal reader 当前 bytes 与外置 before：一致；内存 `compile(candidate, filename, 'exec')` 与 `compile(test, filename, 'exec')`：PASS，不写 pycache。
- Python small-original identity check：P根2578B/SHA与交付一致，changes.json 的51017B/SHA与其 frozen P output-lock row一致；22条 nested commit/path与change/delta相符。
- `git apply --check "$O/compat.patch"`：exit0，只dry-run，未应用。
- `git diff --numstat -- scripts/optimized_translation/combined_adjudication.py scripts/optimized_translation/test_v13_nested_base.py`：空输出，正式code未改。
- `git apply --stat "$O/compat.patch"`：2文件336行插入，其中reader58行、tiny tests278行。

## 实际测试运行（按顺序）

1. PYTHONPATH="$R/../v13-nested-base-compat-20261111/producer:$R/scripts/optimized_translation" python -B -m unittest -v test_v13_nested_base > "$O/nested-tests.log" 2>&1
   - 首次 exit1，19 methods / 56 failed subcases +4 errors，原因仅fixture descriptor用错误字典展开顺序覆盖historical commit；修正test构造，candidate代码未改。保留first-fixture-run-summary.txt，不保留大重复trace。
2. 同一命令再次实际执行。
   - exit1，19 methods /1 failure。no-full-read断言将fixture构造时的tiny evidence read计入prepare；在prepare前clear read_paths修正断言边界，candidate代码未改。保留second-fixture-run-summary.txt。
3. 同一命令第三次实际执行。
   - exit0，19 methods（含多组mutation subTest），0.239s，OK。当前nested-tests.log为此最终运行。
4. PYTHONPATH="$R/../v13-nested-base-compat-20261111/producer:$R/scripts/optimized_translation" python -B -m unittest -v \
 test_combined_adjudication.CombinedReaderTests.test_two_real_components_same_target_preserve_provenance_and_all_other_fields.test_two_real_components_same_target_preserve_provenance_and_all_other_fields \
 test_combined_adjudication.CombinedReaderTests.test_observed_V03_single_component_task_id_paragraph_id_and_target_reader.test_observed_V03_single_component_task_id_paragraph_id_and_target_reader \
 test_combined_adjudication.CombinedReaderTests.test_observed_V04_original_local_components_exact_source_and_base_fields.test_observed_V04_original_local_components_exact_source_and_base_fields \
 test_combined_adjudication.CombinedReaderTests.test_V04_partial_identity_group_rejected.test_V04_partial_identity_group_rejected \
 test_combined_adjudication.CombinedReaderTests.test_V04_anchor_identity_conflicts_rejected.test_V04_anchor_identity_conflicts_rejected \
 test_combined_adjudication.CombinedReaderTests.test_V04_unavailable_old_revision_does_not_require_history.test_V04_unavailable_old_revision_does_not_require_history \
 test_combined_adjudication.CombinedReaderTests.test_unknown_index_rejected_before_any_source_read.test_unknown_index_rejected_before_any_source_read \
 test_combined_adjudication.CombinedReaderTests.test_selected_source_worktree_range_corruption_rejected.test_selected_source_worktree_range_corruption_rejected \
 test_combined_adjudication.CombinedReaderTests.test_snapshot_admission_not_same_index_rejected.test_snapshot_admission_not_same_index_rejected \
 test_combined_adjudication.CombinedReaderTests.test_exact_note_add_missing_null_empty_and_remove_semantics.test_exact_note_add_missing_null_empty_and_remove_semantics \
 test_v07_anchor_format.V07AnchorFormatTests.test_unit_hash_old_spelling_with_validated_full_anchor_is_read_only.test_unit_hash_old_spelling_with_validated_full_anchor_is_read_only \
 test_v07_anchor_format.V07AnchorFormatTests.test_missing_anchor_or_base_group_fields_rejects_legacy_unit_spelling.test_missing_anchor_or_base_group_fields_rejects_legacy_unit_spelling \
 test_v07_anchor_format.V07AnchorFormatTests.test_canonical_revision_and_all_matching_aliases_remain_supported.test_canonical_revision_and_all_matching_aliases_remain_supported \
 test_source_identity_guard.SourceIdentityGuardTests.test_admitted_verify_evidence_never_read_source_or_hash_source.test_admitted_verify_evidence_never_read_source_or_hash_source \
 test_source_identity_guard.SourceIdentityGuardTests.test_ordinary_full_source_read_and_read_after_cache_are_rejected.test_ordinary_full_source_read_and_read_after_cache_are_rejected \
 test_source_identity_guard.SourceIdentityGuardTests.test_unauthenticated_known_source_never_falls_back_to_hash.test_unauthenticated_known_source_never_falls_back_to_hash \
 test_source_identity_guard.SourceIdentityGuardTests.test_existing_scoped_reader_only_reads_selected_ranges_and_rejects_corruption.test_existing_scoped_reader_only_reads_selected_ranges_and_rejects_corruption > "$O/selected-regressions.log" 2>&1
   - exit0，17 selected methods，0.187s，OK。

文件制作仅在 $O 及授权 $D：Python生成候选、exact unified diff、报告、输入身份与output-lock；没有 git add/commit/apply 写入、checkout、源读取/重散列、native、真实QA或工程复制。
