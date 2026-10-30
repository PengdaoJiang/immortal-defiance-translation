# SU1174P40–42：拟古内部句法独立反审

task_id: `/root/review_scripture_carriers`
role: counter-reviewer
producer_task_id: `/root/complete_su219_221_drafts`
status: 局部退修；不是三段整体接受，也不是整章终裁
intended_formal_path: `data/editorial/m5/local-20261030/v09-1171-1178/local-issues-01/counter-review/scripture-carriers-C.md`

## 结论先行

P40正文可支持；P42正文的两项有损诗性选择可附条件支持。P41须把时间短语、众生与后续动词的英文关系落实一致；原共注须去除提前点出后解方向的 `the later explanation of the true self`。因此不支持把当前三条proposal连同原注原样整体安装。退修仅及这两个实际问题，不重开991尾声、999书题或整个旧准根。

## 精确输入与实际阅读

完整读本域 `producer/producer.md`，SHA-256 `71AD0650B3EBC081DE5292CDD2995DDE4856B7C1D914517D509CD440B09C6223`；完整读 `producer/proposals.jsonl` 三条、每条limits和P42完整required_source_note，SHA-256 `900BF3642F8307C19D190EAC2F6FFDCC6796C021228C5E422A2AC7A46705D96D`。

实际源读为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`（全文件SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`）中的1170P64、1171P1及1174P35–52。三条source_zh与生成zh_critical逐字及段哈希均相同；1171P1明确允许多种解释，1174P39/43–52保持不明声音、听者惊疑、苍松子陈述与传闻的层次。未把P的全八章源读声明算成本C全读。

必要旧边只读以下准确范围，均以 `data/nomenclature/batches/attempts/` 为根：

- `M3-N2N4-20261011-ALLUSIONS.cultural-20261022.producer.reading.json`，使用现成 `scripts/judgment_references.read_judgment_view` 验证展开等于其明确Git原件，再读 `/item_records/62`、`/item_records/64` 的完整记录；原P SHA `662F3E6CF0034D1A17905DB6E67FA5A760A1A88F81641135EEC2B1C761889C73`。同stem `-adjudication/adjudication.json` 的A62/A64已读，SHA `59AC8E5AE2FFF2E30310F0ED967430CB607CC1C1CB77F33A7EE93C7CF0EED840`；其性质是有效旧判断继承，不是新裁这三句。
- `M3-allusions-20261011-delegated-final/` 的 `group-adjudication.md` G15、`usage-adjudication.md` 完整U045/U047、`item-adjudication.md` L69/L71、`source-read-recitation.jsonl` 三个1174条目；原P `M3-allusions-20261007-local-issues/original-evidence/01a115a4-fd1f-7822-9ec7-bed4fe7859a0/usage-decisions.md` L71/L73。
- current `M3-N2N4-20261011-ALLUSIONS.cultural-20261022/current-assets/M3-N2N4-20261011-ALLUSIONS.final-20261013/actual-use-current.jsonl` 完整L237，包含有效N3、G15理由、U045全文及继承限制；文件SHA `0FBAD8AC3F46318FAA886447B45EBAE5A069BA5CD5B2E882C9E75DA538115D99`。
- `M3-persons-20261007-complete/inherited-decisions.md` L145，仅核铭志／Willbound接口，不声称重读PERSONS整包或其当前P/A。

没有全史扫描，没有查阅外部《仙逆》英译，没有改中文。

## 逐段完整载体处分

### P40 — 支持正文，不借旧根冒充内部逐字已裁

`Inscribe resolve` 作为反复发声的命令式比题签式 `resolve inscribed` 更有诵读动作；但命令语气是这里的译者补足，不证明有人主动立誓，也不改the Willbound的受困／执念性质。`imprison Heaven's Way and seal it fast` 明确选择主动祈使，保囚与封两层，没有因此建立天道已被囚的旁白事实。`all beings must` 保众生与需，`measureless tribulations` 不缩成一次劫难；`One obsession—to leave the deep prison` 保一与执念及逃离方向。独立成段、前缀、既准尾声和省略号均完整，支持本段，不以未来来历解释补足。

### P41 — 解释路线可行，当前完整英文须退修

把无量前读为不可量的久远过去、补 `ages`，是有根据的时间性诗读；它不等于唯一古义，`before the measureless` 的抽象竞争仍存在。把脱困天之念读为欲脱天之困的念头，保留“困／脱／念”的意象，可作为主动选取；但把困展开成Heaven's bonds、把念变为 `resolve to`，确实重排了定语与施受关系，不是语法零损失，亦未排除“天之念”的属格读法。P对此承认损失，方向可支持，不要求音译或中文校勘。

实际问题在完整英语：`all beings, too, from measureless ages past—unravel this bewildering world; resolve to ...` 没有稳定落实P所声称的“过去时间＋命令”。`from ... past` 可限定众生的来源，也可含自古以来的延续；`all beings ... unravel ...; resolve ...` 又自然可读为有显式主语的现在陈述，而非P说明中的祈使。若坚持祈使，过去时间在命令中的归属仍悬空。这里不是只因原文多义而索求唯一释义，而是P已选的解释、注释和英文句法尚未对齐。

须由P明确时间修饰对象及发话构式，给出连贯的完整后继句，并同步共注；不宜只换一个介词而默默新增“自古一直如此”或“古人已经完成”的事实。保亦、今／当下世界、来生方向及Way；不换成已经达到真我或确定的再生教义。当前 `life to come` 本身可保这些限度。

### P42 — 正文附条件支持，亡／朝竞争不被抹除

`Heaven's doomed fate` 将亡的败亡色彩附于运，不等于已经死去的Heaven；`lock away` 选锁为束缚，不采锁亡合读为锁而灭之。它较“fallen Heaven's fate”少确定一次既成天亡事件，但仍增加doom的前向色彩。这是可接受的诗性取舍，不是证实命定结局。`bind and extinguish Heaven's fate` 与fallen-Heaven属格读法继续作为未排除的竞争。

`seal the nether court` 以印为封、朝为朝廷，和幽深受困的声场相容，grave/ritual理由足以作文学偏好，却不足以证明朝只能读court。`seal the dark dawn` 同样能在冥暗与黎明相冲的意象上成立，不可因现场没有日出机制排除。正文选court可支持，前提是注保留dawn竞争，并明确不建立冥朝专名、真实冥府朝廷或地理；不接受Mingchao把悬置变实体。

后半 `Those among all beings who cannot attain the true Way` 保未得道者的限制，不把所有众生无条件判作永失；`sink ever ... forever losing ...` 保常与永的延续强度，海仍是苦海意象。无需据此新立普遍宇宙机制或抹成一次坠落。三段仍须置于P39/P43给定的诡异复数声音中，不归王林、苍松子或已知经文作者；999书题及听者猜测不反推确定声源。

## 完整共注：必须改动与实际安装边界

共注前部正确标示compressed/enigmatic、时间补足、逃脱之念的选读，并承认doom/court相对binding/extinguishing、fallen Heaven与dark dawn的损失；该说明有必要，不可只留在production notes。后继P41选定后，应确认其中对时间和念的说明确实与新英文同义；无需把所有可能古义列为等概率答案。

末句 `... or the later explanation of the true self` 不支持。读者注也是该处英文阅读对象；即使是否定“已建立”，仍提前告诉读者后文有以true self为方向的解释，跨越U045仅在后解处展开的既准限制。最小修法是删除这段后解指示，使末句止于不认证天亡／冥府朝廷；若另加“不穷尽其意”等一般限制，不得再点名未来解谜内容。该处不是重裁U045，而是把其约束同样用于注。

本次仅实际读取proposal的 `required_source_note`；当前没有供本C读取的正式 `translation/en/units/` SU1174 JSON，因此绝不声称已核过实际P42 `segment.notes`。后继注得到独立A处分后，完整三段英文与整注必须一起交付，整注实际进入P42 `segment.notes`，说明覆盖前面三段；P40/P41不必重复。缺注安装不能借本C对P40/P42正文的支持获准。

## 未决／边界

待P给P41句法后继及无提前披露的共注，再由后继C/A在准确字节上处分。P40和P42上述未变部分不因局部退修重做；亡／朝的诗性竞争继续保留为本案限制，不转化为需要校中文或考证实体的新任务。此稿没有批准SU1174其他段落、整章翻译或任何全局词表。
