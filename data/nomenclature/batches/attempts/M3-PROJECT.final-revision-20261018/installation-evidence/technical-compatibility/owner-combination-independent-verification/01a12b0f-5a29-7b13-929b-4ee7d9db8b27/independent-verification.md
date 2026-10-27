# FB 唯一 owner 草案组合：独立机械核验

**结果：声明范围内机械核验通过；草案仍未接受、未正式写入。** 本报告不是文学 P/C/A，也不确认或改选英文、类别、读音或编号。

## 身份与受审锁

- 被审任务：`01a12af8-5fde-7c73-bc37-fe5463a29e0c`。
- 核验身份：仅取当前 job `stdout.jsonl` 的唯一 `thread.started`：`01a12b0f-5a29-7b13-929b-4ee7d9db8b27`。未以 `request.json` 的继承 owner ID 代签。
- 仓库指令文件 `AGENTS.md` 的 SHA-256：`94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1`。
- 派单给定摘要均匹配：

  | 材料 | SHA-256 |
  |---|---|
  | handoff | `C6570E75E403D046DF25422A78E44922A4AD799F3387BE0423F2789280DB2A8C` |
  | reconciliation | `AB6C3A47AA9B023E3FFAC95079807340D79E88363AD4EAC0F2DBC0DCB3A49416` |
  | input lock | `AF2E5AA47112B70D8DDE159E6AE3B55640AFECB8B4F873C43463A6872E30FE3A` |
  | outer output lock | `4883559C0EA339A2606030069D8EDFE1C8E9A97384F222D106F2082E4E9BD4E3` |
  | candidate output lock | `4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB` |
  | `prepare_candidate.py` | `3E30C0AFCE06C447B7A21CADA0CAFEA1CE6A25B655F9A8D0E10009C8FC15136F` |

  重算了 676 个去重输入文件、七份输入锁中的 1,175 个成员记录，以及 outer 549 项、candidate 544 项；两层输出目录均与各自清单精确相符。未运行冻结的 `prepare_candidate.py`。

## EX 基底到 FB 组合稿的差分

| 状态 | 数量 | 核对结论 |
|---|---:|---|
| 未变 | 491 | EX 锁定文件原样保留 |
| 修改 | 10 | 均为本轮组合所需字段、待办投影或清理后的 pending 表 |
| 新增 | 43 | owner 草稿/hold/delta、32 份 EY/FA 原件副本、EZ 两份筛查件及父锁/状态附件 |
| 删除 | 0 | 无遗漏删除 |

10 个修改文件为：`manifest.json`；三份当前主选面（TSV、JSONL、含来源载荷 JSONL）；`materialization/item-owner-projection-after.tsv`、`materialization/local-to-standard-id-map.tsv`；`materialization/owner-category-holds.tsv`、`materialization/pending-term-fields.tsv`；`termbase/entities.tsv`、`termbase/terms.tsv`。逐路径及基底/候选 SHA-256 见 `candidate-diff.tsv`。

## 重点核验

- **Owner 行与 provisional ID：** 1,236 个本地 owner 键/来源行完整且互异，EY01–EY04 分别为 426/399/85/326。1,232 个分配值与新增表行完全对应、无重号且连续：ENT-1012–1557（546 个）、TERM-1310–1995（686 个）。NOM-000929、001934、002134、002989 保留完整未分配草稿，类别与标准 ID 均为空；37 个保留组织 NOM 未擅加进 `nomenclature/items.tsv`。
- **既有 TERM/REND 与来源历史：** TERM-0789–1309 的 521 行、REND-004349–006969 的 2,621 行均保留。EY03 的 652 个精确字段差分逐项符合 EX 前值和候选后值（520 个 pinyin、132 个 category）。EX 的 653 个 pending 字段减去这 652 项后，仅 `TERM-1284/pinyin` 留空待办；原 132 个 category hold 与 132 项 EY03 category 差分精确对应。旧 owner、items、aliases、term variants、relations 与固定 REND 映射未被改写。
- **FA 读音：** 626 个空栏补值与 FA 差分逐项相同；EY01/EY04 的 126 个既有非空值原样保留。`wu dong chan`、`ca gu`、`pu nan zi` 的有限主读和异读限度，以及 `4876` 的数字字符串限制，均随锁定 reading-limits/evidence 原件保留；未将其提升为无条件读音断言。
- **英文 hold 与当前主选：** 24 个 held owner 的实际 `en_preferred` 均空，EX 当前主选值仍与来源相符，未回填进 owner 字段。七项构式材料由 EY01 的 3 条与 EY04 的 4 条原件完整附存。三份当前主选面各 3,355 项的 owner ID 完全一致，新增 1,232 项；其余主选字段及嵌套来源记录均与 EX 相同。EX 识别的 NOM-001389 357 个 current 字段所涉三个 consumer payload 与 EX 逐字节相同。
- **仍待真实文学 P 确认的提案：** FGS 仅提议 `source_kind`，正式 source 行未改；28 个 TERM 生命周期提案与 ENT-0348 的 `first_source_unit`、`notes` 两字段提案均未写入既有行。EZ 两份附件与原锁逐字节相同：6 个明确错接（NOM-001674、002566、003078、003081、003084、003289）及 3 个需回到既有 P/C/A 条件处置的接口（NOM-000690、000716、002792）仍原样待真 P；NOM-003297 仍 held、`english_main` 为空，错误 raw 表达 `Wu / the state of Wu` 原样保留。四个未分配接口和 24 个英文 owner hold 也仍按其原有 P 边界保留。
- **独立的 M2 绑定/接受待办：** current M2 snapshot 已 stale，替代 snapshot 尚未接受；`current-version-binding-pending.json` 显示未绑定、接受摘要为空、未来摘要/哈希未预填。机械核验未填补或推定该版本绑定。

未发现本轮机械漏项或未解释差分。上列真实 P 待确认提案和 M2 绑定/接受状态仍按原有责任链处理；本核验不替代这些裁定，也不增加管理关卡。

## 复现与产物

在本 job 目录运行 `python -B verify_combination.py` 可重算锁、全文件哈希、EX→FB 差分和上述机械约束。该脚本只读受审输入/草案，只在本 job 写核验产物。

- `verification-results.json`：检查结果与计数，`status=pass`、`issues=[]`。
- `file-verification.jsonl`：输入、输出清单成员和锁文件的逐文件哈希记录。
- `candidate-diff.tsv`：全部 544 个候选路径的差分及前后哈希。
- `verification-locks.json`：本 job 报告、脚本、差分和结果文件的锁定记录（不对自身作递归哈希）。

所有产物仅位于当前核验 job。组合草案仍为未接受准备稿；未执行正式 writer、组装、文学审裁或 acceptance。
