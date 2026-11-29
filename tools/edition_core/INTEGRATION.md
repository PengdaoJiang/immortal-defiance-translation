# 技术接入：保留已接受作品，启用候选工作流

本目录是独立技术工具，不是新的文学阶段，也不覆盖既有三母版、词典、原注、canonical reader 或接受记录。主边界仍是订正原文 → 候选母版；不可变原文与已审校正是短前向。没有为了安装工具而编造的新文学修改。

## 直接入口

使用项目现有要求的 Python 3.11+；本轮实际验证为 Linux 3.12.14 和 Windows 3.13.7。把 `python` 换成当前环境的解释器名，不依赖固定盘符或目录。

候选消费直接使用 archive reader，不经 legacy 兼容桥：

```text
python -B tools/edition_core/read_edition.py PATH_TO_CURRENT.edition.zip --inspect-draft --expected-edition EDITION_ID --chapter SU-000216
```

元数据用 `--metadata`，原注用 `--lookup-original TARGET_ID`（必要时附 `--note-sha256`）。输出文件必须是新路径。候选 HTML/状态明确标识未接受，原注输出保持原始 UTF-8 字节。此命令不改变旧阅读命令或正式链接的含义。

未来编辑由 `Core` 接收明确变更计划：既有 target/source 摘要、版本、已判断的变更及未解决问题仍须齐备；`Session` 固定一个事实版本，再向 `EditionOutlet` 发布完整候选。原文/译文/词典/注释没有变化时不需造一次修改来运行工具。仅安装代码不产生任何候选作品，不重新授予文学接受。

事实存储、候选 outlet、检查点和测试报告放在正式仓之外的明确工作目录；不得默认写入 `translation/en/master/` 或历史 `build/master/`。新出口必须为空，旧出口更新需要预期 edition 身份；回退只针对该候选出口，不回滚正式仓或整个事实存储。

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

## 首次合入与可逆性

拟合入范围仅为这个全新命名空间和根 README 的一个追加分区。合入前核对真实 HEAD/当前变更，目标目录不得存在任何同名资料。不得覆盖或清理用户已有的未跟踪文件。运行当前正式仓自己的 `scripts/restore_master.py --check`，只检查，不执行恢复写入，也不修改历史 hash 使它迎合当前文件。

代码接入前后核对三母版、三个 canonical reader、词典、当前接受控制及直接依赖字节不变；README 旧内容及既有链接原样保留。技术接入无需重做全书文学判断；若以后真的改变正文、原注、注释释放位置或展示含义，则按其实际内容影响判断。

这次是加法接入，不切换已接受消费指针。撤回只允许移除本次新增、仍与安装清单一致的技术文件，并将仍与本次拟改结果一致的 README 恢复到原字节；若有人后续修改了这些文件，必须停止而非覆盖。不能把候选 archive 回退误称为正式 README/Git/事实库共同事务。

详细证据见 `LINUX-WINDOWS-217-VALIDATION.md`、结果 JSON 和 `PLATFORM-SUPPORT.md`。网络/同步盘、混合平台并发写同一 store、断电持久性不在已证范围；macOS 按要求未测。

### 接入与撤回的文件级前提

- 复制只按受校验的 payload 白名单加清单本身，不能复制测试后整棵目录；测试子进程可能产生未列入的缓存。预演/验证进程可设置 `PYTHONDONTWRITEBYTECODE=1`，不更改用户持久环境。
- 检查目标不存在时包括 dangling symlink；检查既有 `tools` 祖先不通过 symlink/junction 指向别处。
- 安装证据另外固定清单本身的摘要，不能把后来被改过的清单当删除授权。
- 撤回前必须先核完所有文件、目录成员集及完整 README 安装后字节；任何变化均整体停止。核验通过才逐个移除本次清单中的文件，再对空目录使用 `rmdir`。不得递归删除后来新增的资料或按标题模糊裁剪 README。

本命名空间自带 `.gitattributes`，只对目录内文件关闭文本换行转换；不修改项目根属性，也不触碰既有作品的属性。这样 Git 往返保留已验证包的确切字节与清单。
