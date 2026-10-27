# ARTIFACTS：三项实际终裁后的限定后继 P

2026-10-15。实际文学 P：`/root/m3_p_species_artifacts`。本稿只交六个已定位当前落点的完整修订；不重选主名，不建立另一候选根，不改 M2 或旧 P/C/A，不签未来标准稿。新字节须由唯一出口物化，交同一 P 确认后再经真实独立 C/A。

## 准确基底与继承

基底 `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-20261013.producer.json`，SHA256 `E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8`；包 subject `76D71EBE628344EEE0A52DF9AD467B2C404BAFCB21E747E57025D397A899C60F`；M2 manifest `CD35ED13336E3CE35A59FAC92D3FBFF3C5413FE7877DDF8AE5434566AA2AE6C4`。

真实 C 为 `01a1342e-03b3-7542-b21d-23c1af660349`，`final-20261013-counter/counter-review.json` SHA256 `9D1B616955DCC6AD743E38B0FDB6B8EF22DAA0F9161D8639673EC49C9BD277AF`。真实 A 为 `01a13484-7f6b-74d1-bffc-193e7e813594`，`final-20261013-adjudication/adjudication.json` SHA256 `95ACC74A7C4C6D7F9A983381790B62AD01FB8B73BBA6792EAB3C4844005F571D`；输出锁 `E35A2455212C2ED1FF0B15103C49110FDB74FECF76821B41B6A7F51E80BFE602`。其 A-F01／02／03分别对应本稿三节。旧尝试关闭为 rework-required，313项采用只在原准确 subject 内有效；本稿继承其未变实质与条件，不把它扩大为新包接受。

## 1. NOM-000068 玉简：排除 LOC 的语义假实证，承 BR 页码

保 `TERM-0055 / REND-000172 / jade slip / semantic-calque`，原 item subject `97CF526BDAF15385C198D1529116A5B4AFDEA898B3B4D6505D3E143145974C97`。三个当前落点如下。

### ENPR-000101 完整当前后继

pointer：`/item_records/5/exact_current_projection/english_precedents/1`。

before 的本次改变字段：

| 字段 | before |
|---|---|
| sense_scope | 玉简：仅在与锁定小说义相符的范围内使用；详见本条 boundary。 |
| locator | pp. 1–3, general rules: Hanyu Pinyin; names written as integral units; no tone marks |
| evidence_type | attested |
| cultural_assumptions | 该来源说明专业英语传统或组件义，不自动证明小说设定与历史制度、宗教教义完全同一。 |
| strengths | Provides a concrete, comparable English route without importing an existing novel translation. |
| risks | Material form is attested; the novel's information-storage function is an analytical extension. |
| status | verified |
| notes | Discovery record M3CORE-0026; evidence class direct-precedent; accessed 2026-08-26. |

完整 after（ID、domain、english_form、source_id不变；保留 source_id 只为识别被排除的旧论证）：

```json
{
  "precedent_id": "ENPR-000101",
  "item_id": "NOM-000068",
  "domain": "linguistics",
  "english_form": "jade tablet",
  "sense_scope": "Excluded comparison for NOM-000068; no attested English correspondence is supplied by the linked LOC source.",
  "source_id": "SRC-M3-LOC-PINYIN",
  "locator": "LOC pp. 1–3, romanization rules only; no locator attesting jade tablet as a semantic correspondence for 玉简.",
  "evidence_type": "analytical-equivalent",
  "cultural_assumptions": "LOC governs romanization here, not the semantic translation of 玉简. This excluded comparison establishes no material form or fictional function.",
  "strengths": "Retains the rejected jade tablet comparison without claiming an external attestation.",
  "risks": "Do not cite romanization rules as semantic naming evidence or infer a fixed tablet shape or universal storage mechanism from this excluded record.",
  "status": "excluded",
  "notes": "Historical discovery record M3CORE-0026, accessed 2026-08-26; its former direct-precedent/attested claim is withdrawn. source_id is retained solely to identify the rejected LOC semantic-evidence link, not as evidence for jade tablet. REND-000173 remains rejected. No replacement source or new visit is claimed on 2026-10-15."
}
```

选择 `excluded`，而不是仅把 verified 换成含混 recorded：这里已知来源不能承担所称语义实证，不是等待补访的记录。`analytical-equivalent`只描述所保留的比较记录类型；excluded和全部说明明确禁止正向消费，不将 jade tablet 复活为已采用译名。LOC源行自身已正确限定拼音，**不改该共享源**，也不连带撤别项合法拼音用途。

### ENPR-000100.locator

pointer：`/item_records/5/exact_current_projection/english_precedents/0/locator`。

before：`PDF p. 90 and fig. 3.2: inscribed jade slips`

after：`Printed pp. 89–91 / PDF pp. 91–93: jade slips; fig. 3.2 begins on PDF p. 92 and continues on PDF p. 93. BR read the text of PDF pp. 91–93 and viewed the figure on PDF p. 92; no whole-thesis reading is claimed.`

该行其余字段、verified状态与原2026-08-26访问登记不改；这是传递既有真实 BR 复核，不是本 P 新外访。

### SRC-M3-WARWICK-JADE.notes

pointer：`/item_records/5/exact_current_projection/linked_sources/1/notes`，同 source_id 的当前源表 notes 同步一次。

before：`Formal M3 normalization of discovery source vocabulary. Original classification: tier=external-professional; kind=doctoral-thesis; authority=academic. 精确证据定位：PDF p. 90 and fig. 3.2: inscribed jade slips`

after：`Formal M3 normalization of discovery source vocabulary. Original classification: tier=external-professional; kind=doctoral-thesis; authority=academic. Effective locator: printed pp. 89–91 / PDF pp. 91–93; fig. 3.2 begins on PDF p. 92 and continues on PDF p. 93. BR's 2026-10-07 review records reading the text of PDF pp. 91–93 and rendering/viewing the figure on PDF p. 92; W's earlier 2026-10-07 access remains its own record. The former PDF p. 90 / fig. 3.2 locator is not current. The original accessed_at=2026-08-26 is preserved. No whole-thesis reading, new external visit, or evidence for the novel's consciousness, soul-control or transport/storage mechanisms is claimed.`

不变：源 title、URL、tier、kind、authority、publisher、allowed_use 与 accessed_at；不趁页码修复重建书目或升级读图范围。具体依据：BR `job-04/n2-review.md:11–12`，C task `01a115c1-c299-7bc0-b1a0-d63764bdba0c`，明示印本89–91／PDF91–93及图92续93；旧器物 complete A的“来源采用”完整承此限制。AY `artifact-naming.md:439,449,473,483,491` 保 slip 类名、特定功能及非材料鉴定；32的口诀和1907两枚分别信息／储物，不推每枚都兼具两用。FORM287的 yao slip、“差不多”的当地判断保留。没有新的全文论文研究或 jade tablet 替代来源。

## 2. NOM-000753 血剑：修 ENT-0315 的实体起点

保 `ENT-0315 / REND-004823 / blood sword / descriptive-compound`，原 item subject `8CBBA4275A18817A32C5E4AE2CCC1FF0362C937CBBE8717B97EC188A37AC124E`。M2 item 的 `SU-001276 / SU-001276-P0026` 已正确，不动。

pointer：`/item_records/64/exact_current_projection/promotion/owner_rows/0/first_source_unit`

before：`SU-000786`

after：`SU-001276`

pointer：`/item_records/64/exact_current_projection/promotion/owner_rows/0/description`

before：`Canonical M3 owner for NOM-000753; bounded to the accepted M2 artifact sense at SU-000786-P0060.`

完整 after：

> Canonical M3 owner for NOM-000753: the palm-sized sword composed of flowing blood that emerges from the shattered peak at SU-001276-P0026 and comes to Wang Lin's right hand in P0027. P0027–P0028 describe his sense of kinship and apparent belonging, not a documented earlier possession. Early descriptive uses remain blood sword; Blood-Bane Sword is used only where the later name is explicitly disclosed, including FORM-000484 / SU-001815-P0011, with the effective AY speaker and seal-release limits retained. Releasing one seal does not mean that all seals have been released. The illusory sword formed from an envoy's spilled blood at SU-000786-P0058–P0060 and dispersed into mist is not this artifact's first occurrence or evidence of its earlier ownership. Do not merge NOM-001652 or NOM-001653 merely because they share the English form blood sword; no intervening transfer, reforging or revival is supplied.

完整读786P55–64与1276P21–31后，前者虚幻、捏散成雾与后者破峰出血体实物的差异足以排除旧首锚承载，无须全书再找“同名”。本稿不将“好似本就属于他”提升为前世持有证明。AY116明确早描述、1815后揭；AY124／125分别保1652诸剑及1653灰衣天运子之剑。BR FORM115以“法宝”扩称作功能说明，不另产 Blood Sword Treasure；FORM484后名、损毁和再形有条件。1286女子的说法与1298叙述再认仍分别继承，不强压成客观一次命名。

仅这两个 owner 字段改变；原 `ENPR-000886.status=excluded` 的786历史比较原样保存，不作本件当前起点或外证。旧REND-001753 shortlisted及其旧收据、REND-001754 rejected、本次主选4823均不改，不另分实体或名称ID。

## 3. NOM-002290 封印之漩：修 ENT-1237 当前说明

保 `ENT-1237 / REND-005989 / Sealing Vortex / semantic-calque`，原 item subject `FABACDC27502291AEB02D7AB6656EB1E9EF2DEE06BBC0704CA4F73643822991D`。

唯一 pointer：`/item_records/192/exact_current_projection/promotion/owner_rows/0/description`。

before：

> 本书义：清水脱困后两次说明封印之漩曾将其封住并令其熬过仙界崩溃，炎雷子后文明确它是清水的自身法宝，用来把元神与肉身分成九份封印。；构形：[封印]＋[之]＋[漩]；义界：九大封印是它施行的禁制结构，白凡疗伤阵则在漩外；二者都不等同于漩体本身。；不确定性：清水的脱困回忆与炎雷子的法宝说明相互补足；器物形制和最初炼制者仍未明说。；证据锚：SU-000772-P0035。

完整 after（一个字段，不拆作新增事实行）：

> 本书义：封印之漩是具有封镇作用、形制未明的法宝。SU-000772-P0035–0036是白发之人向清水发言：他称自己因该漩存活，责问清水为何在“封印之漩外”布下疗伤之阵，并以“除非你再找到一个远古仙域留下的封印之漩”为再次封印的条件。这是白发者的话，不是清水自述，也不单凭责问认证清水确曾布阵。SU-000780-P0067–0077是炎雷子与自称非清水者的对话；炎雷子叙述清水用自身法宝封印之漩将元神与肉身分成九份封印，并叙述白凡“在其九大封印之上”布置疗伤之阵。炎雷子随后出示其所称白凡留下的仙简；听者接简后的沉默与迷茫不等于确认。；构形：[封印]＋[之]＋[漩]。；义界：九份封印属于炎雷子所述的封镇结构，疗伤阵与漩体分别保留；772的“漩外”及其布阵归因不能移署780的白凡，780的“九大封印之上”也不改写为漩外。两处各依声源、叙述时点与条件消费，不强判所指为同一件，也不反断绝不相同，不由外／上绘制新空间关系。；不确定性：两处是否同一实例、器物具体形制与最初炼制者未明；当地人物话语不提升为全知认证。；证据锚：SU-000772-P0031–0037；SU-000780-P0067–0077。

这只是当前 owner 对既有完整条件的同步，不改 item.notes 已接受的中文后继。已完整重读772P31–37及780P67–77：前组由残肢聚出白发者并以对清水的称呼开口；后组从听者否认自己为清水开始，经炎雷子连续叙旧至“说完”、提出仙简、听者迷茫，声源清楚。不能以“相互补足”消除其中的立场和不确定性。

有效链为 CJ→CV→remaining A 的D12限定，再 DS `01a129a0-6b93-74f0-9dd0-a5c67c3200a4`→DY `01a129ab-2e5d-7e40-aa5e-67b26a1c66f1`→two-notes-final A `01a129b9-00ac-7560-b874-5a3688c443f0`，最后由本次实际 ARTIFACTS A 再明确落实到 owner。DS完整新 notes及其三层旧值、DY对应意见、最终 A 已读；旧CV建议不反盖后来A的空间限定。保现有 `item.notes` 原字节、owner其他字段及旧说明历史，不把当前修复回写至 M2。

原 A06／A07局部附件继续分别为 `NOM-002290 / 封印之漩 / SU-000772-P0035`（白发者对清水）、`NOM-002290 / 封印之漩 / SU-000780-P0073`（炎雷子叙清水自封九份，不强合实例）。已读 CJ 两完整附件和 CV 对应意见；不重复生成 FORM，不把当时 `speaker-and-referent-context` 草稿枚举新批准成正式枚举。W400的 `Unless you find another Sealing Vortex left by the ancient Immortal Realm, how will you seal me again?` 保原当处声源与条件，不能改成绝无再封可能。

## 当前消费、实读与交付边界

本次完整读实际 ARTIFACTS A 的 `adjudication.md`／`reading-boundary.md`／三项 findings；完整读 C 总评／三项发现及三项标准 C 记录，读准确 P 的三条全部当前字段（首次输出截断的753旧候选已单独补齐）。未变313项沿同一本 P 原先完整确认与本次 A 的具体采用继承，不重审全316。

必要旧链：BR完整 `n2-review.md`、本案 FORM115／287／484及有效 complete A全文；AY116、124–125及玉简的439／449／473／483／491；W400；remaining A全文、CJ本案附件、CV对应意见；DS／DY／two-notes-final A全文及2290完整三层载荷。宽检索曾输出无关玉简邻项并截断，不算那些未显示段落已读；本案必要单元已按确切范围补齐。未重新打开外网页或PDF，不把 BR 的实际读图记为本人读图。

本次直接读实际 A 保存的 `source-window-evidence.json` 全40段，其中39段为上述两件器物的连续窗口，另1段279P58不新增处分。该文件 SHA256 `3B46EB833CC72E55A8F99F47E7DC6E50A1ACDFE1238FF29B8B31FF164E69C8DE`；核当前 `build/zh-critical.txt` SHA256仍为 `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`，`build/manifests/paragraphs.jsonl`仍为 `EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204`，与原A段落锁相同。没有另造原文读本或声明全文新读。

七附件作本案 item／ENPR／owner IDs 定点检索，三项 `actual_uses` 没有直接 source_key；这不等于无用途：有效 W／AY／BR／DS／DY／A 的完整条件及A06／A07都继续随证据链消费。没有发现需要改写的当前聚合英语句；因此本次 **actual-use、conditional、shared 的 after 为原样继承**，不伪增用例或碰别项同形／哈希偶然命中。empty附属指针不能删除上述适用链。更正内容落在当前N2与owner六处，原 raw/before、已排除 ENPR 与完整旧档案保史。

唯一出口按本稿 before 精确匹配物化；同ID当前表和标准投影同步，正式 M2 字段及输入 manifest 不动。若候选已有不同有效后继，列冲突交原P，不能覆盖。新准确 subject／标准P尚未生成或确认；本稿不注册收据、不分ID，不为未来 C/A 或整包接受预签。0079、ABILITIES已签返修及其他候选字节未改。
