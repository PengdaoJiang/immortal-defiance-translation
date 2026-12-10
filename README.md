# 《仙逆》文学英译项目

本项目以中文校勘、文化考据和文学英译为主体，关注语义、人物声音与叙事节奏。文学判断由 Codex 承担，程序辅助对齐与完整性检查。目标语言为英语。

**快速入口：**[英文全文](translation/en/master/immortal-defiance.en.txt) · [中英对照](translation/en/master/immortal-defiance.bilingual.jsonl) · [人物／地名译名](data/termbase/entities.tsv) · [术语译名](data/termbase/terms.tsv) · [别名／称号](data/termbase/aliases.tsv)

## 阅读译文

| 内容 | 文件与用途 |
| --- | --- |
| [英文全文](translation/en/master/immortal-defiance.en.txt) | 连续英文正文及默认读者注，TXT，可直接下载阅读 |
| [完整中英对照](translation/en/master/immortal-defiance.bilingual.jsonl) | 全书中英对齐、段落标识、原注及样式信息；结构化 JSONL，可按章导出阅读 |
| [母版说明](translation/en/master/manifest.json) | 已接受母版的范围和原始身份；准确字节见[冻结清单](data/editorial/local-master-checksums.json) |

上面的 TXT 和中英对照是 M7 冻结版。要看之后的修订，请读[按单元保存的英文正文](translation/en/units/)和下方译名词典。例如，[第 1555 单元的修订稿](translation/en/units/SU-001555.json)校正了结丹、元婴的译法，可用段落 ID 与冻结版对照。

原文包含 13 卷、2,079 个物理单元、120,697 个源段落。显示章号到 2088，范围题头和重号沿用本地原文；每个物理单元另有稳定 ID。

## 中英译名词典（正式译名表）

| 想查什么 | 直接打开 | 中文 → 英文列 |
| --- | --- | --- |
| 人物、地点、组织、法宝等具名事物 | [实体译名表](data/termbase/entities.tsv) | `zh_canonical` → `en_preferred` |
| 境界、功法、概念及通用术语 | [术语译名表](data/termbase/terms.tsv) | `zh` → `en_preferred` |
| 昵称、化名、称号及对应实体 | [别名表](data/termbase/aliases.tsv) | `zh_alias` → `en_alias` |

正式采用值看 `status=approved` 的行；`deprecated` 为已退役记录。中英文均可搜索，同形词须结合条目 ID、类别、释义和适用范围区分；别名还需看有效区间。正文的词形、大小写和称谓变化以已裁的具体用法为准。

词典以 TSV 提供，可用文本或表格工具搜索。[英文先例](data/nomenclature/english-precedents.tsv)与[译名候选](data/nomenclature/rendering-candidates.tsv)记录研究过程及各方案的处置。

## 完成状态

M7 已于 **2026-11-14** 完成全书总校与本地主母版验收，文学施工已停止。正式状态及独立责任见 [M7 接收记录](data/editorial/m7/master/reception/installed-master.json)。

冻结成品保存在 `translation/en/master/`；项目已进入完工维护。

## 本地阅读与恢复

阅读全文或查表，直接打开上面的文件即可。技术核对需要 Python 3.11 及以上、Git 和所需领域原件；在仓库根运行：

```text
python -B scripts/restore_master.py --check
```

成品缺失时去掉 `--check`，从当前 Git 提交按冻结字节补齐 `translation/en/master/`。现存差异只报告、不覆盖。需要从原输入重新渲染时，使用[技术说明中的历史重放入口](docs/workflow/optimized-translation.md#完工维护与历史取证)。

按章阅读和主动查阅原注的示例：

```text
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --unit SU-000216 --output chapter-216.html
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --lookup-original SU-001122-T0024
```

TXT、JSONL、原 manifest 及绑定阅读器共同承载完整成果，单章导出便于局部阅读。克隆、Windows 长路径、历史 Git/LFS 取证和维护命令见[技术说明](docs/workflow/optimized-translation.md)。

## 资料与维护

- 中文依据：[不可变原文](仙逆.txt)、[已审中文补丁](data/editorial/patches.json)、[源文政策](docs/editorial/source-policy.md)。
- 翻译与研究：[术语政策](docs/editorial/termbase-policy.md)、[名词考据与命名](docs/workflow/nomenclature-research.md)、[翻译风格](docs/editorial/translation-style-guide.md)。
- 项目维护：[工作规则](AGENTS.md)、[里程碑合同](docs/workflow/milestones.md)、[技术说明](docs/workflow/optimized-translation.md)。
- 投稿与隐私：[贡献指南](CONTRIBUTING.md)。
- 历史追溯：[原件与清退记录](data/governance/incidents/build-storage-closeout-20261027.json)、[独立责任记录](data/governance/task-receipts.tsv)及 Git 历史。

## 许可 / License

本项目有权授权的贡献均采用 [MIT 许可证](LICENSE)，包括英文译文中的项目原创表达、词库、考据、审裁记录、数据、文档和代码。许可证中的 “Software” 在此指上述贡献，不限于程序。

《仙逆》中文原著不纳入 MIT，无论是全文、摘录，还是中英对照、样例和证据文件中的中文原文。第三方材料沿用其各自的许可或权利声明。对项目贡献的授权不授予原著或其他第三方权利。

The [MIT License](LICENSE) applies to all contributions this project has the right to license, including the project's original expression in the English translation, as well as its glossary, research, editorial records, data, documentation, and code. “Software” in the license refers to these contributions, not just code. The original Chinese text of *Xian Ni* is excluded wherever it appears, including in excerpts, bilingual files, samples, and evidence files. Third-party material remains subject to its own terms. This license grants no rights in the underlying work or other third-party content.

## 候选编辑与技术验证

新的[候选工作流工具](tools/edition_core/INTEGRATION.md)用于后续编辑和技术验证；以上已接受三母版、正式词典、阅读命令及接受记录不变。工具接入不修改正文，也不等于新增文学验收。

候选 archive 可直接用 `tools/edition_core/read_edition.py` 读取，须显式指定草稿检查与预期版本；不会悄悄替换当前已接受作品。测试、平台支持范围及可逆接入说明见工具目录。

### 已配置工作流的阅读入口

已在本机登记的工作流可用 `python -I -S -B tools/edition_workflow/entry.py --chapter SU-000216` 阅读其选定版本。其[用法](tools/edition_workflow/USAGE.md)依赖该机器的部署记录和独立状态目录；新克隆不携带这些记录，也不会自动启用此入口。普通读者直接使用上方的冻结母版和按章阅读命令。
