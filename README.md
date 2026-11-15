# 《仙逆》文学英译项目

本项目以中文校勘、文化考据和文学英译为主体，关注语义、人物声音与叙事节奏。程序辅助对齐与完整性检查，不替代文学判断。目标语言为英语。

**快速入口：**[英文全文](translation/en/master/immortal-defiance.en.txt) · [中英对照](translation/en/master/immortal-defiance.bilingual.jsonl) · [人物／地名译名](data/termbase/entities.tsv) · [术语译名](data/termbase/terms.tsv) · [别名／称号](data/termbase/aliases.tsv)

## 阅读译文

| 内容 | 文件与用途 |
| --- | --- |
| [英文全文](translation/en/master/immortal-defiance.en.txt) | 连续英文正文及默认读者注，TXT，可直接下载阅读 |
| [完整中英对照](translation/en/master/immortal-defiance.bilingual.jsonl) | 全书中英对齐、段落标识、原注及样式信息；结构化 JSONL，不是排版后的双栏文档 |
| [母版说明](translation/en/master/manifest.json) | 已接受母版的范围和原始身份；准确字节见[冻结清单](data/editorial/local-master-checksums.json) |

原文包含 13 卷、2,079 个物理单元、120,697 个源段落。显示章号到 2088，范围题头和重号保留本地原文事实，不把显示章号当作唯一标识。

## 中英译名词典（正式译名表）

| 想查什么 | 直接打开 | 中文 → 英文列 |
| --- | --- | --- |
| 人物、地点、组织、法宝等具名事物 | [实体译名表](data/termbase/entities.tsv) | `zh_canonical` → `en_preferred` |
| 境界、功法、概念及通用术语 | [术语译名表](data/termbase/terms.tsv) | `zh` → `en_preferred` |
| 昵称、化名、称号及对应实体 | [别名表](data/termbase/aliases.tsv) | `zh_alias` → `en_alias` |

正式采用值看 `status=approved` 的行；`deprecated` 为已退役记录。中英文均可搜索，同形词须结合条目 ID、类别、释义和适用范围区分；别名还需看有效区间。正文的词形、大小写和称谓变化以已裁的具体用法为准。

目前提供的是正式 TSV 底表，尚无统一双向搜索界面。[英文先例](data/nomenclature/english-precedents.tsv)与[译名候选](data/nomenclature/rendering-candidates.tsv)用于追查研究过程，包含未采用或否决方案，不能整表当作最终词典。

## 完成状态

M7 已于 **2026-11-14** 完成全书总校与本地主母版验收，文学施工已停止。正式状态及独立责任见 [M7 接收记录](data/editorial/m7/master/reception/installed-master.json)。

成品保存在 `translation/en/master/`；`build/` 已清空，不是阅读、核对或恢复的前置。仓库保持私有，作品验收不等于获得公开出版或分发许可；拉取、阅读和技术维护不自动恢复文学施工。

## 本地阅读与恢复

阅读全文或查表，直接打开上面的文件即可，不必运行生产流水线。技术核对需要 Python 3.11 及以上、Git 和所需领域原件；在仓库根运行：

```text
python -B scripts/restore_master.py --check
```

只有成品缺失时才去掉 `--check` 执行恢复。恢复仅补齐 `translation/en/master/` 的准确冻结字节，不覆盖漂移文件、不改锁稿、不重新审裁，也不重建 `build/`。

按章阅读和主动查阅原注的示例：

```text
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --unit SU-000216 --output chapter-216.html
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --lookup-original SU-001122-T0024
```

TXT、JSONL、原 manifest 及绑定阅读器共同承载完整成果；单独摘录或导出的单章不自动等同于完整交付。克隆、Windows 长路径、历史 Git/LFS 取证和维护命令见[技术说明](docs/workflow/optimized-translation.md)，不是普通阅读的前置工序。

## 资料与维护

- 中文依据：[不可变原文](仙逆.txt)、[已审中文补丁](data/editorial/patches.json)、[源文政策](docs/editorial/source-policy.md)。
- 翻译与研究：[术语政策](docs/editorial/termbase-policy.md)、[名词考据与命名](docs/workflow/nomenclature-research.md)、[翻译风格](docs/editorial/translation-style-guide.md)。
- 项目维护：[工作规则](AGENTS.md)、[里程碑合同](docs/workflow/milestones.md)、[技术说明](docs/workflow/optimized-translation.md)。
- 历史追溯：[原件与清退记录](data/governance/incidents/build-storage-closeout-20261027.json)、[独立责任记录](data/governance/task-receipts.tsv)及 Git 历史。旧派工、清理批次和过去的暂停状态不作为当前待办。
