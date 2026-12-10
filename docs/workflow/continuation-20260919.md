# 译文维护入口

## 当前执行入口

读者从[项目首页](../../README.md)打开英文全文、中英对照或正式词典。仓库维护一部译文：`translation/en/units/` 和 `translation/en/metadata.json` 保存可编辑的译文；`translation/en/master/` 的 TXT、JSONL 和清单是同一 Git 版本的成品。

## 维护方式

改译对应单元或元数据；若涉及正式译名，同时核对[词典](../../data/termbase/)和受影响段落。读者注的选用及位置见[读者注清单](../../translation/en/reader-notes.json)。中文勘误记入[补丁账本](../../data/editorial/patches.json)，不改底本。改后从仓库根目录运行：

```text
python -B scripts/restore_master.py
python -B scripts/restore_master.py --check
```

第一条从当前输入重新生成三份成品，适用于更新或补缺；第二条只比较、不写入。已存在的成品也可以直接用第二条验证。提交时把输入和由此变动的成品放在同一 PR。

维护和投稿检查实际变化及必要依赖，按[贡献指南](../../CONTRIBUTING.md)走普通 PR；实质改译由独立读者核对、维护者记录取舍。未受影响的文学结论继续适用。

## 历史记录

2026-11-14 的 [M7 接收记录](../../data/editorial/m7/master/reception/installed-master.json)与[该版验收校验清单](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/fb82d6346e3c1e7a070d033dc5c0457c670b2907/data/editorial/local-master-checksums.json)只描述初版。旧译文可从相关 Git 提交查阅；历史阶段重放见[技术说明](optimized-translation.md)。这些收据不用于验收后续 PR。

旧规则、派工、暂停与接管过程保存在 Git 提交 `ca3890f28d993b638c575f5b15c904951667c596`：

- [原 AGENTS.md](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/ca3890f28d993b638c575f5b15c904951667c596/AGENTS.md)
- [原施工接续记录](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/ca3890f28d993b638c575f5b15c904951667c596/docs/workflow/continuation-20260919.md)

此前单独存放的 24 份旧入口全文及暂停副本，已归入 [Git 历史目录](https://github.com/PengdaoJiang/immortal-defiance-translation/tree/7e6ac5efca2a9f9a4c1bd54257160de0de7976c0/docs/workflow/history)。

2026-11-30 的隐私清理保留提交顺序、文学判断、历史稿与当时的成品。上方链接指向处理后的历史版本；历史锁仍标识形成时的原件，不用脱敏后的内容重签。

领域原件保留各自责任和上下文，清理实绩见[存储记录](../../data/governance/incidents/build-storage-closeout-20261027.json)。
