# 领域原件与有界运行时

## 核对与更新当前译文

[`translation/en/master/`](../../translation/en/master/) 提供此 Git 版本的英文全文、中英对照及清单。三份文件由结构化译文、元数据、校勘后的中文和[读者注清单](../../translation/en/reader-notes.json)等输入生成。从仓库根运行：

```text
python -B scripts/restore_master.py --check
python -B scripts/restore_master.py
```

第一条只比较当前输入的渲染结果与现存成品。第二条从当前输入重新生成成品，既能补缺，也能更新旧输出。对生成文件的手工修改不会保留；请改源文件，再核对生成差异。

`python -B scripts/novel_pipeline.py doctor` 使用同一个只读核对，不读取旧阶段准入或本机登记的候选版本。投稿另按[贡献指南](../../CONTRIBUTING.md)核对改动及其必要依赖，程序比对不代替文学审读。

## 历史取证

查旧译可用 `git log -- translation/en/units/SU-001555.json` 找到对应提交，再用 `git show <提交>:translation/en/units/SU-001555.json` 阅读该稿，不需改变当前检出。M7 的[接收记录](../../data/editorial/m7/master/reception/installed-master.json)和[该版校验清单](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/fb82d6346e3c1e7a070d033dc5c0457c670b2907/data/editorial/local-master-checksums.json)只证明初版。

若需重放某一历史阶段，在该 Git 版本的独立检出中使用该版脚本、准确输入及当时的说明。历史全阶段诊断按其原规则核查收据和阶段控制；脱敏资料可阅读，但不能冒充原锁标识的字节。日常阅读、投稿和生成现行版均不需要这一步。

运行环境为 Python 3.11+ 和 Git；检索工具另用标准库 SQLite 的 FTS5/trigram。完整历史备份包括 Git 历史、必要领域原件和 LFS 正文。按需执行 `git lfs install --local`、`git lfs fetch --all origin`，随后增量同步；普通阅读直接使用当前成品。历史 LFS 的 `git show` 结果是对象指针，对应正文由 LFS 获取。原件的换行和字节身份按仓库属性保存。

Windows 克隆的长路径设置：

```text
git clone -c core.longpaths=true https://github.com/PengdaoJiang/immortal-defiance-translation.git
```

历史取证按准确版本选择所需原件。命令 `scripts/editorial_delta.py --read-evidence PATH --evidence-sha256 LOCKED_SHA` 读取指定原件；基底／变化表示的 JSONL 另给 `--record-bundle BUNDLE --record-version VERSION`，并可用 `--line`／`--json-pointer` 限定范围。参数取自实际原锁和对应表示，[原 README 示例](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/89a9b094796f3d6e8249185d4b5afb2df0609dbf/README.md#L100-L116)提供细节。

旧安装或审裁读取器的可选参数：

| 显式参数 | 准确 Git 版本及用途 |
| --- | --- |
| `--m3-evidence-commit` | `05c15a9557b99aac0ee6720e92473bfaf03adfc4`：已退役的 M3 附件、必要前代稿及登记输出 |
| `--m2-evidence-commit` | `f69f628b27d1b6143c632c6710fc1f69f0860aa5`：相应接收入口选定的 M2 签定原件 |
| `--m2-predecessor-commit` | `6ce402f95a1c8f7bb84bbf2b39919c185bb69152`：特定 M2 前态 |

各命令核对选定版本及原锁；差异会作为读取错误报告。M2 旧根账、M5 历史输入及特定接收路径见[历史读法](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/89a9b094796f3d6e8249185d4b5afb2df0609dbf/README.md#L178-L229)。清理批次和恢复实绩见[存储记录](../../data/governance/incidents/build-storage-closeout-20261027.json)。

例如，M2 已签候选锁中的 `build/.../candidate-root/nomenclature/dossiers.tsv` 是当时的路径身份；其准确原件可直接从以下 Git 版本读取。读取器先核对完整原件，再返回所选行；当前正式表已有后续变化，不能替代这个历史版本。

```text
python -B scripts/editorial_delta.py --read-evidence data/nomenclature/dossiers.tsv --evidence-commit f69f628b27d1b6143c632c6710fc1f69f0860aa5 --evidence-sha256 78D1A9BB10BAE34B2BBA1C5D6DF00F7B50A2404FF3920F46EDB497500BB1C047 --line 1
```

这条读取直接使用 Git 原件，旧 `build/` 地址只保留在签定记录中作为来源信息。

完工后退役的旧 M2 全量工作表、收据整表、代码候选和接续副本，完整版本保存在 `7e6ac5efca2a9f9a4c1bd54257160de0de7976c0` 的原路径。已有锁的历史原件可沿用 `editorial_delta.py --read-evidence PATH --evidence-commit 7e6ac5efca2a9f9a4c1bd54257160de0de7976c0 --evidence-sha256 LOCKED_SHA`；普通文档可直接查看该提交。现有 M2 历史输入测试仍使用其原固定提交 `acdcf2abd1084372cb044e5f64595624ec482653`。

生产工具按用途调用：`novel_pipeline.py` 的 `build`、`audit`、全阶段 QA、`gate --refresh`／`milestones --refresh` 会生成或重建 `build/`，`search` 可生成派生物；`translation-qa` 检查现存正文结构。`python -B scripts/novel_pipeline.py master` 和本页开头不带参数的生成命令都更新现行成品；`master --full-stage` 属于历史阶段重放。

## 运行时与技术记录

[候选工作流工具](../../tools/edition_core/INTEGRATION.md)及[可选的本机部署](../../tools/edition_workflow/README.md)用于开发和验证候选稿；二者不决定项目当前版本，阅读或投稿无需配置它们。

[运行时说明](../../scripts/optimized_translation/runtime/README.md)和[平台接口](../../scripts/optimized_translation/runtime/PLATFORM_API.md)介绍有界读取、增量存储、恢复及实际能力。

M6 接入过程、固定版本命令和逐批性能记录保存在[此文档的历史版本](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/78c613ee6c228f747430b4dc8ca287118528a78b/docs/workflow/optimized-translation.md#历史-m6-优化投影已测范围与限制)。[技术验收记录](optimized-translation-validation.md)保留当时的测试数据与适用范围。
