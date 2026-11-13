# V12 两reader精确备份准入 V3：独立复核

Reviewer `/root/resume_translation_work/review_m6_final_reuse_design`，2026-11-13 UTC。

**结论：接受固定backup-admission-v3候选。** 两reader的producer-v2原冻结集合已另行独立技术接受且未要求改hash；此备份候选只匹配那两件准确新字节。没有运行/安装builder、实际备份或上传。

## 身份与基底没有退回

next.py：16926B，SHA256 `57627acee6c4fdd3bb22de7e2080733fee92afb40940b7acb06a6e4bfc23c95e`，所有FROZEN成员长度/hash核实。

实际当前builder：14900B，SHA256 `4c338d44e1be8f5693aed7105c84764d74bdaa0844bce55f33b91e9b71e10404`，与候选BASE_IDENTITY一致。独立AST比较进一步确认：相对先前独立通过的backup-admission-v2基底，只改了BASE/PREV/PREVSHA三项运行锚点，没有暗中退回脚本限制或替换其他代码。

V3保留当前锚点：
- BASE `737f879a8eca33744e40982b61faefff2ea09e67`
- PREV `private-drive-05868d8afe7ee585ec`
- PREVSHA `103b62410d660513aa2d372acbbffdc35a1b075adc12a44f4c310239b2bb56f5`

这些是已观察到的当前运行身份，不是本review擅自重绑。未来运行锚点更新仍由正式出口按原恢复链处理；安全限制与reader pins不得借此改动。

## 唯一新增准入

1. scripts/pipeline_governance.py：原71304B / `4be7b792367d574c8bce97d5aa17784aa49737c6ddc7fcbf6c6a494ece59a1f9` → 新72505B / `38f1f9a58bb3f54c8b70406803e21b7037e40184afa4c138fb16d5cee88d06b2`。
2. scripts/optimized_translation/combined_adjudication.py：原75290B / `0d3abdfb7470638c1be99ece6ac6941c4d1c4bad1f2899c7482f6591dcca6e61` → 新80880B / `5cc4cfaf7f37ec3f95bc1bd4f1328e12a2aef6e3b218da0f26174585ac613f33`。

每项必须M，准确old/new长度和SHA；无A/D/R/T权限，无scripts前缀通配。原CORE旧精确V10转换和其旧cut仅为原有路径保留，新增准确后继；每个commit都验证，所以“新→旧”或改后再回退无法靠旧cut例外过关。新governance最终cut也必须准确after。原六脚本的所有pins不变。

## 其他限制与测试

原8项predicate/AST测试独立复跑通过。独立新增5项通过：
- 全冻结身份及两after与实际已审producer-v2对应；
- 当前base除三运行锚点外与先前已审builder AST一致；
- 未知/路径别名不获准；
- 反向、重复M、A/R/T、改旧bytes或新单字节均拒绝；
- 抽取原build的真实require表达式，验证13卷齐批、PROJECT/M7真、changed-path超限、object数量/单件/总量超限仍拒绝。

全部其他既有require表达式及无关函数保持，size/bundle/ZIP/member/schema、前包验证、无merge、逐commit检查等原限制未放宽。未调用build，仅纯表达式/AST/代码身份测试，证据见independent_tests.py与TEST_RESULTS.txt。

当前V3仍不能备份13/13或PROJECT最终接受及M7工作。到那个边界需要另一个准确范围审查，不能把本次两reader转换批准当最终归档放行。

本次不改原builder/作者候选/生产代码，不读小说源或目标，不真实backup/commit/upload。通过不代表远端备份已完成。审查产物由本域FROZEN.json固定。
