from pathlib import Path
import json,hashlib
root=Path('.')
tmp=Path('[historical staging path omitted]')
p_rel='data/editorial/m5/local-20261031/v10-1548-1555/local-issues/producer/1549-primal-seal-P.json'
p_raw=(root/p_rel).read_bytes(); assert len(p_raw)==6490 and hashlib.sha256(p_raw).hexdigest().upper()=='E1B4AA26D488A402B206F94CC65DF8C5524631C91648702BA92D3B96DEAC7329'
p=json.loads(p_raw); src=json.loads((tmp/'1549-primal-source.json').read_text()); sr={x['paragraph_id']:x for x in src['paragraphs']}
for c in p['carriers']:
 assert sr[c['anchor']]['zh_critical']==c['complete_zh_critical']
 assert sr[c['anchor']]['critical_sha256']==c['critical_sha256']
 assert sr[c['anchor']]['patch_ids']==c['patch_ids']==[]
assert p['carriers'][0]['proposed_note'] is None
locks=json.loads((tmp/'1549-primal-input-locks.json').read_text())
for l in locks:
 b=(root/l['path']).read_bytes(); assert len(b)==l['bytes'] and hashlib.sha256(b).hexdigest().upper()==l['sha256']
head='''# SU-001549 P2/P3：丹田处所与裸元封印宣告——独立 C

- counter_reviewer_task_id: `/root/review_1470_1475_surfaces`
- producer_task_id: `/root/resume_1323_1330_drafts`
- formal_target: `data/editorial/m5/local-20261031/v10-1548-1555/local-issues/counter-review/1549-primal-seal-C.md`
- 阅读及成稿日：2026-10-31 UTC。
- 角色/状态：仅本两完整载体的独立文学 C；完整候选交 root 原字节落域，再由本 C 本人 cmp 确认。此文不冒充 A，不改正式中文、P、名根或正文。

## 1. 先报处分与精确对象

**P2 完整英语 + JSON null：支持。P3 完整英语 + 原整条必注：支持，必须作为联合对象交 A。** P2 是已准丹田词根在本次明写腹部处所中的新实际消费，不是旧 A 已逐字签过本段。P3 则更不能由旧 `元力 → primal power` 头项自动推出：源只写“元”，英语选 power 确有收窄；本次 C 在局部封刺话语、实际施受与其他真实读法间作有条件选择，不把该选择登记成“元”全书定译。

支持理由不是“丹田只存元力”，也不是“第九刺封元神所以第五不可能封元神”。两命题均不成立。当前正文取基础修炼力量，整注明确承认这是所取读法；生命精元、元神与不展开的 yuan 均保有实质竞争力。P 对 vital essence 可能带精质/精液色彩的提示只能算风险，**不能用作它必然含性义、因此被排除的论据**。我以下独立判断不依赖这种排除。

本次唯一所审 P：
`data/editorial/m5/local-20261031/v10-1548-1555/local-issues/producer/1549-primal-seal-P.json`，6490 B，SHA256 `E1B4AA26D488A402B206F94CC65DF8C5524631C91648702BA92D3B96DEAC7329`。完整 JSON 已读，实际字节核同。本 P 内 status 仍留候选字样，是已由原 P 本人确认冻结的原字节，不倒推其尚未冻，也不改写旧 status。

仅 P2、P3 两完整段与各自注态。1548/1549 另四个灵修、战源、造化载体已走独立 A，本次不重审、不重签；既有清水等名根及 P 已完的全章双核不重开。没有把此次边界扩成全 61 段审查，没有以后揭魂身份来解释“其元”。

## 2. 当前源与真实阅读范围

来源是现行 `scripts/novel_pipeline.py` 的 `_current_corpus_for_assembly()` 只读生成结果，不是未校订基线替代。此轮所得 corpus critical SHA256 为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`；P 绑定 SU-001549 unit critical SHA256 为 `1D8BAB4E2275743BF119823AF2DF2C4A88694DCB57AAC34EC65930F99F14FA6F`。P2/P3 逐字及 paragraph critical SHA 与此次生成值核同，patch_ids 均为 `[]`，未校“元”为“元力”。持久源原件为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B，SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。

必要近源实际读完 22 段：SU-001548 P4/P28/P38；SU-001549 P1–P9、P18–P21；SU-001550 P6–P8、P35–P37。读这些是检查封刺列举、施力人和重叠功能，不是重译或重新批准这些段。P 自述读了更大源范围不算我的阅读量；我没有据此声称全部1547–1551或全章实读。临时 native 提取仅帮助阅读，正式依赖仍为上述源原件及稳定锚，未建立新的永久镜像。

### 2.1 两个完整联合载体

'''
parts=[head]
for i,c in enumerate(p['carriers']):
 parts += [f"#### {'A' if i==0 else 'B'}. `{c['anchor']}`\n\n",f"source_line：{c['source_line']}；critical SHA256：`{c['critical_sha256']}`；patch_ids：`[]`。\n\n",'完整现行中文：\n\n'+c['complete_zh_critical']+'\n\n','完整 P 英语（本 C 不改字）：\n\n'+c['proposed_complete_en']+'\n\n']
 if c['proposed_note'] is None: parts+=['注态：**JSON null**，不是空串，也不是漏交待补注。\n\n']
 else: parts+=['完整 P 必注（本 C 不改字，不只截取其结论）：\n\n'+c['proposed_note']+'\n\n']
parts.append('''### 2.2 最小场景控制，不拿旁段替原词

- 1548P4 的第一刺封“心”，P28 第二刺封“筋”，P38 第三与第四刺封“神识”。这为第五又指出一个修士重要机能/根本方面提供正面话语背景；**它不是已经闭合的心、筋、识、力四分医学表**，源前几项也不是都为能量。
- 1549P1 仍是那七彩身影发话。P2 的右手、清水腹部、第五刺、丹田之处，给 P3 “其”的清水指向和地点。P3 是身影的直接宣告，不是新起作者全知术理说明。
- P4 明写王林自己的仙力与道古之力在体内合流、涌入右臂，再由他拔刺；不能把这些力偷换成清水刚被封或刚获释的“元”。P5–P6 写拔出、王林受反震与清水痛苦，没有独立把第五所封物重新命名为元力，也没有清水该力量立即恢复的明示证明。
- P7 是第六、第七在两腿；P8 明说没等七彩之人开口就发力拽，P9 写清水忍痛。所读这些句子不足给第六、第七填上“足力”或另一整类，更不能据假补的完整分类排除第五的其他读法。
- P18–P21 中第八在头顶，P20 明说它“不是封印”，而是开启轮回；不能硬把所有刺统一成十种被封器官/能源。1550P7 的第九同时封肉身和元神，即便换身仍不脱控制；这里正面展示功能可跨类，绝非“元神已分配第九、第五不能再涉及”的排他规则。P35–P37 第十遍及全身血管，不替第五的单字补出血脉精华。

这些实际场景支持基础修炼方面的读法，却没有把 power 变成源已明确的唯一词项；C 的支持必须与该限度一并消费。

## 3. 真实现行名根及旧边：先继承，再判断本新锚

### 3.1 NEXT-LOCALS 丹田的实际范围

完整实际读当前 P `/item_records/0`，NOM-003412 / TERM-2003 / REND-007039；并读当前 C `/item_reviews/0`、A `/item_adjudications/0` 及各自可读 NOM3412 节、组合与共同范围限制。它们确认的主形是小写普通用语 `cinnabar field`，并保留功能处所与 core、旋涡、液滴、小人、元婴等内容物的区别。

这一组合把旧 24 个丹田用法关系和后 14 个关系准确接合为 38，而非把旧 36 个共享方法段再加 14 当成新计数。后组明确包括207失败/进展及丹田碎裂、210条件观察、211后揭整个分身代婴；不能因物在其中就把处所翻作该物，不能补无文的重建，不能把旧黄泉升窍方法搬入每个新丹田句。有关上下中三分、寸数、固定结丹机制都没有由这个头项自动获准。

这些是我实际读到的**当前完整条件化记录及有效继承**，不是我声称又逐页重读其旧36个段、后14个段及全部退休 build 文件。当前 C/A 本来就是准确组合与真实旧责任继承，不能改记成我或当前组合 C/A 新签了原旧全部文本。1549 不在那38关系内，故本案的新处所句仍需第4节独立文学审查。旧 P 内 build 引用作为锁定 provenance 留原，不恢复目录、不另造别名。

### 3.2 CULTURE76 元力根的实际范围

完整实际读当前 CULTURE `/item_records/76`（wrapper 中在 `/document/item_records/76`），NOM-000614 / TERM-0378 / REND-004740，含中文 M2、主选、设计及真实旧链；当前 C/A76 只是 `unchanged-effective-chain-inherited` 的准确绑定，不能从一个 accepted 布尔值自行扩义。

沿该记录准确读旧 `P-CU-item-index.tsv` 第78行及其所指 `P-BZ-producer.md` 气力节（12–32行，元力在29行），`P-BZ-use-decisions.md` 本次所需气/力相接及主体、转化的前段（5–70行；先前一输出中段截断已以5–30行单独补齐），`P-BL-use-decisions.md` 19–24及198–205行；旧 C `C-DD-item-review.md` 的 NOM614 行、`C-DD-use-review.md` U5 和 `C-DD-external-review.md` E2；旧 A 原已完成实读的有效结论继承，本次又核其“气 法则与劫”及相邻元神/魂界线。没有以当前 wrapper hash 冒充原签名 hash。

该根的 `primal power` 是本书明确“元力”的实用力量用法，不是所有元字、所有生命本原、元神、仙元或宇宙最初物质的统一名。旧使用决定容许实际近邻同指与转换，同时反对把元气/元力永久说成互不相干，也不准反向宣称每处同义；修炼阶段、引语、感知、主体和来源要按段保留。**这既反对机械割裂，也反对见元就补力。**

旧历史页中仍可见 `original qi` 等当时工作组合；本次引用它们是读取“不能凭元字全并”的条件，不以旧页面复活被后继处理的当前别项主形，不在本案新签元气根。P 提到的其他名根只作真实语义竞争，没有据本案给它们全书新授权。

旧 E2 关于 Essence/Breath/Spirit 等专业比较及其实际外源访问层级按原锁继承，尤其“来源支持构件，不认证小说整名、机制”的界线。本次不新宣称源中裸元就是某现实内丹实体，不认定作者直接借用某古籍，也不把旧 C 的访问日期改记为本次网页实读。无需为已准最低丹田根重做外源大研究；不是因“透明组件”而免审，本案的适用性由明写处所和第5节有损选择承担。未查询或消费任何既有英文小说。

## 4. P2 独立处所审查：支持完整段/null

### 4.1 句子不是只核一个名词

`In silence` 保“沉默”，`suppressed his misgivings` 是压下疑虑，不是已经释疑、认同七彩身影或不再恐惧；`raised his right hand to grasp` 保右手与抓持动作，没有把 P8 双手动作提前。对象是第五根 spike，`lodged in Qingshui's abdomen` 对应源所述刺在清水腹部，未变成第五根位于王林身上，也未把刺、丹田和手混为一物。

源“抓住了……上”的表面略拗口，当前英语按抓住刺完成自然关系，不声称中文已做校订。`at the site of a cultivator's cinnabar field` 把后一分句的定位接在同一刺上，保修士这一泛称说明与当前清水实例；不是“某另一修士的丹田”，因为同句已经限定其所处清水腹部。没有把源写作“腹部”的本段改成确切寸数、下丹田阶位或一个可被解剖取出的丹核。

### 4.2 真竞争与此处选择

- **cinnabar field**：当前既准主形保“田”的场所意象，现段又以 abdomen、site 明写处所关系，正是最少机制的用法；其陌生意象仍有成本，不靠 A 标签否认读者须按修炼语境理解。但这里不是说清水腹里有一块朱砂矿田，英语没有 material deposit 或 elixir-producing core 的附加断言。
- **dantian**：可更明显保专门名称、避免 cinnabar 的物质联想，是真方案；同时让不识术语的英语读者失去“田”的可感空间意味。它不能仅凭音写被认定无语义责任。已准词根与本段明确腹部定位无实质冲突，故无必要在此另立音写别名。
- **elixir field / core / energy centre**：前者是既有设计认真讨论过的竞争，不因有“丹”就一概错误；但此处没有炼出灵丹的功能说明。core 把处所和内容合并，energy centre 既删田意象，又将此处用途预先专门化成能量中心。它们不比现句更少解释性。

本次处所本身不要求专设脚注：主形已有有效中文义与英语设计链，当前腹部/site 足以限定最低关系，本段没有新三窍或炼丹过程需要揭示。**支持原 JSON null**，不是将注遗漏，也不是批准日后任一丹田段都无注。P2 的地点证据可帮助 P3，但它不承担“此处只能存 power”的证明。

## 5. P3 裸元宣告：为什么支持、为什么不能排尽其余

### 5.1 先把来源、领属、动作和声口分清

源主干是第五根利刺封印“其元”。P2 所抓清水腹部的刺使 `his` 清楚回清水；王林是拔刺者、听话者，不是该 his 指向者。`The fifth spike seals` 保以刺为施封器具、其元为被封对象的实际关系，没有改成刺封印其主人、抽走全部生命、摧毁丹田或已解除封印。简单现在时是身影陈述其作用，与眼前刺尚待拔除相合。

“The figure” 回接 P1 已显的七彩身影；本句没有再逐字重复七彩修饰，但没有另造第二人物、切换说话者或认定隐藏身份，属于近邻明确所指下的短回接。`ethereal voice` 取声音飘渺的听觉轻远感，不声称身影无肉身、来自神界或已经成鬼；`echoed in Wang Lin's ears` 为耳边回荡的自然表达，不添传心术、不规定别人也听见。原感叹宣告的力度保留，未加“perhaps”假造说话人的犹疑；注所承认的是译者对一个单字名词的解释限度，不是把人物句改成猜测。

### 5.2 power 是有正面理由的局部选择，不是词典自动补头

本句把元与先前心、筋、神识一样单提出为被封的修士重要方面。第五又明确落在修士丹田处，这使“修炼的根本力量”成为能够承接该封制用途的积极读法，而不是仅因熟悉 `primal power` 所做替换。英语用 power 可以保被制约的修炼能力/力量而不再立一个有形灵体、独立人格或具体精质物块；primal 保基础/根本的语义方向。按这一读法选择既有 power 形，避免同一力量英语根无故漂移，是一致性收益。

但上述理由**不足证明源暗中必为二字元力**：心/筋并非都能量，丹田可被叙述为多种修炼内容的处所，第五之后也没有同词释义。现段不足把清水的精确力量组成、境阶转换或元力与仙元比例写入正文。C 支持的是最小文学展开 `his primal power`，不是“清水当前一定只有第二步元力”这一体系判断；元仍原字留在源与必注中。

### 5.3 四条真实竞争路线

1. **“The fifth spike seals his vital essence!”**
   这是最强的生命根本/精元读法之一，能保元的基础性，不必先落实元力类别。vital essence 并不必然表示精液，也可泛指生命精粹，故不能以性义联想把它轻率排出。它的真实成本是在此单字上选定“生命精粹/本质”的方向，同样没有源中精字或第五刺释放后独立的精质、生命流失描写支撑。现段序列与修士功能封锁使 power 可取，却没有足以否定 vital essence 的反证。P 的注正面保留它，而非把它当陪衬弱选项。
2. **“The fifth spike seals his primal energy!”**
   energy 有较少专属元力术语感的优势，可以让一般读者读为基础能量；但它仍把元定为能量，并没有避开增明类别。若采用的本就是力量读法，改非主形 energy 只会降低词根一致性，而不消除注释责任。因此本次不为表面模糊另换词；也不声称 energy 在所有语境都错误。
3. **“The fifth spike seals his yuan!” / 保留不展开元字。**
   它真正保留单字未选力、精、神的开放面，不能说音写不许可；也不是因音写就无需文学审查。代价是英语正文读者几乎只得到一个新标签，中文读者可感的基础义被转移到注里。源此处是在强烈的逐刺解释中说话，现选保可读的宣告并把解释损失明确放进必注，是可以负责的文学取舍，而非音写天然更错或 power 天然更忠实。
4. **“The fifth spike seals his original spirit!”**
   元可向元神方向理解，修士丹田与灵体/元婴叙述确有小说义域上的联系；这里不能用第九再次提元神作为逻辑排除。反面是本句既无神字，也无第五被封灵体、神识人格显形的独立叙述。把原单字扩大成完整灵体名，比当前基础力量读更明显指定对象类别。故本次不取，但仍承认它不是不可能的荒诞路线。

这些候选并未穷尽元的根本生命、气等解释；没有把单字强制分成仅 power 与 essence 两格。C 选择 power 的幅度有界：不改中文，不建裸元通用别名，不以既有元力 A 代替本句的选择，也不把不同刺的重叠功能擅改成无重叠体系。

## 6. 整条注释的独立审查

原注三层均须留：源名词只有 yuan；`'the primal'` 给简短基础义提示；`Primal power is the reading taken here` 明言当前选择，末句明确没有由文字区分 power 与 vital essence。它没有伪称中文写了元力，没有自称某权威版本校字，也没有替某个古籍找字源。

`'the primal'` 是本注释义提示，不能另登记为本书固定实体 **The Primal**，也不能把引号解作英语专业词典逐字引文。元在此实际跟随“其”有领属，不能因注中简短定冠词就删正文 his。该释义并没有把 force/energy 等加入原字；真正加入 power 的责任已由下一句明示。

末句没有逐一列 original spirit、qi 等，确有简约的代价，但它说的是 **does not explicitly distinguish** 两个主要方向，并未声称 only two possible meanings。结合第一句 only yuan 和第二句 reading taken here，不会把另一路断言为不可能；本 C 上节保存完整实质竞争，供 A 检验，短注无需搬入整个审稿表。若把注删掉、只留原词音写而删“当前读法”、或改成“元在这里就是元力”，均不在本支持之内。

我不以“加注即可任意增义”为理由：正文本身先通过局部语用、清水受封/王林施力区分和最小类别比较；注只是诚实暴露仍不能消除的解释收窄。此组合比无注直接定元力更忠实于未定面，也比在对白加 perhaps 更能保人物的断然声音。**支持原完整必注原字节，不建议机械改长或去注。**

## 7. 最终独立 C 处分及余限

| 对象 | 实际处分 | 不可拆掉的条件 |
|---|---|---|
| SU-001549-P0002 整段 / JSON null | 支持送独立 A | 只在现句腹部处所消费 cinnabar field；右手、第五刺、清水腹部和压下而未解疑虑不变；不把场所变核心或套三丹田方法。 |
| SU-001549-P0003 整段 / 原整条必注 | 支持送独立 A | primal power 是本次有损但有局部正证的解释；注不可删；his 指清水，王林自身施力不拿来释元；精元/元神/yuan等竞争与重叠封印可能性保留。 |

无本 C 必改字，无新中文 patch，无额外研究文件需要正式落域。尚未由 A 作最终裁定；A 必须对两完整载体及各自注态独立处分，不可只批准两个词头。本次支持不改既有 root 的实际应用范围，不先准后文再次出现的裸元，不通过这段揭示身影或清水之魂的后续身份。

### 必要输入内容锁与阅读指针

下表锁文件全体字节；实际文学阅读限于前文明确指出的相关项/节，不把计算全文件 hash 冒充全包通读。当前 CULTURE reader 的 original 是 `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022.producer.json`，2525413 B，原签名 SHA256 `F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851`，`source_git_commit = 340d9c4e502b9ae3a60f0f9593f50b4d82941674`；下表 reader 本身的 hash 只锁读取载体。原 P 记录按该 reader 的 `document/item_records/76` 读取，不把 record序号混成别项。

''')
for l in locks: parts.append(f"- `{l['path']}` — {l['bytes']} B / `{l['sha256']}`。\n")
parts.append('\n### 本次实际生成源锚锁\n\n这22个锚的作用见第2节；不是22份新英文交付。\n\n')
for r in sorted(sr.values(),key=lambda x:x['paragraph_id']):parts.append(f"- `{r['paragraph_id']}` — `{r['critical_sha256']}`。\n")
parts.append('\n本 C 只在授权临时候选域成稿；正式冻结以 root 原字节放上述 formal_target 后，本人另报 cmp/bytes/SHA 的实际结果为准。\n')
out=tmp/'1549-primal-seal-C.md';out.write_text(''.join(parts),encoding='utf-8')
b=out.read_bytes();print(out,len(b),hashlib.sha256(b).hexdigest().upper())
