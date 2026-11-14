# SU219／221：交不同英语 A 前的技术接收

**结论：通过技术接收；文学 A 仍待不同真实任务执行。** 此处不授予文学接受、安装、ID 或单元 draft 状态。

## 已实际核对

- 英语 C：3 输出／32 输入；英语 P：4 输出／36 输入。均用既有 `verify_handoff_files`；领域原件由既有 `_m2_domain_original_bytes`／`PinnedEditorialView`，历史原件由 `GitPinnedEditorialView` 读取。
- 中文 P／C／A 的直接输出分别 4／3／3，原锁保持不变。不是重放三者全部历史输入。
- 英语 P 的四份输出和其输出锁均为 C 精确锁定；P／C 身份不同，当前准确字节一致。
- C 的 36 源段身份及五目标原文／源行锚／hash 与固定段表一致；3 提案、5 非空完整载体、4 具名发生、1 机制伴段数量分开。
- `reading-scope.md` 与 owner、scope、36 段范围、32 文件身份和五网页记录的声明一致；P 继承的中文 C 49 段读域／锁边一致。只核声明及锁关系，不为旧 C 或新 A 代作文学实读证明；本次未外访。
- C 的 32 输入 = 6 同址原件＋21 领域原件＋5 固定 Git 原件；P 的 36 输入 = 13 同址＋18 领域＋5 固定 Git。
- 失败／未决：无遗留技术缺口；旧 build 缺席及现版 AGENTS／schema 不同已由明确领域原件解决，不恢复旧树、不改锁。
- 未修改仓库文件、台账或 Git；未运行整项目 QA／assemble／capture，未派辅助。

## 下一 A 的最小准确起点

从以下领域原件读取本件完整有效 P／C／中文已裁链，按其 scope 消费全部条件、备选与五完整用法；不要把本技术报告当文学阅读。

共同前缀：`data/nomenclature/batches/attempts/M5-local-naming-20261025/su219-221/`

| 角色 | 领域目录 | 完整直接原件 |
|---|---|---|
| 英语 P | `english/producer/` | `producer-en.md`、`english-proposals.jsonl`、`sources-and-reading.md`、`input-locks.json`、`output-locks.json` |
| 英语 C | `english/counter-review/` | `counter-review.md`、`reading-scope.md`、`input-locks.json`、`output-locks.json` |
| 中文 P | `chinese/producer/` | `producer-zh.md`、`chinese-proposals.jsonl`、`sources-and-reading.md`、`input-locks.json`、`output-locks.json` |
| 中文 C | `chinese/counter-review/` | `counter-review.md`、`reading-scope.md`、`input-locks.json`、`output-locks.json` |
| 中文 A | `chinese/adjudication/` | `adjudication.md`、`reading-scope.md`、`input-locks.json`、`output-locks.json` |

生成源准确原件：

- `data/source/history/zh-critical-B180D6461297.txt`（20,375,184 bytes）
- `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`（80,836,528 bytes）

源段范围：SU219 P1—8、P58—64、P79—88；SU221 P79—89。五目标：219P62、221P86、219P5、219P6（机制伴段）、219P86。`source_line` 是基线锚，不可直接当已补丁 critical 文件的物理行号。

## 旧许可的准确读取

下表全部明确使用 Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 的同一路径与原 C／P 锁定 SHA／bytes，既有 `GitPinnedEditorialView` 可直接读取；不复制完整包。表内 pointer 只是取回完整记录的准确选区，不替代 A 本职阅读责任。

| 原 Git 路径 | 完整相关记录 JSON pointer |
|---|---|
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.cultural-20261022.producer.json` | `NOM-000095 /item_records/9` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.cultural-20261022.producer.json` | `NOM-000071 /item_records/1`；`NOM-000083 /item_records/2`；`NOM-000165 /item_records/9`；`NOM-000166 /item_records/10` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json` | `NOM-002050 /item_records/127` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json` | `NOM-000032 /item_records/1` |
| `data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023.producer.json` | `NOM-002112 /item_records/267` |

同址支持原件（只按有效角色声明的相关行及必要上下文读取，不扩成全包重审）：

- `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md`：141／147／163／164／202 行。
- 同目录 `use-review-inherited.md`：296 行。
- `data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv`：269 行。
- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md`：60 行。
- 旧 0079 表的准确领域原件：`data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-m2-20261015/evidence/current-adjudication/rendering-decisions.jsonl`：10 行（原 SHA `A44FE5B20F8C103ED07868CEB5F2C73B477662A560C46C8488598C07EF999597`，39,864 bytes）。
- 风格／口味：`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md`，仍为原锁字节。

仅为原 P 必要输入身份核验而取的旧规则原件，不覆盖现行 AGENTS 权限：

- `data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/AGENTS-4F7C7677616F.md`
- `data/editorial/history/m1-m2-source-installation/locked-inputs/schema-1AE3ADCC9CAA.md`

全部 C32／P36 逐文件实际读取身份、存储路径及固定版本见同目录 `results.json`，该文件仅为本次技术检查记录，不是新增运行时兼容表。

## A 与后续边界

- 英语 P：`/root/m3_final_four_repairs_c_20261018`；英语 C：`/root/m3_final_combination_astra`。下一 A 必须为与两者不同的真实任务；不得继承这份报告为自己已读。
- 元奎／元兲、搜身／搜神的未定关系与局部 hold 不变；不先改源、不强分实体、不撤其他正面许可。
- 新 A 的实际独立处置、输出冻结及根正式接收仍须按既有入口；本检查不替代其中任何文学步骤。
- 未发现必须技术修复项。无需新消费者、新验收层、兼容表或恢复 build。
