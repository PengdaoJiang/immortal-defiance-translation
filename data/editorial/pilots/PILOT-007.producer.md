# PILOT-007 producer dossier — name types

producer_task_id: `/root/m4_pilot_producer`

subject_sha256: 0AE4D248C4EBA527DC5244E52C660C657D6F4EA70684EC48F355666DC0A0C41D

input_manifest_sha256: 2E1FAA1809ECCA27A7AA69B47680676474DD5146C8F3FF168A58ACF85FE352DF

## Canonical input manifest

- source critical: `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- source unit: `SU-000951` / `F5AD7E4C01F101478B6E51FB4FF408DC96DDE2FF97025DF5B10AFC9C7AD19484`
- exact source IDs: `SU-000951-P0039` through `SU-000951-P0047`, inclusive and in ordinal order
- style guide: `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`
- taste profile: `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`
- M3 snapshot: `7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1`
- nomenclature manifest: `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`
- termbase manifest: `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`
The input hash is SHA-256 over the UTF-8 bytes, with no trailing newline, of the lexicographically key-sorted compact JSON projection of the manifest above. Projection keys are `m3_snapshot_sha256`, `nomenclature_manifest_sha256`, `producer_task_id`, `sample_id`, `source_critical_sha256`, `source_paragraph_ids`, `source_unit_id`, `source_unit_sha256`, `style_guide_sha256`, `taste_profile_sha256`, and `termbase_manifest_sha256`; source IDs remain in ordinal order.

Target container (output): `data/editorial/pilots/m4-producer-candidate.json`. No external English edition, novel site, platform catalog, or fan glossary was consulted.

## Register and rules

Register is formal R0–R1 dialogue and exposition. Rules exercised: S01–S08, S13, and S14. The sample contrasts personal names, whole Daoist names, a semantic Daoist title, and relational address without collapsing them.

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0372 | 一尘子 | Yichenzi | stable whole person-name form |
| ENT-0375 | 柳月龙 | Liu Yuelong | Han surname-given personal name |
| ENT-0374 | 一龙子 | Yilongzi | whole Daoist name/alias owner |
| ENT-0377 | 阵星寒 | Zhenxinghan | stable whole name; M2 rejected an unsupported surname split |
| ENT-0376 | 一星子 | Yixingzi | whole Daoist name/alias owner |
| TERM-0310 | 窥涅 | Nirvana Scrying | realm, contextually modified by “middle” |
| ENT-0016 | 修真界 | the Cultivation World | realm-place |
| ENT-0008 | 罗天星域 | Luotian Star Domain | star domain |
| ENT-0001 / ALIAS-0005 | 王林 / 魔道子 | Wang Lin / Scion of the Demonic Dao | person and source-bounded title |

“Brother Wang” is a relational address, not a personal-name reversal. `道号` is expressed consistently as “Daoist name.”

## Approved target

- `SU-000951-T0001` ← `SU-000951-P0039`: “\"Where are my manners? I haven't introduced my two junior brothers. This is my second junior brother, Liu Yuelong. His Daoist name is Yilongzi.\" Smiling, Yichenzi gestured toward the elder in azure robes.”
- `SU-000951-T0002` ← `SU-000951-P0040`: “The azure-robed elder rose and cupped one fist in the other hand toward Wang Lin. He smiled. \"Names are merely external trappings. Calling myself Yilongzi before Brother Wang is somewhat presumptuous. Please, just call me Liu Yuelong.\"”
- `SU-000951-T0003` ← `SU-000951-P0041`: “\"This is my third junior brother, Zhenxinghan. His Daoist name is Yixingzi.\"”
- `SU-000951-T0004` ← `SU-000951-P0042`: “The middle-aged man in purple had the lowest cultivation of the three. Although he too was in the middle stage of Nirvana Scrying, he was plainly weaker than Yilongzi. He rose, respectfully cupped one fist in the other hand, and said, \"Brother Wang, please call me by my personal name as well.\"”
- `SU-000951-T0005` ← `SU-000951-P0043`: “His introductions complete, Yichenzi looked at Wang Lin. \"May I ask Brother Wang's Daoist name?\"”
- `SU-000951-T0006` ← `SU-000951-P0044`: “Daoist names existed even among low-level cultivators in the Cultivation World, but most were of no consequence and circulated only within a narrow circle. They could not compare to the Daoist names of true wielders of great Supernormal Powers; their significance was entirely different.”
- `SU-000951-T0007` ← `SU-000951-P0045`: “Within the cultivation circles of the second step, a Daoist name was often both a mark of mutual recognition and the epitome of a lifetime's Supernormal Powers.”
- `SU-000951-T0008` ← `SU-000951-P0046`: “Strictly speaking, Wang Lin still had no Daoist name. If any name could qualify, it was the one bestowed on him in the Luotian Star Domain for his killing: Scion of the Demonic Dao.”
- `SU-000951-T0009` ← `SU-000951-P0047`: “After a moment's thought, Wang Lin spoke calmly. \"My Daoist name is Scion of the Demonic Dao.\"”

## Accepted choice and rejected counterexample

At `P0039–P0042`, Liu Yuelong/Yilongzi and Zhenxinghan/Yixingzi remain separate personal-name and Daoist-name owners. The explanatory alternative “Liu Yuelong, known as One-Dragon, and Zhen Xinghan, known as One-Star” was rejected: its calques discard the approved whole Daoist names, while `Zhen Xinghan` reintroduces the surname split explicitly rejected in M2, violating S06, S07, and S13.

At `P0046–P0047`, “Scion of the Demonic Dao” is accepted because ALIAS-0005 governs the disclosed title. The compact alternative “the Demonic Daoist” was rejected because it turns the approved individual title into a generic practitioner label and loses the title's `子` strategy, violating S06 and S13.

## Cadence, annotation, disclosure, and risk

The introductions use repeated “His Daoist name is …” so the structural contrast is unmistakable. The exposition then broadens sentence length before Wang Lin's final short declaration. No annotation is needed: the scene itself defines the social and cultivation function of a Daoist name.

Disclosure is exact: Wang Lin is described as not strictly having a Daoist name before the narration names the title bestowed for slaughter, and only then does he speak it. No other identity is introduced. Residual risk is moderate because ALIAS-0005's legacy note says the English form once awaited title policy, but its current status is `approved`; under the byte-final termbase policy, that approved canonical is binding unless upstream governance changes it. Coverage is exactly nine paragraphs to nine segments.
