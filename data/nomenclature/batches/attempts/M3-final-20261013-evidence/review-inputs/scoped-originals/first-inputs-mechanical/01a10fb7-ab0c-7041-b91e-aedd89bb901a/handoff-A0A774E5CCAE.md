# M3 首两包机械输入交接

日期：2026-10-06（Asia/Shanghai）  
本次 task_id：`01a10fb7-ab0c-7041-b91e-aedd89bb901a`（取自本 job `stdout.jsonl` 第 1 行 `thread.started.thread_id`）  
工件状态：本地未接受的生产输入；不含 N2/N3/N4 文学判断、英文对应或定名。

## 当前身份与输入校验

`scripts.novel_pipeline.require_m2_external_acceptance_for_m3` 对正式 M2→M3 入口返回 valid=true，当前 M2 snapshot 为 captured；snapshot、中文投影及定本文本的锁值记录在 `handoff-locks.json`。随后由同一 pipeline 从受控定本构建 Corpus，并逐条比较 `paragraphs.jsonl`、`paratext.jsonl`、`source-units.jsonl`、`volumes.jsonl` 与对应当前记录；四份索引均全量一致。当前 active 项共 3318 个。

每个目标对象均按 item ID 关联现行 item 行、其全部当前 forms 行、可用的非 superseded 中文姓名字段、唯一当前 M2 disposition、其 required claim IDs 及对应 sources.tsv 行。无法唯一关联、claim/source 不受支持或 anchor 不可解析都会使生成脚本失败。输入投影保留原字段值、原限制、锁定M2证据路径与哈希，并只展开本对象需要的源锚。

## 两包范围

| 包 | 精确筛选 | 对象 | 当前 forms 行 | 当前姓名结构行 | 检索候选词形 |
|---|---|---:|---:|---:|---:|
| M3-N2N4-0078 | active 且现行 `structure_type=compound-surname-given` | 18 | 1 | 18 | 19 |
| M3-N2N4-0079 | active 且当前 `kind=realm` | 94 | 14 | — | 108 |

可读精确中文输入分别见 `m3-n2n4-0078-input.json` 与 `m3-n2n4-0079-input.json`。姓名部分只用当前非 superseded 行；未选旧姓名行、english-precedents、rendering-candidates 和旧英文正文未读入。

## 全量机械称名检索

候选取 canonical `zh_form`、目标对象的全部当前 forms，以及与已登记 canonical/form 完全相同的姓名全称。对四份现行 manifest 的全部正文段落、paratext 段落、source-unit 标题及 volume 标题字段，以 `zh_critical` 做区分大小写无关概念之外的逐字 Unicode 子串匹配（不做任何词界判断）；保留重叠表层词形。检索读取 120697 段正文、10 段paratext、2079 个非空单元标题及 26 个卷标题字段。候选及每处命中有稳定段落 ID/元数据来源、字段、字符偏移与短上下文。

| 包 | 命中行（表层×来源记录） | 子串出现数 |
|---|---:|---:|
| 0078 | 1676 | 1864 |
| 0079 | 10663 | 12168 |

命中不是已读用例、词界裁定、同一性判断或接受对象；它只为后续生产提供完整机械定位。结果分别见 `m3-n2n4-0078-hits.jsonl`、`m3-n2n4-0079-hits.jsonl`。

## 全 active 精确取材索引

`m3-active-index.jsonl` 含 3318 行，逐项给出当前 kind、中文 canonical 表层、研究状态、首次锚、item 行位置和对应旧 M3 dossier 的 ID、批次、路径与状态。只读了 dossiers.tsv 的定位元数据，没有打开旧 M3 dossier 正文。现有 M3 历史 dossier 共 1526 行，均为 superseded，覆盖 1507 个当前 active ID；空数组表示现行 dossiers 表没有该项的旧 M3 dossier 记录。

## 再现与边界

用仓库 Python 执行 `python build_handoff.py` 可在本 job 重建这些文件。脚本只写当前 job；正式库、pipeline、receipt、gate、锁稿、他人 job 均未改。M2 selected claim/source 的真实范围和访问日期保留在包 JSON；本任务未开展专业英文外部检索，没有生成英文 precedent/rendering candidate，也不代替后续真正包 P 的完整锁稿及独立 C/A。

输出文件及输入锁列于 `handoff-locks.json`。本交接不是 accepted dossier、receipt 或 M3 晋升。
