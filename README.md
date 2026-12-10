# 《仙逆》文学英译项目

这是耳根《仙逆》的全本英语文学翻译。初版由 Codex 完成校勘、考据、翻译与独立审读；读者和贡献者可以继续订正文字、考证译名和改进工具。

**快速入口：**[英文全文](translation/en/master/immortal-defiance.en.txt) · [中英对照](translation/en/master/immortal-defiance.bilingual.jsonl) · [人物／地名译名](data/termbase/entities.tsv) · [术语译名](data/termbase/terms.tsv) · [别名／称号](data/termbase/aliases.tsv)

## 阅读译文

| 内容 | 文件与用途 |
| --- | --- |
| [英文全文](translation/en/master/immortal-defiance.en.txt) | 连续英文正文及默认读者注，TXT，可直接下载阅读 |
| [完整中英对照](translation/en/master/immortal-defiance.bilingual.jsonl) | 全书中英对齐、段落标识、原注及样式信息；结构化 JSONL，可按章导出阅读 |
| [版本清单](translation/en/master/manifest.json) | 本次生成的覆盖范围及英文全文、中英对照的文件摘要 |

全文和中英对照都是此 Git 版本的译文，由同一份[单元正文](translation/en/units/)、[书名、简介及卷题](translation/en/metadata.json)、[读者注清单](translation/en/reader-notes.json)和校勘后的中文生成。两种格式随修订一同更新。例如，结丹、元婴的译法可以在[第 1555 单元](translation/en/units/SU-001555.json)与本版全文中对读；要比较改译前的措辞，请查看该文件的 Git 历史。

原文包含 13 卷、2,079 个物理单元、120,697 个源段落。显示章号到 2088，范围题头和重号沿用本地原文；每个物理单元另有稳定 ID。

## 中英译名词典（正式译名表）

| 想查什么 | 直接打开 | 中文 → 英文列 |
| --- | --- | --- |
| 人物、地点、组织、法宝等具名事物 | [实体译名表](data/termbase/entities.tsv) | `zh_canonical` → `en_preferred` |
| 境界、功法、概念及通用术语 | [术语译名表](data/termbase/terms.tsv) | `zh` → `en_preferred` |
| 昵称、化名、称号及对应实体 | [别名表](data/termbase/aliases.tsv) | `zh_alias` → `en_alias` |

正式采用值看 `status=approved` 的行；`deprecated` 为已退役记录。中英文均可搜索，同形词须结合条目 ID、类别、释义和适用范围区分；别名还需看有效区间。正文的词形、大小写和称谓变化以已裁的具体用法为准。

词典以 TSV 提供，可用文本或表格工具搜索。[英文先例](data/nomenclature/english-precedents.tsv)与[译名候选](data/nomenclature/rendering-candidates.tsv)记录研究过程及各方案的处置。

## 初版与修订

2026-11-14，初版完成全书总校和 M7 验收；[接收记录](data/editorial/m7/master/reception/installed-master.json)记载的是当时的文本与审读责任。后续修订通过普通 PR 进入同一部译文；旧版保存在 Git 历史中。改译、勘误与查证方法见[贡献指南](CONTRIBUTING.md)。

## 本地阅读与核对

阅读全文或查表，直接打开上面的文件即可，无需部署。要核对成品是否与当前输入一致，在仓库根目录用 Python 3.11 或以上版本运行：

```text
python -B scripts/restore_master.py --check
```

`--check` 只读。正文或元数据改动后，运行 `python -B scripts/restore_master.py`，用当前输入重新生成 `translation/en/master/` 的三份文件；缺件也用这个命令补齐。不要直接改生成的 TXT、JSONL 或清单。

按章阅读和主动查阅原注的示例：

```text
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --unit SU-000216 --output chapter-216.html
python -B scripts/read_master_chapter.py translation/en/master/immortal-defiance.bilingual.jsonl --lookup-original SU-001122-T0024
```

克隆、Windows 长路径、旧版 Git/LFS 取证和维护命令见[技术说明](docs/workflow/optimized-translation.md)。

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
