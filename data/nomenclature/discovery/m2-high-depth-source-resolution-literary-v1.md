# M2 高深度中文源流补证：典故、度量与纪时 v1

- 输入审计：`m2-high-depth-source-gap-v1.jsonl`
- 输入 SHA-256：`A4ECCE3DA683904B4CACE036FC836185A6812298289CAA7D32C595E08E802ABD`
- 访问日：2026-08-10
- 记录数：47
- 结论：42 项 `qualified`，5 项 `downgrade`，0 项 `still-blocked`
- 语言边界：仅处理中文原文、本书中文语义与中文权威来源；未研究、引入或借用任何既有英文译法。
- ID 边界：`item_id` 是旧 global 快照的父引用。新 global 若拆同形义，必须以旧 ID＋独立锚点＋本记录 `semantic_sense` 重绑，不得按字形唯一匹配。

## 文学裁决

本批不是把章题逐个查成语词典。裁决先读本书中的实际作用，再决定上游证据能证明到哪里：

- `太极`只是两颗紫星旋转形态的文化比喻，不是本书术法。
- `朝生夕死`同时触发短生旧义与“朝闻道，夕死可矣”；`闻道者，朝生夕死`则是本书有意改句，不能被校回《论语》原文。
- `尘归尘、土归土`只以中文和合本措辞作为中文文本层互文线索；其外语上游与英文生态位留到N2以后。
- `每临大事有静气`依《楹联丛话全编》的实载，记作“近人集《兰亭序》字作楹帖”；不采用流行但未由该原典支持的翁同龢归属。
- `只手遮天`在正文被重新字面化为一只手遮天，不能套用“一手遮天”的政治蒙蔽义。
- `九宫八卦`是章题并列壳：正文明确先“九宫”、后“八卦”，两个底层概念必须分立。
- `落叶寻根`把“落叶归根”的自动归返改成主动寻根，正对应故土变貌后的文学姿态。

## 降C的五项

| 整词 | 有限结论 | 构件证据的使用边界 |
|---|---|---|
| 紫气西来 | 本书将“紫气东来”作方向倒置；未锁定与本书相关的既有固定典故链 | 只旁注“紫气东来”，不声称整词首创或绝对无前例 |
| 伤人者，人恒伤之 | 仿拟孟子“X人者，人恒X之”句式并反转为报复命题 | 《孟子》只证句式骨架，不是整句出处 |
| 只手遮天 | 近形成语被宇宙场景字面化 | “一手遮天”只作近形反证，禁止自动套用政治义 |
| 九宫八卦 | 章题并列壳，不是一个吞并下层结构的单概念 | “九宫”“八卦”各自建B层上游项 |
| 落叶寻根 | “落叶归根”与主动“寻根”的作者性改造 | 近形词条不升级为整词出处 |

## 首锚与结构修正

| 项 | 旧发现层问题 | 正式消费动作 |
|---|---|---|
| 里 | `SU-000001-P0051`“十里八乡”是地域惯语，不是长度计量 | measure sense 改绑 `SU-000058-P0008`“距离此地上万里外” |
| 刻 | `SU-000002-P0029`“落地的一刻”是瞬间义，不是时制 | measure sense 改绑 `SU-000080-P0033`“不到一刻钟的路程” |
| 九宫八卦 | 旧整词遮蔽正文先九宫、后八卦的序列 | 外壳降C；确保九宫、八卦独立B项及各自正文锚 |
| 两 | 早期“一两声”是约数而非重量 | 只从 `SU-000236-P0039` 等真实重量语境召回 |

## 逐项结果

| resolution_id | 中文形式 | 当前kind | disposition | 建议 | 精确来源／locator |
|---|---|---|---|---|---|
| M2HDSR-LIT-0001 | 相忘于江湖 | allusion | qualified | B；中文上游可资格化 | SRC-CTEXT-CLASSICS · 《庄子·大宗师》“泉涸，鱼相与处于陆……”段（含“相忘于江湖”） |
| M2HDSR-LIT-0002 | 里 | measure | qualified | B；量距首锚改SU-000058-P0008 | SRC-MOE-REVISED · 词目「里」释义5 |
| M2HDSR-LIT-0003 | 刻 | measure | qualified | B；时制首锚改SU-000080-P0033 | SRC-MOE-REVISED · 词目「刻」读音kè名词释义1—2 |
| M2HDSR-LIT-0004 | 丈 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「丈」名词释义1 |
| M2HDSR-LIT-0005 | 时辰 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「时辰」释义1—2 |
| M2HDSR-LIT-0006 | 尺 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「尺」读音chǐ名词释义1 |
| M2HDSR-LIT-0007 | 炷香 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「一炷香」释义1—2 |
| M2HDSR-LIT-0008 | 息 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「息」名词释义1、动词释义1 |
| M2HDSR-LIT-0009 | 寸 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「寸」名词释义1 |
| M2HDSR-LIT-0010 | 血光之灾 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「血光之灾」释义及书证 |
| M2HDSR-LIT-0011 | 甲子 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「甲子」释义1 |
| M2HDSR-LIT-0012 | 两 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「两」名词释义1(1) |
| M2HDSR-LIT-0013 | 太极 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「太极」释义 |
| M2HDSR-LIT-0014 | 斤 | measure | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「斤」名词释义2 |
| M2HDSR-LIT-0015 | 朝生夕死 | allusion | qualified | B；中文上游可资格化 | SRC-CTEXT-CLASSICS · 《毛诗正义》卷七·七之三，“蜉蝣”疏第9行（含“朝生夕死”）<br>SRC-MOE-REVISED · 词目「朝闻道，夕死可矣」释义及《论语·里仁》书证 |
| M2HDSR-LIT-0016 | 闻道者，朝生夕死 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「朝闻道，夕死可矣」释义及《论语·里仁》书证 |
| M2HDSR-LIT-0017 | 鸠占鹊巢 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「鸠占鹊巢」释义及书证 |
| M2HDSR-LIT-0018 | 道不同 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「道不同，不相为谋」释义及《论语·卫灵公》书证 |
| M2HDSR-LIT-0019 | 紫气东来 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「紫气东来」释义及老子过关相关书证 |
| M2HDSR-LIT-0020 | 扭转乾坤 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「扭转乾坤」释义 |
| M2HDSR-LIT-0021 | 灯火阑珊 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「灯火阑珊」释义及辛弃疾〈青玉案·元夕〉书证 |
| M2HDSR-LIT-0022 | 一鸣惊人 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「一鸣惊人」释义及典故书证 |
| M2HDSR-LIT-0023 | 尘归尘、土归土 | allusion | qualified | B；中文上游可资格化 | SRC-YOUVERSION-CUV · 《创世记》3:19，新标点和合本（神版） |
| M2HDSR-LIT-0024 | 彭祖 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「彭祖」释义 |
| M2HDSR-LIT-0025 | 风声鹤唳草木皆兵 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「风声鹤唳」释义及《晋书·谢玄传》书证<br>SRC-MOE-REVISED · 词目「草木皆兵」释义及相关书证 |
| M2HDSR-LIT-0026 | 牧童遥指杏花村 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「杏花村」释义及杜牧〈清明〉“牧童遥指杏花村”书证 |
| M2HDSR-LIT-0027 | 大漠孤烟 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「孤」形容词释义2书证：王维〈使至塞上〉“大漠孤烟直” |
| M2HDSR-LIT-0028 | 紫气西来 | allusion | downgrade | C；作者性改造 | SRC-MOE-REVISED · 词目「紫气东来」释义及书证 |
| M2HDSR-LIT-0029 | 每临大事有静气 | allusion | qualified | B；中文上游可资格化 | SRC-CTEXT-CLASSICS · 《楹联丛话全编·楹联丛话格言》第41段 |
| M2HDSR-LIT-0030 | 伤人者，人恒伤之 | allusion | downgrade | C；作者性改造 | SRC-CTEXT-CLASSICS · 《孟子·离娄下》第56节 |
| M2HDSR-LIT-0031 | 回眸一笑 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「回眸一笑」释义及白居易〈长恨歌〉书证 |
| M2HDSR-LIT-0032 | 道经 | scripture-or-text | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「道经」释义1—2 |
| M2HDSR-LIT-0033 | 虽千万人吾往矣 | allusion | qualified | B；中文上游可资格化 | SRC-CTEXT-CLASSICS · 《孟子·公孙丑上》“自反而缩……虽千万人，吾往矣”段 |
| M2HDSR-LIT-0034 | 只手遮天 | allusion | downgrade | C；作者性改造 | SRC-MOE-REVISED · 词目「一手遮天」释义及书证 |
| M2HDSR-LIT-0035 | 九宫八卦 | allusion | downgrade | C外壳；九宫／八卦分立B | SRC-MOE-REVISED · 词目「九宫」释义3<br>SRC-MOE-REVISED · 词目「八卦」释义1 |
| M2HDSR-LIT-0036 | 惊弓之鸟 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「惊弓之鸟」释义及典故书证 |
| M2HDSR-LIT-0037 | 浮生若梦 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「浮生若梦」释义及《庄子》、李白相关书证 |
| M2HDSR-LIT-0038 | 螳螂捕蝉 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「螳螂捕蝉，黄雀在后」释义及书证 |
| M2HDSR-LIT-0039 | 老冉冉其将至兮 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「冉冉」相关释义及屈原《离骚》“老冉冉其将至兮”书证 |
| M2HDSR-LIT-0040 | 螳臂挡车 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「螳臂当车」释义及书证 |
| M2HDSR-LIT-0041 | 落叶寻根 | allusion | downgrade | C；作者性改造 | SRC-MOE-REVISED · 词目「落叶归根」释义及书证 |
| M2HDSR-LIT-0042 | 纪元 | time-expression | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「纪元」释义1—2 |
| M2HDSR-LIT-0043 | 隔墙有耳 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「隔墙有耳」释义及书证 |
| M2HDSR-LIT-0044 | 金蝉脱壳 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「金蝉脱壳」释义及书证 |
| M2HDSR-LIT-0045 | 瞒天过海 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「瞒天过海」释义及书证 |
| M2HDSR-LIT-0046 | 蓦然回首 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「蓦然」释义及辛弃疾〈青玉案·元夕〉“蓦然回首”书证 |
| M2HDSR-LIT-0047 | 冲冠一怒 | allusion | qualified | B；中文上游可资格化 | SRC-MOE-REVISED · 词目「红颜」书证：吴伟业〈圆圆曲〉“恸哭六军俱缟素，冲冠一怒为红颜”<br>SRC-MOE-REVISED · 词目「冲冠」释义及书证 |

## 新来源注册建议

本批只有中文和合本页面需要新增 registry row；其余使用已登记的 `SRC-MOE-REVISED` 与 `SRC-CTEXT-CLASSICS`。

| 字段 | 建议值 |
|---|---|
| source_id | SRC-YOUVERSION-CUV |
| tier | primary-source |
| language | zh |
| source_kind | scripture-edition（需先扩展受控枚举） |
| authority_level | primary |
| title | 《圣经》和合本·创世记 |
| publisher_or_owner | YouVersion（经文版本标注：新标点和合本，神版） |
| locator | https://www.bible.com/zh-TW/bible/46/GEN.3.19.CUNP-%E7%A5%9E |
| accessed_at | 2026-08-10 |
| allowed_use | 中文译经传统中的固定意象与措辞核对；仅作N1中文文本层上游线索 |
| notes | 本书整句不是该节逐字引文；不用于提前研究英文或原文语源，N2另行处理外语上游。 |

注册前置治理：在 `RESEARCH_SOURCE_KINDS` 新增 `scripture-edition`，并允许 `primary-source + scripture-edition + primary`。这是中文译本具体经文版本的一手文本证据；既不是 `classical-text`，也不应误称 `critical-edition`。本发现层只提出扩展，不直接修改来源合同或正式 registry。

## 证据边界

- `qualified` 表示所列具体页足以支持记录中的有限中文上游 claim，不表示来源解释了本书全部意义。
- 每条 `qualified_sources`／`component_sources` 均显式携带受控 `claim_type`：原典或原句互文用 `allusion`，辞书义项用 `established-sense`，彭祖的具体传统人物史义用 `historical-sense`；不得再由正式脚本统一误写为 `historical-sense`。
- `downgrade` 的 `qualified_sources` 必为空；`component_sources` 只证明构件、近形或仿拟骨架。
- 度量项只核定单位身份和制度差异；除“甲子”的六十年周期外，不把现代换算强加给架空世界。
- 本批没有用检索摘要结案，也不作“最早出现”“作者首创”“绝对无源”之类穷尽性断言。
- 生成前断言已核：47个唯一resolution ID、47个唯一旧item ID、42/5/0 disposition、URL/locator/访问日完整、降C项无item-level qualified source。
