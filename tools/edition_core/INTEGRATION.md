# 在隔离目录试验修订

要读当前全书或提交正式修订，见[项目首页](../../README.md)和[贡献指南](../../CONTRIBUTING.md)。本目录把校勘中文、当前英文正文、译名和注释导入仓库外的工作目录，便于比较候选改法。试验输出不是仓库的另一个发行版。

## 直接入口

使用项目现有要求的 Python 3.11+；本轮实际验证为 Linux 3.12.14 和 Windows 3.13.7。把 `python` 换成当前环境的解释器名，不依赖固定盘符或目录。

候选消费直接使用 archive reader，不经 legacy 兼容桥：

```text
python -B tools/edition_core/read_edition.py PATH_TO_CURRENT.edition.zip --inspect-draft --expected-edition EDITION_ID --chapter SU-000216
```

元数据用 `--metadata`，原注用 `--lookup-original TARGET_ID`（必要时附 `--note-sha256`）。输出文件必须是新路径。候选 HTML/状态明确标识未接受，原注输出保持原始 UTF-8 字节。此命令不改变旧阅读命令或正式链接的含义。

未来编辑由 `Core` 接收明确变更计划：既有 target/source 摘要、版本、已判断的变更及未解决问题仍须齐备；`Session` 固定一个事实版本，再向 `EditionOutlet` 发布完整候选。原文/译文/词典/注释没有变化时不需造一次修改来运行工具。仅安装代码不产生任何候选作品，不重新授予文学接受。

事实存储、候选出口、检查点和测试报告放在仓库外的工作目录。新出口必须为空；更新时提供预期 edition 身份。回退只针对候选出口。

## 无文学修改的最短启动示例

下面是给执行 agent 的 Python API 示例，不是另一层 CLI。把两个路径替换为本机明确位置；工作目录必须全新且在正式仓外。先导入现有源与译文，再安装完整候选，不强造任何变更计划：

```python
from pathlib import Path
import sys
sys.dont_write_bytecode = True
repo = Path("PATH_TO_PROJECT").resolve()
work = Path("NEW_WORK_DIRECTORY_OUTSIDE_PROJECT").resolve()
if work.is_relative_to(repo):
    raise ValueError("工作目录必须在正式仓之外")
work.mkdir()  # 已存在则拒绝，不复用未知目录
sys.path.insert(0, str(repo / "tools" / "edition_core"))
from core import Core
from session import Session
from edition_outlet import EditionOutlet
facts = Core(work / "facts", repo)
facts.import_project()
outlet = EditionOutlet.create(work / "edition")
edition = Session(facts, True).install_isolated(outlet, expected_edition=None)
print(edition["edition_id"])
```

所得仍是明确未接受的候选。后续用上面的直接阅读命令，路径为工作目录内的 `edition/CURRENT.edition.zip`，预期版本用刚返回的 ID。正式已接受文件及其 reader 不受影响。

## 验证与研究工具

```text
python -B tools/edition_core/reproduce.py
python -B tools/edition_core/run_consumer_replay.py --repo PATH_TO_PROJECT --report NEW_PATH_OUTSIDE_PROJECT --legacy-entry-replay
```

第二条是明确的隔离验证，不是日常出版命令。它复用此前的两句实验选择，不向正式数据写入该选择。`legacy_consumer.py`、`candidate_links.py`、benchmark 与 `reference_previous/` 用于对照或验证，不是主工作流的必经层；静态快照只在显式验证/导出时生成，不常驻复制全书。

## 既有验证记录

[平台验证](LINUX-WINDOWS-217-VALIDATION.md)和同目录的接入清单记录了当时验证过的工具版本，不决定当前译文或投稿资格。日常维护只需在结构化正文等原件上修订，用 `python -B scripts/restore_master.py` 刷新两种阅读格式，再用 `--check` 检查是否一致。
