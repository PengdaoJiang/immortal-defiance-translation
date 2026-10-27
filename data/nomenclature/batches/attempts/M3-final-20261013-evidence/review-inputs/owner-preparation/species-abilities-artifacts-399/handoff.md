# 399项既裁英文的局部承载准备

本份任务准备已交付；以同目录 `output-locks.json` 为冻结清单。未接受，不是最终 PROJECT P，也不是独立 C/A。准备任务真实身份为 `01a12ac6-f9e1-7b83-944c-087c03394600`，取本 job 的 thread.started；没有代签原 P/C/A、收据或正式编号。

准确基底为 `m3-effective-consumer-successor-20261011-ex/job-01/build/candidate-combination`。已核两个指定锁摘要：candidate-combination `201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182`；外层 build `DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773`。本生成器另核了前者所锁501文件。主任务原先9输入/506输出、357字段差分的检查仍归原核验者。

| 交付内容 | 实际范围 |
|---|---:|
| [局部承载总表](owner-preparation.tsv) | 399项：species 65、abilities 136、artifacts 198 |
| [entities局部草稿](entities.local.tsv) | 104行，category=artifact |
| [terms局部草稿](terms.local.tsv) | 295行：species 65、ability 136、artifact-class 87、cultivated-object 7 |
| [称形及已裁构式原文](forms.local-evidence.jsonl) | 87条已有FORM；没有新FORM/alias编号 |
| [主名文学证据](literary-evidence.jsonl) | 399份当前实值、选名原行、适用P表行、A位置和限制 |
| [局部A覆盖](local-after-values.jsonl) | 18条适用原载荷；原P/A字节未改 |
| [首锚原文](first-anchor-evidence.jsonl) | 主名和FORM的当前生成中文锚记录 |

逐项可读稿为 [species](species-preparation.md)、[abilities](abilities-preparation.md)、[artifacts](artifacts-preparation.md)。ID列全部留空，只用 `LOCAL-EY02-NOM-……` 局部键；未建议复用任何旧owner、未合并同形对象。新行生命周期都是未接受的provisional草稿。类别方案沿现有items.kind及现有枚举，仍待真正P确认此表示，不改变中文身份或边界。

11项有具体字段差异，见 [field-holds.jsonl](field-holds.jsonl)。其中移形、怒火、逆行者之珠的3个英语承载格留空；当前英语原值及另一边已锁结论仍在总表和证据内。回鼎、点仙笔、吉、雨之第二剑、道器、万界封魂鞭、四品木道灵的7个说明承载格留空。元兽保当前中文和既裁主名，只禁用旧P“精华凝兽形”的解释。其余字段继续交付，未借本准备稿决定冲突优先级或改中文。

拼音只作中文转写：6项复用明确锁P值，391项按当前中文字面给出普通转写草稿，2项留空。八爪刀兽的爪、湮空炼星的湮未替其定音。详见 [转写输入](local-transliteration.tsv) 和 [转写限度](transliteration-provenance.json)。没有从这些拼音造新英文名；未把辅助词库默认输出当终裁。

[FGS来源草案](FGS-source-row.draft.tsv) 只把 `source_kind=dictionary` 改拟为 `institutional-reference`；tier仍为institutional-terminology，authority仍为institutional，所有其它来源字段原样保留。已有实读仅PDF文本印刷56—58/零基73—75；未取得截图或原在线词条；仅作五衰传统背景，不证明小说编号化衰劫或症状。此建议须后续真实P/C/A确认，见 [前后值与理由](FGS-source-representation.json)。

[28条生命周期提案](inherited-term-status-proposal.tsv) 按输入字节原样继承，仍是proposed→provisional、pending-literary-P，未改成approved。

[自检](self-check.json) 已核399主名与87FORM首锚存在、当前critical字面相符，类别兼容、范围和键不重不漏、原英语未另选、来源只变单字段、无新标准ID。8311条保留载荷包含导航、排除、关联及历史判断，不是8311处真实命名，也不是本任务重读8311个原段的证明。自检不充当独立核验；局部键、空正式ID与保留字段意味着本件不能直接安装，未运行正式PROJECT验收。

当前M1为D9A4；M2版本后继尚待独立接受，EO→ES→EU的rework-required关闭不等接受，37新增未正式入表。本件没有绑定未来M2摘要，没有据旧3338行证明M2完整，没有新N2/N3研究或选词。工作到本份冻结准备稿为止，不等待未来M2，不启动M4/TP5或翻译。

复核命令：在本job运行 `python -B build/prepare.py --verify`。命令只读核输入与输出锁。重现须在另一允许写入的准备目录使用相同基底及本件锁定的 `representation-decisions.json`、`local-transliteration.tsv`；不要在冻结目录重新生成。详见 [准备说明](preparation-notes.md)。
