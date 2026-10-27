# PILOT-001 producer dossier — normal narrative

producer_task_id: `/root/m4_pilot_producer`

subject_sha256: 475FCA9C5570413E38D2D85EA1FC7FBB4E548445A9D20404B17585BA3E54366F

input_manifest_sha256: 39917901C44E88C0A402F09344770CC1F725683CEFD798060A6F67CAA74B61B2

## Canonical input manifest

- source critical: `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- source unit: `SU-000058` / `020730599DF5FDDC9D672F5B0B450E8C5CB369EC16EA51D5C18318F9022995BE`
- exact source IDs: `SU-000058-P0004` through `SU-000058-P0011`, inclusive and in ordinal order
- style guide: `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`
- taste profile: `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`
- M3 snapshot: `7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1`
- nomenclature manifest: `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`
- termbase manifest: `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`
The input hash is SHA-256 over the UTF-8 bytes, with no trailing newline, of the lexicographically key-sorted compact JSON projection of the manifest above. Projection keys are `m3_snapshot_sha256`, `nomenclature_manifest_sha256`, `producer_task_id`, `sample_id`, `source_critical_sha256`, `source_paragraph_ids`, `source_unit_id`, `source_unit_sha256`, `style_guide_sha256`, `taste_profile_sha256`, and `termbase_manifest_sha256`; source IDs remain in ordinal order.

Target container (output): `data/editorial/pilots/m4-producer-candidate.json`. No external English edition, novel site, platform catalog, or fan glossary was consulted.

## Register and rules

Register is R0 throughout, with only the restrained image “a long arc of rainbow light” rising toward R1. Rules exercised: S01–S06 and S14. The paragraph-to-segment map is one-to-one, so coverage can be reversed without inference.

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | person |
| TERM-0051 | 飞剑 | flying sword | artifact class |
| ENT-0038 | 恒岳峰 | Hengyue Peak | place |
| ENT-0019 | 赵国 | Zhao State | state |
| ENT-0040 | 天水城 | Skywater City | city |
| TERM-0028 | 里 | li | unchanged measure |
| ENT-0016 | 修真界 | the Cultivation World | realm-place |

The later phrase “northern Zhao” is a grammatical abbreviation of Zhao State, not a second owner. `li` is not converted to miles.

## Approved target

- `SU-000058-T0001` ← `SU-000058-P0004`: “Wang Lin stepped onto his flying sword. In a blur, he became a long arc of rainbow light and sped away across the open sky, vanishing from sight in an instant.”
- `SU-000058-T0002` ← `SU-000058-P0005`: “The beasts lying prostrate on the ground visibly relaxed. One after another, they scrambled away and scattered in every direction.”
- `SU-000058-T0003` ← `SU-000058-P0006`: “Skirting Hengyue Peak, Wang Lin sped onward atop his flying sword, headlong into the fierce wind. Mountain ranges, forests, and villages shrank below him and swept rapidly past.”
- `SU-000058-T0004` ← `SU-000058-P0007`: “In the next moment, his home village came into view. He checked his flight for the briefest instant and looked down; then he raced on without turning back.”
- `SU-000058-T0005` ← `SU-000058-P0008`: “Hengyue Peak stood at the northernmost edge of Zhao State. The region was remote, and most of its settlements were villages. Wang Lin's destination was Skywater City, more than ten thousand li away and the largest city in all northern Zhao.”
- `SU-000058-T0006` ← `SU-000058-P0009`: “Wang Lin knew Skywater City only from what his schoolteacher had told him. It was said to be vast beyond measure, with hundreds of thousands of Zhao's troops stationed there. He had longed to see it since childhood, had even dreamed of going there.”
- `SU-000058-T0007` ← `SU-000058-P0010`: “Before entering the Cultivation World, Wang Lin's greatest ambition had been to distinguish himself in the county examinations, go to the capital, and become a high official—bringing his parents there with him.”
- `SU-000058-T0008` ← `SU-000058-P0011`: “Those thoughts from years ago echoed through Wang Lin's mind. A smile touched his lips, but he did not slow as he flew swiftly southwest.”

## Accepted choice and rejected counterexample

At `P0007`, “He checked his flight for the briefest instant … then he raced on without turning back” preserves the minute pause without implying a stumble or loss of control. A plausible closer alternative was rejected: “Wang Lin paused to look down at his home village, then flew past without looking back.” Making `微顿` an unqualified, purposive pause loses its fleeting degree and slightly changes the action's causality, violating S02 and S04.

At `P0008`, “more than ten thousand li” is accepted. Rejected: “more than ten thousand miles.” The conversion changes the magnitude, discards canonical TERM-0028, and falsely implies a precise English-unit equivalence.

## Cadence, annotation, disclosure, and risk

The cadence moves from rapid escape to a single backward glance, expands for geographic and childhood exposition, then accelerates southwest. Past perfect is limited to the ambitions that predate the present flight. No annotation is needed: `li` remains legible as a world measure in context. The translation discloses no motive beyond the remembered ambitions explicitly stated in `P0010`.

Residual risk is low. `挂空而遁` is rendered as flight across open sky rather than the literal but unnatural “hang in the air and escape”; the direction and instant disappearance remain intact. Reverse mapping confirms every source paragraph contributes exactly one target segment and no source ID lies outside the authorized range.
