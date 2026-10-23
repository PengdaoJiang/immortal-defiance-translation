# 三既有／两包：准确引用式安装候选

机械组合确认：`/root/m3_final_combination_astra`。本目录仅是供 root 串行执行既有标准事务的准确候选；本人没有正式写入、运行 guard／assemble／全 QA 或操作 Git。

## 实际范围与原作者

PLACES 369 项、ARTIFACTS 316 项使用已经真正完成且正式归档的两条 P/C/A：原 P `/root/m3_final_four_repairs_c_20261018`、C `/root/m4_bilingual_counter_astra`、A `/root/m3_final_places_wanglin_a_20261018`。准确路径、哈希、subject 和 canonical input 见 `current-package-bindings.json`，未改它们的原字节。

本件仅 NOM-002791、NOM-002792、NOM-000045 及六处已裁用途；682 未变完整记录和另外 16 包 2670 项沿原有效责任继承。35P16 已在原 P 当前载体正确保存的“紫衣师兄”声源，依本次 A 优先于旧实名简写；没有为此改中文表。NOM-002796／SU80、16 新项、八源修、其他 M5 局部事项不在本件，未被解除。

## 最少物化与真实治理

- `candidate-bindings.json` 精确绑定 15 个逻辑文件：12 个未变文件直接引用文化修订的冻结 install-ready 原件；entities 引用原 494B 候选中已获原 P 确认的原件；本目录只新制 dossiers 与 rendering-candidates 两张必要表。
- DOS 设置六治理字段，实际只有 dossier_path 和 P/C/A 三收据字段各 685 处改变。research_batch_id、status 原值相同；notes、M2 行、历史行及其他包均不动。
- 两包全部 685 条 approved REND 回接真实 C：PLACES 369 条为7582、ARTIFACTS 316 条为7585。不仅新增7021／7022；除 review_receipt_id 外完全等于已确认原候选。名称、原两行 shortlisted、新两行 approved、用途、声源与条件均未另改。
- `successor-registry.tsv` 是完整 3632 行候选：正式3626行顺序保留，仅7510—7512、7534—7536六条旧包链 status／notes 改 superseded；7551—7553旧 M3 PROJECT 三条改 stale；追加真实7581—7586六行。原 M4 六行7561—7563／7571—7573及 M2 的 RCP-20261018-7404—7406逐字段不变。
- P 证据时间取原作者真实确认 `2026-10-23T05:05:09Z`；机械行生成时间另记 `limited-differences.json`，不冒作文学完成。C `05:26:47Z`、A `05:41:41Z` 两组原行逐字段保留。`actual-six-receipts.tsv` 仅供检查，不作为额外追加入口。

三用途资产及六份正式 P/C/A 已核实际目标原字节，无须再复制旧证据树。共享报告、读域与锁继续引用其不可变原路径。EB2 说明、9E9D 完整附件及其三项／六key／两控制／三资产前后关系，由本次真实 P/C/A 共同锁定；本组合不另造 M4 解释。

## root 的唯一安装入口

在仓库根目录使用既有 CLI；这是写入事务，只由 root 执行：

```powershell
$threeExistingCandidate = 'build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-three-existing-install-ready-20261023'
python scripts/novel_pipeline.py m3-assemble --candidate-bindings "$threeExistingCandidate/candidate-bindings.json" --successor-registry "$threeExistingCandidate/successor-registry.tsv"
```

不同时传 `--receipts`，不另追加六行，不把本目录仅两张表当完整物理 candidate-root。`--candidate-bindings` 的15项必须完整使用，不回落到可变正式表。现行已接入代码为 `2F1E4756C3CF095283610E34351C9CCAAA9DA281B48956A213B8D82DBBDA2F48`。

当前正式 registry 前态仍为3626行、`C236C8AAF1C5D62947034104AA988ABEB25D04EB7AD9CDE3EB518224C4AA56AB`。候选未执行任何控制变更；标准事务须按真实 EB2／9E9D 三方限定验证并保留现 M4 六链和原控制，仍关闭旧 M3 PROJECT，后续真正新 PROJECT 只能在实际安装结果上生产。本人没有预签新 PROJECT 或 M4。

## 限定核对与安全边界

现成 PinnedEditorialView 对15绑定核原字节；现成 selected receipt reader 只读取六个实际新 dossier，检查全注册表结构及这六行身份／时间／链／输出，结果 valid、errors空；两个当前链均与原 P subject 相符。其余仅做表差分与身份比较，不重算685／3355文学subject，不重审未变内容，不运行技术全验。

`limited-differences.json` 保存准确差分；`input-locks.json` 保存必要直接依赖与正式前态；`output-locks.json` 锁定本次完整交付。全部未变文学和实际用途依先前冻结稿及真实当前链继承，标准安装成功与否仍以 root 的实际返回为准。

完成本候选确认与冻结后停止写入，等待根的实际安装结果，不自行续派。
