# M2 高深度中文来源缺口处置（非典故／度量分片）

## 锁定范围

- 输入：`data/nomenclature/discovery/m2-high-depth-source-gap-v1.jsonl`
- 输入 SHA-256：`A4ECCE3DA683904B4CACE036FC836185A6812298289CAA7D32C595E08E802ABD`
- 访问日期：`2026-08-10`
- 本包只处理原审计中 `external-source-still-required` 且 kind 不属于 `allusion`、`measure`、`time-expression`、`scripture-or-text` 的项目。后四类由独立文学来源包处置，未在此重复。
- 判深单位是完整词形／完整概念。只有完整概念确有既存中文上游才保留 A/B；小说以传统构件重组出的专名、术式、器物、地名、题名或机制降 C/D，构件源流另挂。
- 本包没有参考英文语境、既有英文版、平台目录或起点来源。检索只用于中文内部源流与语义边界。

## 精确计数

- 输入总行数：463
- 输入 `external-source-still-required`：131
- 独立文学来源分片：47
- 本分片：84
- `qualified`：49
- `downgrade`：35
- `still-blocked`：0
- 建议深度：A=28，B=21，C=35，D=0

当前 kind 分布：

- `ability`：3
- `artifact`：3
- `cultural-concept`：45
- `other`：2
- `person-name`：3
- `place`：2
- `poetic-compound`：13
- `realm`：1
- `species`：3
- `technique`：3
- `title`：6

## 处置清单

### 保留 A/B（来源已资格化）

- `M2G-ITEM-000020` 修心 → A；SRC-CBETA-CANON
- `M2G-ITEM-000025` 仙人 → B；SRC-MOE-REVISED
- `M2G-ITEM-000080` 五行 → A；SRC-MOE-REVISED
- `M2G-ITEM-000112` 黄泉 → A；SRC-MOE-REVISED
- `M2G-ITEM-000122` 修罗 → A；SRC-MOE-REVISED
- `M2G-ITEM-000140` 炉鼎 → B；SRC-DAOINFO-DB, SRC-DAOINFO-DB
- `M2G-ITEM-000141` 灵魂 → B；SRC-MOE-REVISED
- `M2G-ITEM-000190` 精魂 → B；SRC-CTEXT-CLASSICS
- `M2G-ITEM-000197` 天道 → A；SRC-MOE-REVISED
- `M2G-ITEM-000198` 道心 → A；SRC-MOE-REVISED
- `M2G-ITEM-000203` 魔头 → B；SRC-MOE-REVISED
- `M2G-ITEM-000214` 悟道 → A；SRC-DAOINFO-DB, SRC-DAOINFO-DB
- `M2G-ITEM-000237` 风云变色 → B；SRC-MOE-REVISED
- `M2G-ITEM-000289` 禅 → A；SRC-MOE-REVISED
- `M2G-ITEM-000296` 怨气 → B；SRC-MOE-REVISED
- `M2G-ITEM-000309` 乾坤 → A；SRC-MOE-REVISED
- `M2G-ITEM-000311` 风卷残云 → B；SRC-MOE-REVISED
- `M2G-ITEM-000333` 佛 → A；SRC-MOE-REVISED
- `M2G-ITEM-000348` 祭天 → A；SRC-MOE-REVISED
- `M2G-ITEM-000350` 阴阳 → A；SRC-MOE-REVISED
- `M2G-ITEM-000351` 血祭 → B；SRC-MOE-REVISED
- `M2G-ITEM-000369` 浩然之气 → A；SRC-MOE-REVISED
- `M2G-ITEM-000372` 顿悟 → B；SRC-MOE-REVISED
- `M2G-ITEM-000402` 飞升 → A；SRC-MOE-REVISED
- `M2G-ITEM-000410` 转世 → B；SRC-MOE-REVISED
- `M2G-ITEM-000428` 造化 → A；SRC-MOE-REVISED
- `M2G-ITEM-000441` 闻道 → A；SRC-CTEXT-CLASSICS
- `M2G-ITEM-000465` 天命 → A；SRC-MOE-REVISED
- `M2G-ITEM-000482` 孺慕 → A；SRC-MOE-REVISED
- `M2G-ITEM-000485` 香火 → A；SRC-MOE-REVISED
- `M2G-ITEM-000491` 道统 → A；SRC-MOE-REVISED
- `M2G-ITEM-000511` 祭祀 → A；SRC-MOE-REVISED
- `M2G-ITEM-000526` 菩提 → A；SRC-MOE-REVISED
- `M2G-ITEM-000537` 天尊 → B；SRC-MOE-REVISED
- `M2G-ITEM-000553` 濡慕 → B；SRC-NPM-JOURNAL-GUGONG-31-1
- `M2G-ITEM-000578` 八卦 → A；SRC-MOE-REVISED
- `M2G-ITEM-000589` 言出法随 → B；SRC-MOE-REVISED
- `M2G-ITEM-000590` 道念 → B；SRC-DAOINFO-DB
- `M2G-ITEM-000593` 天威 → A；SRC-MOE-REVISED
- `M2G-ITEM-000595` 元气 → A；SRC-MOE-REVISED
- `M2G-ITEM-000857` 真阳 → B；SRC-DAOINFO-DB, SRC-DAOINFO-DB
- `M2G-ITEM-000923` 涅槃 → A；SRC-MOE-REVISED
- `M2G-ITEM-001075` 彼岸 → A；SRC-MOE-REVISED
- `M2G-ITEM-001258` 红尘 → A；SRC-MOE-REVISED
- `M2G-ITEM-001277` 道一 → B；SRC-MOE-REVISED
- `M2G-ITEM-001279` 七魄 → B；SRC-MOE-REVISED
- `M2G-ITEM-001280` 三魂七魄 → B；SRC-MOE-REVISED
- `M2G-ITEM-001447` 计都 → B；SRC-MOE-REVISED
- `M2G-ITEM-001488` 司南 → B；SRC-MOE-REVISED

### 降 C/D（完整词形属本书构造或未达到高深度必要性）

- `M2G-ITEM-000007` 道在人为 → C
- `M2G-ITEM-000032` 赵国 → C
- `M2G-ITEM-000179` 米粒之光 → C
- `M2G-ITEM-000209` 渡劫 → C
- `M2G-ITEM-000216` 识海 → C
- `M2G-ITEM-000285` 缩地成寸 → C
- `M2G-ITEM-000319` 天劫 → C
- `M2G-ITEM-000379` 化凡 → C
- `M2G-ITEM-000403` 天道无情 → C
- `M2G-ITEM-000437` 开天斧 → C
- `M2G-ITEM-000483` 天意弄人 → C
- `M2G-ITEM-000492` 命魂 → C
- `M2G-ITEM-000534` 剑意 → C
- `M2G-ITEM-000604` 第二元神 → C
- `M2G-ITEM-000667` 仙风轻拂，树欲不静 → C
- `M2G-ITEM-000729` 虚 → C
- `M2G-ITEM-000993` 量劫 → C
- `M2G-ITEM-001049` 鱼儿与飞鸟 → C
- `M2G-ITEM-001080` 虚火境界 → C
- `M2G-ITEM-001122` 空门 → C
- `M2G-ITEM-001132` 天荒地老 → C
- `M2G-ITEM-001161` 业火魂中起 → C
- `M2G-ITEM-001193` 叱咤界内 → C
- `M2G-ITEM-001223` 李广之弓 → C
- `M2G-ITEM-001235` 李广之箭 → C
- `M2G-ITEM-001246` 大尊 → C
- `M2G-ITEM-001255` 大天尊 → C
- `M2G-ITEM-001303` 空灭 → C
- `M2G-ITEM-001326` 青牛真人 → C
- `M2G-ITEM-001335` 青牛老祖 → C
- `M2G-ITEM-001382` 金尊 → C
- `M2G-ITEM-001439` 诅术 → C
- `M2G-ITEM-001441` 曲终人散空愁暮 → C
- `M2G-ITEM-001468` 罗睺郡 → C
- `M2G-ITEM-001473` 一百零八灵 → C

## 来源使用

- `SRC-CBETA-CANON`：1 个来源记录
- `SRC-CTEXT-CLASSICS`：2 个来源记录
- `SRC-DAOINFO-DB`：7 个来源记录
- `SRC-MOE-REVISED`：41 个来源记录
- `SRC-NPM-JOURNAL-GUGONG-31-1`：1 个来源记录

受控 claim_type 分布：

- `allusion`：1
- `established-sense`：47
- `form`：2
- `historical-sense`：1
- `name-structure`：1

### 新来源 registry 建议

#### `SRC-NPM-JOURNAL-GUGONG-31-1`

```json
{"accessed_at":"2026-08-10","allowed_use":"核对“濡慕”完整写法及其在现代中文学术书面语中的敬仰用例","authority_level":"scholarly","language":"zh","locator":"https://www.npm.gov.tw/NewChineseArtDownload.ashx?bid=4764；《故宫学术季刊》第31卷第1期，印刷页163","notes":"只证明该写法与该处敬仰用法实有其例；不证明词源，不裁定濡慕／孺慕／襦慕校勘关系，也不用于英语命名。","publisher_or_owner":"国立故宫博物院","source_id":"SRC-NPM-JOURNAL-GUGONG-31-1","source_kind":"journal-article","tier":"peer-reviewed-research","title":"许媛婷〈杨守敬东瀛访书及其搜书成果——以国立故宫博物院观海堂小学类藏书为探讨对象〉"}
```

## 整词边界的代表性裁定

- 识海、渡劫、天劫、缩地成寸、化凡、命魂、剑意、第二元神：传统构件或近形旧例不能证明本书完整机制；均降 C。
- 赵国、开天斧、李广之弓、李广之箭、罗睺郡：历史／神话／人物构件只是命名资源，小说内完整指称降 C。
- 道一、计都、司南：整名已有可靠中文命名资源，保留 B；但来源只证明命名语感，不建立人物同一性。
- 天尊：本项只覆盖早期个人尊称，保留 B；后期作为位阶的同形项已由 global 拆项，不借本项越界。
- 濡慕：国立故宫博物院学术期刊提供精确完整写法用例，保留 B；证据不裁定濡慕／孺慕／襦慕之间的校勘关系。

## 剩余阻断

- 本分片 `still-blocked`：0。
- 本分片没有遗留外部中文来源阻断；M2 总体仍须合并独立的 47 项文学来源分片后再计算。

## 自检

- JSONL 行数／唯一 item_id：84 / 84
- item_id、zh_form、kind、首锚与输入逐项精确对齐；无缺项、无越过分片的多项。
- 每条都保留输入整文件哈希和该 gap 行的独立 SHA-256；可定位到原审计行。
- 每个 `qualified` 均有精确中文来源、locator、URL、accessed_at、受控 claim_type、claim 与限定；非受控 source ID 均附符合 `RESEARCH_SOURCE_HEADER` 的完整 registry 建议。
- 每个 `downgrade` 的 `qualified_sources` 为空；负检索与整词边界写在 searches/rationale 中，没有把“未发现”伪装成存在性证明。
- 84 条 rationale 与 search finding 均逐项书写；49 个 `qualified` 项所用的 52 条 source claim 与 bounded note 均按具体来源书写，没有跨项复用模板文本。
- 没有英文来源、既有英文版、平台目录或起点来源。
- 输出 JSONL SHA-256：`DDAFE0050C19219B39E971A7870A95DE7D7C6CA03175400349510036AEB4C5AD`
- 输出 JSONL 字节数：143048
- 本次只生成 discovery 下本 JSONL 与本说明；未修改 global/formal TSV、receipts 或 gate。
