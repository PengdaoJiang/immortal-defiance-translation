# M4 输入盘点 · 2026-10-18

身份：`/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol／xhigh。仅机械准备与依赖定位；没有生产译文、文学裁定、正式写入、派生助手或向消费者发消息。M1—M3 的既有接受保持不动。本轮 M4 尚未接受。

## 中文源文：七样本／49段

以 `data/editorial/history/m4-before-restart-20261018/pilot-approval.json` 为旧基底，以冻结声明 `data/editorial/history/pilot-declared-matrix-20261018.json`（E5E27EC5…160B270）为本轮范围。七样本的49个源ID及顺序完全一致；当前49段逐段UTF-8文本hash均与当前paragraph manifest相符。

| 样本 | 单位／正文范围 | 段数 | 旧单位锁对当前 | 恢复旧源后正文逐字比较 |
| --- | --- | --- | --- | --- |
| 001 | SU-000058／P0004–P0011 | 8 | 相同 | 全同 |
| 002 | SU-000124／P0032–P0036 | 5 | 不同 | 全同 |
| 003 | SU-000425／P0008–P0013 | 6 | 相同 | 全同 |
| 004 | SU-000268／P0042–P0047 | 6 | 相同 | 全同 |
| 005 | SU-000799／P0045–P0049 | 5 | 相同 | 全同 |
| 006 | SU-000237／P0022–P0031 | 10 | 相同 | 全同 |
| 007 | SU-000951／P0039–P0047 | 9 | 相同 | 全同 |

找到可复算的历史源，而非只有hash：Git `2e43cd0:data/editorial/patches.json` 原blob、不可变baseline与现有标准 `apply_patches`／`segment_corpus` 在内存恢复出旧全书 SHA256 `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`，且七个旧单位hash全部准确复现。只保存旧补丁原字节及本次有界比较，没有生成第二套正式定本。

七个所属单位内仅一个文本差异：`SU-000124-P0056`（不在本轮五段正文）开头由“任凭那魔头如何咆哮挥动”变为“任凭那巨人如何咆哮挥动”。因此002整体单位锁变化，不等于其P0032–P0036正文有改。完整新旧49段、hash、源行及该处差异见 `historical-source-recovery.json`；纯当前49段定位见 `source-comparison.json`。

当前定本仍为 `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`。当前段落ID、边界、顺序与原文均未改。最初检查的2026-10-11候选源副本也已是此当前版本，未冒充旧852BFE版本。

## 可交付的中文／共同风格

- `source-paired.md`：004／005／006所属三个完整中文单位；21个本轮正文段逐段标定，邻接单位只列定位，不设为默认必读；不含旧英文或预写释义。
- `source-other-four.md`：其余四样本所属完整中文单位，同样标定28段正文。
- `source-paired.manifest.jsonl`：共同三单位逐段ID、原始manifest行、源行、准确hash与patch IDs。机器清单不要求消费者通读。
- `common-style.md`：现行指南7–59、62–72行的精确摘录；含S01–S14、R0–R3及句法／对白／命名／注释原则；省略旧stale开头、旧命名示例整段和全部旧七类范例。规则中的边界词保留。不是新style-freeze。

已交主任务的共同六件由 `paired-input-locks.json` 锁定，之后未变。两侧启动后没有追加或替换其初始输入；本目录余下命名材料只供主任务／集合P盘点，不倒灌消费者或事后换条件。

## 实际命名依赖与边界

`naming-inputs.md` 对照旧七P实际列出的命名对象与当前正式M3；48次样本引用涉及41个不同item。`naming-seven-current-records.json` 保存各项完整当前接口、owner、approved REND、准确accepted DOS与P/C/A收据及hash、P item pointer、继承链、实际use索引及包级limits。

结构化source_key全部可解析。`naming-seven-current-use-records.jsonl` 只导出同时带七个所属中文单位显式源锚的1157条完整当前记录；这是聚合记录，不是1157个独立原文用法、也不表示全部条件已由本助手重新文学审理。未导出的全书级／别处记录仍按正式P路径保留，shared不会变成non-use。机器解析结果见 `current-use-key-resolution.json`。

具体差异包括：轮回当前 `the cycle of rebirth`；蛟龙木雕当前 `wooden jiao-dragon carving`；封纹现归 `TERM-1344`，为 `sealing glyph`，不能消费旧 `TERM-0437` 表值；仙力当前 `immortal power`；神通当前 `supernatural power(s)`；元神owner为 `Original Spirit` 而approved REND为 `original spirit`，当前P条件原样保留，不自行大小写判等。其余全部逐项列在命名盘点，不以同串推许可。

追加给主任务的四个现行M3原件定位在 `naming-supplement-for-main.json`：凡人NOM-001987、肉身NOM-002054、无根水NOM-002162、道号NOM-002492；分别有当前P item pointer、真实P/C/A与完整原条件。无根水的当前item源锚就是SU-000268-P0043。这些已接受M3仍可由两侧自行查阅，但本补充不是新消费者输入。

实际有限性：本助手实读当前49段及旧七样本英文／命名表，机械提取指定当前item及必要载荷；没有重审18包或3355全池、没有宣称全文读完每个P/C/A包及1157条载荷。`source-surface-locators-not-permissions.json` 是48项中文表面命中定位，不是owner归属证明。旧003的一代朱雀／第二步／大圆满，以及007的场景称呼等，仍须由消费者沿有效M3与语境处理；此清单不替其判断，也不因旧表未列而豁免命名规则。

## 旧风格依赖的实际完整性

旧style-freeze为stale。其锁定的style-guide、taste及approved pilot均在 `data/editorial/history/integrity-reopen-20260827/` 找到精确同hash历史副本。当前style-guide、taste及旧stale control已不等于这些旧锁；当前nomenclature manifest也不同。`data/termbase/corpus-manifest.json` 虽仍匹配旧6F0F…锁，但只是不可变baseline的计数规则，不是当前英文表已保持旧字节的证明。

`style-dependency-check.json` 列完整路径／hash／匹配结果；两份`.diff.txt` 保存冻结旧稿与当前指南／品味的实际差异。主要差异包含历史/stale标记及按当前control、真实样本与独立链重新冻结的条件；不能把旧接受或原配额当本轮批准。没有给消费者旧pilot例句、旧品味范例或旧译文。

## 复算与实际检查范围

源导出方法在本目录 `prepare_inputs.py`，后续有界比较方法在 `complete_inventory.py`；二者只写本目录、不运行命名全量QA／public guard／assemble，也不取得文学身份。恢复旧源所用Git blob完整定位和SHA在恢复JSON。四项补充按固定item序列1987／2054／2162／2492，从accepted M3 DOS定位当前P的`item_records`并保留n2/n3/n4、selection/promotion、继承链、use及包limits，按UTF-8、两空格JSON序列化。

`input-locks.json` 合并本次实际输入及来源；`output-locks.json` 锁最终产物。输入hash读取／结构化全集比较与实义阅读严格区分；没有用hash声称重新文学接受任何内容。只完成本次准备与盘点，不预签M4、TP5或style接受。
