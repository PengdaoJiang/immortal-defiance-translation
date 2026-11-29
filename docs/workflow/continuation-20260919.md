# 完工维护入口

## 当前执行入口

M7 已完成全书总校与母版验收，文学施工已停止。项目进入维护，具体工作范围由用户当次需求确定。

- [M7 接收记录](../../data/editorial/m7/master/reception/installed-master.json)：完成事实及真实责任。
- [项目首页](../../README.md)：全文、对照和词典入口。
- `translation/en/master/`：三份准确成品，与[冻结清单](../../data/editorial/local-master-checksums.json)对应。
- `data/termbase/`：正式译名表。
- 仓库目前私有，`build/` 为空。

## 维护方式

从仓库根核对成品：

```text
python -B scripts/restore_master.py --check
```

成品缺失时去掉 `--check` 补齐。工具读取领域原件，现存文件出现差异时报告具体问题。运行环境和历史取证见[技术说明](optimized-translation.md)。

文档与存储维护检查实际变化及必要依赖；文学修订遵循[工作规则](../../AGENTS.md)中的独立审裁与统一合并流程。现有文学结论按其范围继承。

## 历史记录

旧规则、派工、暂停与接管过程保存在 Git 提交 `f5d831817c330e29e4a2cb12c9aa84b9a7035762`：

- [原 AGENTS.md](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/f5d831817c330e29e4a2cb12c9aa84b9a7035762/AGENTS.md)
- [原施工接续记录](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/f5d831817c330e29e4a2cb12c9aa84b9a7035762/docs/workflow/continuation-20260919.md)

此前单独存放的 24 份旧入口全文及暂停副本，已归入 [Git 历史目录](https://github.com/PengdaoJiang/immortal-defiance-translation/tree/e8328b8d200657034e46b104695021db729bcfda/docs/workflow/history)。

2026-11-30 的隐私清理保留提交顺序、文学判断、历史稿与正式成品；其中私人邮箱、机器路径和私有定位按实际命中脱敏。上方链接指向处理后的历史版本。历史锁和旧接收记录仍标识清理前的原件，不用派生内容重新签署；需要按旧提交号或旧摘要重放时，使用私下保全的原始对象。处理后仓库中的正式 M7 母版仍按上方恢复入口独立核验。

领域原件保留各自责任和上下文，清理实绩见[存储记录](../../data/governance/incidents/build-storage-closeout-20261027.json)。
