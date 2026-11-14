# SU1473 P5、P47：两完整源面载体的独立 C

实际 C：`/root/review_1416_1420_surfaces`；实际 P：`/root/resume_1323_1330_drafts`。拟域 `data/editorial/m5/local-20261031/v10-1468-1475/local-issues/counter-review/1473-two-surfaces-C.md`；root 唯一正式域写者。这里只审已冻结两项，不翻译整章，不代 A，不连坐同批其他章。

VERDICT

## 1. 输入、完整阅读与必要源

完整 P：`data/editorial/m5/local-20261031/v10-1468-1475/local-issues/producer/1473-two-surfaces-P.json`，8684 B，SHA-256 `D9DA88BABDAAF72EC0F260901B6B6B8D7E3820A04F93E3E780D4A44579004053`。本人完整读两 carrier、各自整注、理由、真实竞争、必要上下文、existing_roots 和责任限度。文件内 scratch 旧状态不覆盖 root 所报 P 本人已域冻的事实；未重写冻结 P。

生成中文 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，SHA-256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；源单元表 `data/source/history/source-units-8E0A7047DCB2.jsonl`，SHA-256 `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。实际完整读 SU1473 P1–12、P40–52 及 manifest。原题第1483章《此事，无碍！》，62 段，unit critical SHA-256 `4ED29595496C01B78E1BBD2FDDCFC8E3F10B96E1B75929F0A9C15D48E2844E51`。这些是本案邻源，不冒称全章重读。两个锚均 `patch_ids=[]`。

- P5：`SU-001473-P0005`，line 90596，critical SHA-256 `C92198B223250F3EA6D7026BEFE5CCB20504105BFAA38191D824A5CFD93C460B`。
- P47：`SU-001473-P0047`，line 90638，critical SHA-256 `8923ADD6A634154C4C5C7B8BF12E2006C204742291D50B29EFD020DF8B6EA9DA`。

## 2. P5：完整对象及语义判断

### 源
> 　　他当年满怀复活李慕婉的希望，从联盟来到界内，一路拼杀之后，最终在那封仙一战内，获得了雷仙封号，更是取得了让上古修真家族向家的一次承诺。

### 英文
> Back then, filled with hope of reviving Li Muwan, he had come from the Alliance into the Inner Realm. He had fought his way onward until, in the battle for immortal investiture, he won the title of Thunder Immortal and, more than that, a promise from the Xiang clan, a cultivation clan of ancient lineage.

### 整注
> The Chinese says “from the Alliance into the Inner Realm,” although the Alliance is itself within the Inner Realm. The narrative here recalls Wang Lin’s journey to Luotian. The translation retains “Inner Realm” rather than substituting that destination.

### 2.1 联盟／界内：保原表面不是无理由保错

当前王林立于东临星之外，回想当年的复活希望、受封、向家承诺、向云东引路，接着忆起向家老祖夺其生机。回忆的叙事地点在罗天这一判断有具体连续场景支持，但源句确写“从联盟来到界内”，不是“来到罗天”。联盟自身处于界内使这个路径表达别扭，却不构成严格逻辑矛盾：从一个地区进入包含它的更广大活动范围，也可能是宽泛说法。故不以“联盟不可能在界内”倒改宇宙疆界，也不把宽读当成唯一原意。

四条路线有不同实损：

- **to Luotian**：实际旅行回忆会更顺，但把明写的宏观地域替换为另一名，不是单纯英语润色。当前拒绝是有实质理由的，不是拒绝自然英语。
- **into the inner region**：可弱化尺度冲突，却将此处宏观 Inner Realm 降成未指明何物的普通内部地带，抹去实际名根及源面。
- **left the Alliance**：可保离开起点而不冒矛盾，但删掉源给的目的方向，不是完整载体的等值解。
- **from the Alliance into the Inner Realm**：保两端及宽读空间，代价是英语读者也会感到部分→整体的不顺；整注使这个代价显明，而不是伪装成流畅已校文字。

我支持最后一路及其整注：注先列实际中文，再说明联盟位于界内、此次叙事回忆罗天，最后明确未替换。`although` 标记张力而未宣布字误；`recalls` 不把说明作为改写源名的许可。注不能消灭真实不顺，但透明保留下来比无声重画或换地名更负责。

本项**不只是借宏观主头自行新判**。本次已读 PLACES 精确有效原件，明确 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`：

`data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022/current-assets/M3-N2N4-20261011-PLACES.final-20261013/complete-package-condition-carriers.jsonl`，1226539 B，SHA-256 `C1B65D4FC657BF0799266F382E9904A01E7D5DCD895F0C6C0B79172B457BAE1C`。

- one-based record 4／`current_content_utf8` L330 的完整宏观判断区分 the Inner Realm／the Outer Realm／实写封界，普通界内不自动同化成宏观专名。
- record 5 同字段 L132 完整判断给地理／战事用的裸 **the Alliance / Luotian**，不并同名组织、殿堂；L144 **直接处置 1473 P5**，保 `came from the Alliance into the Inner Realm` 及地理张力，不替成 Luotian。
- `data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md`，22621 B／SHA-256 `4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93`，本次实际读 A01–A05；L64 对同一 P5 片段明裁保留，并禁止改 Luotian 或重画联盟疆界。它只准该片段，不等已读本次新完整英文或新注。

当前 PLACES item72（Alliance Star Domain）和既有 item70（Luotian Star Domain）有效完整设计及相应 C/A 已读／按本人前次实际已读未变部分继承；未将 whole head 自动截成短名，短形另由上述实际原用法支撑。当前 P 内容身份 5497456 B／`D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948`，经 `...PLACES.m5-three-existing-20261022.producer.reading.json` 明确 original 读取；当前 `...PLACES.m5-three-existing-20261022-counter/counter-review.json` 为 123083 B／`6CA67EBC9D670DCCDD7CB3A8A11109795530CE91A52836616FAEEAA2465BDBF1`，`...PLACES.m5-three-existing-20261022-adjudication/adjudication.json` 为 305580 B／`CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10`。省略号只缩共同目录 `data/nomenclature/batches/attempts/M3-N2N4-20261011-`，不是新增来源。

### 2.2 其余完整叙事，不由地理片段包准

`filled with hope of reviving Li Muwan` 保主观希望，不声称她已经复活；`Back then` 和过去完成时使当下怒意中的往事有清楚时层。`fought his way onward` 保一路拼杀而未额外写出具体敌军、地点或胜场；`until … won` 保最终受封。

`battle for immortal investiture` 小写为封仙一战的事件描写，保争取受封，不当新增术名或将王林叙成已获得不死神格。`the title of …` 明示这是一项公开授予的职号，不是肉身性质。

`more than that, a promise from the Xiang clan` 保更进一步得到向家一次承诺，而不保证承诺兑现或向家真有复活之能。P7–12 后续欺骗／夺生机不应倒把早先“承诺”删成从未承诺。`a cultivation clan of ancient lineage` 以同位描述承上古修真家族，不把 Ancient Lineage 注册为新等级或把上古解释成 Ancient 神族。

源里的“取得了让上古修真家族向家的一次承诺”尚有让字与完整名词组相接的拗处。其“向家的一次承诺”及上下文承诺来源足以支持 from the Xiang clan；若强译“使向家……”必须自行补一个未给的动词／履约行为。本 C 采取得到承诺的最低关系，不声称让字已删或已校，也不因有疑字就另造一个强制源修案。

Li Muwan 沿当前 0080 `/item_records/13` NOM-000226 的完整中文结构／所选设计及相应 C/A，本次实际读李姓＋慕婉双字名、亲昵称呼限度；本句不取 Wan'er，不拆音义。当前 P 内容身份 9160934 B／`D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692`，读取入口 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json`；C `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/counter-review/counter-review.json` 310835 B／`2AB8A2561E1EB36E109A7AB02B0637053FF792DB6193D8B37D52533229613704`；A 同批 `adjudication/dot-20261028/adjudication.json` 365226 B／`90C8F9E90978252ADD0820036D604B6EBCD63CC2308379A46CEB9D7F991BBEA4`。

Xiang clan 继承本人 1469 案已完整读的当前 ORGANIZATIONS item33 及原判断，不假装本轮再读整族。必要精确原 P 是 `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md` L267，103143 B／`9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23`；原 C `item-opinions.tsv` L35，68501 B／`91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6` 及 G04 完整判断；原 A `adjudication.md`，8811 B／`FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16`，本人已实际整读。当前 ORGANIZATIONS cultural-20261022 P/C/A 内容 SHA 分别 `52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16`／`5D922AB7358312738BB71FDA5217B19576F453F3F2FDA88D129F30624373FCA1`／`F493DE97C01BD7896F498EB209C224E9F8D8505AB2FF4783E591301F25B6354E`。本句没有理由另作 Xiang House 或让姓氏变地名。

### 2.3 Thunder Immortal 实际短职号：精确准边处分

TITLE_DISPOSITION

## 3. P47：完整对象及独立支持

### 源
> 　　海水直奔陆地，要把这到底彻底掩盖！

### 英文
> The seawater rushed ashore, threatening to drown the land completely!

### 整注
> The Chinese has daodi (到底, “to the end” or “after all”) after “this,” where dadi (大地, “the land”) would fit the preceding description. The translation reads the land as the object to be submerged; the Chinese text is unchanged.

P45 的大地裂开、山崩、河流倒卷，P46 北海受吼声气浪冲到海底后卷起千丈巨浪向陆地淹没，以及 P47 自己开头的“海水直奔陆地”，共同提供当下受淹对象。P48 另一处陆地上的两位老者又受冲击；这里不是海水最终覆盖整个星球的总结。

**我支持 land 的明说，但不把到底必错、大地唯一可读当作成立前提。** 源仍“这到底”；真实竞争至少有以下三路：

1. “这”作代词指前述陆地，“到底”作究竟／终究／达到尽头的副词，而“彻底”再强化。这样不改任何字，也能得到大致受淹之意。把字句及两层副词次序拗而不等不可能；英文若用指示代词和 finally/completely 可尝试保这种口气。当前 `the land` 牺牲原指代形式及到底的额外语气，换来清楚宾语；即使不作大地校读，也可由“这”承前陆地实现这个最低所指。
2. “到底”读到水底。不能只说字典不许：P46 确实有“深入海底”，此竞争在邻文有真实空间词，不是空造。问题在于深入海底的是先前吼声化气浪的冲击方向，后续推动的海水已明确向陆地。将 P47 的掩盖对象或目的地再改成海底，会把这两个动作阶段混在一起，并使“这”缺乏自然的受淹对象。
3. 将本处按“这大地”解释。近形有提示但不是决定证据；它承接已有陆地对象最稳，代价是以译文填明源上并未实际写出的名词。注将这点明说，没有静改中文。

因此 P 的方向性比较有根据，但“字序较拗”只能降低首路的自然度，不能撤销它。当前译文在两条陆地读法的共同最低关系上成立，不必由 C 强行宣布已证明字误来获得可读英语。

### 3.1 全句英语动作与强度

`rushed ashore` 不是我免检的润色。若 ashore 只能说“已经全部上岸”，会较直奔陆地提前完成动作；为这个真实用法问题，我实际查到 Cambridge 官方词条的释义是 **“towards or onto land from an area of water”**，确有朝陆地的方向义，而不只完成登陆。[Cambridge Dictionary: ashore](https://dictionary.cambridge.org/us/dictionary/english/ashore)（2026-10-31，实际读官方搜索返回的词条释义；直接打开无参数英版页返回 403，未声称整网页成功读取）。这仅支撑英语介词／副词的方向用法，不证明小说事件已经上岸。以此结合后面的 threatening，本句可读为海水迅猛向岸扑来，不强添“全浪已经登陆”。

`threatening to drown` 保“要”所指将淹、势欲淹的前景，不断言已全部淹没，也不为无意志海水虚加人格计划。`drown the land` 是水淹陆地的形象表达，不增“陆地上每个人已经死去”；`completely` 保彻底而不把 the land 强制扩大成全星球表面。短句感叹号保巨浪威胁的骤然力度，未替源添加新角色或解释术法机制。

### 3.2 整注本身

整注准确区分实际 daodi／到底 与拟合上下文的 dadi／大地。所列 “to the end”／“after all” 是两种可能义，并未声称穷尽，因此没有隐瞒我保留的到水底竞争。`would fit` 和 `translation reads` 是解释选择，不是“中文已改”；结尾明说中文不变。注略偏向大地近字校读，但未排斥“这”回指的未修路线；C 在此明确它同样有意义，A 不应把支持整注误读成只准唯一校字论。

**P47 完整 carrier＋整注：支持。** 无论 P5 的短职号接口最后如何处分，都不影响此独立对象；不要求原 P 为已经成立的 P47 再产同字节新版本。

## 4. 本轮责任与交接界线

FINAL_LIMITS

源正文、P 原字节、旧 C/A 均未改。未读或使用任何小说英文译本、平台目录；只对 ashore 这一真实英语用法问题做了上述官方词条查询。引用有效精确原件而不新建整链镜像；机器查锚／hash 不冒文学阅读或接受。本 C 仍不是终裁；root 域放后还需本人字节确认及实际第三身份 A 对有效链明确处分。
