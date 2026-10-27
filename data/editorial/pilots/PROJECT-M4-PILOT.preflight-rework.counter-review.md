# PROJECT-M4-PILOT isolated bilingual counter-review

counter_reviewer_task_id: `/root/m4_pilot_counter`

planned_counter_receipt_id: `RCP-20260827-1431`

immediate_upstream_producer_receipt_id: `RCP-20260827-1430`

locked_producer_sha256: `8210BF5F6E20DE5E38C2739CE24C330C0634F270B5584E44E10A4177E9504329`

context_policy: `isolated-context`

sample_producer_receipt_ids: `RCP-20260827-1400`, `RCP-20260827-1401`, `RCP-20260827-1402`, `RCP-20260827-1403`, `RCP-20260827-1404`, `RCP-20260827-1405`, `RCP-20260827-1406`

## Evidence actually read and locks verified

I verified the exact producer SHA-256 locks for the project dossier and all seven sample producer dossiers before reviewing them. I read the complete `PROJECT-M4-PILOT.producer.md`, all seven locked sample dossiers, every one of the 49 Chinese critical paragraphs in `build/manifests/paragraphs.jsonl`, all 49 English segments in the producer candidate and pilot control, and the current source/M3/style/taste/manifest hashes. I also checked the approved termbase and nomenclature rows actually invoked by the samples, including name analyses, rendering candidates, the TERM-0059 Formation Arts owner exposed by the combat source, the competing `碎仙印` surface, and ALIAS-0005. Relevant governance, nomenclature, pilot, milestone, style, taste, and termbase schemas/policies were read. Existing English editions, platform catalogs, novel sites, fan glossaries, and translation memory were excluded.

The locked project input statements reproduce the current hashes: control `ED3C44B92ACAE804849C765F737BE6ACD436DB21E432437608F8A16EAE5E7BF8`, candidate `A610F12EBF45B372641465F8C9D0D1F76F83BB84206BF4A3BC1BFC7DD54A21D6`, style guide `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`, taste profile `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`, M3 snapshot `7D69ED57D1B56E25061C7D4819B9B73D3636A1C607F2F8A6B57FC5C6452802E1`, nomenclature manifest `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`, and termbase manifest `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`.

## Coverage and parity audit

The matrix has exactly seven samples and each required category occurs exactly once. Segment counts are 8 + 5 + 6 + 6 + 5 + 10 + 9 = 49. All 49 target IDs are globally unique; all 49 declared source paragraph IDs are globally unique. Within every sample, the union of target-segment source IDs equals the declared source-ID set exactly, without omission, duplication, cross-sample reuse, or unauthorized extension.

Candidate and control match for sample ID, category, source unit, source-unit hash, ordered source IDs, every target mapping, every English string, and notes. The control and candidate governed sample hashes both recompute to the seven `subject_sha256` values declared by the sample producer dossiers. The control's governed project projection recomputes to `1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1`, matching the project producer dossier. After Markdown quote escaping is normalized, all 49 English strings appear exactly in their corresponding producer dossiers. Thus coverage, linkage, and parity pass independently of literary disposition.

## Complete package disposition matrix

| sample | category | segments | counter recommendation | decisive finding |
| --- | --- | ---: | --- | --- |
| `PILOT-001` | normal-narrative | 8 | `accept` | Past-tense R0 movement, geography, hearsay, childhood time frame, and minute village glance are complete; canonical names and `li` are stable. |
| `PILOT-002` | combat-spatial | 5 | `rework-required` | Spatial action is strong, but exact source owner `阵法` is silently reduced from approved TERM-0059 “Formation Arts” to lowercase “formation,” and the dossier incorrectly labels it an unowned description. |
| `PILOT-003` | cultivation-exposition | 6 | `accept` | Realm order, macro step/realm distinction, rumor, succession knowledge, and M3 family forms are preserved. |
| `PILOT-004` | poetic-philosophical | 6 | `accept` | `亡/忘` is honestly approximated, image order and recurrence survive, PATCH-GLOBAL-0103 is respected, and no explanatory theology or note is added. |
| `PILOT-005` | classical-ritual | 5 | `accept` | Modern-pronoun R2 naming works without R3; artifact disclosure, measures, manufacture, and canonical power concepts remain distinct; the `碎/封` heading uncertainty is not silently resolved. |
| `PILOT-006` | dialogue | 10 | `accept` | Child, father, and Wang Lin have distinct natural voices; address terms preserve relation without inventing kinship; the Flood-Dragon Woodcarving owner is exact. |
| `PILOT-007` | name-types | 9 | `accept` | Personal names, whole Daoist names, uncertain Zhenxinghan structure, relational address, and Scion of the Demonic Dao remain separate and disclosure-bounded. |

## Cross-sample literary challenge

R0 is demonstrated in ordinary movement and dialogue, R1 in philosophical cadence and forceful description, and R2 in the formal naming act. R3 is properly tested by refusal: no source trigger justifies early-modern pronouns, spelling, or Christianized naming language. Past tense is stable outside universal or immediate direct speech. Combat actors, directions, planes, impact states, and pursuit speed are visible. Exposition distinguishes realm, sequence, macro-step, condition, completion, and breakthrough. Names follow their owner-specific structures. Annotation is consistently withheld where the English can carry equivalent comprehension or uncertainty.

The producer's accepted/rejected comparisons are real neighboring solutions: a full pause versus a bodily check, shattering versus forced penetration, synonymized Nirvana forms versus canonical family forms, explanatory loss language versus the partial `gone` echo, pseudo-archaic naming versus modern R2, kinship “Uncle” versus functional address, and calqued/split Daoist names versus whole approved owners. My sample reviews add independent counterexamples and reverse-paraphrase tests.

One finding defeats project acceptance. In `SU-000124-P0032`, `阵法` is not merely a free descriptive substring: TERM-0059 owns the exact formation-system sense and M3 approves “Formation Arts.” The target “formation site” may be fluent, but neither the target nor dossier records a controlled grammatical departure. More seriously, the dossier groups it with genuinely unowned visual descriptions and says it is not registered. That is an S06 and termbase-policy failure inside the category whose purpose includes precise action and canonical control. It cannot be silently fixed by this counter-review.

The pilot control is structurally populated with planned review/adjudication IDs and `approved` lifecycle values, but this review does not treat those fields as literary acceptance. Under the receipt contract, only a distinct adjudicator can close the attempt, and a `rework-required` disposition requires a new producer → counter-reviewer → adjudicator chain rather than overwriting these locked outputs.

## Disposition recommendation

disposition_recommendation: `rework-required`

Reason: six samples are fit for acceptance, and all mechanical coverage/parity tests pass, but PILOT-002 contains one blocking canonical-owner omission and a contradictory owner analysis. Because M4 requires all seven categories to pass, the complete project package cannot be recommended for acceptance on this attempt.

Remaining project risk after a new combat-sample chain is moderate but bounded: preserve the successful spatial sequence while resolving TERM-0059; continue to track the `亡/忘` approximation, `金光万丈` hyperbole, the `碎/封` competitive artifact surface, scene-dependent address choices, Zhenxinghan's unsplit structure, and ALIAS-0005's legacy note. None of those six retained risks independently requires rework on the present evidence.
