# SU1832 左邹／黑山道：四完整联合独立 C

- C task_id：`/root/review_1832_two_names`。
- P task_id：`/root/resume_1315_1322_drafts`；我不是该 P，未制作其英文或本案释名。
- 日期：2026-11-02 UTC。
- formal_target：`data/editorial/m5/local-20261102/v12-1825-1832/local-names-03/counter-review/1832-two-names-C.md`。
- 结论：**建议原样采用 C01—C04 四个完整 source/en/notes 联合，保留 P31 的现有整必注；无强制返工。** 这是独立 C 推荐，不是最终 A、正式写入或 SU1832 全55段验收。

## 1. 锁定输入与实际阅读边界

已全文读下列两个正式域原件，包括 P 的全部候选比较、指代解释、既有边声明、限制与四条 JSONL 的完整正文和 notes；不是只读姓名字符串或中文摘句。

| 输入（相对于本批 `local-names-03/producer/`） | UTF-8 bytes | SHA-256 |
|---|---:|---|
| `1832-two-names-P.md` | 11146 | `516A1158217BF4CAC41F94C183DE7078DBE63E338F107C54841729ABA38471C7` |
| `1832-two-names-carriers.jsonl` | 3232 | `09128829FA54F4B9D6A14AC57B083E86EB921F68CE4049D36966B5C4464B3DAA` |

原生中文按 ID 读取 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，完整连续读 SU1831 P31—55、SU1832 P1—32 的 `zh_critical` 与各段 `patch_ids`，重点用于三追者、救援师父、阻止逃者的另一老者、四人回述的区分。另按 ID 读取 `data/source/history/source-units-8E0A7047DCB2.jsonl` 的 SU1831、SU1832 记录。SU1832 是 V12、display1841《惊变！》occ1、55段，unit critical 为 `742F671C5AC07B8283EAB61E7BAD43F7F2DFA2FD051604D09D8E13F26FF70C6C`。本 C 不以读过部分后段中文或 P 的全章自述代替全章英译验收。

四目标的原生 `zh_critical`、段 critical hash、source_line、patch_ids 与锁定 carrier 一一相同；四段 patch_ids 均确为空。SU1832 P6 原生 `PATCH-GLOBAL-0112` 是“嘎然而止”→“戛然而止”，我消费的是已生效 critical，未提新校改，也没有用 unit 层空数组否定段补丁。

### 当前 PERSONS／0080：有限而真实的检查

实际定点查了当前 `items.tsv`、`forms.tsv`、`name-analysis.tsv`，以及下面四个 reader 的 item_records 与准确两称／英形／本单元锚；没有取得可直接发射本案两整称的阳性旧准。不把此结果写成“全史无名字”。

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json`，SHA `57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683`。
- 同域 `M3-N2N4-20261011-0080.final-m2-20261015.producer.reading.json`，SHA `88F60016366C660F643C8784BB439008218E5F16280901CB966115C7FF254C29`。
- 同域 `M3-N2N4-20261011-0080.rework-01-20261015.producer.reading.json`，SHA `F2DE7204611761F9353FD8321B737E40335CB33172FC349617CA6E60207EF5CB`。
- 同域 `M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json`，SHA `B09F0049724632C2B5E19931DCF65ADF7E75B321A1ADA638DCC44667329935C8`。

0080 这些 reader 大量记录只是 `original_record_ref`，故我没有把 reader 未命中当内容不存在；沿其明确实际边打开了同域 `M3-N2N4-20261011-0080.final-20261013.producer.json`（6997281 bytes；`8CE1A825687F30A12D67B23DB7477116E8903647340882B9642A72F960DEF0F4`），对280个实际 item records作同样有限词面／本单元定位，仍未取得本案直接整称许可。这是该明确原件的有限检查，不声称逐项文学重审或搜索所有附录、排除项、全书旧史。当前 next-locals 的红儿三用变更不产生本两称许可；其余有效继承不被此案重开。

P 报告的 TITLES／ORGANIZATIONS 查询及旧 PERSONS 查询保留为 P 的实际工作说明，不冒称我重做了它们。姓名构形、道的类别、师徒关系在下面按本地源句独立审定；拼音形式、组件准根、旧排除项或有限未命中均不是免审凭据。

## 2. 源内所指：不能混成一个老者或五人

SU1831 P32—34给出三个持续追随的神识，P43、46显为三人并分逃；P47—50由傀、蚊王追击其中两人，P51—53第三人被火口追吞并喊“师尊救我”。P54—55地下回声“住手”，紧接 SU1832 P1—4土拳来援、拳散、土黄身影遁走；P6—7第三追者死亡，P8—21王林追杀这个来援而逃的修士。P16才从附近洞府走出另一位苍发老者，P17—20把逃者打回；P21死者不是他。

P22自报“老夫左邹”的是这位仍在场的苍发老者，“此人……已经身亡”是刚死的逃者。P29其他散修现身后，P30说“左前辈”的说话人敬称这个救场老者；P30“此人”“其自身”指已经离去的王林。P31的“黑山道师徒四人”回顾前述师父加三个追者，**四是师徒合计，不是师父之外另有四徒**。P32再次发话的苍发老者与左邹同指，当然不能同时把黑山道也定为该仍生还的老者。该角色链为人的称谓解释提供正证，而不是以“没有组织条目”反推人名。

## 3. 两称及最强竞争处分

### 左邹／左前辈

赞同 `Zuo Zou`：P22的完整自报与P30单取“左”作敬称姓头互证，足以按姓左、名邹保源序分写。不是看到两个汉字就默认姓—名，也不是以现实姓氏频率代替书内证。连写 `Zuozou` 在本例反而抹去已有姓证；倒序 `Zou Zuo` 无依据；`Left Zou` 将姓名首字作方位昵称，与呼语不合。

赞同 `Senior Zuo`：它保称谓礼貌和辈分而不替说话者建立师徒关系。`Master Zuo` 在刚有师尊求救的现场尤其容易误接那个死去师父；`Elder Zuo` 可在英语门派场景读成宗职。Senior略带译文称呼感，但此处短句可接受，且没有添加确切年龄、职位或宗派。P22的“I am”不逐字重演“老夫”，叙述的 gray-haired old man已保年老外貌与自报人同一性；无需专门名法注。两次明确空注均赞同。

### 黑山道

赞同**只在这两条、按当前整注条件**使用 `Heishandao` 作师父的完整称谓。正文 “Heishandao and his disciples” 确实选择了指人读法，不能称音译没有语义承诺；本地呼救、来援、四死者回述给它足够支撑。连写仅避免无证姓界或把 Dao独立拆成另一术名，不认证黑／山／道的姓名学内部构成，更不证明它是本名。

`the Black Mountain Daoist and his disciples` 是实质强竞争，不是可凭“非纯道教”排除的路线。它保留黑山的山色图像并让道的修行／宗教称谓联想即时可读；缺点是在源只给“黑山道”而未给“道人／道长”的此处，把道明确补足为一个职位／人物类别。不能断言这种补足必错，但当前保整形、把选向写进首注的方案较少锁死这个未展开的尾字。P所说“道可作道人／道者省称”在此仅是候选解析，不升格为有外部出处的确定词源；本 C 未新增传统身份、真实组织或直接借典断言。

`the four master and disciples of the Black Mountain Way` 的组织／修行途径读法也不能语法性排除。“师徒四人”可以依附于某体系名称，不会因人数或当前ORG查无整形便自动消失。不过本地只连续交代一个来援师父及三个弟子，没有另立组织成员制、黑山住地或Way的活动；把所属关系直接加成 `of the ... Way` 在当前会增设体系名读法。人称方案较连贯而非唯一可能。首注必须真实保留这个竞争，不能改成“中国原文明确是某人的名字”。

`Heishan Dao` 没有比连写多出源内分界证，且可能令读者误作姓／名或独立Dao名；`Black Mountain` 丢道；`the master and his three disciples` 虽关系顺却删整称。均同意不采用。现选确实牺牲黑山即时意象、道的即时类别感；这是本场为不擅展开的具体取舍，不是今后所有道号都须拼音的规则，更不是今后 `Daoist` 路线禁令。

## 4. 四个完整联合逐项处分

完整 source/en/notes 以已锁 carrier 的对应 joint 为准，不在 C 再制一套全文副本。下面的推荐涵盖整段，不仅名字。

| joint / source paragraph | source_line | source critical SHA-256 | EN bytes / notes bytes | C处分与准确注态 |
|---|---:|---|---:|---|
| C01 / SU-001832-P0022 | 112005 | `D5359BFF312DDE47846045E471426D6B353F752AD46706DD409C9003E9090302` | 409 / 0 | 原样推荐；notes明确空字符串 |
| C02 / SU-001832-P0030 | 112013 | `3F92FA3455804C69E8189C77F7DF167F25334E43970039C63DF511C170E78312` | 221 / 0 | 原样推荐；notes明确空字符串 |
| C03 / SU-001832-P0031 | 112014 | `2804BCD84CAC8D6718B43C93409851806AE73A2A76836CAC7DD6D614AEB47490` | 222 / 179 | 原样推荐；首用必须保下面准确整注 |
| C04 / SU-001832-P0032 | 112015 | `680A23DCA628D92CEA6EB554D0285BB9C41B7A053EC094F9E20740FC3016E38E` | 285 / 0 | 原样推荐；notes明确空字符串，不重复P31注 |

**C01 整段。** 自报、先挑衅已死亡、请停道法、低地理由、保护散修根基、老者现空抱拳远望的各动作及话语关系均保留。`disperse this art` 略有修行译语感，但准确回指仍在作用的道法，不冒充新专名；`lowest-lying ground`不将草原改为高原。`It must not be damaged`与后面恳止毁地同向；`land that sustains`把根基的生活／立足基础译明，未制造灵脉或地底产权。句中地形断言仍是左邹的劝止理由，不能让P25王林的地心推论倒灌成此人的解释。gray-haired old man、midair、in the distance、clasped his hands保叙述事实。无须因Zuo Zou本身另加注。

**C02 整段。** `acted decisively`保行事果断，虽未另显“还是”的赞许转折，随后对不可招惹者的惊惧足以保语气；不影响归属。`This is no man for us to provoke`在整句内可读为这人不可招惹，不是说王林非人。傀、兽、本人三层评价清楚，`He himself is formidable`不硬推“比另二者战力更高”。`must belong to a school or order`保发话者的确信推断，不当作者授予王林宗籍，也不生产新组织。空注足够。

**C03 整段。** `He kills without hesitation`／`in quick succession`保杀伐果断、连续杀死四人的评价；`All four of them—Heishandao and his disciples—`保持总数四，未变成一师四徒。前文有傀、蚊王、本源真身执行，不妨碍源中旁人把杀人归于王林；英文未额外说他每次都亲手杀。`ruthless`保狠辣；`by his appearance, he is clearly a cultivator on the demonic path`仍是旁观者据外貌作强断定，不是叙述者确定魔修身份，更不是非人恶魔种类。首次整注准确文本为：

> The English reads 黑山道 (Heishandao) as the master's designation. The wording could also evoke a Daoist title or a group's name; it does not explicitly expand 道 ('Dao/way').

这179-byte注的SHA为 `E6E6DFE361407779525F677A992D96E038213EAFE209C8D588665E7D769FE846`。其第一句明确是英文选读，不伪称源已经消歧；第二句保title/group竞争并说明未展开道。`master's designation`包括人的称谓／道号，不等于可证明的世俗姓名；Daoist title与人的designation可以相交，不应据两句并列再误造互斥人物。注本身简短、可理解，没有后事泄露。**删注、弱化组织竞争、改成确定真名或截取前半注，都不在本推荐内。**

**C04 整段。** 四人及所属关系与P31一致；`have only themselves to blame`保咎由自取，`They followed him for days`保左邹对整组的追随指控，不要求在叙述里额外展示第四人逐日跟踪。`They're dead, and that's that`保“死了也就死了”的冷硬；`Let the matter end here`保掀过此事，未偷偷校中文。“散了吧”与沉声、转身、融地离去明确为那个仍生还的苍发老者；英文没有把这次说话交给Heishandao。转身一晃的速度未逐字另述，但merged with the earth and left仍连贯保瞬变退出，没有反造地道。P31刚已注明，本段同一复称不重复注合理。

## 5. 必要既准边的继承与不扩签

P22实际出现的 Celestial Bull Province／Heaven's Reach Grassland，沿当前 `M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.reading.json` 的 `/item_records/156`、`/item_records/166`，实际读到其明确原件 `data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json` 的这两个完整记录；并读当前同批 counter `counter-review.json` 的 `/item_reviews/156`、`/item_reviews/166` 与 adjudication `adjudication.json` 的对应 `/item_adjudications` 及其继承范围。其条目是 NOM-001313、NOM-001338，保有效全文条件，不将旧 raw expression误当现选。

本案继承天牛洲的省域类别而不当牛兽；极天草原为低平开阔地，Heaven's Reach是文学构式而不是高海拔、天体尽头或词源确证。P22明确lowest-lying，与已有条件相合。未重选这两个旧名称，未重新裁全部PLACES。P提到但本四句不承载的 Pill Sea、Eastern Region、Kang Ren，以及本场其他既准名根，按既有有效范围留在原链，不因本案重根，不由其组件或旧准给Zuo Zou／Heishandao背书。P35、38以后是否合条件不是这份C的新签名范围。

对P其余说明的完整处分：有限查询未命中应保持有限，同意；姓名与黑山道为真实本地新构形而需独立C/A，同意；四joint准确注态同意；其他51段“双核”仅是原P本职报告，不被此C继承成已审；P17有手、P42倾盘、P49云涌所述处理不在本次签名内，既不返工也不借此放行；整55 held和原8范围不自扩继续保留。

## 6. 交接状态与首确认

mandatory_rework：无。current_blocker：无。下一动作：root将这份准确C候选按formal_target接域，交真实不同身份A读取完整锁定P、wholecarriers、此C和必要原生中文；是否最终采用由该A决定。无需叫P再对同物formal cmp，也不设置作者末次同物复核门；准确首确认后的技术同物继承由root承担。若改四joint的任一正文或注态，则那是实际改变，不由本签名自动覆盖。

本C作者确认本文件为本人完整独立反审意见；输出的首次准确bytes/SHA-256随交接消息给root，由root技术接域。仅写指定候选文件；未改正式库、治理表、Git、备份、原中文、全章英稿；未调用助手／桌面、未查英文版、未进M6。C的推荐不解除全55未完成的独立终审，也不构成全史阴性证明。
