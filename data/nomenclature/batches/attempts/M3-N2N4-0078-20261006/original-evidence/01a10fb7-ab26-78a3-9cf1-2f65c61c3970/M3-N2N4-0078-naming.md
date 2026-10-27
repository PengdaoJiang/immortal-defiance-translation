# M3-N2N4-0078：复姓—名结构簇 N2/N3 定名生产稿

**状态：本 job 的未接受生产辅助稿。** 本稿仅交付 18 项的专业拼音书写依据与 N3 定名判断；不表示包 P、C、A 或 QA 通过，也不声称已完成 N4 全书实际用法。本稿生产 task_id：`01a10fb7-ab26-78a3-9cf1-2f65c61c3970`，取自本 job `stdout.jsonl` 第 1 行 `thread.started.thread_id`；不以 owner 或继承身份代签。

## 输入范围与承接
对象集合严格为 `M3-N2N4-0078` 的 18 个 `item_id`（见逐项 JSONL）。本稿读取现行 `items.tsv`、非 superseded `name-analysis.tsv`、相应一条受支持的本书用法 claim、精确姓名锚；读取已接受 M2 manifest 所指向的锁定 `input-dispositions.json`，仅抽取每个目标对象的 disposition 成员记录、其单独 `item:NOM-…` 输入、`required_claim_ids` 和与该姓名对应的一条锚。**18 项的筛查 `required_claim_ids` 均为空**，mode 均为 `no-additional-external`；这表示现有 M2 审裁没有为这些姓名选入额外书外文化 claim，不是“证明无来源”，亦不授权读取/继承混池里其他对象的研究结论。逐项本书义仍由 `ZHOR` 本地 claim、现行 item/name 字段与锚文承担。
M1 定本 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`；M2 snapshot `104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B`；中文 projection `56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247`。不改写任何正式表、候选、来源登记或受审稿。

## N2 依据与写词规则
GB/T 28039—2011 当前仍行，规定汉语姓名按普通话拼写，姓在前、姓与名分写；标准将多字姓（包括欧阳、司马）列为复姓。美国国会图书馆 ALA–LC《中国罗马化表》对姓名给出英文书写层面的细则：多字复姓与多音节名各自连写、不加空格或连字符；虚构人物同样处理；称呼和头衔与姓名分开。LOC 的统一书目拼写不写声调符号。故本包统一写作“姓词 名词”，复姓作为一个词，双字给名也作为一个词（如 `Sima Rufeng`、`Sima Yunnan`）；不写 tone marks、不混用连字符、不做字符意译。依据只支持拼写与读音约定，不证明姓氏族谱、同姓人物亲缘或外部文化源流。
比较仅限同一拼音形式的两种排印：无调号、用于连续正文的 Pinyin，与加调号的语音提示写法。后者并非另一种译名，亦不是可在正文随机切换的候选；按 LOC 书目规范选无调号形式。已确认普通复姓—名不产生语义转译备选。旧稿曾把程序召回的拼音称作 recall；本次不以程序作为任何音读证据，也不沿用旧稿笼统的误联想句。
唯一显式专名音读风险是 **华**：教育部辞典列 huā、huá、huà；当前姓名锚不含音注。`Ouyang Hua` 是按普通话常用字音 huá 的可读工作拼法，英文字面不标声调；旧程序输出和此普通字音都不能证明该人物专名的特殊读法。此点明确交 N4/独立审裁按可得证据复核，当前保留不确定性。

## 六项文学检查的共同结论
1. **语义界**：18 项都按已审姓名处理；不把天、寒、云、风、卓、泰、墨、极、南、华、虎、隆、慧等字逐字译作性格/功法/命运/身份。
2. **文本生态**：只让姓名在自报、叙述、题名或属格中保持同一稳定字串；宗门、职务、尊号、受话称谓、地点和关系词均分开。
3. **语音**：使用标准普通话 Pinyin 音节作诊断，最终候选省略调号。专名读音没有外部逐人佐证；明确标记华的多音歧义。
4. **形态**：复姓固定为单一拼写词，姓与名间一个空格；双字名连写。尊号或职务不因邻接而吸收到姓名。
5. **语域**：统一、可复现的标准拼音个人名适用于叙述和对白，不在正文加入词典音标或读音调号。
6. **误联想**：逐项记下实际会影响身份、字界或所指的同形/同音风险；不得把常见姓氏联想推成历史亲属或把拼音近形并主。每条具体检查和 N4 接口见下。

## 逐项提案与回代接口

### NOM-002171 · 欧阳天 — Ouyang Tian
- M2/锚：`ZHOR-004046`（supported，`SU-000381-P0034`）；姓名字段 `NAME-000567`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-MIDDLE-N01`，无额外 required claim。
- 拼写与字音：**Ouyang Tian**；[欧阳复姓 Ouyang] + [天单名 Tian]；姓与名之间一空格，姓内不分写。 普通话字音提示 `Ōu-yáng-tiān`。
- 当地声音/称呼：本人以“在下欧阳天，见过少宗”正式自报；当前M2条目另记王林随后以姓氏加道友称呼。 锚句为完整姓名自报名；当前M2分析记有“欧阳道友”短称接口，须与全名分开。
- 六项检查中的本项界限：“天”可唤起“heaven/sky”，但当前姓名证据不把字义转成性格或称号。欧阳是整段复姓；不可拆为 Ou + Yang，也不可据姓氏并入其他欧阳氏人物。
- N4 具体回代：核全书 Ouyang Tian 的全名与后续姓氏称呼（当前M2记有“欧阳道友”）；“道友”须由其独立条目/称呼规则承担，不并入姓名。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-002307 · 欧阳群 — Ouyang Qun
- M2/锚：`ZHOR-004188`（supported，`SU-000807-P0021`）；姓名字段 `NAME-000599`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-LATE-N01`，无额外 required claim。
- 拼写与字音：**Ouyang Qun**；[欧阳 Ouyang] + [群 Qun]；Qun 是单字名，不增“group”等意译。 普通话字音提示 `Ōu-yáng-qún`。
- 当地声音/称呼：“玄尘星欧阳群，见过姚族天穹使者”：星球来源、个人姓名和受礼者在同一见礼句中并列。 正式见礼名式，地点前缀后接全名；未在本锚发现姓名别称。
- 六项检查中的本项界限：“群”字与后文“我等”相邻，可能被误解为欧阳一群人；句法和现行M2分析锁定“欧阳群”为个人全名，“我等”才是同行者。玄尘星、天穹使者均不进入姓名。
- N4 具体回代：回代所有全名、姓氏称呼及“我等”复指；与地点玄尘星、姚族天穹使者分别保持条目链接。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-002367 · 南宫寒 — Nangong Han
- M2/锚：`ZHOR-004251`（supported，`SU-000849-P0034`）；姓名字段 `NAME-000617`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-LATE-N01`，无额外 required claim。
- 拼写与字音：**Nangong Han**；[南宫 Nangong] + [寒 Han]；复姓一词，单名一词。 普通话字音提示 `Nán-gōng-hán`。
- 当地声音/称呼：黑衣刀修在交锋中自称“我南宫寒”，随即以全名贯穿战斗叙述。 自我指称“我南宫寒”，挑战语气强烈；拼写只保留姓名，不把战斗宣言并入称号。
- 六项检查中的本项界限：Han 与其他“汉”字历史/族称同形于无声调拼写；此处底字是“寒”，不是身份或族属来源。“寒”也不证明人物冷峻。南宫是整段复姓，不能拆为 Nan + Gonghan。
- N4 具体回代：核全书姓名与后续刀法、称号的共指；不因“寒”字或拼写 Han 增设性格、朝代或族属关系。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-002606 · 上官云 — Shangguan Yun
- M2/锚：`ZHOR-004522`（supported，`SU-000098-P0031`）；姓名字段 `NAME-000673`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-LATE-N01`，无额外 required claim。
- 拼写与字音：**Shangguan Yun**；[上官 Shangguan] + [云 Yun]；compound surname 为一个词。 普通话字音提示 `Shàng-guān-yún`。
- 当地声音/称呼：叙述以“元兲派始祖之一的上官云”点名，随后是对辛海的宽慰与试探。 叙述全名；同段称辛海“辛兄”，后续姓氏加关系称呼不得变成姓名组成。
- 六项检查中的本项界限：“上官”不可当官职，“云”虽可令人联想到云象，当前M2分析明确未把云象写成性格钥匙；不得和另一位上官墨合并。
- N4 具体回代：当前name-analysis记录“上官老弟”作为后续称呼接口；定位其实际段落并与全名、辛海对上官云的关系称谓分开处理。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-002686 · 司马如风 — Sima Rufeng
- M2/锚：`ZHOR-004611`（supported，`SU-000473-P0015`）；姓名字段 `NAME-000696`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-LATE-N01`，无额外 required claim。
- 拼写与字音：**Sima Rufeng**；[司马 Sima] + [如风 Rufeng]；给名两音节连写为 Rufeng，不作 Ru Feng 或 Ru-Feng。 普通话字音提示 `Sī-mǎ-rú-fēng`。
- 当地声音/称呼：人物在“天运宗，蓝宗一脉排行第三”之后报出司马如风；蓝宗排行是身份说明。 自报后以温和神态塑形；此处未用外加尊号，蓝宗第三是排名而非姓名。
- 六项检查中的本项界限：“如风”可能被直译成“like wind”或读作身法外号；当前M2只确认双字名，未建立风系功法或速度隐喻。
- N4 具体回代：核全书蓝宗排行、师兄称呼、讲道与重逢处的复指；rank、sect 和师兄关系置于姓名之外。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-002966 · 慕容卓 — Murong Zhuo
- M2/锚：`ZHOR-004922`（supported，`SU-000618-P0020`）；姓名字段 `NAME-000778`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-LATE-N01`，无额外 required claim。
- 拼写与字音：**Murong Zhuo**；[慕容 Murong] + [卓 Zhuo]；复姓连写，单名独立。 普通话字音提示 `Mù-róng-zhuó`。
- 当地声音/称呼：杜建当面介绍“墨门慕容卓”，同句另提浮云派的两位道友。 由杜建第三人称介绍；“墨门”是门派前置语，不进入个人姓名。
- 六项检查中的本项界限：“卓”可有卓异义，但M2明确正文没有用字义评价人物；不可译为“outstanding”。慕容是复姓，不能拆成 Mu + Rongzhuo。
- N4 具体回代：查全名、墨门身份和同场浮云派人物的后续复指；不把门派归属变成姓名后缀。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-001646 · 东临泰 — Donglin Tai
- M2/锚：`ZHOR-002087`（supported，`SU-001476-P0018`）；姓名字段 `NAME-000888`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-MIDDLE-N01`，无额外 required claim。
- 拼写与字音：**Donglin Tai**；[东临 Donglin] + [泰 Tai]；接受的M2结构为复姓+单名。 普通话字音提示 `Dōng-lín-tài`。
- 当地声音/称呼：人物连续说“东临家族分支”“东临家族旁系族人”并自报“老夫东临泰”，结构在同锚中闭合。 临死自报，家族支系与个人名在同一发言中区分；不得借后续搜魂披露回填此处。
- 六项检查中的本项界限：拼音 Donglin 可能与其他汉字同音写法相撞；本项底字是“东临”，既非东临星等地名，也不可误改成向姓。名字“泰”不支持命运或性格推演。
- N4 具体回代：保留现行M2关系 member-of → NOM-001197 @ SU-001476-P0018；这是个人与家族条目的关系，不是别名、拼接姓名或同一 owner。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-001836 · 上官墨 — Shangguan Mo
- M2/锚：`ZHOR-005906`（supported，`SU-000136-P0034`）；姓名字段 `NAME-000914`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-M329-0148`，无额外 required claim。
- 拼写与字音：**Shangguan Mo**；[上官 Shangguan] + [墨 Mo]；复姓为一个拼写词。 普通话字音提示 `Shàng-guān-mò`。
- 当地声音/称呼：叙述在“散修魔君”身份描述后给出上官墨全名，并交代结丹中期巅峰与受掌教礼遇。 身份称谓在姓名前；英语名保持 Shangguan Mo，角色称号由独立N4对象承接。
- 六项检查中的本项界限：“墨”可唤起墨色或书墨，但现行M2限定不由此推断功法、衣着、阵营；“散修魔君”也不是姓名的一部分。
- N4 具体回代：回代“散修魔君”及所有上官称呼，确保身份描述/称号与姓名不粘连；不得与上官云合并。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-001840 · 端木极 — Duanmu Ji
- M2/锚：`ZHOR-005910`（supported，`SU-000151-P0004`）；姓名字段 `NAME-000917`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-M329-0149`，无额外 required claim。
- 拼写与字音：**Duanmu Ji**；[端木 Duanmu] + [极 Ji]；姓内连写，姓名两词。 普通话字音提示 `Duān-mù-jí`。
- 当地声音/称呼：人物直接称呼“端木极”，问土行舟是否好用；同单元后段以“八极魔君端木极”并列尊号和姓名。 对话直接呼全名；同一文学单元的八极魔君是称号，不是复名。
- 六项检查中的本项界限：名“极”与尊号“八极魔君”共享字形，是可见呼应，但M2不证明尊号由本名派生。不得把“八极”并入个人姓名。
- N4 具体回代：现行FORM-000201把“八极魔君”登记为端木极的 title-surface，锚 SU-000151-P0006（SHA-256 `959B2743605DAEA52B4DB11991C1656A49A50A030CD40385D843F0B4504D7B5E`）；核所有别称时保持 title 与 Duanmu Ji 分层。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-001893 · 司马云 — Sima Yun
- M2/锚：`ZHOR-005963`（supported，`SU-000291-P0065`）；姓名字段 `NAME-000935`（当前表状态 `reviewed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-MIDDLE-N01`，无额外 required claim。
- 拼写与字音：**Sima Yun**；[司马 Sima] + [云 Yun]；单名 Yun，不添加“南”音节。 普通话字音提示 `Sī-mǎ-yún`。
- 当地声音/称呼：白衣青年接过结晶后自报“在下葵水派司马云”，门派和个人名有清楚边界。 本人以“在下”自报，葵水派是门派归属而非姓名前缀词素。
- 六项检查中的本项界限：须与 NOM-000356“司马云南”严格分开：Sima Yun 是本项完整姓名；Sima Yunnan 是另一个人的姓+双字名，不能截并/扩写互换。现行M2还指明与 NOM-000442、NOM-001923 异主。
- N4 具体回代：集中校对 NOM-001893 / NOM-000356 的相邻拼写及 NOM-000442、NOM-001923 的既有异主关系；不得按字符串前缀合并。
- 旧提案：现行 `dossiers.tsv` 未发现该 item 的旧 M3 包行；本拼写为本 job 新提出。

### NOM-000101 · 司徒南 — Situ Nan
- M2/锚：`ZHOR-006183`（supported，`SU-000047-P0007`）；姓名字段 `NAME-000987`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-FIRST-N01`，无额外 required claim。
- 拼写与字音：**Situ Nan**；[司徒 Situ] + [南 Nan]；“司徒”整段复姓，姓与名一空格。 普通话字音提示 `Sī-tú-nán`。
- 当地声音/称呼：珠中老修士在第一人称话语中自称“我司徒南”，并以戏谑口吻催王林修炼、许诺庇护。 自我指称全名；“小子”等受话称谓另行处理，不作为名字变体。
- 六项检查中的本项界限：“司徒”可另作历史官名，“南”可作方位；当前M2只认个人复姓名，不在此姓名中作官职或方向解读。不可把珠子并入名称。
- N4 具体回代：保留该人物在珠中说话的自我称名与亲密/戏谑声音；遵守当前披露限制，不借后文倒填化名或身份。
- 旧提案：`M3-N2N4-0006` / `superseded`，旧拼写 `Situ Nan`（候选 REND-000259, REND-000260）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

### NOM-000356 · 司马云南 — Sima Yunnan
- M2/锚：`ZHOR-006400`（supported，`SU-000209-P0081`）；姓名字段 `NAME-001014`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-FIRST-N01`，无额外 required claim。
- 拼写与字音：**Sima Yunnan**；[司马 Sima] + [云南 Yunnan]；双字名两音节合写为一个词。 普通话字音提示 `Sī-mǎ-yún-nán`。
- 当地声音/称呼：叙述称其为浩然宗掌门司马云南，继而与宋、柳二人见礼。 叙述全名后接掌门身份与抱拳见礼；“掌门”是职务，不纳入姓名。
- 六项检查中的本项界限：“Yunnan”与云南省的罗马字母形式相同，但当前M2姓名字段明确排除地名义；按姓+双字名读，不替换为地域标签。与 NOM-001893 Sima Yun 是前缀相似而独立的人。
- N4 具体回代：全书复指须与 NOM-001893 保持不同 owner；在本项内把 Yunnan 保持完整双音节 given-name，不截短为 Yun。
- 旧提案：`M3-N2N4-0018` / `superseded`，旧拼写 `Sima Yunnan`（候选 REND-000859, REND-000860）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

### NOM-000508 · 慕容云 — Murong Yun
- M2/锚：`ZHOR-006538`（supported，`SU-000430#heading`）；姓名字段 `NAME-001045`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-FIRST-N01`，无额外 required claim。
- 拼写与字音：**Murong Yun**；[慕容 Murong] + [云 Yun]；复姓一词、单名一词。 普通话字音提示 `Mù-róng-yún`。
- 当地声音/称呼：当前首锚是 SU-000430 的章题“第445章 慕容云”；仅凭章题不补写人物行为。 章题层首见，未据此判断正文称呼或关系；正文全部用法留给N4。
- 六项检查中的本项界限：Yun 可与云气字面相连，但M2只确认姓名；不把云象、角色气质或同姓关系塞入章题。Murong 与本簇其他复姓相似不代表亲缘。
- N4 具体回代：逐项核该姓名在 SU-000430 正文及全书的实际出现、标题与正文关系；当前稿只锁章题首锚，不声称完成实际用法盘点。
- 旧提案：`M3-N2N4-0026` / `superseded`，旧拼写 `Murong Yun`（候选 REND-001218, REND-001219）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

### NOM-000561 · 欧阳华 — Ouyang Hua
- M2/锚：`ZHOR-006595`（supported，`SU-000507-P0019`）；姓名字段 `NAME-001059`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-FIRST-N01`，无额外 required claim。
- 拼写与字音：**Ouyang Hua**；[欧阳 Ouyang] + [华 Hua]；不变成 Ou Yang，也不拼写 Ouyang Huá 于正文。 普通话字音提示 `Ōu-yáng-huá (provisional character reading; name-specific reading unproved)`。
- 当地声音/称呼：老者自报“老夫欧阳华”，随后说明山谷长老身份并提出释放族人的交涉。 完整自报后接长老职务；“老夫”是自称语，不作姓名部分。
- 六项检查中的本项界限：华/華在教育部辞典中列 huá、huā、huà 多音；M2和本锚没有专名音注。字音常读 huá 可支持本稿工作拼法 Hua，但不能据程序或字典常读声称已证明此人专名读音。字义也不转成华贵/中国等姓名寓意。
- N4 具体回代：重点确认是否有本名专门音读证据；若无，清楚保留 Hua 的标准字音工作依据及不确定性。核“老夫”、长老职务与姓名边界。
- 旧提案：`M3-N2N4-0028` / `superseded`，旧拼写 `Ouyang Hua`（候选 REND-001335, REND-001336）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

### NOM-000706 · 申公虎 — Shengong Hu
- M2/锚：`ZHOR-005411`（supported，`SU-000711-P0020`）；姓名字段 `NAME-001093`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-FIRST-N01`，无额外 required claim。
- 拼写与字音：**Shengong Hu**；[申公 Shengong] + [虎 Hu]；申公作为一个复姓词，Hu 为单字名。 普通话字音提示 `Shēn-gōng-hǔ`。
- 当地声音/称呼：人物以“雷仙殿二级使者申公虎”自报并拜见前辈，叙述写其匍匐与崇敬。 晚辈/使者身份先出，姓名后接；跪拜表示敬崇而非名称语义。
- 六项检查中的本项界限：这是全批最易错切的复姓：申公必须写成一个 surname token Shengong；不能作 Shen Gonghu 或 Shen Gong Hu。虎是名，不是职务或兽类身份。
- N4 具体回代：核使者等级、称呼、拜见对象全部留在姓名外；回代 M2 明确裁正的申公|虎边界，避免旧表误拆。
- 旧提案：`M3-N2N4-0036` / `superseded`，旧拼写 `Shengong Hu`（候选 REND-001655, REND-001656）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

### NOM-000970 · 司马墨 — Sima Mo
- M2/锚：`ZHOR-006851`（supported，`SU-001146-P0054`）；姓名字段 `NAME-001164`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-FIRST-N01`，无额外 required claim。
- 拼写与字音：**Sima Mo**；[司马 Sima] + [墨 Mo]；复姓一词，姓名两个词。 普通话字音提示 `Sī-mǎ-mò`。
- 当地声音/称呼：沧桑声音说“司马墨的玉简出现”，令受话者前往五阶星域找寻持简者。 此锚是远处声音中的属格提及，不是人物当面自称；后续称名按披露顺序处理。
- 六项检查中的本项界限：“墨”可能让读者联想墨色/书写；当前证据只确立人物名和玉简归属，不推导身份、阵营或功法。声音所指人物、当前持简者不是自动同一人。
- N4 具体回代：保留“司马墨的玉简”所属关系与此刻未知项；不得暗示司马墨在此场面现身、仍生存或等同持简者。
- 旧提案：`M3-N2N4-0049` / `superseded`，旧拼写 `Sima Mo`（候选 REND-002216, REND-002217）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

### NOM-000981 · 欧阳隆 — Ouyang Long
- M2/锚：`ZHOR-006864`（supported，`SU-001156-P0013`）；姓名字段 `NAME-001167`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-FIRST-N01`，无额外 required claim。
- 拼写与字音：**Ouyang Long**；[欧阳 Ouyang] + [隆 Long]；隆为单名。 普通话字音提示 `Ōu-yáng-lóng`。
- 当地声音/称呼：人物自称“老夫欧阳隆”，表示交友，并随即提醒听者提防杨玉。 自报姓名后提出结交与风险警告；关系意向及老夫自称均在姓名之外。
- 六项检查中的本项界限：Long 可被英语读者联想到 dragon，但原字是隆（lóng），不是龙；不可转译成 Dragon。杨玉是另一个被警告的人物，不与欧阳隆合并。
- N4 具体回代：维持欧阳隆与杨玉两人的指称；核全书的友谊语气/警告语境，不由“隆/龙”同音添加龙族、龙形等信息。
- 旧提案：`M3-N2N4-0049` / `superseded`，旧拼写 `Ouyang Long`（候选 REND-002239, REND-002240）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

### NOM-001343 · 欧阳慧 — Ouyang Hui
- M2/锚：`ZHOR-005662`（supported，`SU-001845-P0008`）；姓名字段 `NAME-001239`（当前表状态 `proposed`；中文结构事实沿本任务声明的已接受 M2）。筛查 `M2-SCREEN-NEG-MIDDLE-N01`，无额外 required claim。
- 拼写与字音：**Ouyang Hui**；[欧阳 Ouyang] + [慧 Hui]；复姓与单名分成两个写词单位。 普通话字音提示 `Ōu-yáng-huì`。
- 当地声音/称呼：第三人称叙述欧阳慧与孟梓海等参与丹海交战及按预令佯败撤退。 此处为第三人称报告，不是当事人自报名；门派、同行者和战事属于关系上下文。
- 六项检查中的本项界限：慧可被读者误当作性格“聪慧”提示；当前M2不把字义转成角色特征。不能仅据姓名推断性别、职衔或未披露的经历。
- N4 具体回代：核同场孟梓海、吕文冉、归一宗及绿魔使者的分人链接；所有代词/后续身份须由正文证据定，不由姓名称呼猜性别。
- 旧提案：`M3-N2N4-0068` / `superseded`，旧拼写 `Ouyang Hui`（候选 REND-003019, REND-003020）。只承接此拼写作为可争辩先例；旧链已 superseded，旧 subject 与现行 M2 不同。旧稿未逐项化的通用风险句不承接。

## 交接状态
N2/N3 生产提案覆盖完整 18 项。N4 全量实际用法尚由独立生产辅助推进；本稿只核了所列姓名首锚、现行已选中文判断和 FORM-000201 尊号锚，不以首锚或少量称呼代替全书实用盘点。尤其要复核：`NOM-001893 Sima Yun` 与 `NOM-000356 Sima Yunnan` 及 M2 已记异主对象；东临泰与 `NOM-001197` 家族的成员关系；`NOM-001840` 的八极魔君 title-surface；以及欧阳华中“华”字的专名音读。合成包 P 应以现行 M2 证据和这些范围限制重建本包锁稿，再交未参与生产的 C 与独立 A；本稿不能单独晋升任何 rendering。

## N2 来源
- **JOB03-REF-GB28039** — GB/T 28039—2011 中国人名汉语拼音字母拼写规则 / The Chinese phonetic alphabet spelling rules for Chinese names（访问：2026-10-06；定位：Official registry record: standard is current. Full text §§3.1–3.2 (mono-/multi-character surname definitions; examples 欧阳、司马), 4.1 (Han names spelled according to Putonghua), 5.1.1 (surname and given name, surname first and separated).）。
  - https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=22334869F6825C2492FC9BC913430EAD
  - https://www.moe.gov.cn/ewebeditor/uploadfile/2015/01/13/20150113091249368.pdf
  - 资格边界：Professional orthographic standard for name segmentation and Mandarin basis; it does not attest any fictional person’s historical lineage or name-specific pronunciation.
- **SRC-M3-LOC-PINYIN** — Chinese Romanization Table (2011), ALA-LC Romanization Tables（访问：2026-10-06；定位：pp. 2–3, “Connection of syllables” 1 and 1C: connect multi-character surnames and given names without spaces/hyphens; fictional characters follow the same personal-name method. p. 2, terms of address/titles are separated from personal names.）。
  - https://www.loc.gov/catdir/cpso/romanization/chinese-2011.pdf
  - 资格边界：Qualified institutional romanization convention; spelling guidance only, not an attestation of any character’s identity or cultural origin. Existing project registry record allows name romanization.
- **JOB03-REF-LOC-ROMCOVER** — New Chinese Romanization Guidelines（访问：2026-10-06；定位：Introduction, paragraphs on tone marks and standard Chinese pronunciation (web text lines 24–37 as retrieved on access date).）。
  - https://www.loc.gov/catdir/pinyin/romcover.html
  - 资格边界：Supports unmarked prose romanization and recommends authoritative dictionaries for pronunciation variants; does not resolve a fictional name’s special reading.
- **JOB03-REF-MOE-HUA** — 教育部《國語辭典簡編本》2021, 華 entry（访问：2026-10-06；定位：Entry 華, Hanyu Pinyin and “多音” list: huā, huá, huà.）。
  - https://dict.concised.moe.edu.tw/dictView.jsp?ID=20107&la=0&powerMode=0
  - 资格边界：A dictionary check for the one polyphonic character; it establishes possible Mandarin readings only, not which one the fictional personal name uses.

新补来源仅以 job-local key 标示，尚未加入 `data/research/sources.tsv`。复用的 `SRC-M3-LOC-PINYIN` 已在本次复核其原登记 URL 和适用规则；未查询任何本小说既有英文版或平台目录。
