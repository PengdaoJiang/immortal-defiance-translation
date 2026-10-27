# M2 深度与中文源流路线裁决（2026-08-31）

## 裁决身份与范围

- 裁决任务：`/root`
- 原始文学生产：`/root/m2_178_200_close_read`
- 独立深度反审：`/root/m2_depth_route_001_082`
- 中文源流生产：`/root/name_rewrite_001_059`、`/root/name_rewrite_060_118`、`/root/m2_upstream_165_246`
- 范围：post-N0 新增项中被深度反审点出的 246 项，以及其中保留 A/B 路线的 125 项中文源流研究。
- 本裁决只处理中文内部词界、小说义、研究深度和中文上游证据；未查看、引用或比较任何英语版本、平台目录或既有英译。

## 锁定输入

| 输入 | 行数 | SHA-256 |
|---|---:|---|
| `build/staging/m2-depth-route-reconciliation-001-082.jsonl` | 82 | `EB1BA13B7F07068AFB197450221C99195B5BBC8ED94D24F4ED4496F5A4E17BB6` |
| `build/staging/m2-depth-route-reconciliation-083-164.jsonl` | 82 | `678FA29F86AE5EF7EDD58B0E0858F7D943288C3EBDBF83FC81148603A85426D9` |
| `build/staging/m2-depth-route-reconciliation-165-246.jsonl` | 82 | `4BDCA4A2F7777A4BC93B4EAC04BFBD78C7935A7ADD5E67DFED3B6325F1DFA9A3` |
| `build/staging/m2-upstream-research-001-082.jsonl` | 30 | `F0F0E514F202BFF0EB9461200F78BD0D2FBBDE0EE7BBED5F58AD7C2AECDB53D6` |
| `build/staging/m2-upstream-research-083-164.jsonl` | 45 | `2020E63EC19EE4CCFF1F326FEA2CD45A1B6634AC6DAA61DF92D33E12B8C3C3C3` |
| `build/staging/m2-upstream-research-165-246.jsonl` | 50 | `A077D25D86CD652895239DDAD0537BB1CDEEF163384E11F2306E867650C5341B` |

## 回读与判断

深度反审完整覆盖 246 个互异 item。121 项降为 C，理由均落在本书局部透明组合、服色／排行／即时描述或仅由 critical 建立的小说内部指称，不再用外部检索制造虚假的高深度来源义务。其余 125 项保留研究路线，其中 A 15 项、B 110 项；这些项目确有制度称谓、宗教哲学、修炼阶段、固定语汇或高风险同形边界，保留 A/B 的理由成立。

125 项中文源流记录与深度路线逐位置、item、表层和深度一致。研究结果为 98 项 `supported-upstream`、27 项 `no-upstream-after-search`。有源项均给出非本地 primary source 与可定位 locator，并明确把上游词形／义域同小说机制分开；无源项均保留实际检索范围，不把“本轮未见”写成作者首创或绝对无源。代表性回读包括：

- “记名弟子”以传统传承层级为上游，只把恒岳派的测试、杂役、服色和晋升条件留给小说内证；
- “修道第三步”只借内丹修炼的程序性说明“修道”可分阶段，不把传统第三阶段等同本书第三步；
- “逆道”保留“仙道是逆”等思想构件，同时拒绝把王林的个人道路缩成单一逆炼技术；
- “虚化芥子”“骨劫”“肉劫”等项目分别限制佛道巨细互摄、劫与身体转化母题，不向小说的具体机制倒灌；
- “太阿罗”“始动魔神”等限定检索未见可靠完整上游，故维持有边界的负面结论。

第三组沿用了早期发现阶段的 `M2SRC-*` 标识。合并时只做来源身份规范化：已登记来源映射到正式 `SRC-*` ID；《道德经》、DILA 佛学辞汇和国家标准平台按既有中文来源目录补成正式登记。该操作没有改写任何研究 claim、locator 或文学结论。合并后的新增来源共 16 条，语言字段均为 `zh`。

## 裁决

1. 接受 246 项深度路线反审：121 项按 `downgrade-local` 进入 C，125 项按 `keep-research` 保留 A/B。
2. 接受 125 项中文源流生产：98 项记为有资格的中文上游，27 项记为限定检索后的无可靠上游。
3. 接受来源 ID 的纯结构规范化；禁止把同形、构件相似或来源标题扩写成影响关系、最早出处或作者首创。
4. 正式生产仍须经过独立 producer → counter-reviewer → adjudicator 链；本裁决不替代最终包级反审与裁决。

## 投影结果

- `data/nomenclature/discovery/m2-post-n0-accepted-additions-literary-ledger.jsonl`：1,351 行，合并时 SHA-256 `9183E1DF6952563253998D15677E6A5FEF7D9DA0192830A30EADACADCE364F0F`。
- `data/nomenclature/discovery/m2-post-n0-source-additions-literary-ledger.jsonl`：16 行，SHA-256 `F3CF90B88D162A913C799D5B70D1E9C47918E66960CA1A14D985610AD56D8B7B`。
- 裁决处置：`accepted-with-structural-source-id-normalization`。

