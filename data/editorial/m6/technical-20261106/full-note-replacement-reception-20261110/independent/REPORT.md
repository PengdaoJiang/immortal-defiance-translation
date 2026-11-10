# 整 notes 替换接收助手：独立技术审阅

结论：**未发现技术阻断，可应用下列精确技术候选。不得据此提前接收文学稿。** 实际独立 A、最新 HEAD 的认证 prepare 和已有的一次 scoped QA 仍由唯一正式出口完成。本审阅没有接受生产者所提 36 处 en，也没有更改任何候选、正式文件、旧锁或 Git 状态。

## 精确输入

- 候选 `../full-note-replacement-reception-20261110/receive_rolling_slices.py`：43,550B，SHA256 `6db87b226033ed257d3fbacf42b0bd78452d587479ce9b6ec856362e222921a2`。
- `../full-note-replacement-reception-20261110/SCOPE.patch`：7,090B，SHA256 `6d8384db1f48aed6ff7ebac0401b0b776521cae7a2d92cbc76933087e1687c94`。
- 基底 `../advance-v09-1163-reception-20261110/receive_rolling_slices.py`：39,449B，SHA256 `0da548c900240a6e22683ff4e26bb1bc7cb3fd9ff2c6566eece7f31a051a1ff1`。

先读仓库 AGENTS、精确差分、候选报告/验证记录及相关有界接入说明。独立脚本仅解析上述源码，不导入项目模块，也不复用或运行作者测试。内存应用 16 个零上下文 hunk 后与候选字节完全相同。候选相对基底增加 4,101B；本目录不另存整源码、文学镜像或新的 patch。

## 受影响行为

1. 新映射仅 `v06-586-601`，previous 为 585；所有旧映射不变。精确 scope 必须声明 `note_replacements: 1`，只选 SU589 的 `/segments/42/notes`，`notes_additions` 仍为 0。计数、错址、缺少 selection 或夹带 title 字段均拒绝。
2. 唯一 notes 操作要求完整非空字符串到完整非空字符串的 replace，presence 必须为真正的 true，前后完整 UTF-8 值分别计算 SHA256。空串、空白、null、非字符串、缺键、删除、新增、值尾部不符、错 hash、重复、遗漏、无实际变化均拒绝。
3. 逆恢复后比较完整 unit，不仅比较所选字段。单独注入未选 unit note/title、源绑定、TID、presentation、额外字段、status、旧注改动或新注均拒绝。合成新片含 979 段：975 缺键保留、3 既有注保留、1 整注替换，原 present 总数 4。
4. 同一段同时改 en 和 notes 可正常接收，两种操作分开计数。独立测试 en 为 0、2、7，而非默认认定 36；有 2 个 en 操作时 QA 要求 3 个操作锚，漏算或多算均拒绝。安装新增 QA0 的字段和真实 writer 尾均未改变。
5. 四个合成旧范围分别覆盖 en-only、en+title、en+title+missing-note-add、notes-only-add，与精确旧基底返回值一致，且均拒绝新 replacement 字段。其他旧范围由映射/全局与未改函数 AST 等价确认，不宣称重跑全部旧测试。
6. 合成主 summary 仅将 V06 边界 585 改到 601，保留不相关正文及 `5850`，累计 notes 新增仍为 7；2 个 en 只累加 2，notes replacement 不挤入 en 或新增。单独渲染记录文本，确认 4/3/1/975、准确地址、独立替换说明及 native 不支持声明均出现；未执行 install。

## 保护和真实验收边界

AST 对比确认仅 `check_scope_input`、`census`、`validate_qa`、`install` 四函数改变。所有其他函数及除 SLICES 外的模块层定义完全相同，包括 preflight、外选真实 final A/roles、最新 HEAD、认证 pipeline/plan/source、准确 payload/prestate、受保护原件和累计 summary 检查。install 从“clean prestate immediately before sole writer”开始的整个验证/写入尾 AST 完全相同，仍调用既有 evidence handoff 和 atomic writer。保留普通 Exception 回滚边界，不宣称 KeyboardInterrupt、崩溃或断电跨文件原子性；INTENT/RESULT 仍在该事务外。不改 combined typed 层。

本审阅没有读取任何真实 unit、中文源、P/C/A 原件或运行真实 reader/prepare/QA/install/native/cold。4 原 present/975 缺键是上级提供的真实范围基准，本次仅按该基准构造合成数据，不把合成结果当作重读真实 16 单元的证明。正式接受时仍需最终 A/plan 和准确前后 payload 自身验证。

## 实际成本和证据

- 自建 12 组合成/静态检查全部通过，单次耗时 0.516 秒，完整结果在 `CHECKS.json`。
- 脚本显式读取源码/patch 共 90,089B，身份逐件记录；该数是脚本输入计量，不是交互审阅中重复查看代码片段/差分的累计 I/O。新范围合成 before 的规范 JSON 合计 97,647B，仅在内存；另有四个旧范围合成样例。
- 真实数据读取、真实 prepare/QA/install/native/cold/Git 调用、项目模块导入、整源码副本、pycache 创建均为 0。选出纯函数执行期间禁止文件及子进程 I/O。作者的 50 项全套未重跑。
- 复核脚本 `check_independent.py`：18,490B，SHA256 `9af55726041be7d261d23aa52c5d0f0cbc1af2f9aeebdd10048e2759a7438b47`。
- 结果 `CHECKS.json`：3,348B，SHA256 `65b94f3b7e7070fccc52e46c3216685e4e32889a1bfbafe0680aef3df4c124d5`。

复现仅需在本目录执行 `python -B -X pycache_prefix=[historical staging path omitted]一个从未存在的独有新路径 check_independent.py`。所有项目 Python 调用均须保留这两项启动限制。没有待修阻断；结论只适用于上述精确字节。
