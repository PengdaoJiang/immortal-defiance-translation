# 多对象 P 行对象关联范围筛查

状态：Luna/max 的机械筛查交付；不构成文学 P/C/A、接受或 M3 验收。未更改主选、候选、编号、英语表述或任何锁定输入。

本次执行身份取自本 job 的 stdout.jsonl 首条 thread.started：thread_id 01a12ad0-7d3b-7850-bd01-b0461e75bcb4。request.json 中 task_id 为空；owner_task_id 未用于代签。

## 锁定范围与复现

唯一基底为：

build/cli-construction/m3-effective-consumer-successor-20261011-ex/job-01/build/candidate-combination/

output-locks.json SHA-256：201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182。

主选输入：

- nomenclature/english-main-selections.tsv — SHA-256 CDFF0A8C181B4FE5B025963B6E240D185EA7236ABA5012BDFC8D87C290011068。
- materialization/english-main-selections-with-source-payloads.jsonl — SHA-256 574F2DAA804451DFCAF4232BEE439CC0A3CB781033D67B0C46ABD391AEF43E23。
- NOM-003296/003297 的 hold 边界另核 materialization/single-field-holds-for-P.jsonl — SHA-256 A1ED9ADF36DB197C4F9E5CA7E5965FAE906EAE1FBAABAF4CD73FC6F04BAF14CE。

有效输入及锁：

- W P：producer.md SHA-256 B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE；对应实际用法审阅副本 SHA-256 C4F6AFC44A94F82CDCBAD9AC9F37DE137ABEC9AFE9FC8DB787684464444F8A9B。
- AY P：producer.md SHA-256 0B7B4B91B6DCFDEFA6101F369B640BC3F27FB629CCC9A7051EA9CE80C83BF78A；对应实际用法审阅副本 SHA-256 9813975B54B41A99C2FBDC2578C98B85138F849507C3A2F9B365471A15D68304。
- 有效 A：data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md SHA-256 4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93；锁定副本为 evidence/streams/EN04/evidence/places/data__nomenclature__batches__attempts__M3-places-20261011-delegated-final__adjudication.md。各相关对象的 payload 均记录“采用锁定有效P选择与全部局部限制；见adjudication.md A01–A05/A10”，并保存其锁定 C 意见和行内定位。

## 筛选方法与覆盖

逐行核对 3,355 条 TSV 主选及 3,355 条 JSONL payload；两者 item_id 集合完全一致。扫描没有按 standard_owner_id 筛选：全量含 2,119 个有 owner 项、1,236 个空 owner 项。范围内 300 条带锁定 Markdown 表行的 producer payload 记录对应 288 个 P 行定位；按精确 source path、line、SHA 分组后，得到 10 个同一 P 行列出多个 NOM 的组，共 20 个对象位置，其中 5 个已有 owner、15 个为空 owner。

每个候选组都用 payload 的 producer_record_verbatim 读取对象列和英语字段，按 P 行顺序对应对象和值；对这 10 个 P 行，又在有效副本中逐行核实原文与 payload 完全一致。对象标识和行定位优先于“字符串在整行出现”的布尔值。selected_value_exactly_present_in_locked_P_record=true 只证明串在整行出现，不证明它属于当前 item。

## 全部命中组

以下每组对象和值按 P 行原顺序列出。完整 P 原行、各 item 的实值、owner、主选状态、条件字段、C/A 定位与锁均保存在 shared-producer-row-groups.jsonl。

| 锁定 P 定位 | P 行对象及其对应值 | 当前主选（同序） | 筛查处置 |
|---|---|---|---|
| AY P:39 | NOM-000883 风妖郡 — Wind Yao Commandery；NOM-003078 木妖郡 — Wood Yao Commandery | Wind Yao Commandery；Wind Yao Commandery | NOM-003078 明确对象字段错接 |
| AY P:41 | NOM-003079 第五座仙府 — the fifth immortal abode；NOM-003081 第四座仙府 — the fourth immortal abode | the fifth immortal abode；the fifth immortal abode | NOM-003081 明确对象字段错接 |
| AY P:52 | NOM-003083 云妖郡 — Cloud Yao Commandery；NOM-003084 云妖塔 — Cloud Yao Tower | Cloud Yao Commandery；Cloud Yao Commandery | NOM-003084 明确对象字段错接 |
| AY P:91 | NOM-002565 金关 — the Metal Trial；NOM-002566 土关 — the Earth Trial | the Metal Trial；the Metal Trial | NOM-002566 明确对象字段错接 |
| AY P:299 | NOM-003290 苏山 — Mount Su；NOM-003289 苏山寺 — Mount Su Temple | Mount Su；Mount Su | NOM-003289 明确对象字段错接 |
| AY P:300 | NOM-003296 吴国 — Wu / the state of Wu；NOM-003297 孙国 — Sun / the state of Sun | 两项 english_main 均为空 | NOM-003297 处于 held；其 raw_selected_expression 错沿首项 Wu / the state of Wu |
| W P:31 | NOM-002036 后山 — the Rear Mountain；NOM-002792 恒岳派后山 — the Hengyue Sect's Rear Mountain | the Rear Mountain；the Rear Mountain | NOM-002792 保留既有 P/C/A 对短式范围的判断 |
| W P:437 | NOM-001673 罗天北域 — Luotian's Northern Region；NOM-001674 罗天南域 — Luotian's Southern Region | Luotian's Northern Region；Luotian's Northern Region | NOM-001674 明确对象字段错接 |
| W P:438 | NOM-000689 帝山 — Dishan；NOM-000690 帝山国 — the Dishan Empire | Dishan；Dishan | NOM-000690 保留既有 P/C/A 对长短式及主选范围的判断 |
| W P:451 | NOM-000713 横云峰 — Cloudspan Peak；NOM-000716 横云山 — Mount Cloudspan | Cloudspan Peak；Cloudspan Peak | NOM-000716 保留既有 P/C/A 对同山关系和名称范围的判断 |

汇总：9 个非空 english_main 与同对象 P 顺序值不同；其中 6 个对象对应没有文本歧义，3 个需回到有效 P/C/A 的既裁关系与用法条件。另有 1 个 held 对象的原始表达字段错接，但其 english_main 为空，不能把它记成已采用 canonical。上述 9 个非空冲突值均等于该 P 行第一项的英语值。没有仅凭同一 source row、相同英文或跨引对象就合并 NOM 的结论。

### 明确的对象字段错接

- NOM-003078：P 行以 Wind/Wood 区分风妖郡与木妖郡，候选木妖郡主选仍为 Wind Yao Commandery。
- NOM-001674：P 行以 Northern/Southern 区分罗天北域与南域，候选南域主选仍为 Luotian's Northern Region。
- NOM-002566：P 行明确金关为 Metal Trial、土关为 Earth Trial，候选土关主选仍为 the Metal Trial。
- NOM-003081：P 行序数为第五/第四，候选第四座主选仍为 the fifth immortal abode。
- NOM-003084：P 行类别为 Commandery/Tower，候选云妖塔主选仍为 Cloud Yao Commandery；AY C 的 7049–7054 汇总也明确区分 Commandery、Tower 与 capital（use-review.md:55）。
- NOM-003289：P 行和说明明确山、寺两类分明，候选苏山寺主选仍为 Mount Su；AY C 记载“Mount Su Temple钟源、Mount Su墓地分”（use-review.md:345）。

这些是锁定行中对象和值的机械对应差异；报告不替代文学链判定最终应安装的字段。

### 保留既有 P/C/A 判断的三项

以下三项记录有 P 行值差异，但现有 C 同时保留短式、长式或同一山体关系，因此本筛查不将候选值直接判为新的英语选择错误。报告保留完整相关原行、C 局部文本、A 处置及锁，供既有文学链按原责任判断。

三项共同适用的有效 A 原文定位与文本：A01 line 26 说明采用有效 P 主选及当地长短式边界：“逐项索引覆盖369项和55 forms；我采用其中有效P的主选、当地长短式和未选比较的边界。State/City/Village/Peak/Planet/Star Domain/Province/Commandery提供了有用的层级辨认，介词和所有格能顺接叙事。拼音专根不是待机械拆译的姓氏；确认的家姓宅第则保Li/Wang/Teng等姓形。Chu/Qin及the state of…可保修真政域，Qin不补成Great Qin，国家等级的变化不迫使改成现实王朝名。” A03 line 42：“藏经阁、通天塔、杏花村、两处天山、早晚血星及周武大陆的同形，不足证明同址。同英语可共享名称或类型而分实例；对血星等未证同体处保未决，不添加迁移史。桑园、凤凰村、凤凰城的关联保持当前证据限度。FORM460/461咒符星、符文星不能因现表parent就认证为朱雀的确定全局别名。” 相关 item payload 对应的 A_disposition 原文均为“采用锁定有效P选择与全部局部限制；见adjudication.md A01–A05/A10”；C_opinion_locked 原文均为“支持有效P；G1–G8及原稿实际例外全部适用”。

#### NOM-000690：Dishan / the Dishan Empire

P W:438 原行：

| NOM-000689 帝山；NOM-000690 帝山国 | Dishan；the Dishan Empire | 按现行M2整体国名省称/长称，不把山字作地貌中心；同一冉云凡俗帝国非后出实体帝山；Dishan两音节清楚；in/the capital of；政域叙事；Imperial Mountain Empire可传图像但会把未释整名过分解析为山制王朝，当前保Dishan；Empire由三帝国上下文支持，不使每个国都帝国化。 |

C W 实际用法审阅副本 SHA C4F6AFC44A94F82CDCBAD9AC9F37DE137ABEC9AFE9FC8DB787684464444F8A9B，line 592：

| 4763–4764,4766,4768–4781三国 | Dishan／the Dishan Empire，Great Qin，必要第三国接口Dustcloud／the Dustcloud Empire；天行教派占据/信众与TianxingEmpire建国分开；4775原国灭、新国取代，4778旧国事件仍旧名；4780天行国实际短形不强每次补帝字，联盟约定为三国盟约非Alliance Star Domain。 |

A 主文 A01 line 26 说明采用有效 P 的主选与当地长短式边界；payload 对该对象记录有效 A 采用锁定 P 与全部局部限制。机械筛查可确认候选 Dishan 对不上该行第二格，但 C 同时记录短式和长式实际用法；是否能将短式用作 NOM-000690 的主选仍属原链判断。

#### NOM-000716：Cloudspan Peak / Mount Cloudspan

P W:451 原行：

| NOM-000713 横云峰；NOM-000716 横云山 | Cloudspan Peak；Mount Cloudspan | 横云的横亘云际图像保，不加会移动的云机制；同一青灵最高山，峰/山按表层；Cloudspan两音节有形象且与Cloud Sea可辨；on/at the foot of；山居地标；Hengyun保声可备但当前无姓氏人名约束，Cloud-Crossing更像行路动作，取Cloudspan；横云山峰即Cloudspan Peak，不立第三山。 |

C W 实际用法审阅副本 SHA C4F6AFC44A94F82CDCBAD9AC9F37DE137ABEC9AFE9FC8DB787684464444F8A9B，line 615：

| 4991–5008南域/青灵/横云 | wildlands是南域部分，废弃星仍有凡国与家族；Cloudspan Peak/Mount Cloudspan同山，旧张家住地到王林入住按时序；看见荒星想朱雀是感觉相似非两星同体；万里禁圈不说山体万里宽。 |

同一 C 文件 line 709 又记 5845 横云峰/横云上为 Cloudspan Peak / on Cloudspan，同山。A 主文 A03 lines 40–42 明确：同形不足证明同址，同英语可共享名称或类型而分实例。payload 对 NOM-000716 记录 A 采用锁定 P 选择与全部局部限制。故本筛查仅列出 NOM-000716 主选与第二格不同；不自行决定同山关联是否允许该项主选复用 Cloudspan Peak。

#### NOM-002792：Rear Mountain / the Hengyue Sect's Rear Mountain

P W:31 原行：

| NOM-002036 后山；NOM-002792 恒岳派后山 | the Rear Mountain；the Hengyue Sect's Rear Mountain | 保留故意命名的山及后；另辟空间，35P16自释并非山背；Rear Mountain可与behind Mount Hengyue形成清楚反定义；带领属仅实际所属；作为地名大写，非通用方向；不提前释成Hidden Realm。两中文active记录照存，英语共享词根，不擅并owner。 |

C W 实际用法审阅副本 SHA C4F6AFC44A94F82CDCBAD9AC9F37DE137ABEC9AFE9FC8DB787684464444F8A9B，line 24：

| 2036/2792：the Rear Mountain | 27,60,66–69,71,73,74,91,92,101,127–130 | 69/130全式 the Hengyue Sect's Rear Mountain；其他当地短式仍同地。66题名 The Rear Mountain。69最小反定义：called the Rear Mountain, though it is not actually behind Mount Hengyue。127–130原恒岳派/玄道宗弟子争名额，地已易主而回忆全名不改写为玄道后山。 |

该 C 文件 line 227 还记录 1797–1799 等用 the Rear Mountain at the Xuan Dao Sect 及已明短式 the Rear Mountain，并用 1530 的闭关地点补充 225 的关系。A 主文 A01 line 26 采用当地长短式边界，相关 item disposition 采用有效 P 与全部局部限制。机械筛查不据此决定短式是否可作为 NOM-002792 的主选；只保留 P/C/A 的对象顺序差异和实际短式条件。

## 交付物与边界

- shared-producer-row-groups.jsonl：10 组完整 P 原行、20 个对象的 P 顺序值、当前主选/原始表达、owner 与状态、逐项 C/A 处置、P/C/A 锁。
- screen-metrics.json：全量覆盖、所有输入哈希、命中数、身份与限制。
- reproduce_association_screen.py：只读指定锁定基底；验证锁、payload 与每条 P 原行，再在本 job/build 写出上面两个机器可读文件。可从 job 目录执行：py build/reproduce_association_screen.py。

筛查没有重放单对象 P 行，也没有把未检查的其他异常类型称作全通过；没有新增研究、候选改动或接受关卡。
