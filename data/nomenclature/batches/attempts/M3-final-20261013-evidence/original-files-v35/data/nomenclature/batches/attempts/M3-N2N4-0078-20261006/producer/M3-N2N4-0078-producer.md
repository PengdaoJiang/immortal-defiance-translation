# M3-N2N4-0078 生产稿：复姓—名关系簇

## 生产责任与状态

生产负责人（P）：本 job `stdout.jsonl` 首条 `thread.started` 给出的真实 Codex task ID `01a10fdb-c6af-7211-aa73-f048cea65be7`。本稿只承担M3-N2—N4生产，不冒充独立双语C或根A。

这是锁定的候选，不是接受结果。`producer.json` 中的 `approved` 是为计算候选安装后的subject所作的投影；任何行都尚未迁入正式表，尚无独立C、A、receipt或M3接受。根须先按本稿所列两项局部M2形式问题裁定是否需要修订；若接受中文修订，当前M3输入subject随之陈旧，须按新M2快照重新绑定后才可走接受链。其余不受这两处形式修订影响的N2/N3/N4文学生产已完成。

完整机器案卷在 [`M3-N2N4-0078.producer.json`](M3-N2N4-0078.producer.json)，表行差分在 [`M3-N2N4-0078-row-proposals.json`](M3-N2N4-0078-row-proposals.json)，逐处正文用法在四个 `M3-N2N4-0078-usage-adaptation-part-*.jsonl`，八个章题在 [`M3-N2N4-0078-chapter-title-adaptation.jsonl`](M3-N2N4-0078-chapter-title-adaptation.jsonl)，115条明确排除项在 [`M3-N2N4-0078-screened-exclusions.jsonl`](M3-N2N4-0078-screened-exclusions.jsonl)。哈希复现程序 [`reproduce_subject.py`](reproduce_subject.py) 只读文件；它将候选行叠加在内存，调用仓库的subject哈希函数，并可从标准输出重现用法附件，不写文件。

## 锁定依据与继承边界

本包精确范围为18个现行active姓名对象：NOM-002171、002307、002367、002606、002686、002966、001646、001836、001840、001893、000101、000356、000508、000561、000706、000970、000981、001343。沿用M1定本D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00、M2 snapshot `104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B`、中文投影`56072854BB15CEA239D9CB3F9671E4F62B0CACD1DFDD9838F4A3DD4F44238247`。不改任何中文行或M2 notes。

继承N3辅助job-03的锁定命名分析与18项记录，以及N4辅助job-04的全量用法分类、例外和阅读记录；保留原P身份和来源路径。本P逐项复核N3英语方案与全部正向用法之间的适配，完成英文回代和跨用法规则。job-04未读N3方案，故本稿承担二者结合及每个实际命名表层的英文责任，不把两份辅助稿并排装订当作完成。

机械N4交接覆盖1,843个合并段落：1,621个全名候选段、273个短称／称号候选段与8个章题；正向映射是1,812处全名及178处短称／称号，共1,990处正文用法。另有8个章题逐题映射，总计1,998条正向表层。锁定映射还保留115条有明确候选排除理由的记录；其中15处“司马云”是“司马云南”的前缀，不分派给NOM-001893。273是辅助稿记载的候选段落阅读范围，115是实际显式候选排除记录数；本稿不把二者混称为273条逐项排除，也不把未映射字串伪称已读用法。

逐处附件保留原`paragraph_id`、原映射行、字符起止、表层、原分类、原判断依据和正文UTF-8 SHA-256；审者可用锁定输入逐处复位上下文。脚本只执行已判定的映射规则，不以字符串命中代替文学识别。没有命中的用法不生成英文映射，也不宣称覆盖。

## N2：专业英语对应与限度

18项均沿已确认的复姓—名结构使用姓在前、无声调符号的标准汉语拼音。LOC《Chinese Romanization Guidelines》`SRC-M3-LOC-PINYIN`是已登记且内容未变的机构依据；其元数据原访问日为2026-08-26，本稿复用其姓名整体书写、拼音及无调号规范。LOC不决定人物身份、家系、语义或具体专名读音。拼音只转写已接受中文姓名，不把单字拆作英文意象，也不把共姓字串变成家族关系。

本包新增的专业来源只支撑实际称号、交际称呼与章题的局部英语对应：

- Mark Meulenbeld, “Vernacular ‘Fiction’ and Celestial Script: A Daoist Manual for the Use of *Water Margin*,” *Religions* 10(9), 518 (2019), [DOI全文](https://doi.org/10.3390/rel10090518)，访问日2026-10-06。引言称《水浒传》108人作“Demon Lords (魔君 Mo Jun)”。这为本地`魔君`提供跨文本分析性英语对应，不是本书精确用词见证、普遍一对一辞典等式或本书取材证据；不导入道教组织身份。
- Lucas Rambo Bender, “Three Narrative-Poetic Series from Du Fu’s Exile on the Western Frontiers,” *Journal of Oriental Studies* 51(1) (2021), p.49，[Yale托管论文](https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/a/3702/files/2021/08/Bender-Three-Narrative-Poetic-Series-from-Du-Fus-Exile-on-the-Western-Frontiers_cropped.pdf)，访问日2026-10-06。对杜甫诗句“舉意八極周”的分析使用“the world’s eight extremes”。本稿只借用可用的词组`Eight Extremes`，不称端木极直接取材于杜甫，也不把八极认作疆域或八卦。
- Hajni Elias, “Stele for Magistrate Jing Yun 景雲: An Eastern Han memorial stele from the south-west with reference to the Chuci 楚辭,” *Bulletin of SOAS* 84(1) (2021), 115–140, [Cambridge全文与元数据](https://doi.org/10.1017/S0041977X20003079)，访问日2026-10-06。文中用“Vermilion Bird (zhuque 朱雀)”。仅据此为章题中的“朱雀”提供英语词汇对应；不决定谁拥有这个称号、不把含问号的标题改成身份断言，也不声称本书采用该文讨论的宗教或天文体系。
- Enhai Lei and Xudong Hu, “Presentation and Analysis of ‘Three Teachings Syncretism’ in Song and Jin Poetry and Its Modern Significance,” *Religions* 16(1), 39 (2025), [MDPI全文与元数据](https://doi.org/10.3390/rel16010039)，访问日2026-10-06。表1将赠众道友二首写作“Two Poems for Fellow Daoist Friends”。这里只把它用作英语词组依据；不据此声称本书称呼源于该诗或人物具有真实道教身份。
- Aiqing Wang, “Cliché-ridden Online Danmei Fiction? A Case Study of *Tianguan ci fu*,” *Acta Asiatica Varsoviensia* 35 (2022), 281–314, [期刊DOI](https://doi.org/10.60018/AcAsVa.iray5065)，访问日2026-10-06。p.296将`道友`分析为“Daoist friend”，用于同道修行者之间的称呼。本稿仅借其说明地址功能与英语词汇对应；其研究对象是另一部作品，不用其版本文本或称名，也不把该身份断言移植到本书人物。
- Xiaoting Wang and Yixuan Li, “The Nameless Dao in Concealment: Historical Transformations of the Quanzhen Seven Masters’ Image from Antiquity to Modernity,” *Religions* 16(6), 801 (2025), [MDPI全文与元数据](https://doi.org/10.3390/rel16060801)，访问日2026-10-06。p.13 §3.2以“Senior Brother”译出另一部全真叙事里的`师兄`。本稿只据此支持可用英语称呼；本包关系判断仍来自本书M2与具体语境。

上述对应均以`analytical-equivalent`记录，来源ID、locators、访问日期及边界在拟议ENPR/source行中可追溯。这些来源只支持专业英语表达，不构成本书中文取源、直接借用、现实宗教归属或新增M2文化结论。`掌门`是另一个M3对象的跨包职务接口，`闭关`仅按本章题动作处理。

## N3：定名方案与六项文学检验

全簇的规范方案为不加调号的姓名拼音。复姓保持一个词，姓与名之间一个空格，多音节名内部连写；无语义翻译。对每项分别按语义、生态、音系、构词、语域、误联想六项检验。机器候选行保留短的六项投影，完整个体理由如下：

| Item | 中文／拟定英文 | 正文用法数 | 个体边界与六项检验重点 |
|---|---|---:|---|
| NOM-002171 | 欧阳天 — **Ouyang Tian** | 8 | `欧阳|天`只按姓名读音处理；不把“天”译作Heaven。欧阳道友是对话中的称呼；不据同姓推亲缘或合并人物。 |
| NOM-002307 | 欧阳群 — **Ouyang Qun** | 1 | 群是单字名，不是集体名；附近“我等”指同伴，不是欧阳氏群体。一次全名足以使用标准姓名，不制造短称。 |
| NOM-002367 | 南宫寒 — **Nangong Han** | 45 | 复姓一词。首次自称“南宫”只写**Nangong**；姓名全形仅在稍后的原文披露点写出，不把后知身份前移。 |
| NOM-002606 | 上官云 — **Shangguan Yun** | 6 | 与上官墨保持两个人名、两个owner。“上官老弟”作熟络的**Brother Shangguan**；保留长者对晚辈的语气于周围台词，不声称血亲。 |
| NOM-002686 | 司马如风 — **Sima Rufeng** | 5 | `司马|如风`姓名边界；不把如风改作“like the wind”。与司马云、司马云南、司马墨分开。 |
| NOM-002966 | 慕容卓 — **Murong Zhuo** | 50 | 与慕容云区分；“慕容兄”作**Brother Murong**，是交际称呼而非兄弟关系。“慕容道友”作**Fellow Daoist Murong**。SU-001916-P0059中身份未定的白发长者不指派给此人。 |
| NOM-001646 | 东临泰 — **Donglin Tai** | 1 | 保持M2的`东临|泰`。在首次披露锚前不把其改姓“向”；“向家老祖”是称谓，不是姓名。后文身份不回填本次首见。 |
| NOM-001836 | 上官墨 — **Shangguan Mo** | 45 | 个人名和称号分开。两处“黑衣魔君”作**Black-Clad Demon Lord**；P0032先仅报称号，P0037才在同一呼指中给出姓名。专名保持未加调号形式。 |
| NOM-001840 | 端木极 — **Duanmu Ji** | 128 | 个人名和“八极魔君”分开；称号作**Demon Lord of the Eight Extremes**。这一英语“of”不表示统治八方疆域。SU-000145-P0047先用称号、之后才给出姓名；不把姓名前移。 |
| NOM-001893 | 司马云 — **Sima Yun** | 1 | 只映射该对象唯一全名用法；不把15处“司马云南”前缀当成它，也不与司马云南、后出无名司马或司马炎合并。 |
| NOM-000101 | 司徒南 — **Situ Nan** | 1,031 | 905处全名写Situ Nan；126处姓氏短称只写Situ，不扩成全名。称谓留在姓名外；首次短称、呼告及后来身份披露均守本地信息量。 |
| NOM-000356 | 司马云南 — **Sima Yunnan** | 19 | 与Sima Yun严格区分。全名之外，称呼分别按语境作**Sect Master Sima**、**Fellow Daoist Sima**、**old Sima**；职位或贬称不并入本名。 |
| NOM-000508 | 慕容云 — **Murong Yun** | 65 | 与慕容卓区分。两处“慕容道友”作**Fellow Daoist Murong**；此称呼不宣称现实道教身份。 |
| NOM-000561 | 欧阳华 — **Ouyang Hua** | 201 | `Ouyang|Hua`照无调号拼音写；华的专名声调没有本地语音证据。不得把多音字的一般辞书读音说成此人已证读音，也不把“华”译成splendor。 |
| NOM-000706 | 申公虎 — **Shengong Hu** | 278 | 申公作为整体复姓；Hu为名的拼音，不拆成申／公两个所有者，也不把虎变成英语绰号。 |
| NOM-000970 | 司马墨 — **Sima Mo** | 69 | 67处全名和两处“司马师兄”都不扩展成其它司马名。保留司马墨与司墨子的原文当场争点、否认及后续称呼；司马炎的54处嵌套命中和未具名“司马”均排除。姓名出现不授权提前补出尚未公开身份。 |
| NOM-000981 | 欧阳隆 — **Ouyang Long** | 36 | 两处“欧阳道友”作**Fellow Daoist Ouyang**；与其他欧阳人物及宗门成员关系不凭姓氏推定。 |
| NOM-001343 | 欧阳慧 — **Ouyang Hui** | 1 | `Hui`是名字音节，不作“wise”性格评价；本行不推出性别、职位或个人经历。 |

八个旧拼音候选只把锁定候选的生命周期由`shortlisted`提议转为`approved`，文本、ID、旧receipt指针及原始英文审查文字不改；其调号对照仍为`rejected`。十个目前没有英文候选的对象新增REND候选，使用当前尾部后继ID。旧M3稿及旧英文行不因被引用而自动接受；本P逐项检验仍完整写在锁定案卷中。

六项测试的共通判断：

1. **语义**：只写M2确认的姓名结构和汉语读音，不附会天、群、云、华、虎、风等字符的英语词义或命运象征。
2. **生态**：保持18个owner与M2范围，不从共姓、前缀、相邻称谓或共同出场强并人物；实际短称、尊称和称号按用例映射。
3. **音系**：用无调号标准拼音避免正文视觉负担；不把机器转写或汉字常见读音说成人物专名读音证明。欧阳华特别保留声调未知。
4. **构词**：姓在前；复姓内部连写；名内多音节连写；姓名与职位、尊称、称号之间保持清楚边界。
5. **语域**：姓名在叙述、呼告及称谓组合中维持同一拼写；称谓可随人物距离变化，不因此改变姓名。
6. **误联想**：不导入宗族、血亲、现实道教职衔、古代官名或未经披露的真实身份；已列举的短称前缀误命中、异名争点和未知长者保持原界限。

## N4：逐处英文适配

正文1,990处逐用法英文映射都在`usage-adaptation-part-01..04.jsonl`，每处均连接到选定的canonical name candidate；头衔词另附ENPR依据。八个章题在独立附件逐题保留全题、源锚、散列、受控姓名子串和其它暂定短语。

实际表层适配规则：

- 全名使用所选标准拼音；当姓名紧接“的”且英语句法为所有格时写`Name’s`，不把“的”机械逐字翻译。相邻“八极魔君端木极”与“黑衣魔君上官墨”分成标题与姓名两个span，并另记其英语同位序列，姓名不提前到更早的称号用例。
- 单独“司徒”只写**Situ**。单姓加修行者称呼“道友”作**Fellow Daoist [surname]**，只表示此处修行者交际称谓，不作真实宗教组织成员断言。`司马师兄`作**Senior Brother Sima**，保留师承辈分，不改成亲兄弟。
- “司马掌门”作**Sect Master Sima**，对应独立M2对象NOM-002005（掌门）。该对象当前尚无本包英文方案，**Sect Master**仅作具体、待该对象M3包审理的接口词，不是它已接受的M3翻译，也不并入Sima Yunnan姓名。
- “司马老儿”作**old Sima**，语气保留宋青熟人间嘲弄，不陈述年龄。`慕容兄`和`上官老弟`分别用**Brother Murong**、**Brother Shangguan**作交际称呼，不凭英语Brother称呼建立血亲。后者的年长者对晚辈语气仍由对话承载。
- “八极魔君”逐处作**Demon Lord of the Eight Extremes**；其首用SU-000145-P0047只有称号和自称，没有姓名。后来标题与端木极紧邻时写同位结构，不把其余后文经历放入首见。词汇对应是分析性的，禁止推出领土统治、借用来源或固定教派身份。
- “黑衣魔君”两处作**Black-Clad Demon Lord**，P0032保持只有称号的首见，P0037才紧接“上官墨”。该称号不属于姓名，且当前forms表没有相应表层行；本包不删掉实际称号，也不虚构其已受控。

章题拟稿如下，问号与感叹号均保留：

| Source unit | 中文标题 | 英文标题建议 | N4限制 |
|---|---|---|---|
| SU-000343 | 司徒南 | Situ Nan | 仅标题姓名。 |
| SU-000404 | 二代朱雀？司徒南？ | Second-Generation Vermilion Bird? Situ Nan? | 两个问号保留；疑问不改成认定。`Vermilion Bird`为专业英语对应，未在本包指定给某一朱雀人物或标题owner。 |
| SU-000409 | 司徒南 | Situ Nan | 仅标题姓名。 |
| SU-000430 | 慕容云 | Murong Yun | 仅标题姓名；不与慕容卓合并。 |
| SU-000660 | 司徒南再次闭关 | Situ Nan Enters Seclusion Again | “闭关”按动作理解；此处不把它设成受控术语。 |
| SU-000872 | 司徒南出关 | Situ Nan Emerges from Seclusion | 保留与前题相反的动作，不把“出关”改成突破境界。 |
| SU-001182 | 司马墨的秘密 | The Secret of Sima Mo | 所属关系保留；不把秘密内容提前揭露。 |
| SU-002061 | 你是司徒南！ | You Are Situ Nan! | 保留惊认和感叹，不附加新信息。 |

章题中的“朱雀”在本题保留为问号里的**Vermilion Bird**，但不选定NOM-000467、NOM-000474、NOM-001143或其它朱雀标题对象，也不把“二代朱雀”转成肯定身份。`闭关／出关`只给本章题的动作英语，不将尚未形成的术语行宣称通过。SU-001182的全名只在原章题出现时给出。

`玉简`是司马墨周边情节中的另一概念，不是司马墨姓名组成，也非NOM-000970的别名。当前TERM-0055的`jade slip`定义明确限于NOM-000068；本包不把这个词扩大到其它所有表层，也不重判该对象M3状态。

## 两项局部M2形式修订请求

这些是具体的受控中文表层冲突，限制标题alias受控晋升；它们不否定已完成的姓名拼音或1,990处英文映射，也不要求重开整个M2。

1. **FORM-000201锚后移。** 当前登记为NOM-001840 `八极魔君`，first anchor为SU-000151-P0006；锁定N4全量映射中更早且确切的同一标题已经出现在SU-000145-P0047（“我八极魔君”）。这是29处实际标题用法中最早一处。建议由适用M2任务仅校正该FORM行的`first_source_unit`和`context_anchor`为SU-000145、SU-000145-P0047，保留form ID、owner、中文表层、关系类别和其余证据。不会在本job改forms.tsv。
2. **上官墨标题漏登记。** 当前M2 item notes明确“黑衣魔君”是上官墨称号，不是另一个人物；锁定全文映射核出SU-000136-P0032和P0037两处实际称号，但现行forms.tsv没有对应行。建议适用M2局部审阅最小新增一条`title-surface`：item NOM-001836，中文`黑衣魔君`，首锚SU-000136-P0032，source_status clean；当前最大FORM ID为000551，FORM-000552仅为此刻建议的下一个可用值，**未分配、未保留**。

候选term库中相应ALIAS-0023（Black-Clad Demon Lord）与ALIAS-0024（Demon Lord of the Eight Extremes）仅列在条件差分中，不在当前正式候选overlay，不纳入本次subject。两个ID也仅是当前未占用尾部建议，不保留。须先完成相应M2行审裁；若M2修订被接受，重新捕获M2 snapshot并重算所有成员subject与batch input manifest。正式root candidate不得使用本稿当前哈希越过新的M2状态。

## 提议行差分与机器哈希

`M3-N2N4-0078-row-proposals.json`给出源表SHA、全部18项`items.tsv`生命周期／owner变更、18条现行`name-analysis.tsv`的仅英文字段变更、8条旧候选状态更新和所有新precedent、rendering、source元数据、entity行的完整before/after或append数据。中文source fields、forms、M2 notes、原始正文及历史收据均不作为本包修改目标。新增ID按现行最大值之后的未占用值核定：10个ENT-000744—000753、10个REND-003452—003461、ENPR-001712—001730；LOC来源沿用原ID。两条title alias候选仍只在待M2完成后的条件差分内，未纳入当前subject。

`producer.json`和差分文件记录由`scripts/novel_pipeline.py`规范函数实际计算的18项M2 subject、18项投影M3 subject、package input manifest及batch subject。这里的M3字段`approved`只构成“若C/A接受后安装这些行”的假设投影。它不表示C/A已读、M3 QA已跑、receipt已生成、正式表已装配或任何对象被接受。标题alias及中文行都没有混入当前subject；局部M2修订一旦进入正式输入会令现有散列失效。

## 冻结交接

实际task ID取本job宿主记录。输入、候选表基线、pipeline、M2 snapshot及各附件SHA在[`handoff-locks.json`](handoff-locks.json)列明；不把会变化的宿主`request.json`、`stdout.jsonl`或`stderr.log`列作不可变文件。写完哈希后完整重读本job锁定输出，核对1,990处正文正向用法、8个章题、115条显式排除、18个selected rendering与两项M2请求，再冻结本P稿停止。
