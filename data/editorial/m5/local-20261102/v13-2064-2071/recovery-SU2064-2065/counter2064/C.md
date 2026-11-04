# SU-002064 恢复稿：独立新 C

2026-11-04 UTC。实际反审任务 `/root/review_unit_2064`，与新继承 P `/root/inherit_unit_2064` 不同。范围为本单元完整62段、章题、完整源疑注、原稿至继承稿的真实差分及必要相邻接口。本件仅为**未冻结临时 C**；不判单元/卷/M5 accepted，不启动 M6/M7，不写正式仓、状态、命名表、收据或远程。根仍是唯一正式接收与写入者。

## 结论先行

1. **没有找到可直接继承的本单元旧 C。** 此次是真实的新 C，不补签旧作者或旧审者。恢复 selfchecked 稿应保原字节；旧身份仍按真实证据归属，不由本次继承改成新 P 的全文初译。
2. **支持 P53/P55/P57 的 New Immortal Realm 和 P54 的 Four Great Star Domains of the Inner Realm 四处修复。** 完整称名与当地省称分别处理，不能从本次推出全书字符串替换。
3. **提出一处实质窄修：P40 的 so long that 给灵魂不存新增时间导致的因果。** 需 P 处理并交后继字节；不要求重译其余61段。
4. **P12、P23 的完整英语＋原注可有界采用。** 中文异常仍未消歧；本 C 不校字，不把保留的竞争读法说成英语已全部表达。P23 的 main road 有词义根据，但不是已证作者本意。
5. **赤魂教的局部命名仍待共享 A 与领域回流。** 本 C 推荐保留 Chihun Sect，理由、代价和只限 SU2064-P61／SU2065-P8、P19 的接口见下；它尚不是全局 canonical。三处需一个一致的裁定，不以相邻两份 P 相互背书。

## 输入身份、恢复边界和实际阅读

本 C 阅读的新候选是 `m5-inherit-su2064-p/SU-002064.json`，20712 bytes，SHA-256 **C87C9350B943FEAC92BC7D0DE1BA3344681C507855BA3B4A4C8665706C220B3B**。完整新 P 为同目录 `P.md`，SHA **0158134611605AEC7E8C116246FF16D9FE900A73A3DF4B35A21D1CD9B24F2AB7**；已完整读 delta、naming-return、lexical-evidence、verification 和交接身份清单。准确读时输入见 `input-identities.json`，不是形式冻结。

恢复原稿为 `recovered-wip/recovery-candidates/workspace/v13-2064-2071-resumed/SU-002064.selfchecked-working.json`，SHA **B78187FF3EC4E909007C914D996DBAD81532389E30DA49DB80169319DBCA9261**。恢复目录的文件列举、当前 `data/editorial/m5/local-20261102/v13-2064-2071/` 及 recovered-wip/recovery-incoming 的本单元文件名检索，没有找到 SU2064 旧 C/A 或顶层 note 指向的旧 production-SU2064.md。这是有界恢复检查，不是对所有历史位置不存在的证明；没有全局按 hash 追索。原工作线 `/root/resume_1307_1314_drafts` 只是根传达的身份线索，本 C 未在恢复原件中发现其签名，故不认证或重署该旧责任。

实读工作如下：

- AGENTS、M5 生产合同、风格指南、品味档案、translation-unit schema、治理收据合同。M6/M7能力描述不构成本任务授权。
- 完整逐段对照62段当前 critical 中文和62段新候选英语，包括 P12、P23 **完整 notes**，然后另一次从章题至 P62 连读全英文。四处命名修复也在 P49–62 完整场景中重读。过长资料输出的截断不计已读；相关缺段随后单独补齐。
- 完整读 first-working→selfchecked 的 P3/P18/P38/P62 四处实际差分：保婚酒归周佚青霜、去掉无据 beyond heaven and earth、改回对遗忘的容许而非指令、将屠星威胁明确为杀星上人。这四项均支持继承，未退回较早稿。
- 必要前接 SU2063-P52–68：青霖的家庭选择、王林远望及与红蝶并置。必要后接 SU2065-P1–8、P14–21：南云子元神存留、群修回应、青年与红雾长者分开、赤魂子身份与创教后来才明示。
- TP4 `docs/research/translation-preparation/tp4-reserve-review-source-first.md` 的完整 H08-p1；TP3 `tp3-b065-blind.md` 的 B065-O13/O14/O15 各至下一同级标题。它们是继承的中文观察/实验材料，不冒作已经反审此英语稿。
- 当前 items/实体/术语/形式中的本章实际根及相关行；关键地名完整选择与限制另见下面。普通根未出现新的实质冲突，直接继承，不重开全 M3。

源提取 `SU-002064-source.json` SHA **C9C20AEEB5C0CAB359A1F5B3A56AC8F4D6B44032C3278CC7E00A0FDE75A5C464** 的 unit 和62个段对象与正式保留的 `data/source/history/source-units-8E0A7047DCB2.jsonl`、`paragraphs-BFB1F7BD9B4C.jsonl` 一一全等。标准管线 sha256_text 对题头和62段 LF 拼接，重算源 hash 为 **2D6A2A0A468F67FDF06E4F3ABBCF70C086AF68241AF55A00FCF657E68DA7A4BC**，与候选一致。P12 critical 的模样已消费既有 PATCH-GLOBAL-0002，不把题头 patch_ids 空值误读成全章无 patch。

## C01：P40 必须去掉新增因果

源文：`对于一个死去那么久，甚至连灵魂都不存在的人，将其复活，王林做不到，只是，他没有去告诉清水，若一个人连希望都没有，或许就只剩下了绝望。`

现英文首句：`Wang Lin could not bring back someone who had been dead so long that even her soul no longer existed.`

“死去那么久”与“甚至连灵魂都不存在”叠加困难，源句没有说**因为死得太久，灵魂才消失**。英语 so…that 正常读法却把后者作为前者结果。新 P 已保王林能力有限、没有说出口、或许只余绝望等主要边界，但对这一局部因果没有给出理由。TP4 原观察亦作“死去很久且连魂也无”，支持分列而非因果。

建议完整后继段（建议而非已改稿）：

`Wang Lin could not bring back someone who had been dead for so long and whose very soul no longer existed. But he did not tell Qingshui. If a person no longer had even hope, perhaps despair was all that remained.`

这保原困难、灵魂全无和 even 的加强，同时不另解释消魂机制。用 her 或 someone/whose 都能在 P39 含烟之后清楚回指；本 C 不强制抹去女性代词。另一可取路线是用逗号插入 `someone long dead, whose soul no longer even existed`，但长短偏好不是本项要求。要求仅为撤去新增因果，其他两句原样保留。P39 的 perhaps→must 是清水希望加固，P40 是王林的当下能力边界，二者不能改成世界永恒不可能或王林当面劝告。

## C02：P12 完整源疑联合

现正文完整动作链已在全章对读：王林先抬右手一指，牛魂痛颤，符文在表面闪现、似扎根；细线从符文生出，在虚幻魂体内连接，形成心脏形球体。接 P13 跳动、P14 核心、P15 第二指碎外符并使内心缩小、P16 飞出并被捏碎。英语没有把洲土还原成牛肉身，也没有把真心脏挖走。

原完整 note：`The source writes 连接子一起. The English takes the threads as joining together; the character 子 is unresolved, not assigned a separate child, seed, or component. The Chinese has not been corrected.`

支持 `joined together`＋此整注。源“连接…一起”和随后的单一球体足以支持连接合成；子不被偷偷变成一个孩子、种子或技术部件，是明确披露的不可逐字确定部分。整注承担的是未发出字的损失，不是用注撤销正文另造的事件。`connected to one another` 是同义可行竞争，不能解决子，因此无必要仅换同义词。不同意把本项写成子必为在或批准校成在。无需为这一个字新增正文脚注标记；编辑证据必须完整保留。

## C03：P23 完整源疑联合

正文 `began to climb along the damaged main road` 保破损、循路、上行；后句保很慢、似要记住一草一木及入雾。P24再明确山路、顶峰与七道宗门殿，P20–25是同一入山过程，没有证据支持另造一条平地公路或换路事件。

原完整 note：`The source has 上路, with an attested sense of 'main road'; the next paragraph has 山路 ('mountain path'). The English keeps the former reading here. A mountain-path reading fits the scene strongly, but the Chinese has not been emended.`

本 C 于2026-11-04实际打开[教育部《重編國語辭典修訂本》“上路”](https://dict.revised.moe.edu.tw/dictView.jsp?ID=131996&la=0&powerMode=0)，第三义确为“大路”。这验证词义可成立，不验证小说作者有意用古义，也不证明《滕王阁序》借源。P 的词证使用限度准确。

**支持现正文＋整注作为有界未决读法，不据词典消歧。** `mountain path`在场景中很强，却会在此直接选山字解释；`road`可减少 main 的主要道路属性，但也放弃当前可成立的上路词义，对传承有效草稿不构成必须更动。main road与山上通往山门的路并非事实冲突，英语也没有说它宽阔、车行、唯一或地区干道。其代价确为将“主要”性质显化，note必须保“山路竞争强、中文未改”，而不能缩成“上路即大路，已解决”。本 C 不认正文同时表达两读，也不把未决移交用户做校勘。

## C04：四处地名修复及其边界

实际读了 `M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` 的洞府界完整条、重划内外完整覆盖条、新仙界完整小节及结尾回乡完整小节；当前 PLACES `m5-three-existing-20261022.producer.reading.json` document/item_records/149、150及其指向的 `M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json` 两完整 record；当前相应 counter-review 的 item_reviews/149、150和 adjudication 的 item_adjudications/149、150；完整旧 `M3-places-20261011-delegated-final/adjudication.md`。当前 C/A明确为未变旧判断继承，不冒称这些旧任务读了本次恢复稿。

- **P53/P55/P57**：完整“新仙界”确为 NOM-001266/ENT-0589，采用 New Immortal Realm。现短称 P54/P56/P60/P62 的 Immortal Realm依2064–69明确当地回指保留，不全扩为新仙界，也不转仙罡大陆或风仙界。
- **P54**：完整“界内四大星域”为 NOM-003054/ENT-1434。旧地名 A02明确采用 the Four Great Star Domains of the Inner Realm，当前表相同；支持此次 full name 替代 four great starfields。保持迁民、战争幸存、亲见者和并战少数三层，不把四域与四大仙界混同。
- **P19/P27–29/P35–36/P41/P43–44/P46/P49/P51/P55及题名**：Abode World指整座洞府世界，关口/七道宗/其中地理并不等于全仙罡。P50 Inner/Outer对在洞府内，不能据新界遇袭反写为前段外军已破壁成功。
- **P5–18**：Celestial Bull与Celestial Bull Province分本兽/魂与地方，旧 A04明确容许解魂而洲仍在。P8已有肉身不能收回，英语不违背它。天牛不是昆虫、普通阉牛或新增人物。

其余 Wang Lin、Qingshui、Li Qianmei、Zhou Yi、Qingshuang、Situ Nan、Haizi、Hanyan、Thirteen、Mu Bingmei、Dao Venerable Lanmeng、Nanyunzi及两宗一门等现有准确根没有发现冲突。Thirteen明确是一个人；original spirit不与soul、physical body随便合并。`Immortal Ancestor`在P7是同一封印者的本场祖称；另实读当前正式SU1816生产说明的祖称限制，不把1662 Ancient Ancestor或1816两个局部joint的A冒作仙祖全局许可，也不从复合术名自动拆出批准新title。本处连续源已明确同一仙祖/封印回忆，支持已有局部描述性称述，不新增所有同形者的全球身份断言。

## C05：赤魂教共享接口的独立比较

准确读 `m5-inherit-su2064-p/naming-return.json` 全件与 `m5-redo-su2065/naming-and-source-returns.json` N01全条，后者 SHA **C9DCFD0FBE3E938605DDEA3E0D1981773FFC8AE56FFE20D21CE642BE38768364**。这是 P提案输入，不是2065已审结论。本 C未以其他C的结果替代自己的比较。

当前 items/entities/terms/forms/aliases 的赤魂教 exact match均为0。`M3-persons-20261007-complete/inherited-decisions.md` NOM1236整行及 `inherited-producer.md`相关完整段明确：Chihunzi是人，赤魂教排除为另组织。保这个对象分界，不能拿NOM1236批准组织。

**本 C推荐在这三个已定位用法保 Chihun Sect，交共享 A作最终选择。**

- Chihun有两音节名根，Sect给出组织中心，P61 `Submit to my Chihun Sect`在威胁口气中自然、清楚。SU2065-P8把Chihun Sect与Chihunzi并排贬称，P19才叙明赤魂子创建该教；保音的可听近缘在那里实际发挥作用，不是只为了延续恢复稿。P61不因同根先解释师尊身份或创教。
- Crimson Soul Sect是同样能成立、有真文学收益的竞争：恢复赤/魂意象，也与本场血色和冤魂视觉照应，不会自动令人物更名。其代价是同已批准Chihunzi失去直接声音照应，而不是意译天然不合法。两条P都已比较并明示损失，本 C未发现必须推翻它们共同主选的内容冲突。
- Crimson Soul Cult可以承“教”，但会强化教团/异端或贬称色彩；残酷行为本身不证明全组织有特定宗教制度。在本场政治归顺和围攻中Sect足以表达组织，并不替其漂白。

以上是本 C的**局部文学推荐**，不是命名准入已经完成。必须由根将2064-P61与2065-P8/P19的同一个称名接口交独立A作一致处置，并在现有命名领域留存必要结论。不得新建两个相互背书的审批、把本地三锚提案扩为全局正准，或让其他未查用法自动继承。也不在这里代审2065其余正文或N02–N04。

## 全62段的连续审读处置

下列为全覆盖后的场景判断，不是抽样代全文；各段英文与源文已逐段实读，未列为返修者推荐继承。

- **P1–6**：两例外人物保留，回忆解开/离去遗忘的开放语法没有强行统一为同一种选择；告别周佚青霜、远望海子没有添婚礼到场或感情决定。P5碎句带回乡落点，passing重复保行路记忆，可读而无需为整齐改句。
- **P7–18**：自署、恩怨、提问和天牛应允形成自愿报恩，不是放逐。earth qi与似然、巨大虚影比拟、两指先后、符文/细线/心形封核层级正确。P11 booming可承低沉共鸣，不把感谢改成P17嘶吼。P18地貌变化难察觉及魂远去均有界。P12按C02联合保留。
- **P19–33**：雾中由男子到师兄再到清水的揭示次序完整。青色blue-green可接受，不取新颜色定名。门与山相连、封闭青苔和腐朽的静景保留。自行记忆恢复、印记几乎不可察而未来才消散，不被改成王林刚解除。P23按C03联合保留。
- **P34–45**：笑声渐大、拥抱、醉酒谈哭及苦笑后不忘的选择能连成重逢温度；没有因为提到复活便剪成信息摘要。P35 drank themselves drunk略显复沓但不误共醉，非必修。P38 so be it让他人选择存在；P41只为看一看、P42一生及反复轮回坚持都保。P40按C01窄修。only Thirteen与most forgotten保持各自量化。
- **P46–54**：开门强光→消失→闭门→遗址→洞府界独行完成镜头转场。近千年与一次失败冲击未改计数；传说“不真实”保社会记忆语境而非宣判角色虚构。雕像圣地与新仙界的两地保留，P53–54修复支持。
- **P55–62**：木冰眉等待、蓝梦镇守、南云留界不被并成共同等待动机。伤重与元神存留不是死亡；血色冤魂有as though。P61五天/过三天/剩两天，青年/师尊和归顺要求准确；P62另逼木冰眉成为道侣，slaughter the people及雕像威胁都是未来条件，不写成已实施。cultivation partner在明确胁迫中不是平淡自愿训练搭档；Lin, or whatever his name is保轻慢和不知。赤魂教按C05待共享A。

## 窄检、未决和下一手

独立重跑标准 `validate_translation_units(validation_only=True)`，使用本单元临时source/status fixture：**62/62非空覆盖、0 errors、0 warnings**。另核 selfchecked→新P只改P53/P54/P55/P57四段英文和顶层notes；58个segment对象原样，全部segment notes原样。完整结果在 `verification.json`。它不证明命名已批准、整卷QA通过或文学accepted。

下一手：P对C01给真实后继与简明差分，回读P37–43；C再核准确后继。C02/C03保整注及源字未决；C04四改建议采用。C05由共享命名A合并实际三锚决定，当前未决不能在安装时消失。后续根按领域放置被选的必要原件、作者确认准确字节后才冻结；本临时目录不是永久文学依赖。没有改中国源、候选或正式译文；没有替原作者宣称读过新链，也没有代A签接受。
