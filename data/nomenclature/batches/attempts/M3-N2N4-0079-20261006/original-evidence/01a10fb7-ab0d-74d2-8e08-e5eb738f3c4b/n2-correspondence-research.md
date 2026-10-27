# M3-N2N4-0079：境界词族的专业英语对应研究（N2）

**生产任务身份：** `01a10fb7-ab0d-74d2-8e08-e5eb738f3c4b`（取自本 job 的 `thread.started`）  
**记录日期：** 2026-10-06  
**状态：** 本地生产草稿；未接受。这里不定 canonical rendering、不写 ENPR/REND approved，也不代替包级 C/A。

## 范围与实读

范围由当前 `data/nomenclature/items.tsv` 精确过滤：`research_status != deprecated && kind == realm`。共94项，零缺项；同时读取了与这94项直接关联的14条现行 `forms.tsv` 形式记录。精确条目清单、分组和逐项依据见 [selected-realm-items.tsv](selected-realm-items.tsv) 与 [item-family-map.jsonl](item-family-map.jsonl)。

本批逐项使用正式接受的 M2 证据：`build/cli-construction/root-m2-project-pca-receipted-20261004-t/nomenclature/input-dispositions.json`（SHA-256 `F7D0D2DB4D4141A8189C909598767CDDB975546F1747D20E899E42CA7D9B02CC`）及同目录 `chinese-origins.tsv`（SHA-256 `950897BCE5CE873C9B4621FD5A6AB0A9310327FCB1329171D4F23D761446E41F`）。94项的窄化附件含92条适用处置记录，映射到86个不同 `required_claim_ids`；86个ID均在所用接受版中文来源表中找到且状态为 `supported`。未把未选 claims、整组历史材料或上游 evidence 递归带入。94项的 item/group/input/claim/anchor 连结及原处置限制保存在 [m2-selected-item-links.jsonl](m2-selected-item-links.jsonl)。

`data/nomenclature/manifest.json` 中保留的旧时态候选注记未被当作当前状态判断；这里遵从宿主提供的 M2 snapshot/receipt/gate 正式接受状态及其锁。

我直接阅读了定本 [paragraphs.jsonl](</./build/manifests/paragraphs.jsonl>) 中76段正文及 [source-units.jsonl](</./build/manifests/source-units.jsonl>) 中7个标题，共83个条目首锚；另读14条形式记录对应的12个锚（11段正文、1个标题），其中3锚重叠，合计92个独立正文/标题锚，均成功定位。逐条摘录在 [selected-realm-contexts-unique.jsonl](selected-realm-contexts-unique.jsonl) 和 [selected-realm-form-contexts.jsonl](selected-realm-form-contexts.jsonl)。其余全书称名用法未在本N2任务中作穷尽适配；不可把本范围当作 N4 全书用法审查。

底本清单 SHA-256：items `79EAC255A448A7C89413F83FFC1D2EAD75B05B4D21AA9602951AA2F04ED317E6`；forms `02088EB4C6F2899CB583C83066A01D74D4D78005CF6E7F433C35D0433AEC65D4`。实际阅读锚及 M2 锁的机器可读范围见 [scope.json](scope.json)。

## 来源与证据资格

以下网页/原文均于 **2026-10-06** 访问。注册来源保留其现有 `source_id`；新增来源键仅为本 job 追溯用，不是正式 source-register ID。

| 本稿来源键 | 来源、定位与实际支持 | 资格与边界 |
|---|---|---|
| `SRC-M3-PREGADIO-DICT` | Fabrizio Pregadio, *A Dictionary of Taoist Internal Alchemy*，Brill / Handbook of Oriental Studies 样页；[PDF](https://www.fabriziopregadio.com/files/PREGADIO_Dictionary_of_Taoist_Internal_Alchemy_SAMPLE.pdf)。封面与样页范围说明在 PDF pp. 0–1；`Golden Elixir` 对应 `金丹`、内丹称谓见 PDF p.58（书页168）及英文索引 p.104；`Breath` 与 Essence/Spirit 的构件关系见 PDF p.63；embryo、Emptiness/Fullness、`Empty Mystery, kong xuan 空玄` 等索引见 PDF pp.97–100。 | 专门内丹词典，适合核定相邻传统术语与词形。在线文件是节选：前言、各字母仅头两页、表格及英文索引；不能把样页未命中说成全书或领域中不存在。它直接支持 `Golden Elixir`／`Empty Mystery` 等具体邻接词，不支持本书等级体系。 |
| `SRC-M3-SEP-RELDAO` | Fabrizio Pregadio, “Religious Daoism,” *Stanford Encyclopedia of Philosophy*, Fall 2023 archive，[§§7、10.3](https://plato.stanford.edu/archives/fall2023/entries/daoism-religion/)；§10.3以胚胎形成、孕育、出生描述一种内丹模型，并讨论精、气、神。 | 学术综述，具体流派与模型并存；只是内丹图像/构件依据。全文检索 `five signs`、`decay`、`deva` 均未命中，不能支持“五衰”的整词直证。 |
| `SRC-M3-SEP-METAPHYSICS` | Franklin Perkins, “Metaphysics in Chinese Philosophy,” *Stanford Encyclopedia of Philosophy*, Fall 2023 archive，[qi 讨论](https://plato.stanford.edu/archives/fall2023/entries/chinese-metaphysics/)；文中用 `vital energy` 处理 qi，也交代其概念史和哲学流派差异。 | 可支持 qi 的专业英文语域，不证明它在本书是单一实体、固定能量学说或等级名称。 |
| `SRC-M3-IEP-YINYANG` | Robin R. Wang, “Yinyang (Yin-yang),” *Internet Encyclopedia of Philosophy*，[§§1–3](https://iep.utm.edu/yinyang/)；讨论阴阳用法的差异、互动、盈亏变化与和合过程，以及 qi 的关联。 | 哲学参考条目；支持词族语域和负向边界，不支持本书的阴阳意两关、顺序或医学诊断。 |
| `SRC-M3-FGS-FIVE-DECAYS` | Fo Guang Shan Institute of Humanistic Buddhism, 双语条目“**Five Signs of Decay**”，[entry 0004320](https://www.fgsihb.org/dictionary/search-result/0004320/?__locale=en)，含五大衰相、五小衰相的词条解释及词汇表出处。 | 直接支持词头 `五衰相现 / Five Signs of Decay`。词头不等于小说整词 `天人五衰` 的等级制度，也不支持本书每次劫难与传统症状一一对应。 |
| `N2E-DILA-NIRVANA` | Dharma Drum Institute of Liberal Arts, [DILA Buddhist glossaries 查询“涅槃”](https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E6%B6%85%E6%A7%83&utf8=%E2%9C%93)：Digital Dictionary of Buddhism 词条标出 Sanskrit `nirvāṇa`；鸠摩罗什《法华经》词汇表也用 `nirvāṇa`。 | 聚合多部词典/文本的检索页；这里只取词头层面的译名对应，不把跨学派解释合并成唯一教义，也不把小说的“涅”系列当成涅槃阶段。 |
| `N2E-DILA-KALPA` | [DILA Buddhist glossaries 查询“劫”](https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E5%8A%AB&utf8=%E2%9C%93)：所列《法华经》词汇表、Soothill–Hodous《A Dictionary of Chinese Buddhist Terms》及《Dictionary of Buddhist Studies》记录 `kalpa`、eon/world-age 与世界时段等用法。 | 多词典检索结果，不是统一教义定义。此处只作“劫 = kalpa”可能产生时间尺度误读的负控；不否认 `劫` 在其他上下文有其他含义。 |
| `N2E-ZUO-LEGGE` | James Legge, *The Ch’un Ts’ew with the Tso Chuen*, Duke Xuan, year 3；[University of Virginia IATH 文本](https://www2.iath.virginia.edu/saxon/servlet/SaxonServlet?chunk.id=d2.13&doc.lang=english&source=xwomen%2Ftexts%2Fchunqiu.xml&style=xwomen%2Fxsl%2Fdynaxml.xsl&toc.id=d2.13)。本段直接描述楚子问鼎的大小轻重。 | 早期专业汉学译文，可核对历史叙事的英文表达，不是本书用语或现代唯一规范。 |
| `N2E-ZUO-DURRANT-WILLIAMS` | Stephen Durrant、Wai-yee Li、David Schaberg 译 *Zuo Tradition / Zuozhuan*（University of Washington Press, 2016），[出版社书目](https://uwapress.uw.edu/book/9780295999159/zuo-tradition-zuozhuan/)；Nicholas Morrow Williams, “Chinese Characters and Poetics,” 2025，[pp.120–121](https://brill.com/display/book/9789004523562/BP000013.pdf)，以英语转述该问鼎段并注明 Durrant 等译本 pp.601–603。 | 出版社确认译者、双语校注本与专业出版背景；Williams 的公开章节支持“询问鼎的大小与重量”这一历史描述。本次未直接取得 Durrant 译本 pp.601–603，因此不将逐字措辞归给该译本。 |
| `N2E-ZHUQUE-VANGOETHEM` | Ellen Elza Melina Albert Van Goethem, “The Four Directional Animals in East Asia: A Comparative Analysis,” 同行评审书章，[Kyushu University 书目/摘要](https://kyushu-u.elsevierpure.com/en/publications/the-four-directional-animals-in-east-asia-a-comparative-analysis/)，2011，pp.201–216；摘要把中国的 `朱雀` 对应为 `Vermilion Bird`，并将其置于四方动物语境。 | 支持朱雀这一母名的专业英语对应；不支持小说的“四次觉醒”、虚实火转变或其战斗机制。 |

Pregadio 样页的精确字符串检索对 `Foundation Establishment`、`Elixir Formation`、`Spirit Transformation`、`Nascent Soul` 与 `Qi Condensation` 均无匹配；该负结果严格限于上述节选文件，不扩写成“整个专业文献中没有此词”。

## 词族结果与逐项交接

| 词族 | 项数 | N2结论与边界 |
|---|---:|---|
| `N2-F1-neidan-components` | 32 | 分开处理 qi/吐纳、筑基、结丹、元婴/婴变、化神及初中后期。专业资料提供构件、过程或意象对应；没有资料把本书一至七层写成同一历史内丹阶梯。 |
| `N2-F2-wending-historical-idiom` | 2 | 英文历史文本描写楚子问鼎大小轻重；此历史动作和政治暗示并非小说境阶的英文名称。 |
| `N2-F3-second-step-and-yinyang` | 14 | 阴阳哲学术语与佛教完整词 `涅槃 / nirvāṇa` 只提供受限根词背景。阴阳两意与碎涅三境的具体先后、门槛和修炼能力只由小说定本界定。 |
| `N2-F4-tianren-five-declines` | 7 | `Five Signs of Decay` 是传统词头的直接对应；书中次第衰劫和“五指”旧称是本书重构，不能倒灌成佛典症状列表。 |
| `N2-F5-ancient-deity-damage-and-tribulations` | 5 | 古神三损七劫另成一套；M2已撤骨劫/肉劫的传统劫名类比。本次 `kalpa` 证据只说明不可把长时段义自动投到肉/骨灾关。 |
| `N2-F6-late-ordeals-and-trials` | 8 | 劫、试炼、幻真/本我、魂三劫、十息枯神、天尊涅与九转业火按各自本地机制保留；`kalpa` 不作统一总译，涅字也不据形强接 Nirvana。 |
| `N2-F7-third-step-void-and-heaven-path` | 11 | `空玄` 在 Pregadio 内丹索引中确有同形术语 `Empty Mystery`，但不是此书境阶的直接对应；`涅槃`、`劫/kalpa` 仅完整词根对比。四境、空门和踏天路是本地路径。 |
| `N2-F8-fire-and-zhuque-awakening` | 2 | `朱雀 / Vermilion Bird` 有专业英语对照；本书朱雀四次觉醒、由实火至虚火的进阶不因此成为传统四方动物体系的属性。 |
| `N2-F9-other-local-systems` | 13 | 极境/始境、灵动假圆满、半神、十二叶、道境、幻婴/假神、四祖、神之始、化思如神、顺生顺死等，没有在本批所查专业英语来源中得到整词/整阶对应；按本书局部词汇交 N3 依上下文构形，不强造古典原型。 |

逐项映射含每个 `item_id`、中文定义摘要、实际锚点哈希、当前 M2 group/input/claim/source ID、N2 来源键、证据关系、实际适用范围、排除边界和关联表层形式。逐项无外部对应处仅说明“所查来源中无适用整词对应”，不宣称任何上游来源绝不存在。

## 旧专业来源与先前提案的核对

核对了现行 `sources.tsv` 中与本批实际相关的五条登记来源、`english-precedents.tsv` 中命中这94项的78行，以及 discovery-only `m3-core-english-precedents-v1.jsonl` 中本批10个精确对象记录。78行中的历史提案按各自来源与状态处理；没有source_id的排除提案不计作证据。`dossiers.tsv` 只按精确本批对象检查299条状态/范围元数据，没有把 superseded dossier 正文当成当前权威。未改写任何登记行、历史提案、旧 dossier 或其他任务稿。

- `ENPR-000081/000082` 把 `Foundation Establishment` 与 `Laying the Foundations` 标为直接 attested。Pregadio 样页检索无 `Foundation Establishment`；词典仅支持内丹语境中 foundation 与 Elixir 的邻接概念，SEP 描述的是更广的内丹实践。现稿将其降为过程类比，不作筑基整词或境阶直证。
- `ENPR-000083/000084` 把 `Elixir Formation` 与 `Golden-Elixir Formation` 标为直接 attested。原词典直接列 `Golden Elixir / 金丹`，而样页没有 `Elixir Formation`；金丹/金丹道不能自动等同本书的结丹门槛。因此只保留相关构件证据。
- `ENPR-000088`、`ENPR-000136` 的旧词族记录本身区分“未找到整阶”与分析类比；当前重核保留 `Spirit` 与 embryo 的构件/意象，不把它们扩成化神、婴变或元婴整词。
- `ENPR-000437/000438` 对问鼎挂接的“transcendents”“Cultivation of Reality”不适用；现有历史提案不作为支持。历史 Zuo 用例只提供“询问鼎的大小/重量”描述与典故背景。
- `ENPR-000729/000740` 的阴虚、阳实记录只能用作有界负控；IEP 的阴阳哲学条目不是医疗诊断词典，也不支持把本书门槛解释为病症或固定医学状态。
- `ENPR-001051/001052` 的“Five Signs of Decay of Devas”“Five Decays of Celestials”均不能由其整词记录自动视作直接对应：FGS 直接条目只显示 `五衰相现 / Five Signs of Decay`；SEP Religious Daoism 对 `five signs`、`decay`、`deva` 均无命中。当前本书义仍须按 M2 所选边界保留。

这些都是本批对旧提案的适用范围核正；不改源文件，也不把任何旧 ENPR 状态当作接受或最终术语。

## 供 N3 消费的限制

1. 按 [item-family-map.jsonl](item-family-map.jsonl) 的 item 与 form 精确关联逐项决策；尤其不要把第一步、第二步、第三步、天人五衰、古神劫序、局部境界和衍生称法并成一个宇宙等级表。
2. `Golden Elixir`、`qi/Breath`、`Essence/Breath/Spirit`、胚胎意象、`nirvāṇa`、`kalpa`、`Five Signs of Decay`、`Empty Mystery`、`Vermilion Bird` 各自证据资格不同，不能互相推导小说全词译法。
3. 旧源缺项或样页未命中不是“无上游来源”的证明。当前结论覆盖本稿逐项所列的专业来源及精确核对范围；项目接受的小型外部发现盲区仍成立。
4. 本稿不提供定稿候选，不批准大小写、连字符、造词、阶名、术语或同义表层形式；这些留给包 P 的完整命名比较、独立双语 C 与 A。
5. 本 job 只交 N2 专业英语对应研究和有限形式语境读取；未完成全书 N4 称名用法适配，也未执行任何正式装配、晋升或接受。
