# 中文已裁内容接续交付

本候选由本 job 以 ED02 冻结候选为基底作机械续接，**未接受、未安装、没有新的 P/C/A 或正式收据**。本轮真实准备身份取本 job 首条 `thread.started`：`01a12a2f-6a3e-7663-91ee-ee87f1ee60fa`（`stdout.jsonl` 第 1 行）。

## 已落实

- 在候选 `items.tsv` 实际追加 37 个组织对象，使用根保留的 NOM-003359—NOM-003395。每个对象保留已裁最小本书义、声源／条件／关系边界及可复用证据，并与 37 条真实 M2 筛查输入一一相连。表层选择仅取 A 载荷所列且在稳定锚中可逐字核对的字面；R025 取锚中实际出现的“吕家”，R038 取较早锚中实际出现的“朱雀圣族”。这两项及全部 canonical form 仍待真实 M2 P 确认。未增 FORM、owner、外部正面源流主张或新含义。
- 37 条筛查输入现都挂接最终 69 行组织处分表及其对应完整行。消费了七条最终裁定记录的实际差分：E006、E018、R006、R009、R016、R037、R043 共 12 个字段变化；旧表保留为历史输入。R040 的白虎族两处受限用法跟随最终完整处分行；保字接口及白虎用法不增加对象。
- 在候选 `chinese-origins.tsv` 实际加入 ZHOR-020256，放在 20255 与 20257 之间。只对 `evidence_excerpt_or_fact` 使用可逆 JSON 字符串转义以适配 TSV；逐字回解通过。claim 内容、锚、声源、日期、前驱 ZHOR-004197 与其旧收据均保留，原始多段 JSONL sidecar 不变。其真实 P 确认仍待完成。
- 沿用 ED02 已正确落表的 dossier successors、七条器物用法附记、两条 claim-support，并逐项核对化灵草七条旧摘要消费值已进入 NOM-000058 当前 notes；N07、乾风 N02 筛查组及 NAME-001299 保持原锁定内容。回鼎与封印之漩使用完整 DS 新值，未先写入被替代的 CJ pending 值。旧筛查 2,118 组／3,765 inputs、8,008 dossiers、旧源表、source registry、FORM／NAME 表均未重写。

## 锚点与状态

37 个对象的每个已裁稳定锚都在正式 B571 与未安装 D9A4 候选段落清单中核实；选定表层字面在两层对应锚中均存在。此项是候选锚检查，不绑定 D9A4，也不签 M2 subject 或接受状态。

字段、行数、ID、防碰撞、源指针、最终处分内容、ZHOR 序列化回环以及继承消费者均完成针对性核验，详见 [`verification.json`](verification.json)。继承 ED02 的 `D9BEFA…` 预检只覆盖其旧 80 文件基底；本接续改变候选后该预检不代表当前树的状态。本轮未跑正式装配或全量 validator，也未放宽接受标准。

## 待接续

- 37 个新增对象仍待真实 M2 P/C/A、subject binding 和适用的字段补全；depth、cultural_density、recurrence_scope、mistranslation_risk 及 canonical owner 留空，不由机械准备者推定。
- ZHOR-020256 仅完成无损 TSV 表示，含义及状态未改；仍待既定真实 P/C/A 与版本绑定。
- 候选的 M1/M2 最终版本绑定及之后的独立接受、正式合并均未完成。本交付不产生新文化源流主张；如既有 A 链没有给出对应外部正面证据，不在本轮补造。

复现：在仓库根运行 `python build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-02/build/replay_chinese_candidate.py`。脚本只写本 job 的 `build/`，验证输入锁后从 ED02 候选重建本候选。
