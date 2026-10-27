# 中文源文候选交付

本任务真实身份：`01a12995-0033-79f0-908c-11f7f7f5b094`（取本 job 的 `stdout.jsonl` 首个 `thread.started.thread_id`）。角色为源文交付准备；未代签 P/C/A 或治理收据。

## 候选内容

候选目录：`candidate-reproduction-01/`。以不可变底本 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` 与现行正式补丁账本 `7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA` 为基底，采用七条已完成 P→C→A 的源文裁定，共 30 条：measures 4、persons 14、species 4、organizations 4、canglong-three 2、container-670 1、camp-1518 1。新候选critical：`D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`；段落清单：`EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204`；源单元清单：`EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64`。

候选中有 30 个稳定段落和 29 个源单元的 critical 内容受影响；段落 ID、源单元 ID、原序、章界、基线物理行和底本字节均保持。完整逐行旧/新锚、行哈希、段落及源单元哈希和 P/C/A 文件锁见 `source-patch-lineage.json` 与 `source-version-impact.json`。

现有根 `source-units.jsonl`（锁 `8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20`）与标准管线按当前critical重建的基底清单在 3 个源单元的 `critical_sha256` 不同：SU-000169、SU-000289、SU-000298。其余行字段、ID和顺序均吻合；本候选按标准管线生成的新源单元清单未沿用这些旧哈希。该输入差异保留在机械验证记录中，未改写根清单。

候选账本包含现行补丁原记录，并追加30条由 A 明确采用的修订。新记录使用 `novel_pipeline.py` 接口所需的 `approved` 状态，仅为隔离候选生成新critical；正式 `data/editorial/patches.json` 哈希仍为 `7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA`，未写根目录 issues、patches、critical、manifest、M2 快照或收据。没有正式合并、正式接受或 M3 通过声明。

## 保留原字及非源文后继

未把说明、notes、claim、登记字段、英语最低读法或义界变化改写成源patch。明确保留：1969P3数量修饰未决；506P2“古神涂司”；798P36“古神体内”及2314吉／吉穷的有限未决；组织2021P1“道古三脉皇族”；苍龙三案1253P16“苍龙的声音”；新组织A的 R004、R021、R036、R037、R042、R043、R044七项未决。乾风、吉、苍龙阵、化灵草、鬼魂幻人、点仙笔和地名的notes/claim/字段后继另列为非源文处分；乾风450P18的源修只在人物P/C/A链计一次。

670P55 使用 C/A 纠正过定位错误后的理由，采用范围只限该行“仙→天”；1518P10只采用“界外→界内”，不扩到P30、1537或其它用例。苍龙三案仅采用1265P37、1406P24两处，不改1253P16。原始 P/C/A 工件及其原字节保存在 `source-records/` 镜像并由锁清单绑定；P原理由未被改写。

## 只读验证和后续依赖

现行基线critical经标准管线内存重建得到 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`，与已锁当前critical一致；候选通过标准补丁契约、完整基线行锚、expected occurrence、稳定段落及源单元结构核验。机械验证结果在 `read-only-verification.json`。M2快照 `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA` 及旧中文projection `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C` 保持原版本；本任务没有生成新快照或PROJECT责任。

若根选择受控安装该源后继，需按实际字节重绑受影响的中文投影、M2/M3来源锚及相关名称用法；这 30 个段落的英语依赖变旧，须依其适用链重核。已接受M1/M2状态不会由本候选自动改变。完整依赖说明见 `source-version-impact.json`。

## 最小复现入口

在全新 job 子目录运行：

```powershell
python -B prepare_source_candidate.py --output-root candidate-reproduction-01
```

脚本只会在自身 job 下新建指定输出目录；它会核验固定输入哈希，创建最小本地管线输入副本，再调用标准管线的 `validate_baseline_manifest`、`validate_patch_ledger`、`read_and_validate_baseline`、`apply_patches` 和 `segment_corpus`。本次实际生成文件与逐项锁见 `handoff-locks.json`。候选已冻结，交独立版本核验。
