# M3 frozen-P independent mechanical verification

Date: 2026-10-13  
Canonical task path: `/root/m3_final_independent_channel`

## Result and scope

This is a bounded mechanical transfer check of the four frozen P packages. It is not literary production, counter-review, adjudication, final-candidate confirmation, acceptance, a formal receipt, or whole-stage QA. The running final-combination outlet was not inspected. The fixed FB candidate snapshot and completed FN02 records were used only where the frozen P inputs specified them.

All four P output-lock hashes and every listed output file hash/size match the expected frozen locks:

| Frozen P | Output-lock SHA-256 | Inputs / outputs | Mechanical transfer result |
|---|---|---:|---|
| Culture/techniques | `DA9F0DA7A4B369C831CA9347A576049BA2B95D4F9B2D36A0D92C8C709A813711` | 54 / 10 | Scoped carrier and inheritance checks passed |
| Species/artifacts | `B4F2DB28B73B6F4DCD03CCF1A5292908742430A2E65C1CE9B5C52F528BAEB30B` | 68 / 9 | Scoped owner, lifecycle, source, and precedent checks passed |
| Places/materials | `42C2DE0A0C4020F0A5E89E4A2169D00BCD8C9E0BAF567943560A4249B9F35767` | 61 / 8 | Scoped inherited and conditional-head checks passed, with one input-lock drift noted below |
| Names/titles | `606AA7A72933B6BC9D79E1945C19815A51D74636868A08B660210CE3118157EC` | 44 / 13 | Scoped owner, construction, and inheritance checks passed |

The places package has one current input-lock mismatch, so the aggregate input-lock check is not fully green. This is reported as version drift, not silently refreshed or treated as an adjudication of that document.

## Verified transfer details

- **Culture/techniques:** The seven scoped carrier deltas have exact FB before-values and no new IDs. The seven changes are limited to NOM-003284 and the main/REND/TERM carriers for NOM-001765 and NOM-002662; English after-values propagate identically across those carriers, and the two FN02-overlap rows match their locked after-values. The 954 inherited members and 606 unique representation confirmations reconcile. The 85 new local owner routes plus 521 existing TERM rows reconcile with the 606 representations. The inherited EY draft has 652 field proposals: 520 pinyin values retained, one pinyin change, and 132 category fills; 389 category values remain inherited. Formal M2 Chinese text, anchors, kinds, and source-unit relationships are unchanged in the checked confirmations. No conclusion is made about whether a proposed pronunciation is correct.
- **Species/artifacts:** The 27 unique owner-field operations have exact FB before-values and do not change Chinese identity, category, or IDs. The 399 representation confirmations reconcile. All 28 lifecycle entries are actual `provisional`→`provisional` no-ops. FGS changes only `source_kind`; its source identity, date, URL, authority, and limits remain unchanged. The 21 ENPR records match their source rows: 16 `analytical-equivalent|verified` and five `attested|excluded` negative controls; none is upgraded by this check. NOM-003125 remains bound to TERM-1924 and provisional, with only `en_preferred` and `notes` proposed; its new local P wording is “the Green Demon's roar.” This does not resolve an older A choice.
- **Places/materials:** All 15 scoped before-carriers match the FB snapshot. Eleven after-values match the complete FN02 inherited records, including recorded line/hash evidence. Four additional main-head proposals retain their distinct construction sets and nonempty local conditions/limits: `sea of blood` (`a sea of blood`, `the sea of blood`); `Flamevein Peak` (`Flamevein Peak`, `Mount Flamevein`); `the state of Wu` (`the state of Wu`, `Wu`); and `the state of Sun` (`the state of Sun`, `Sun`). The 326 owner confirmations and 644 inherited members reconcile, with IDs, Chinese forms, categories, pinyin, and statuses carried through. NOM-001335 and NOM-003126 retain their current FB values and are not changed by this package. The 18-member 0078 scope is retained with no local delta; this is not a renewed literary audit or proof of its historical source limits.
- **Names/titles:** The 104 field deltas have exact bound before-values; unbound rows agree with the same local owner proposals. All 15 construction records map to their FB before-values and preserve serialized conditions. The 70 description repairs match both their P field deltas and current M2 notes. ENT-0348 changes only the proposed `first_source_unit` and `notes` fields. The 426 owner proposals and 1,070 inherited members reconcile. NOM-000929 explicitly reuses existing TERM-0503 while proposing the power-title category and revised English form; this is a new P proposal, not an old locked English decision. Three named-individual proposals and four cross-package roots remain unallocated/conditional P work, not new IDs or literary approvals.

## Input-lock limitation

The places P input lock records `docs/workflow/continuation-20260919.md` as SHA-256 `8E2FB51FFD7C0804CC520D46F33CDE9FF77F3BB648A3AC443726747724022642`, 13,962 bytes. The current file is SHA-256 `9C0E1078017F96B37F1703FDABB044A6534A7141FE855235D06FC553651A90CB`, 14,249 bytes. The file was not changed or re-locked here. The frozen places output lock and its outputs remain exact; no semantic effect of the changed input document is adjudicated in this report.

## Reproduction and locks

Run `python build/native-construction/m3-final-independent-channel-20261013/verify_locked_inputs.py` from the repository root. It reads the four frozen preparations, their locked inputs/outputs, the fixed FB snapshot, completed FN02 evidence, and formal M2 comparison rows; it writes only this assigned directory. The recorded single failed mechanical check is the places input-lock mismatch above. All scoped transfer checks and all four frozen output locks passed.

See [mechanical-checks.json](mechanical-checks.json), [input-locks.json](input-locks.json), [output-locks.json](output-locks.json), and [verify_locked_inputs.py](verify_locked_inputs.py). These records do not substitute for the later literary review chain or for independent checks of the final exact candidate.
