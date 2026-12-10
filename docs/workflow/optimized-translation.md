# 领域原件与有界运行时

## 完工维护与历史取证

M7 已完成，项目进入维护。[接收记录](../../data/editorial/m7/master/reception/installed-master.json)记载完成事实，成品位于 [`translation/en/master/`](../../translation/en/master/)。从仓库根运行：

```text
python -B scripts/restore_master.py --repository . --check
python -B scripts/restore_master.py --repository .
```

第一条核对现存成品；第二条从当前 Git 提交的正式成品补齐缺件。只补与 M7 清单逐字节匹配的成品，不覆盖现存差异，也不调用原生产渲染器。

完工维护核对实际接受的 M7 成品及必要输入；`python -B scripts/novel_pipeline.py doctor` 使用同一个只读核对，不读取旧收据、旧阶段准入或本机登记的候选版本。普通 PR 检查本次改动和必要依赖。

历史生产诊断用 `doctor --full-stage` 和精确原件；在早期检出中，使用该版原有的 `doctor`。重新从原输入渲染母版用 `restore_master.py --repository <原版检出> --rebuild`。旧诊断仍按原规则核查收据和阶段控制；脱敏档案供阅读，其字节不能代替原收据核验的原件。两者都不是阅读、投稿或补齐已发布文件的前置。

运行环境为 Python 3.11+ 和 Git；检索工具另用标准库 SQLite 的 FTS5/trigram。完整历史备份包括 Git 历史、必要领域原件和 LFS 正文。按需执行 `git lfs install --local`、`git lfs fetch --all origin`，随后增量同步；普通阅读直接使用当前成品。历史 LFS 的 `git show` 结果是对象指针，对应正文由 LFS 获取。原件的换行和字节身份按仓库属性保存。

Windows 克隆的长路径设置：

```text
git clone -c core.longpaths=true https://github.com/PengdaoJiang/immortal-defiance-translation.git
```

历史取证按准确版本选择所需原件。命令 `scripts/editorial_delta.py --read-evidence PATH --evidence-sha256 LOCKED_SHA` 读取指定原件；基底／变化表示的 JSONL 另给 `--record-bundle BUNDLE --record-version VERSION`，并可用 `--line`／`--json-pointer` 限定范围。参数取自实际原锁和对应表示，[原 README 示例](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/fd8044bc9548ff797ba40a941c36ae258eb25b4a/README.md#L100-L116)提供细节。

旧安装或审裁读取器的可选参数：

| 显式参数 | 准确 Git 版本及用途 |
| --- | --- |
| `--m3-evidence-commit` | `c9f81d90b363c380487c22a94508e5bbf787da8e`：已退役的 M3 附件、必要前代稿及登记输出 |
| `--m2-evidence-commit` | `d254baa71bf5789e1110e77677de063a0e6bc046`：相应接收入口选定的 M2 签定原件 |
| `--m2-predecessor-commit` | `6ce402f95a1c8f7bb84bbf2b39919c185bb69152`：特定 M2 前态 |

各命令核对选定版本及原锁；差异会作为读取错误报告。M2 旧根账、M5 历史输入及特定接收路径见[历史读法](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/fd8044bc9548ff797ba40a941c36ae258eb25b4a/README.md#L178-L229)。清理批次和恢复实绩见[存储记录](../../data/governance/incidents/build-storage-closeout-20261027.json)。

例如，M2 已签候选锁中的 `build/.../candidate-root/nomenclature/dossiers.tsv` 是当时的路径身份；其准确原件可直接从以下 Git 版本读取。读取器先核对完整原件，再返回所选行；当前正式表已有后续变化，不能替代这个历史版本。

```text
python -B scripts/editorial_delta.py --read-evidence data/nomenclature/dossiers.tsv --evidence-commit d254baa71bf5789e1110e77677de063a0e6bc046 --evidence-sha256 78D1A9BB10BAE34B2BBA1C5D6DF00F7B50A2404FF3920F46EDB497500BB1C047 --line 1
```

这条读取直接使用 Git 原件，旧 `build/` 地址只保留在签定记录中作为来源信息。

完工后退役的旧 M2 全量工作表、收据整表、代码候选和接续副本，完整版本保存在 `a721930dc5af9ce16c1950f8c5977fbbff1cd15d` 的原路径。已有锁的历史原件可沿用 `editorial_delta.py --read-evidence PATH --evidence-commit a721930dc5af9ce16c1950f8c5977fbbff1cd15d --evidence-sha256 LOCKED_SHA`；普通文档可直接查看该提交。现有 M2 历史输入测试仍使用其原固定提交 `08a7fe1827f84b2131a81e644e8476ed80512ac9`。

生产工具按用途调用：`novel_pipeline.py` 的 `build`、`audit`、全阶段 QA、`gate --refresh`／`milestones --refresh` 会生成或重建 `build/`，`search` 可生成派生物；`translation-qa` 检查现存正文结构。assemble／capture／freeze／master 等命令用于相应生产任务。成品阅读使用本页开头的直接文件与恢复工具。

## 运行时与技术记录

[运行时说明](../../scripts/optimized_translation/runtime/README.md)和[平台接口](../../scripts/optimized_translation/runtime/PLATFORM_API.md)介绍有界读取、增量存储、恢复及实际能力。

M6 接入过程、固定版本命令和逐批性能记录保存在[此文档的历史版本](https://github.com/PengdaoJiang/immortal-defiance-translation/blob/d9ed3deb9b922a3fccad0e6f18e7bc298973b51a/docs/workflow/optimized-translation.md#历史-m6-优化投影已测范围与限制)。[技术验收记录](optimized-translation-validation.md)保留当时的测试数据与适用范围。
