# SU1658–1659 — 西子短称与孽缘回忆的独立反审 C

2026-11-01 UTC。实际 C：`/root/review_1658_1659_xizi_nieyuan`；实际 P：`/root/resume_1331_1338_drafts`。本 C **分别建议支持两组原样完整对象及各自注态**，没有要求换字的阻断。两组不是相互代偿的许可证；任何一组的通过不替另一组通过。本件不是 A，不解除待独立 A 的 hold，不批准全章。

拟正式地址：`data/editorial/m5/local-20261101/v11-1652-1659/local-issues/counter-review/1658-1659-xizi-nieyuan-C.md`。本候选只供 root 放置；root 是唯一正式写入/Git者，须由本人核正式件与本候选逐字相同后冻结。

## 1. 实读输入、锁与范围

已完整实读并重算两件正式输入：

| 输入 | 字节 | SHA256 |
|---|---:|---|
| `data/editorial/m5/local-20261101/v11-1652-1659/local-issues/producer/1658-1659-xizi-nieyuan-P.md` | 11785 | `C3B1040097AE91B526747FBAFBA261A7712D9A9DF44DF5DA0DB8950FED4338B0` |
| `data/research/m5/local-20261101/1658-1659-xizi-nieyuan-P-sources.md` | 3310 | `BBE94A148CCA31585742EDD3E3A09CFC648B4BB213CB1E617A3C668BC86C3D02` |

直接源为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；`data/source/history/source-units-8E0A7047DCB2.jsonl`，1370066B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。本次两整文件实算相符。SU1658显示第1668章《属于西子的一年》，64段，unitcritical `8F7FCBDF27D4D9C4E8368383C73A3ADD1CE71AFF4CE1DE565FD9CA8F66D5A9CC`；SU1659显示第1669章《酒温，还不够》，52段，unitcritical `BF60A5600C3714D382539E7AF779B7C8718A83B86D745617178B632E61E623B6`。两单元及所审三段均无 patch。

实际直接阅读：SU1658标题与P26–52、SU1659P8–11和P49–52的完整 `zh_critical`；四完整英文对象和必注逐一双语比较，再连读英文声口。SU1658P27–37提供人物、请求、长期爱恋及主观不确定，P39–45提供拒绝与记忆，P46–52提供一年的答应及其边界；SU1659前后两处回指均闭合。其他中文只作本地语境，不冒称其英文也受本 C 批准。P记载的64+52段双核仍归P；本次不重做全章，不将机械哈希称作文学阅读。

## 2. 两个精确联合对象

下列 JSON 仅是本 C 审阅对象描述，不要求改 native schema。每组独立用 Python `json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=True)` 编码 UTF-8、无末尾LF。字符串从锁P实提取；全部单件字节及哈希与P相符。

### 组 A：标题及两个完整称呼段，三处无文学注

```json
{"group":"SU1658-title-and-SU1659-Xizi-addresses","objects":[{"kind":"title","literary_note_state":"absent","source_heading_sha256":"8F5C8ED304D6E64EB14FD91640A71A2A01224A889E1E307D026E633227657520","source_unit_id":"SU-001658","text_en":"A Year for Xizi"},{"notes_state":"absent","paragraph_id":"SU-001659-P0010","source_critical_sha256":"AC8D63F39FDF92B0C38E80F7294B2624AA3069523B494973DBCEABD040C582B0","text_en":"“Xizi, keep warming the wine.” His voice was calm. As he finished speaking, he stepped forward, his white robes fluttering, an air of untrammeled grace about him."},{"notes_state":"absent","paragraph_id":"SU-001659-P0051","source_critical_sha256":"E15449BEEED6F0CEB50807D36639764E2CE42EC87664D45C2DE111858AA6E59F","text_en":"“The wine is not warm yet. Xizi, warm it a little longer.”"}]}
```

**A组联合锁：812B / `947E975DD274995538F9A438FA667EEE769E026DA4BB608C0E793817A5C4274A`。** 标题15B / `FA08B989BF66790EB778C829CDA304CCD389CA8B078E0BD41C8F841FCE7D178D`；P10为166B / `7B647400F82E954F6AA613FBC82167F017148BD0E17FBC7B3AE52FF5771BF48D`；P51为62B / `BA417B39F7BCD6C9A6CBEED675AA6CB72340A9CAC385B68F24BBF169398B4DC0`。source_line分别为标题101713、P10 101790、P51 101831。两段 native `notes` 缺省，不是 JSON null；标题无读者文学注，常规 production-notes 元数据不算文学注。

### 组 B：完整回忆段与必需的完整注

```json
{"group":"SU1658-remembered-nieyuan-judgment","objects":[{"note_en":"Nieyuan can mean a bond of karmic retribution or an unhappy romantic union. Here it is her remembered teacher's judgment; the phrase does not establish a past-life debt or a curse upon the two characters.","notes_state":"mandatory-present","paragraph_id":"SU-001658-P0043","source_critical_sha256":"F196BF338CDDD79ADB954F353E0EEC6BC3BCD5ACD92F37EBE2EF68BF5DA9EEC2","text_en":"“An ill-fated bond…” Her master's words from long ago seemed still to echo in her ears."}]}
```

**B组联合锁：542B / `4C4025B3797703D1122D218F6BD9FEE0F5E68A29A29AE9E98BA6B55A03C4E73B`。** P43为93B / `C39DB6848615B5CF374BB11E162791B7672516E7D031528C39C922AFAF6AECB0`；必注204B / `CA1DFA501B1C74CCA915474415DC6DC9D01E4BC08D2AE9E04E16712E9B5023A0`；source_line101756。不许只拿出 `ill-fated bond` 准词而删掉归声框架，也不许把有注改成缺省、缩注或隐注。这不是注可以补救任何正文的原则，而是对这一完整组合的限定建议。

## 3. 既准全名：承接而不重立；短称另判

实读 current reader `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json`，219502B / `B09F0049724632C2B5E19931DCF65ADF7E75B321A1ADA638DCC44667329935C8`。它明载 original.path 与固定提交 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`；据此实际读取该提交中的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025.producer.json`，9160934B / `D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692`，完整 `/item_records/68`，包括 n2/n3/n4、所有 current projection、六项形态/语域等判断、NAME记录、原操作与actual-use边界。

现行 C `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/counter-review/counter-review.json`，310835B / `2AB8A2561E1EB36E109A7AB02B0637053FF792DB6193D8B37D52533229613704`，完整 `/item_reviews/68`；现行 A `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.json`，365226B / `90C8F9E90978252ADD0820036D604B6EBCD63CC2308379A46CEB9D7F991BBEA4`，完整 `/item_adjudications/68`及继承规则，均实读且实算相符。原责任分别是组合P `/root/m3_final_combination_astra`、C `/root/m4_bilingual_counter_astra`、A `/root/adjudicate_next_locals_0080`，不挪给本C。

现行C/A明载的上一层完整同项C/A也实读：`data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-m2-20261015-counter/counter-review.json`，364296B / `86D990043E776927A65A94451989D6EC1D1459D6DAFA6DB92CEF0E27D279D2DE`；对应 `M3-N2N4-20261011-0080.final-m2-20261015-adjudication/adjudication.json`，461589B / `F755AB96578A8E85D4964F2D95DFB00164C7C97F24C6D5E0078DEA8F54CBE3E5`，均为index68。它们承接未变全名而不宣称新全读。

必要旧原P则按派发导航实读同一固定Git提交的 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013/exact-P-scope-handoffs.jsonl`，5876549B / `0B58346318A7AEB4760FA0BD6304C0473C6195DDBE2265C0F0159A1E8E824605`，physical L69，完整解析 `effective_sources.complete_selection_source_record`，原P `01a110b8-21ad-7fe1-92ef-641ea76943dd`。这条将源短称排除于 canonical morphology 外，将 local address 另路处理；空 `locked_short_form_decisions` 不能证明全部历史没有短称判决，144 candidate-map rows也不是144个已准直接用例。

据此承接 **NOM-000752 / ENT-0314 / REND-001751，西｜子凤 → Xi Zifeng**。其姓界、拼音次序、命意未释、无个体读音认证等条件不变。旧 full-name projection 排除把全名认成西施，不等于禁止新出现的“西子”具有真实文化回声；反过来，文化回声也不许可把全名拆成 Xizi Feng。这里没有另立全名或把Xizi设为新姓、新人物。

最初曾把缺少的原 `.producer.json` 当作工作树文件打开，得到 FileNotFound；该次没有读到原件，随后由明载reader的固定Git原件补齐。没有权限拒绝或未解决读取阻断；没有全史追hash、恢复旧build、重建旧use-map或重审0080全包。上述旧接口仅用来继承全名及辨清短称未被自动授权，不用“未找到”冒充新短称的正面证据。

## 4. 组 A：字典回声、局部人物与英文声口

### 直接外证及其处分

2026-11-01 11:16 UTC直接打开并读了[教育部《重编国语辞典修订本·西施》](https://dict.revised.moe.edu.tw/dictView.jsp?ID=104242&la=1&powerMode=0)完整有关释义：它确列西子为西施别称，亦列西施作为绝色美女的代称。**支持**P说的文化关联；**不支持**由此确认作者借典意图、人物历史同一或命名动机。我未把未成功打开的独立“西子”条算作本次已读，也不据这一词条重认证小说的姓界。

### 选择不是自动截字

1. **同人证据是动作与应答。** SU1658P27明确西子凤走近，P28–44持续同一女子的请求与失望，P46–51是王林对她的答应；SU1659P8在他身边的西子凤，P10称西子后P11立即由西子凤安定、微笑并应答。P50又返回她身旁拿酒，P51再称西子。标题和两处对白共用这一收束，不靠共享汉字推测人物。
2. **Xizi：支持为本地整体短称。** 从三音节全名切到两音节呼称，听觉上保留源文的短促熟近；拼写连写将它读为一个呼称单位，而不是改写全名的姓/名解析。这是本次文学选择，不声称某拼音规范强制把所有含姓短称连写，也不认证新发音标准。英语读者可能一瞬间把它当另一名字；附近反复出现的Xi Zifeng和她紧接的应答足以消解，因而不需解释性插话。
3. **Xi Zi：认真可比，但此处不优选。** 分写更直观显出保留的姓与名首字，读者也更容易从Xi Zifeng认出联系；相应代价是像一套新完整两段名，少了整体爱称般的紧密感。源文没有专门宣布一项法律/宗族短名结构，本C认为这里连写的呼称节奏胜过姓界展示。不能因此把Xi Zi宣布为普遍错误。
4. **Xi Zifeng / Zifeng：各有清晰度，均付出实义代价。** 全名最稳辨人，却删除了源文可听的缩短；Zifeng是英语读者熟悉的“只叫名字”路径，却留下源中删掉的凤、删掉源中保留的西，实际改造了称呼动作。这里不为英语习惯改用它们。
5. **Beauty of the West / Western Beauty：不是因宗教或文化而禁用。** 它们会使英语读者听到赞美；一年的温柔相处及P11所写美丽确使这种回声有文学价值。但对白的明确功能仍是对已知女子的平和呼唤，没有称她如西施或释名。义译把潜在回声前置成王林当场说出的恭维，而且Western可能引出地理/族群方向。Xizi确实损失英语读者无背景时听不到的美人联想；本C接受此损失，不把它写成源文不存在联想。

### 三个完整载体

- **标题 `A Year for Xizi`：支持。** 属于在本章落实为她请求、他给出的一年。`for`保受益者与给予的情感方向，并非把王林所有权交给她；不导出婚约或永恒结合。`Xizi's Year` 更凝练且贴近所属关系，`The Year That Belonged to Xizi` 更显叙事回望，但都不是必须返修的优势。所选标题轻而有余味，与“一年，给你”相接，也不把其余两女子的默契变成他已逐一许诺。
- **SU1659P10：支持完整段。** `keep warming`保继续已有动作，`His voice was calm`保平和，而不增强成爱语/誓言；上一段明确王林起身，故本段用His/he不丢声源。`As he finished speaking, he stepped forward`保说后迈步，英语stepped forward足以承载此处一步的动作，不补远距离瞬移。白衣飘动和整体飘逸气质分别保留为robes fluttering与untrammeled grace；后者略显高雅，并带无拘束的轻盈，适合从容应敌，不是新修为品阶或自由哲学断言。
- **SU1659P51：支持完整段。** `not warm yet`是温度/温好状态不足，不是酒已凉、酒不够多；`a little longer`保继续温一会，不增加盛酒或换酒动作。把中间呼称保留在后一句开头，自然呈现平和回环，而非惊惶催促。它与此前大场面的反差仍在。
- **三无注：支持。** 这里无需从读者文本跳出解释短称结构，文化说明若写成“即西施”反而会过度确定化。无注不等于无文化研究；正是比较过实际回声收益和声口成本后保留的选择。

## 5. 组 B：孽缘的负面因果色彩与具体记忆

### 直接外证，不把词典变成小说命运表

同在2026-11-01 11:16 UTC直接读了[教育部《重编国语辞典修订本·孽缘》](https://dict.revised.moe.edu.tw/dictView.jsp?ID=57678&q=1&word=%E5%AD%BD%E7%B7%A3)：一义涉及前世所结之因的果报，一义是不美满的姻缘；足以支持P保留业报背景和情爱不幸双层。又实读[教育部《国语辞典简编本·孽》](https://dict.concised.moe.edu.tw/dictView.jsp?ID=12648&la=0&powerMode=0)，其恶因、罪过和坏的义向支持这一复合词并非中性联系。没有把无关的庶生子义移入此处，也没有由单字强迫人物背负道德罪名。

[Cambridge `ill-fated`](https://dictionary.cambridge.org/dictionary/english/ill-fated)直接open返回403，不算成功直接页阅读；随后官方站点搜索返回完整相关英英词义块并实读。其不幸/不成功以及可能不可避免失败的义向，**支持**所选英文的负面命运感，也**暴露**容易让读者听成结局已定的风险。它只是英文成分和语域证据，不是孽缘整词的专业既成译名。本C不声称已找到此整词公认对应，也不把未找到当作不存在。

### 局部语义与声音

SU1658P34–37写她漫长的单向爱恋、自己感觉对方心里或许没有她、只求一年；P39–42的拒绝与泪水，使P43的回忆具有强烈触发点。这里不是抽象讲授佛教业理，而是昔日师尊一句话重新刺入她当下经验。`An ill-fated bond…`保住“这个关联含不幸”的浓缩判断，`bond`保牵连而不预先成立婚姻或相互承诺，`ill-fated`的沉重比单纯unhappy更接近孽的负面重量。

与此同时，**不幸的命运感不能抹去业报来源**。短句没有完整说出恶业偿还，本C将此视为真实损失而非“宗教不适用”的理由。必注第一句恢复词义的两条通路；第二句把当前话语归于她记起的师尊，而不是保证师尊一定正确或一定错误。`does not establish`是“这一句没有证明”，不是“本书绝无因果/前世”；也不以注替小说裁定两人无辜。`an unhappy romantic union`是can mean中的一般词义，不声称此刻已存在双方认可的婚姻。没有借“teacher”识别其具体姓名、判断其存亡，或把这位师尊偷换为王林。

完整叙述 `Her master's words from long ago seemed still to echo in her ears`保当年、师尊、似与耳边环绕：话语属于过去，似仍回响的是当下主观经验。它没有把两字变成现时新发声的诅咒，未宣告她听到真实鬼声，也没有由旁白写下未来悲剧判决。主段自身已有清楚归声，故不是靠脚注抢救一条无主的命运断言。

### 真实竞争项与结论

- **An ill-fated karmic bond…** 更直接保存业报维度，是最强竞争项而非“不准宗教化”的稻草人；但两层形容使短促的记起之语更像术语判病，局部没有具体恶业机制可据以增加这一级显性。保短句、由必注交代文化双义，是此处可成立的平衡。
- **A karmic entanglement… / A bond of ill karma…** 前者有纠缠的负担却可能让不幸锋芒变钝，后者更显恶业成因且句式较解释性；本段不需要把师尊的悲叹改成一份机制说明。
- **A cursed bond… / A sinful bond…** 分别增强施咒/受诅与罪责/禁忌恋的可能解读；都比源文此处能确证的事实更具体。不是英语宗教词天然不准，而是会把当前未定的原因选死。
- **An unhappy attachment… / nieyuan…** 前者流畅却削弱宿因和宿命压力；后者保标签但在情绪断点制造理解障碍，且照样要选择如何解释。它们不足以压倒锁P的完整组B。

因此**支持组B原样含必注**，保留ill-fated可能被听成预定不幸的风险说明，不宣布它为孽缘的全书通用对应。随后王林答应一年既不抹去当时的痛，也不证明一生结局；不允许据本组另补前世欠债、被谁施咒、命中必死、婚姻身份或未来终局。

## 6. 两组各自条件与最终建议

**A组：建议支持第2节812B联合对象。** 条件是Xizi仅为三处当前源短称；仍指西子凤，完整姓名维持Xi Zifeng；不把它升为新姓、独立人物或西施同人，不把可能的美人回声改成已认证借典。标题一年仍是局部给予/陪伴，不生配偶所有权；两段温酒动作、从容声口和完整叙述不删，三处无文学注。任何改名、加注或删去段内动作都不再是本锁对象。

**B组：建议支持第2节542B联合对象。** 条件是完整忆语、师尊的过去话语及“似仍回响”框架和204B必注共同保留；业报/情爱不幸的双义不扁平化，人物具体前世、诅咒、罪责与结局不认证。不要把这一局部对应扩为所有缘/孽缘的全局替换，也不要拿A组温柔短称反向证明师尊说错或两人已有终身结合。

两组均须由第三个真实且不同任务身份的 A 阅读精确锁P/研究、本C及必要直接源，分别明确处分。本C没有正式安装、中文静校或源文更改；SU1659P37诏曰属另一独立在审链，我未替它作判断、重开主根或连带放行。未用现成英译、平台目录、全史哈希追索；不涉及M6/M7、helpers、本机旧主、上传或Git提交。
