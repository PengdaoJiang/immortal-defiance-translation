# SU1656P38 — 三姓名与完整独白的独立反审 C

2026-11-01 UTC。实际 C：`/root/review_1656_three_names`；实际 P：`/root/resume_1331_1338_drafts`。两者不同。本 C **建议支持 P 提交的完整 P38 英文及无注状态**，没有要求换字的阻断；它不是 A，不解除待独立 A 的 hold，不批准全章，也不替 P 重做或代签全50段双核。

拟正式地址：`data/editorial/m5/local-20261101/v11-1652-1659/local-issues/counter-review/1656-three-names-C.md`。本候选只供 root 放置；root 是唯一正式写入/Git者，须由本人核正式件与本候选逐字相同后冻结。

## 1. 实读输入、版本与准确范围

我完整读了以下两件正式输入，实算长度和 SHA256 与派发锁相同：

| 输入 | 字节 | SHA256 |
|---|---:|---|
| `data/editorial/m5/local-20261101/v11-1652-1659/local-issues/producer/1656-three-names-P.md` | 10478 | `8EDE58D1F176E880FA75AB8BBA24F3AEA57CDFECB56AFC186DD1B21F805C4C00` |
| `data/research/m5/local-20261101/1656-three-names-P-sources.md` | 4078 | `A638AA187A2E54073619D2671C8E63B45542F78856539447494649FFB1EA680A` |

直接源为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；`data/source/history/source-units-8E0A7047DCB2.jsonl`，1370066B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。两整文件锁本次重算相符。SU1656为显示第1666章《祭奠》，50段，unitcritical `BB1B477B26C4C844EB2E34495231C9A52ABFBC232A453A4DC95B81032DADA2A2`。P38 source_line101638，critical `05AD3F41EABC2D0CC0F2C8EEDDCD28B3A87ED8BF2ECBF9BFB997077CEBA79D7C`，patch_ids[]。

实际直接阅读是 P30–43 的完整 zh_critical 与 P50 的完整 zh_critical，P38完整英文逐句双语反审后再通读。P30–36交代英魂赴阵与旁观者悲敬，P37–43固定说话者、呼告性质和后续动作；P50只用于确认范围排除。不声称我读了本章其余全部英文。P的全章检查记录仍归P，不能用机械锁替代本C的文学判断，也不能把本C范围冒写成全章反审。

## 2. 受审完整联合对象，非三词脱离许可证

完整英文（UTF-8，无末尾换行）470B / `3393D98B4328BC7696DA3F2D94C87BA5860EDF4E53F39D99D093B09A20EB0A8C`，本次从锁P提取后实算一致：

> “Lü Cai… Li Dong, Chang Yi… are you here as well…? You died in battle so long ago. Only I am still in this world… Back then, we too wondered why the Inner and Outer Realms were at war… What a cruel turn of fate. Now I have become a driving force behind the very war that once filled me with rage and resentment… We swore together that we would change all this, destroy the Great Realm-Sealing Formation, and let the Inner Realm break free of this world…

**文学注状态：无注。** 对应 native segment.notes 应缺省，不能偷换成正文注释或把 JSON null 冒作已检查的字段缺省。此处联合锁是独立的审阅对象描述，不要求修改 native schema：用键 `notes_state`=`absent`、`paragraph_id`=`SU-001656-P0038`、`source_critical_sha256`=上述P38锁、`text_en`=上述完整字符串；Python `json.dumps(obj,ensure_ascii=False,separators=(',',':'),sort_keys=True)` 的 UTF-8 字节、无末尾LF，632B / **`3988F5DC65228410E6DCDFF031AE27E95F196B7420EB8C1B10EE0BE431B985D2`**。任何姓名替换、正文删节、加注或源义变动均不是这个联合对象。

## 3. 三人、姓/名结构与外源的独立判断

P37明写战老鬼望着漂过的魂而神色低落，P38三组呼名后接复数“你们”，再说他们早已战死、他仍在人世，并追述共同猜测战争缘由和共同誓言。这里是向旧同伴的私人呼告，不是三门功法、三个境界、一条并合长号，也没有组织正式命名。姓在前、名在后的 **吕|才、李|东、常|易** 是最合当地句法及普通人名形式的分析；但小说没有直接给三人的家谱或释名，不能把这个分析扩成作者已详述的族谱事实。

我于2026-11-01 11:02 UTC直接打开并读了下列教育部词条的实际读音/释义，不只沿用P摘要。所有外源结论在此作有限转述：

| 直接词条 | 实读支持 | 本地裁断与不能推出的事 |
|---|---|---|
| [呂·简编本](https://dict.concised.moe.edu.tw/dictView.jsp?ID=15703&la=0&powerMode=0) | lǚ；姓氏义，另有律吕义 | 支持 Lü 的元音及可作姓；不是吕才身份、朝代或音律职业证据。 |
| [李·修订本](https://dict.revised.moe.edu.tw/dictView.jsp?ID=3429&la=1&powerMode=0) | lǐ；姓氏义及植物义 | 支持 Li；不能由植物义补梅李象征或把本名译成树木。 |
| [常·简编本](https://dict.concised.moe.edu.tw/dictView.jsp?ID=32163&la=0&powerMode=0) | cháng；姓氏义及恒常、普通、经常等义 | 支持 Chang 作为姓；不能单靠字典裁定常易必为概念短语。 |
| [才·修订本](https://dict.revised.moe.edu.tw/dictView.jsp?ID=9756&word=%3D%E6%89%8D) | cái；才性/能力等义，也载姓氏及语法用法 | 支持 Cai 的音；并不证明此人天赋杰出，更不能因才亦可作姓而倒置吕才。 |
| [東·教育百科所载教育部简编/修订条](https://pedia.cloud.edu.tw/Entry/Detail?title=%E6%9D%B1) | dōng；东向、主人及姓等义，定义正文已读 | 支持 Dong；在李东中的第二位置及人名平行结构，胜过方位称号读法。未把P记录的另一失效嵌入定义算作本次证据。 |
| [易·教育百科所载教育部简编/修订条](https://pedia.cloud.edu.tw/Entry/Detail?title=%E6%98%93) | yì；容易、和易、交换、改变、姓及经典简称诸义 | 支持 Yi，确认“变易”只是可讨论的词义材料；没有证明本名引用《易》或人物具有变易哲学身份。 |

反审要点不是“字典出现姓→完整姓名已证明”。才、东、易也有姓氏用法，恰好说明字典无法代替小说的词界判断。真正的正面依据是三组并列称呼与其后人的死亡、共同往事和誓言；字典只检验拟用姓及标准音读是否成立。

### 三个具体选择和真实代价

- **Lü Cai：支持。** 去掉 lǚ 的声调符后是 Lü，不是把区别元音的两点也删成 Lu。此 UTF-8正文没有迫使 Lyu 的技术约束，也没有该角色自定罗马字拼写。Talented Lü 等义译会把未作评价的名字变成才能绰号。相同“吕才”字形不能把旧同伴认成历史同名人物：本段没有时代、身份、著述或事迹的正面连接。我不据“未搜索所有史书”宣称绝无作者联想，只裁定现有证据不足以在英文中落实历史同人或典故；不为证明否定而展开传记追猎。
- **Li Dong：支持。** Li 与 Dong 的分词、姓先名后及大小写自然保持并列人名辨识。East/Eastern Li 会使读者优先接收方位标签，源文既未释名也未赋方向性角色。保音确实失去东字即时可见的意义，但这里不能以补足一层潜在字义为由虚增绰号。
- **Chang Yi：支持。** Constant Change 可以展示“常/易”的字面张力，是值得比较而非荒唐的语义竞争项；然而当地没有把两个字展开成命题，也没有让名字承担经典说明。把第三人改成抽象英语短语会破坏三个旧同伴相同的称名层级。Chang Yi保称呼而牺牲可能的常/变联想；这是真实损失，不是认定中文毫无文学回声。

## 4. 声源、在场问题与完整句子的反审

1. **在场不认证。** 源文“你们也在这里么”是真问题。英文 `are you here as well…?` 保留这一悬问；眼前确有漂过的魂，不等于叙述者确认其中三道魂分别就是这三人。后句的战死与共同过去是战老鬼自己的回忆，不能回填可见外貌、应答或三人已经融阵。
2. **P中“alone”的说明收窄。** P37只把战老鬼写在一处空旷星空中，没有另叙当前交谈者；并未明说这一空间绝无其他生者。P的该词可作“独自入镜”的场景概括，不能充当排他事实。目标P38并未把alone加入英文，因此本项不要求返修载体，也不是对P全部解释不加区分的背书。
3. **生死与群体边界。** `Only I am still in this world` 在紧接 `You died in battle` 的呼告里指他们这群旧同伴的生死对照，不是宣判整个修真世界只剩战老鬼一个活人。不加“of all living beings”。`so long ago` 保很久以前，不制造确切年份。
4. **战争与责任转折。** `we too wondered why` 保共同追问/猜测而非已知答案；英文较“speculated”自然，略少显式推测动作，是可接受语体取舍。`What a cruel turn of fate` 把没想到的惊悔融入感叹，牺牲“未预料”的逐字形式，不虚构命运之神。`a driving force behind` 保主动推动和一名推动者，既不降为无辜旁观，也不升为唯一发动者。`rage and resentment` 保两个相近但不同情绪。
5. **誓言与时间。** `We swore together that we would` 保过去共同誓言，后接改变、毁阵、走出这片天地三个欲为目标；不写成三项都已完成。`let the Inner Realm break free of this world` 对集体/地域作源文已有的转喻，保挣脱局限的愿望，不补“已到仙罡”、具体路径或新的具名世界。较逐字“walk out”更顺英语，但仍是人物愿望中的解脱，不是旁白认证其今日行为正确。
6. **完整连续话语。** 省略号形成断续悲悔的独白，而不是给三人加正式礼仪唱名。P38末无闭引号，与源P39继续同一话语再闭合相合；不把开放话语误修为技术漏符。P39尚未说明的秘密和P42体内力量的身份不应提前塞进本段。
7. **无注：支持。** 三名字义没有被作者解说，读者此刻需要感到说话者念到旧人而非阅读无证的命名学。加历史同人或常/易哲理注会把可能联想抬成正面依据，并打断独白。无注是本次比较后的选择，不是“拼音自动免研究”的规则。

## 5. 有限当前检查及实际旧边，不另开全史任务

### 三姓名的既有实体检查

实际精确查了 `data/termbase/entities.tsv`（625286B / `B05F7FB0761CA85CD2B1CCF6C312F8AF346D99F1EAE81673EA4D73542DED449F`）及 `data/nomenclature/items.tsv`（2321137B / `92F748AAE16EA472D82C9208E28801DEE4E919BFAC0137D58FC61F31886F973A`）中的吕才/呂才、李东/李東、常易，无命中。

root随后指明现行直接 reader：`data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json`（1963574B / `57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683`）。按其明载 `source_git_commit`=`340d9c4e502b9ae3a60f0f9593f50b4d82941674` 和 `original.path`，实际只读 Git 中 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json`，3574418B / `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`，长度/锁相符；199个item_records中上述精确字串均未命中。这个有限检查没有找到可直接继承的三个人物完整映射，不证明所有历史材料不存在它们，更不等于全199项文学重审。三名仍应按本次新局部应用经过独立P/C/A，而非伪挂旧owner。

开始曾把缺少的 `*.producer.json` 当作工作树路径打开，得到 FileNotFound；那次没有读到原件，不算成功阅读。现已由明载reader/固定Git原件补齐，无权限拒绝、无未解读取阻断，也没有全库追hash或恢复旧树。

### 保持原责任的两个直接接口

- **造化弄人。** 实读 `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-use-decisions.md` L321，143649B / `9FD09E47B3944C5E8ADE80B95B073A8CD84864362771A6B4E5F3D1D146DADC9D`，直接列SU1656的 `fate's cruel turn`，且区别英魂主动融阵与香魂。实读同目录 `C-DD-use-review.md` 适用U1/U2段，15930B / `3E4F3180D557975684D17EAE9B33DB21EAEC4A7FD53B7800605D15F1F25A6461`，以及完整 `adjudication.md`，13044B / `0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3`。它们的声源、普通用法不物化和原有效分流继续有效；本C没有重签206项，也不把这一已准路线说成今天新发现的宗教命运实体。
- **封界大阵。** `data/termbase/terms.tsv` 的TERM-0487当前主形一致。直接 reader `data/nomenclature/batches/attempts/M3-N2N4-20261011-FORMATIONS.cultural-20261022.producer.reading.json`（981551B / `53CC625C5D9BC19E959D213C370F6EFAD531C6D145C80D6785FD122998D59601`）明载同一固定Git提交；实际原件 `data/nomenclature/batches/attempts/M3-N2N4-20261011-FORMATIONS.cultural-20261022.producer.json` 为1382977B / `4B966005B42AFFB5C3AA978A81526D11F53FECA07288B95F30979192F8F0602B`。实核item_records/27的selected、owner、完整语义投影及effective继承链，NOM-000897→TERM-0487/REND-002060。现行同前缀 `-counter/counter-review.json`（23676B / `C7F72F51E03A47C775DB053CB7908921D29B1E80BA7F8B69839E1917C92AB019`）item_reviews/27、`-adjudication/adjudication.json`（59131B / `2AA405828C394150451AD3754369D95A66C30424BA7D554526FAF7D812BFD409`）item_adjudications/27，均明确继承旧有效判断而非新全读。必要旧文学边实际读了 `data/nomenclature/batches/attempts/M3-formations-20261007-complete/original-evidence/01a11487-b554-7472-adff-ac8376b8e09c/formation-renderings.tsv` row29（49236B / `BB950FEB08F51DF3E605389AD57AAF03CF7B0BB838E9489FF443F10B8E5CEBA7`），同complete目录 `item-review.tsv` row29（17989B / `C69569F9518CCBF0F1E72B64D7FE84BC03AF3375BBAB4BE8FB5B36F7FF65A515`）及完整 `adjudication.md`（4391B / `01CE8576A62D41E95F68BF9F03F5569953EA4D51F8DEA6555709AE644BAC0309`）。主形Great Realm-Sealing Formation成立，1508战争义例外不取消这里明确阵名；P38回忆的是旧誓言，不把先前被毁的阵与当下英魂加入的阵强并一物。

Inner/Outer Realm在本段分别是战争双方的既有地域/群体称呼，本C没有提出新地理名或调整旧root；它们的既有有效条件按P实际承接。未把任何excluded english_precedents条目当英语先例。上述局部核查旨在排除当前姓名冲突和这两个真实载体接口，不递归重审整套M3或搜遍所有历史附件。

## 6. 建议处置与不能连带放行的边界

**C建议：支持第2节精确完整联合对象，含 Lü Cai / Li Dong / Chang Yi 与无注；不要求P返修正文。** 第4节对“alone”解释的收窄作为本C独立限定保留，不当成源中已明示的事实。应由第三个真实、不同任务身份的 A 阅读锁P、锁研究、本C及必要直接源，明确裁定，不能把本建议登记成已接受。

适用条件为：三个名字仍只指这次呼告的旧同伴；ü保留；姓先名后不倒置；不添历史同人、宗教/哲学典故、才能/方向绰号、亲缘/排行/性别设定；是否在场继续为问；过去死亡、共同旧誓、现时推动战争的转折及开放引语仍在；无注状态不可悄然变化。

P50“马师伯”是姓加辈分/关系称呼，不是本对象新增的全姓名或人物传记，本C不连坐扩大到它，也不从这次三姓名判断预签其全部译文。其余章/局部已有链仍各自有效、各自保hold或解除状态；本C不更新它们，不重做中文静校、不改源文，不涉及现成英译/目录、M6/M7、helpers、上传、提交或正式库写入。
