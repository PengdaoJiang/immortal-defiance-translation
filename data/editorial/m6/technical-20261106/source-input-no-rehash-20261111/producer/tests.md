# 实际命令与结果

工作目录为项目根。候选代码外置于当前 checkout 的同级 `source-input-no-rehash-fix-20261111/producer/scripts/optimized_translation`；PYTHONPATH 中候选在原代码前。两次 Python 均 `-B`，且 pycache_prefix 预先检查不存在。所有 Git 写操作只发生于测试创建并自动销毁的微型临时 Git fixture。没有针对真实源的读取或散列。

## 1. 新增精确回归

实际命令：

```sh
test ! -e [historical staging path omitted] && PYTHONPATH=../source-input-no-rehash-fix-20261111/producer/scripts/optimized_translation:scripts/optimized_translation python -B -X pycache_prefix=[historical staging path omitted] -m unittest -v test_source_identity_guard
```

退出 0，`Ran 9 tests in 0.321s`，`OK`。9 个实际 test 名：

- test_admitted_verify_evidence_never_read_source_or_hash_source
- test_changed_index_authentication_missing_file_or_empty_guards_rejected
- test_changed_source_blob_and_guard_rejected
- test_existing_scoped_reader_only_reads_selected_ranges_and_rejects_corruption
- test_explicit_first_build_supported_but_not_admitted_or_changed_basis
- test_ordinary_full_source_read_and_read_after_cache_are_rejected
- test_ordinary_originals_still_check_exact_bytes_sha_and_git_content
- test_source_row_bad_size_hash_and_optional_blob_rejected
- test_unauthenticated_known_source_never_falls_back_to_hash

## 2. 既有微型测试精确选择

实际命令：

```sh
test ! -e [historical staging path omitted] && PYTHONPATH=../source-input-no-rehash-fix-20261111/producer/scripts/optimized_translation:scripts/optimized_translation python -B -X pycache_prefix=[historical staging path omitted] -m unittest -v test_combined_adjudication.CombinedReaderTests.test_two_real_components_same_target_preserve_provenance_and_all_other_fields test_combined_adjudication.CombinedReaderTests.test_source_mismatch_rejected test_combined_adjudication.CombinedReaderTests.test_unknown_index_rejected_before_any_source_read test_combined_adjudication.CombinedReaderTests.test_selected_source_worktree_range_corruption_rejected test_combined_adjudication.CombinedReaderTests.test_snapshot_admission_not_same_index_rejected test_combined_adjudication.CombinedReaderTests.test_one_component_is_bounded_compatible test_notes_adjudication.NotesChainTests.test_complete_chain_adds_absent_note test_retained_candidates.SyntheticRealRouteTests.test_real_snapshot_tree_preparation_and_existing_scoped_QA_with_no_patches
```

退出 0，全部 8 项 ok，`Ran 8 tests in 0.732s`，`OK`。最后一项使用自动销毁的微型临时 Git、两单元及现有单次 scoped QA，不读真实小说或真实库状态。

## 3. 不应用的适用性及原代码未变检查

实际命令：

```sh
git apply --check data/editorial/m6/technical-20261106/source-input-no-rehash-20261111/producer/patch.diff
```

退出 0，无输出。仅检查，未应用。

```sh
git diff --exit-code -- scripts/optimized_translation/mainline_bridge.py scripts/optimized_translation/scoped_source.py
test ! -e scripts/optimized_translation/test_source_identity_guard.py
test ! -e [historical staging path omitted]
test ! -e [historical staging path omitted]
```

均退出 0，无输出。两个受控模块未修改，新测试尚未安装，没有生成这两处 pycache 目录。

此外进行了 AGENTS、现行 continuation 边界、现有桥／source／entry、相关微型测试及精确调用点的只读代码检查；候选生成与 manifest 只读／散列上述小型代码、测试和 patch。基底两个代码文件分别用当前 HEAD 的 blob ID 对比内容计算的 Git blob ID，均精确相同。未执行整套测试或真实 source admission。
