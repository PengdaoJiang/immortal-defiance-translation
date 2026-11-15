# 完工维护入口

## 当前执行入口

M7 已完成全书总校与母版验收，文学施工已停止。本入口没有待续派工、预算暂停队列或默认接管任务；历史指令不授权复工、重新研究、安装或下一阶段。后续维护只按用户当次授权的范围进行。

- 正式完成事实及真实责任：[M7 接收记录](../../data/editorial/m7/master/reception/installed-master.json)。
- 阅读与查词：[项目首页](../../README.md)；全文成品在 `translation/en/master/`，正式词表在 `data/termbase/`。
- 三份母版保持[原冻结字节](../../data/editorial/local-master-checksums.json)。`build/` 已清空，不是当前阅读、检查或恢复的依赖。
- 当前仓库保持私有；完工、维护、克隆或换端均不自动授权公开发布或文学施工。

## 允许范围内的维护

从仓库根只读核对：

```text
python -B scripts/restore_master.py --check
```

仅在成品缺失时去掉 `--check` 恢复准确字节，不覆盖漂移文件、不改锁稿、不重签审裁、不重建 `build/`。阅读方法、Git/LFS 取证和已有技术能力边界见[技术说明](optimized-translation.md)，无需先重跑全库验收或旧运行实例。

文档和存储整理保留准确原件、必要证据及历史责任，只检查实际变化与必要依赖。新文学修改或重新施工须另行明确授权，并遵守[工作规则](../../AGENTS.md)、既有独立审裁和单一正式合并出口；不因维护重开 M1–M7 或 TP。推送、上传和共享权限变更仍需明确授权。

## 必要历史

完整旧规则、派工、暂停、接管与断点均保留在 Git 提交 `d180c36720b4adbef902276899a363781e64daa2` 的原相对路径：

- [原 AGENTS.md](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/d180c36720b4adbef902276899a363781e64daa2/AGENTS.md)
- [原施工接续记录](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/d180c36720b4adbef902276899a363781e64daa2/docs/workflow/continuation-20260919.md)

这些是历史证据，不是当前任务清单。旧锁或安装请求指定了其他提交时，仍读取其指定的准确版本，不改签、不用本页或上述后来的汇总版冒充当时输入。原文学证据仍在各领域，物理清退实绩见[既有存储记录](../../data/governance/incidents/build-storage-closeout-20261027.json)；不另复制一份历史归档或迁址表。
