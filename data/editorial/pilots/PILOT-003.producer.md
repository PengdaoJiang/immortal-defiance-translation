# PILOT-003 producer dossier — cultivation exposition

producer_task_id: `/root/m4_pilot_producer`

subject_sha256: 7B3CD94AE96610B04F0B00611D42050E7846E9678800AC7C1B8DFC3772E7CFB6

input_manifest_sha256: 4B51F1D83932F2342102E3C1EE6C2799BCF56FF5F692B38716C1A02B9D87C7DB

## Canonical input manifest

- source critical: `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- source unit: `SU-000425` / `9EFF9F41AA4F0167E3CA3D666B295E4F64802939E895ACE143C0941B817D6F06`
- exact source IDs: `SU-000425-P0008` through `SU-000425-P0013`, inclusive and in ordinal order
- style guide: `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`
- taste profile: `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`
- M3 snapshot: `7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1`
- nomenclature manifest: `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`
- termbase manifest: `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`
The input hash is SHA-256 over the UTF-8 bytes, with no trailing newline, of the lexicographically key-sorted compact JSON projection of the manifest above. Projection keys are `m3_snapshot_sha256`, `nomenclature_manifest_sha256`, `producer_task_id`, `sample_id`, `source_critical_sha256`, `source_paragraph_ids`, `source_unit_id`, `source_unit_sha256`, `style_guide_sha256`, `taste_profile_sha256`, and `termbase_manifest_sha256`; source IDs remain in ordinal order.

Target container (output): `data/editorial/pilots/m4-producer-candidate.json`. No external English edition, novel site, platform catalog, or fan glossary was consulted.

## Register and rules

Register is R0 explanatory dialogue, with R1 emphasis on the named realm sequence and “supreme Dao.” Rules exercised: S01–S06, S08, S10, and S14. The dialogue must teach a hierarchy without becoming an encyclopedia entry.

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | person |
| ENT-0003 | 司徒南 | Situ Nan | compound-surname personal name |
| TERM-0228 | 问鼎 | Ascendant Stage | prior realm |
| TERM-0308 | 碎涅三境 | Three Nirvana Realms | collective realm sequence |
| ENT-0199 | 叶无忧 | Ye Wuyou | person |
| ENT-0035 | 修真联盟 | Cultivation Alliance | organization |
| TERM-0310 | 窥涅 | Nirvana Scrying | first realm |
| TERM-0309 | 净涅 | Nirvana Purification | second realm |
| TERM-0307 | 碎涅 | Nirvana Shattering | third realm |
| TERM-0003 | 道 | Dao | metaphysical path/principle |
| TERM-0002 | 修仙 | Cultivation of Immortality | contextually shortened to “cultivation” under its approved fluency note |

“First-generation Vermilion Bird,” “second step,” and “grand completion” are relational descriptions in this source, not substitute canonical realm owners.

## Approved target

- `SU-000425-T0001` ← `SU-000425-P0008`: “\"Beyond the Ascendant Stage come the Three Nirvana Realms!\" Situ Nan drew a deep breath, his eyes turning reflective.”
- `SU-000425-T0002` ← `SU-000425-P0009`: “\"The Three Nirvana Realms?\" Wang Lin's eyes flashed.”
- `SU-000425-T0003` ← `SU-000425-P0010`: “\"That's right. The Three Nirvana Realms. Ye Wuyou, the first-generation Vermilion Bird, told me of them after he returned with a reward from the Cultivation Alliance. Otherwise, I would not have learned any of this until I became the Vermilion Bird myself.\" Situ Nan sighed softly, his voice touched by melancholy and remembrance.”
- `SU-000425-T0004` ← `SU-000425-P0011`: “\"Of the Three Nirvana Realms, the first is Nirvana Scrying, the second Nirvana Purification, and the third Nirvana Shattering. These three realms are the supreme Dao beyond the Ascendant Stage,\" Situ Nan said gravely.”
- `SU-000425-T0005` ← `SU-000425-P0012`: “Wang Lin drew a deep breath and frowned slightly. \"And after the Three Nirvana Realms? Would that be the very summit?\"”
- `SU-000425-T0006` ← `SU-000425-P0013`: “Situ Nan shook his head. \"Hardly. The Three Nirvana Realms are only the second step on the journey of cultivation. Still, a cultivator at the grand completion of Nirvana Shattering can be counted a formidable power within the Cultivation Alliance, and very few would dare provoke one. Rumor has it that even some old monsters in the Cultivation Alliance have never truly broken through Nirvana Shattering.\"”

## Accepted choice and rejected counterexample

At `P0011`, the accepted sequence names Nirvana Scrying, Nirvana Purification, and Nirvana Shattering in numbered order, then identifies all three as lying beyond the Ascendant Stage. A fluent synonymizing alternative was rejected: “The three stages are Nirvana Insight, Nirvana Cleansing, and Nirvana Shattering.” `Insight` and `Cleansing` sound workable in isolation but break the approved canonical forms and their cross-text family, violating S06 and S10.

At `P0013`, “only the second step on the journey of cultivation” preserves the larger model. Here lower-case “cultivation” is TERM-0002's documented fluent contextual form: the surrounding realm names make its immortality-oriented sense unambiguous, and no competing cultivation concept is invoked. The alternative “The Three Nirvana Realms are only the second realm on the path of cultivation” was rejected because it turns a macro-level `step` into another `realm` and thereby blurs the system hierarchy, violating S10.

## Cadence, annotation, disclosure, and risk

The repeated full collective name is retained because the source uses repetition to introduce unfamiliar system information. The sequence sentence uses parallel clauses so the numbering remains audible. No footnote or parenthetical ladder is added; the characters disclose only what is said here. “Cultivation” is the approved contextual shortening of TERM-0002, not a replacement owner.

Residual risk is moderate around the title “Vermilion Bird”: the selected paragraph uses it relationally for succession, while the stable persons Ye Wuyou and Situ Nan remain explicit. No extra dynastic mechanics are inferred. Reverse mapping confirms six source paragraphs and six target segments with exact one-to-one coverage.
