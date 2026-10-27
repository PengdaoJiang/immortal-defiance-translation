已完成候选整理，后续请以 [delivery.md](./build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/candidate-delivery-v2/delivery.md) 和 [handoff-locks.json](./build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/candidate-delivery-v2/handoff-locks.json) 为准。候选包含 0078、0080、171 项 owner、20 个退役对象、东海 notes、REND-004264，以及四项已裁本地后继 sidecar；0079 仍明确保留未闭合范围。

独立机械核验通过：100 项输出锁、200 项来源锁均匹配；1,309 条表差分都有互异的 P/C/A、范围和锁定来源。重建的 V 产物中，24 个文件与首次输出字节一致，0080 差分也与旧 V 锁定哈希一致。候选没有正式安装，不代表 M3 通过。

job 中较早的 `candidate-delivery` 是缺少四项本地后继 sidecar 的旧版本，保持原样；请使用 v2。v2 附有[复现脚本](./build/cli-construction/m3-adjudicated-delivery-20261011-dm/job-01/candidate-delivery-v2/reproduction/prepare_candidate.py)。

核验时产生了一个未列入输出锁的 `.pyc` 缓存文件；清理操作被自动策略拦截。100 项已锁输出均未受影响。