已完成局部实现候选，未修改正式代码、schema 或文学表，也未分配类别或 ID。NOM-000929 已有合法的 `title → power-title` 路径，无需新增类别。

候选为昵称/别称增加通用的 `named-individual` 实体类别；纯数字英语形式仅在真实条目为 `title`、中文表记为 ASCII 数字且英语字段逐字相同时通过。现有英文形式、收据和 QA 校验保留。

交付文件：

- [实现补丁](./build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/novel_pipeline.py.patch)
- [handoff](./build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/handoff.md)
- [定点测试](./build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/test_candidate.py) 与 [重放脚本](./build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/replay_candidate.py)
- [输入锁](./build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/input-locks.json) 与 [产物锁](./build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/output-locks.json)

从仓库根目录重放，6 项测试全部通过。源脚本锁定哈希为 `b614575a…937e761a`；当前脚本字节与本任务首次读取时一致。`git status` 显示该脚本为 `M`，本任务未改变其内容；补丁只在 job 内临时副本上应用。