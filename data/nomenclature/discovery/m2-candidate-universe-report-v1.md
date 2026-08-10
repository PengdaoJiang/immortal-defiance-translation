# M2/N0 全书候选召回宇宙 v1

> 本报告及两份 JSONL 只是发现证据，不是名词认定、消歧、分级、源流结论或 N0 覆盖终审。

## 绑定与完整性

- 当前 `build/zh-critical.txt` SHA-256：`852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`。
- 扫描范围：2,093/2,093；稳定锚点：122,799。
- 原始候选表层：40,796；全部保持 `review_status=unreviewed`。
- 已知最低义务：115/115 个不同中文词形召回。
- 与 M1 问题精确行或问题原文相交的候选：193。
- 机器暂未保留候选的范围：0；这些范围仍是 `unreviewed`，绝不等于 `no-new-items`。
- 透明噪声拒绝事件：65,428；逐范围摘要保存在 scope JSONL。
- UTF-8、自有锚点、raw ID 唯一性、同表层合并和跨文件引用均已在写入前自检。

## 建议类别计数（多标签，不能相加为项目总数）

| 建议类别 | 原始表层数 |
| --- | ---: |
| `ability` | 12,148 |
| `alias` | 92 |
| `allusion` | 325 |
| `artifact` | 7,764 |
| `cultural-concept` | 12,230 |
| `epithet` | 3,652 |
| `formation` | 12,147 |
| `institution` | 10,218 |
| `material` | 7,596 |
| `measure` | 15 |
| `nickname` | 422 |
| `ordinary-noun` | 24 |
| `organization` | 10,117 |
| `other` | 2,292 |
| `person-name` | 4,267 |
| `place` | 5,089 |
| `poetic-compound` | 2,148 |
| `realm` | 12,163 |
| `scripture-or-text` | 325 |
| `species` | 17,491 |
| `technique` | 12,333 |
| `time-expression` | 15 |
| `title` | 3,986 |

## 召回规则计数（同一表层可由多条规则召回）

| 规则 | 原始表层数 |
| --- | ---: |
| `artifact-material-suffix` | 7,572 |
| `chapter-title-whole` | 1,517 |
| `cultural-risk-lexicon` | 50 |
| `explicit-naming` | 211 |
| `explicit-person-name` | 92 |
| `heading-component` | 612 |
| `institution-text-suffix` | 275 |
| `m1-issue-observed-phrase` | 24 |
| `measure-expression` | 15 |
| `organization-suffix` | 9,919 |
| `person-title-suffix` | 3,648 |
| `place-suffix` | 4,878 |
| `realm-technique-suffix` | 12,147 |
| `seed-obligation` | 115 |
| `speech-attribution-name` | 338 |
| `volume-title-whole` | 13 |

## 召回边界

召回综合了115个不同中文种子词形、显式命名构式、卷章题、说话人归属、人物称号、组织族群、地名、器物材料、境界术法、制度文本、量衡时制与中文文化风险词族。章题整体与后缀窗口被故意宽收，均带有边界或噪声标志。频次只记录检索事实，不决定项目身份、研究深度、文化谱系或文学价值。

相同中文表层在 raw 层合并为一个稳定 ID，并汇总规则、类别建议、代表锚点和问题链接；这只是候选去重。同形异义、同名异人、类名/单件名、境界/过程义以及人物本名/别名/称号，必须在后续 Codex 逐项审理中拆成独立 authoritative items。反过来，嵌套后缀窗口也可能是同一词的错误长短边界，不能按 raw 行数直接晋升。

## 误差与拒绝队列

后缀窗口和说话人构式会召回代词、修饰语及一般身份词；章题整体可能是句子而非词。脚本只删除可解释的单次弱后缀、低支持功能词开头窗口和纯一般说话人身份，并把删除原因计入所属 scope 的 `rejection_queue_summary`。拒绝队列仍须被反审抽查，尤其关注低频人名、一次性器物、后期化名、佛道儒词义、量衡制度以及 M1 未决字形。

本工具只打开 `nomenclature-seed-obligations.tsv` 的中文表层、允许类别与 owner 义务，不读取或利用现有英文工作译名；也不读取任何既有英文版或平台材料。
