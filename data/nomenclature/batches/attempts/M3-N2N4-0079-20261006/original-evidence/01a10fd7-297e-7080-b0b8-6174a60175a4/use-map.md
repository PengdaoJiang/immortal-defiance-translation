# M3-N2N4-0079 — exact-use decision map

This file maps the full registered-use range in the locked producer input for the 18 assigned items. Each exact source span is already enumerated in the input n4-usage-map.jsonl with item ID, surface, source anchor, span and critical-text context. The decision is applied by the item/surface key below, with anchor-specific overrides listed here and in use-review.md. The map is exhaustive at that key: every assignment for the selected item IDs receives its row's base decision or an explicit override.

## Input filter and coverage

Selected IDs: NOM-000502, NOM-000504, NOM-000505, NOM-000506, NOM-000599, NOM-000609, NOM-000900, NOM-000911, NOM-000935, NOM-001009, NOM-001016, NOM-001054, NOM-001055, NOM-001056, NOM-001090, NOM-001120, NOM-001389, NOM-001981.

The locked map yields 3,459 item-span assignments at 2,680 distinct anchors: 3,443 paragraph assignments over 2,664 unique body paragraphs, plus 16 heading assignments at 16 chapter headings. All associated body paragraphs were read from zh_critical and every heading from heading_critical. Multiple uses at one anchor remain separate exact spans. See reading-log.md for the ordered read counts and heading list.

## Decision keys

- **R — stage/referent:** a named cultivation stage, one of its explicit sub-stages, or a local stage-system label. Keep each label and sub-stage distinct.
- **M — metonymic/relational:** practitioner, power, aura, combat level, or attainment referred to through its stage; preserve what the source actually attributes.
- **C — calamity:** a locally ordered calamity/trial; not automatically a technique, medical symptom, death prediction or cultivation realm.
- **A — artifact grade:** a treasure/object class named by the source, distinct from the cultivation stage with the same character sequence.
- **G — gate event:** the local visible 空门 threshold; distinguish approach, strike, crack, opening, collapse and passage.
- **T — trial system:** a bounded trial place/system, separate from cultivation stages.
- **O — ordinary lexical use:** ordinary action, description, contemplative state or poetic image; do not turn it into the nominal stage.
- **X — boundary/overlap:** exact character match crosses a longer unrelated word or compound; retain the locator but exclude from the item's lexical use.
- **Q — qualified report:** a claim, comparison, rumor, prediction or question whose source/modality remains explicit.

## Complete item-to-decision map

| Item and surface | Exact assignments / distinct anchors | Base assignment for every exact map row | Overrides or qualifications |
|---|---:|---|---|
| NOM-000502 碎涅 | 428 / 381 | R/M | O at SU-000897-P0018, where 碎涅 is the verb applied to a serpent. |
| NOM-000504 净涅 | 308 / 267 | R/M | Preserve the named substage and speaker in the exact clause. |
| NOM-000505 窥涅 | 310 / 278 | R/M | Distinct from 净涅 and 碎涅; preserve explicit early/late/complete conditions. |
| NOM-000506 窥涅初期 | 73 / 71 | R | The initial substage; keep 初期 and do not broaden to the whole 窥涅 item. |
| NOM-000599 阴虚 | 197 / 186 | R/M | Medical homonym is excluded; selected M2 comparison is only a boundary. |
| NOM-000609 阳实 | 178 / 166 | R/M | Medical homonym is excluded; selected M2 comparison is only a boundary. |
| NOM-000900 天人第三衰 | 31 / 29 | C/M | May name a calamity or a locally represented/released attainment; not a technique. |
| NOM-000911 天人第一衰 | 61 / 58 | C/M | The 61 exact 天人第一衰 spans. Keep distinct from the additional 肉衰 span below. |
| NOM-000911 肉衰 | 1 / 1 | M (nested manifestation) | SU-001057-P0025; local bodily manifestation within the first-decline arc, not a synonym for the whole item. |
| NOM-000935 天人第四衰 | 37 / 36 | C/M | Ordered calamity/attainment frame; no universal symptoms or guarantee. |
| NOM-001009 空灵 | 161 / 140 | R/M | O at SU-000509-P0033, SU-000523-P0033, SU-000539-P0005, SU-000713-P0026, SU-001780-P0057 and SU-002066-P0027. Stage-derived or practitioner uses at SU-001297-P0032/P0038, SU-001511-P0001, SU-001538-P0056 and SU-001891-P0008 remain M/R. SU-002007-P0026 is the expanded phrase 空灵俱灭之气息; retain its local phrase status. |
| NOM-001016 踏天 | 66 / 61 | R/M/Q | O/poetic image at SU-001186-P0004. X at SU-001916-P0034: 初踏天尊之列 splits 踏 from 天尊. T for the 21 踏天之桥 spans at the 20 anchors listed below; this is Wang Lin's particular trial route, not a nine-substage realm. Later attainment uses keep speaker, progress and source limits. |
| NOM-001016 踏天之道 | 3 / 3 | R/M/Q | Same conceptual family, but each attribution and degree of certainty stays local. |
| NOM-001054 空劫 | 474 / 400 | R/M | X at SU-001093-P0027/P0038, SU-001326-P0041 and SU-001329-P0044: 星空劫云／上空劫云／天空劫云. Q at SU-001190-P0028: Wang Lin's conjecture only. |
| NOM-001055 空涅 | 207 / 177 | R/M | A-object-grade override for all 77 spans at the 64 anchors below, where the exact hit sits in 次空涅 terminology. Keep the correction and object-specific uncertainty at SU-001036-P0002 and SU-001175-P0051. |
| NOM-001056 空玄 | 186 / 158 | R/M | Stage in the local four-realm frame; also the lower boundary for the separate nine 玄劫 trials. |
| NOM-001090 天人第五衰 | 64 / 60 | C/M | Ordered calamity/attainment frame; not a technique or medical event. |
| NOM-001120 空门 | 312 / 234 | G/Q | At the event anchors, classify exact action and result locally; a strike or crack is not full passage. |
| NOM-001120 空之大门 | 42 / 41 | G/Q | Same visible threshold phenomenon as 空门, including heading SU-001355#heading; not a second gate item or separate realm. |
| NOM-001389 天尊涅 | 175 / 164 | T/Q | Specialized nineteen-level trial system/place, not a cultivation realm. Preserve hearsay, character understanding and narrated event separately. |
| NOM-001981 玄劫 | 145 / 119 | C/Q | Bounded nine-trial sequence between 空玄 and 空劫. X at SU-001354-P0033, where 涅灵玄劫 is a longer compound. |

### Exact anchor overrides for dense compound families

For NOM-001055, every exact 空涅 hit at the following 64 anchors occurs in a 次空涅 artifact-grade discussion or name; 77 spans are affected. The narrative explicitly distinguishes grade, aura and object identity, so do not map these to the cultivator stage:

SU-000917#heading; SU-000917-P0056; SU-000918-P0003; SU-000918-P0006; SU-000918-P0026; SU-000918-P0027; SU-000918-P0029; SU-000918-P0039; SU-000918-P0041; SU-000918-P0044; SU-000918-P0061; SU-000919-P0004; SU-000919-P0008; SU-000919-P0039; SU-000919-P0040; SU-000927-P0005; SU-000937-P0006; SU-000937-P0007; SU-000939-P0026; SU-001031#heading; SU-001031-P0028; SU-001031-P0029; SU-001034-P0013; SU-001034-P0021; SU-001034-P0027; SU-001034-P0032; SU-001034-P0034; SU-001035-P0011; SU-001035-P0012; SU-001035-P0015; SU-001036-P0002; SU-001036-P0011; SU-001036-P0012; SU-001036-P0013; SU-001036-P0016; SU-001037-P0049; SU-001040-P0047; SU-001064-P0017; SU-001065-P0030; SU-001130-P0049; SU-001141-P0050; SU-001142-P0019; SU-001142-P0024; SU-001167-P0009; SU-001175-P0023; SU-001175-P0028; SU-001175-P0051; SU-001175-P0052; SU-001178-P0050; SU-001179-P0005; SU-001179-P0046; SU-001181-P0010; SU-001182-P0021; SU-001192-P0028; SU-001211-P0047; SU-001211-P0049; SU-001211-P0053; SU-001211-P0054; SU-001212-P0004; SU-001215-P0009; SU-001257-P0028; SU-001335-P0034; SU-001482-P0048; SU-001483-P0006.

For NOM-001016, the 21 spans with 踏天之桥 occur at these 20 anchors: SU-002038-P0038/P0045; SU-002039-P0056/P0057; SU-002040-P0002/P0004/P0006; SU-002045-P0005; SU-002048-P0011; SU-002052-P0040/P0060; SU-002053-P0001/P0002/P0028; SU-002054-P0026/P0030; SU-002076-P0020/P0022/P0053; SU-002079-P0011. This phrase names a concrete local nine-bridge trial sequence. SU-002039-P0006 is Wang Lin's explicit question whether he is now 踏天; SU-002039-P0029 records 久帝's startled reaction, not an omniscient explanation. SU-002040-P0001's 如踏天之上 is a simile. SU-002056-P0018's 一式道天 wording and P0023's general 踏天之意 are local technique/philosophical phrases, not standalone evidence of a cultivation transition. SU-001826-P0010 is Wang Lin's autonomy/path declaration. Keep each speaker and local function.

## Cross-row sequence boundaries

1. NOM-000504, 000505 and 000502 retain their own stage order and local phase qualifiers. A practitioner or power comparison is M, not a new canonical stage.
2. The five-decline family is a separate ordered calamity/attainment sequence. Its Buddhist motif does not make it a universal death-cycle. NOM-000911 肉衰 stays nested and local.
3. The local four-realm third-step explanation associates 空涅、空灵、空玄、空劫 at SU-001305-P0037. It does not license an automatic universal stage ladder wherever one of these words appears.
4. 空门 is a breakthrough threshold, 玄劫 a bounded nine-trial sequence, and 天尊涅 a specialized trial system. Similar characters and adjacent plot events do not merge them.
5. NOM-001982 古祖之赐 and NOM-001283 古道三分神 retain their nested, speaker-conditioned sequences in the directed passages. The exact paragraphs and limits are recorded in use-review.md; no locked Chinese entry was edited.

## Mechanical use

For any row in the locked candidate map whose candidate_item_ids contains one of the selected IDs, apply the matching item/surface row above. Where the source anchor appears under an override, use that override for the exact span only. For all remaining rows, the base decision is the reviewed disposition. This makes each underlying anchor and span directly auditable without copying thousands of source paragraphs into a duplicate artifact. This rule records literary judgment; it does not convert a literal match into acceptance or a final English rendering.
