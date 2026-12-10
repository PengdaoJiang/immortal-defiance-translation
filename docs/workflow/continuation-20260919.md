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

成品缺失时去掉 `--check`，从当前 Git 提交保存的冻结母版补齐；现存文件有差异时只报告，不覆盖。按接受输入重新渲染是另行选择的历史重放，见[技术说明](optimized-translation.md)。

维护和投稿检查实际变化及必要依赖，按[贡献指南](../../CONTRIBUTING.md)走普通 PR；实质改译由独立读者核对、维护者裁定。现有文学结论按其范围继承。历史收据供追溯，不是恢复成品或接收投稿的前置。

## 历史记录

旧规则、派工、暂停与接管过程保存在 Git 提交 `3eabc2e3d54da87e8e709633d20949c5d0adfd61`：

- [原 AGENTS.md](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/3eabc2e3d54da87e8e709633d20949c5d0adfd61/AGENTS.md)
- [原施工接续记录](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/3eabc2e3d54da87e8e709633d20949c5d0adfd61/docs/workflow/continuation-20260919.md)

此前单独存放的 24 份旧入口全文及暂停副本，已归入 [Git 历史目录](https://github.com/PengdaoJiang/immortal-defiance-translation/tree/a721930dc5af9ce16c1950f8c5977fbbff1cd15d/docs/workflow/history)。

2026-11-30 的隐私清理保留提交顺序、文学判断、历史稿与正式成品；其中私人邮箱、机器路径和私有定位按实际命中脱敏。上方链接指向处理后的历史版本。历史锁和旧接收记录仍标识清理前的原件，不用派生内容重新签署；需要按旧提交号或旧摘要重放时，使用私下保全的原始对象。处理后仓库中的正式 M7 母版仍按上方恢复入口独立核验。

领域原件保留各自责任和上下文，清理实绩见[存储记录](../../data/governance/incidents/build-storage-closeout-20261027.json)。
