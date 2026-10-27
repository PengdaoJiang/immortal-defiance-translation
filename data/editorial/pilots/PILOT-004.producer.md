# PILOT-004 producer dossier — poetic and philosophical

producer_task_id: `/root/m4_pilot_producer`

subject_sha256: 6CDAD2494CD90BA34899598D2AAB2E16ED7848F6FE66B8F9E4BFF432E2222F1D

input_manifest_sha256: 9A449C644D2FE19D31D814A2DC4DE7D7BDB2AFC96626552F640DCFFE49FE037B

## Canonical input manifest

- source critical: `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- source unit: `SU-000268` / `D729FDFFCFA89A87556F1202101884547604A404D2F6296FFAC35AAEF5945777`
- exact source IDs: `SU-000268-P0042` through `SU-000268-P0047`, inclusive and in ordinal order
- style guide: `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`
- taste profile: `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`
- M3 snapshot: `7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1`
- nomenclature manifest: `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`
- termbase manifest: `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`
The input hash is SHA-256 over the UTF-8 bytes, with no trailing newline, of the lexicographically key-sorted compact JSON projection of the manifest above. Projection keys are `m3_snapshot_sha256`, `nomenclature_manifest_sha256`, `producer_task_id`, `sample_id`, `source_critical_sha256`, `source_paragraph_ids`, `source_unit_id`, `source_unit_sha256`, `style_guide_sha256`, `taste_profile_sha256`, and `termbase_manifest_sha256`; source IDs remain in ordinal order.

Target container (output): `data/editorial/pilots/m4-producer-candidate.json`. No external English edition, novel site, platform catalog, or fan glossary was consulted.

## Register and rules

Register is R1 philosophical speech inside R0 narrative framing. The universal propositions remain in the present tense as a controlled S03 exception. Rules exercised: S01–S06, S11, and S14.

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0157 | 墨智 | Mozhi | person; whole stable name, not split as a Han surname-given name |
| TERM-0067 | 轮回 | Reincarnation | philosophical/cultivation concept |
| ENT-0001 | 王林 | Wang Lin | person |

`无根水` is rendered transparently as “rootless water” because the source immediately defines it through falling rain and loss of flow; the rendering does not promote a new canonical owner or import an external allusion.

## Approved target

- `SU-000268-T0001` ← `SU-000268-P0042`: “To die is to be gone. When a person is gone, that is death; when the heart is gone, that is forgetting...”
- `SU-000268-T0002` ← `SU-000268-P0043`: “A hollow look entered Mozhi's eyes. He looked around, then idly pointed toward a puddle outside the temple and murmured, \"Today, rootless water falls, and the water in this hollow is life. Another day, when the rootless water is gone, the water here will be death. No vitality, no flow—this is what is meant by dead water.\"”
- `SU-000268-T0003` ← `SU-000268-P0044`: “He pointed again, this time at the men beside the fire. The emptiness in his eyes deepened as he murmured, \"Today, they may rejoice, rage, grieve, and delight—that is life. One day, they will no longer know joy or anger, grief or delight; they will not escape Reincarnation. That is death.\"”
- `SU-000268-T0004` ← `SU-000268-P0045`: “His right hand moved abruptly, pointing to the flower-petal pedestal inside the temple. \"When this temple's idol was here, the temple lived. Now the idol is gone, and the temple is dead.\"”
- `SU-000268-T0005` ← `SU-000268-P0046`: “At this, he rose and pointed toward the sky. \"This rain is born in the heavens and dies upon the earth. What lies between is a human life. When I watch the rain, I do not watch the heavens, or the earth, or even the rain itself. I watch the whole life of the rain... This is life and death.\"”
- `SU-000268-T0006` ← `SU-000268-P0047`: “Wang Lin was deeply moved. He stood and bowed low before Mozhi.”

## Accepted choice and rejected counterexample

At `P0042`, the repeated “gone” is accepted because it carries one English sound through the source's linked `亡` senses and into forgetting without adding an explanation. The more literal alternative “Death is loss. Lose a person, and there is death; lose the heart, and there is forgetting” was rejected because English `lose a person` shifts the viewpoint to a bereaved survivor and `lose heart` evokes courage rather than `心亡`, violating S02, S05, and S11.

Across `P0043–P0046`, the accepted target preserves the demonstrative chain puddle → people → temple → rain. The polished compression “Rain is born in heaven and dies on earth; its fall is a life in miniature” was rejected because it deletes the puddle, people, temple, the threefold “I do not watch” recurrence, and Mozhi's explicit conclusion, violating S01, S05, and S11.

## Cadence, annotation, disclosure, and risk

Parallel “Today … One day” and “I do not watch …” clauses rebuild the source's recurrence without mechanically retaining every Chinese connective. The final short sentence lets Wang Lin's bow carry the response rather than adding interpretation. No annotation is used for the `亡/忘` graph relation: an explanatory note would overdetermine the line, while repeated “gone” preserves a functional echo.

Residual risk is moderate because no English pair can reproduce the exact Chinese character relation. The chosen line favors audible recurrence over a false etymological claim. “Rootless water” remains lower-case and source-bounded; if governance later establishes it as a reusable allusion owner, this segment must be checked for staleness. Coverage is exactly six paragraphs to six segments.
