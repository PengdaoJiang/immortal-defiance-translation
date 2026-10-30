# SU1007P42 本名朱雀 — 独立文学反审

task_id: /root/review_benming_pit_sources
role: counter-reviewer
model: GPT-6 Astra
reasoning_effort: xhigh
rate: ordinary
producer_task_id: /root/draft_su228_230_scenes
scope: SU-001007-P0042 的完整英文 carrier 与不可删源面说明；不覆盖全章
formal_target: data/editorial/m5/local-20261030/v08-1003-1010/local-issues/counter-review/1007-benming-counter-review.md
status: C 完成，建议按原文与原注配对采用；尚待不同身份 A，非正式安装或 M5 接受

## 锁定对象与实际读域

完整读取 P `data/editorial/m5/local-20261030/v08-1003-1010/local-issues/producer/1007-benming-surface.md`，7769 bytes，SHA256 `0B9F9DD54788A4F45613D16B44B4A095794FA1ED9D31A96F39C38509FD35E5F0`，包括全部 carrier、不可删注、四条比较及上游边界。无改写 P；本 C 不另嵌完整段落和全链。

源文实读：P 所列 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 中 SU1007 全54段及 `source-units-8E0A7047DCB2.jsonl` 的章题/记录；三份历史源文件 SHA 均核同 P 所列值，章 SHA 为 `851C4E14D6F11382911C5AF0138AC6E7AD2D017B91DFDD44E7BA8EA5F59D69D9`。P13、P30–45 的眉心印记显化是本句必要语境；P45–46 的有条件继位只核边界，不倒填进 P42。

准入边实际读取：`data/nomenclature/batches/attempts/M3-N2N4-20261011-{OTHER,TITLES,ORGANIZATIONS}.cultural-20261022.producer.json` 的 OTHER `/item_records/53`、TITLES `/item_records/60`、ORGANIZATIONS `/item_records/37,59`；这些原文件以固定 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 直接只读消费，SHA 分别核同 P 的 `32202908…`、`8D258916…`、`52ECD26D…`，不将 reading 导航件当原件。现存同名前缀 `-counter/counter-review.json` 与 `-adjudication/adjudication.json` 对应 item 行亦读，当前 A 均为继承式 accepted。另读 P 精确列出的原文学行：OTHER literary:70，TITLES producer:50 与 item-adjudication.tsv:186，ORGANIZATIONS producer-inherited.md:271,343 与 item-opinions.tsv:39,61；所列 SHA 全核同。此处继承其有效边界，不重新裁定命名包或声称读完三个包。

OTHER53 的决定性补读均在 `data/nomenclature/batches/attempts/M3-other-20261007-complete/`：
- `original-evidence/01a115a4-fd20-7ed3-adef-4851dc6fbba5/usage.md`:27,107，SHA `EB0C2EE7266A1DDF8FFFE4F6214690A0688897DCA442C9B688F7119C5B577D6A`；
- `original-evidence/01a115fc-be34-7e60-bb59-a63f1206944a/item-review.md`:60–62，SHA `A43350B8779A699FBA9945410658D61091DBDA7335B8EA9FDE3E5D8F7534676B`；同目录 `usage-review.md`:23–24,37,43，SHA `1427921EF6C38E9D6C8D1573F4532EAA051B77A0ED535F1AB75847E34F1720DF`；
- `adjudication.md` 全文，SHA `88BE5C33E5D969608D411F2DAE71A19CBFC3ECAA7BCBF1190AE13BF646FA4375`。

## 独立判断与逐项处置

**建议原 carrier 加原不可删注一并采用；不要求增补 life-bound，不要求改名，也不提出中文字修订。**

1. **own 的依据和限度。** P40 明写鸟从王林眉心印记化出，P31–33 先让同一印记逐渐成为鸟，P45 才称本灵；所以 “Wang Lin's own Vermilion Bird” 在此回指具体显化者，有独立于名/命猜测的所属依据。它不等于把本名译成 own，不能声称字面无损。原注承认名的命名面丢失，并保留尚未获解的 name-bearing 竞争读法，正是本选择成立的必要代价说明。删除该注后不得沿用此反审结论。
2. **本命不是强制补全。** OTHER53 的原 literary 行允许 life-bound 对应本命；其 usage:27 同时给本命朱雀以 “his own Vermilion Bird spirit”，原 C usage-review:23 也仅在原文明示强调本命关系时许可 life-bound。故这条有效链并不要求凡个人朱雀都译 life-bound，更不能把 P42 的名字视为已获命字校订。原 P 对 life-bound 的不选理由成立，但应精确理解为此锚没有足够明示关系，而非上游禁止这个构式。
3. **命名面竞争是真实损失，不是被证明错误。** “of his original name” 会保留名，却使英语必须选择本句未明确的命名依附；“name-bearing” 也容易额外建立名称机制。它们不因陌生而无效，只是在当前句法里比 own 更易确定一个无证关系。P 的比较与原注没有把王林或鸟另命为朱雀，也没有宣布名必为错字；支持保留这项未决，而不将语境优选写成中文定本结论。
4. **完整 carrier 可读且对象未混。** “a phoenix's cry” 对应同句凤鸣，与其后 Vermilion Bird 的专名同在，不把凤凰设成朱雀的全书替称。先判声音、再交代其觉醒及王林身份的两句组织仍可承原段推进；末尾 membership 与 candidate 没有改成已登位、唯一且不可撤的继承人。鸟仍是个人显化者，不被 Sacred School 的机构名吞并，也未并入后来外来 True Spirit。无需借 P45 的 spirit 或后续唯一性填满本句。

## 采用条件与停止边界

供 A 判定的是上述锁定 P 的**完整 carrier 与完整原注**，不是仅准入 own 一个词。源面的名/命竞争、命名面损失、个人鸟/外来真灵区别及候选条件须同时保留。未发现此受审组合有须返 P 的实质错误；上游许可不替代本锚的新判断。本 C 不认可中文校勘、不新增命名 owner、不证明所有历史材料均不存在另一处明确裁定；也不接受全章、全卷或 M5。若后续 carrier、源注或关键源字改变，不能用本件 SHA 作为该变化的已审证据。
