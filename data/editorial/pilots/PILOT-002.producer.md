# PILOT-002 producer dossier — combat and spatial continuity

producer_task_id: `/root/m4_pilot_producer`

subject_sha256: 6F921978215D6BC219DE57FA656DAE486B0C9792C70B6D6866F0785287A86918

input_manifest_sha256: B956F9F6D91AC3FCF4B37BB53B2DA354D26CBD8649640566F00DA857C0997FAA

## Canonical input manifest

- source critical: `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835`
- source unit: `SU-000124` / `61464EEC9E6FCA4547F947E81AB07DF4E0F0A83E77EE18A8BA6CA490B1951E31`
- exact source IDs: `SU-000124-P0032` through `SU-000124-P0036`, inclusive and in ordinal order
- style guide: `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`
- taste profile: `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`
- M3 snapshot: `7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1`
- nomenclature manifest: `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`
- termbase manifest: `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`
The input hash is SHA-256 over the UTF-8 bytes, with no trailing newline, of the lexicographically key-sorted compact JSON projection of the manifest above. Projection keys are `m3_snapshot_sha256`, `nomenclature_manifest_sha256`, `producer_task_id`, `sample_id`, `source_critical_sha256`, `source_paragraph_ids`, `source_unit_id`, `source_unit_sha256`, `style_guide_sha256`, `taste_profile_sha256`, and `termbase_manifest_sha256`; source IDs remain in ordinal order.

Target container (output): `data/editorial/pilots/m4-producer-candidate.json`. No external English edition, novel site, platform catalog, or fan glossary was consulted.

## Register and rules

Register is R0 combat with compressed R1 impact cadence. Rules exercised: S01–S06, S09, and S14. The spatial chain is ground impact → Wang Lin's emergence → movement toward the formation site → rear-launched projectile → rearward interception → projectile penetration and continued pursuit.

## Canonical owners used

| owner | Chinese | canonical English | use |
| --- | --- | --- | --- |
| ENT-0001 | 王林 | Wang Lin | person |
| TERM-0045 | 结丹期 | Elixir Formation Stage | attacker realm |
| TERM-0054 | 筑基期 | Foundation Establishment Stage | victims in the attacker's inference |
| TERM-0048 | 法宝 | arcane treasure | artifact class |
| ENT-0064 | 火焚国 | Fire-Scourged State | state |
| TERM-0092 | 丹宝 | pill treasure | issued artifact class |
| TERM-0059 | 阵法 | Formation Arts | destination system at `P0032`; controlled local realization “formation site” |

At `P0032`, `布置阵法之处` means the place where the Formation Arts had been laid out. “Formation site” is a reversible, context-controlled grammatical and local realization of the registered owner TERM-0059 inside that destination phrase: it does not create a new nomenclature candidate, and it is not an unregistered term. The golden awl, silver fist, and palm print remain lowercase source-bounded descriptions; those descriptions are not registered or presented as new canonical owners.

## Approved target

- `SU-000124-T0001` ← `SU-000124-P0032`: “The instant the Elixir Formation Stage cultivator charged, Wang Lin fled. The man sneered, gave a low shout, and pressed his right hand downward. At once, a palm print appeared across the ground, and with a thunderous roar the whole surface caved in. Wang Lin burst from the earth, touched down lightly, and sprang toward the formation site.”
- `SU-000124-T0002` ← `SU-000124-P0033`: “A flicker of scorn entered the Elixir Formation Stage cultivator's eyes. In his estimation, his opponent had killed so many Foundation Establishment Stage cultivators only because he possessed a powerful arcane treasure. If he remained cautious, taking Wang Lin would be effortless.”
- `SU-000124-T0003` ← `SU-000124-P0034`: “At the thought, he turned both hands over. A golden awl appeared between them, spinning. It paused, then shot through the air like an arrow loosed from the string. It flew so fast that rings of ripples spread through the air around it.”
- `SU-000124-T0004` ← `SU-000124-P0035`: “Without looking back, Wang Lin threw out the all-but-useless pill treasure issued by Fire-Scourged State. He did not wait to see what happened, but kept springing forward. The pill treasure transformed at once into a silver fist and swung at the awl with a boom.”
- `SU-000124-T0005` ← `SU-000124-P0036`: “At the instant of impact, the awl spun even faster. It forced its way through the fist and bored out the other side. Its luster dimmed slightly, but it lost no speed as it drove straight toward Wang Lin.”

## Accepted choice and rejected counterexample

At `P0032`, “burst from the earth … sprang toward the formation site” fixes Wang Lin's emergence and destination before the projectile enters. Within `布置阵法之处`, the local compound “formation site” remains transparently reversible to TERM-0059 Formation Arts plus `之处`; it is an idiomatic realization of the full phrase, not a replacement canonical. A concise alternative was rejected: “Wang Lin leaped clear and headed for the formation.” Though fluent, it removes his emergence through the collapsed ground and weakens the vertical plane required by the action, violating S02 and S09.

Across `P0034–P0036`, the awl pauses, launches, is intercepted from behind, penetrates the silver fist, dims, and continues without slowing. A plausible compression was rejected: “The spinning awl shattered the silver fist and continued flying at Wang Lin.” `Shattered` overstates `冲破`, while the compression deletes the awl's dimmed luster and explicit lack of speed loss, violating S02, S05, and S09.

## Cadence, annotation, disclosure, and risk

The first segment establishes the ground plane with longer clauses; the launch and collision use shorter finite verbs. Repeated “awl” is retained where pronouns could make the attacker ambiguous. The attacker's belief at `P0033` remains focalized as his misjudgment, not narrator-confirmed fact.

No annotation is needed. “All-but-useless” carries `鸡肋` as the narrator's low-value assessment without importing its cultural story. Residual risk is low: “golden awl” selects the pointed tool sense of `锥子`, and the target keeps it lowercase and source-bounded. Coverage is exactly five paragraphs to five segments.
