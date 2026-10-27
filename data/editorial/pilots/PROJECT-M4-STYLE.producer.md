# PROJECT-M4-STYLE producer dossier

producer_task_id: `/root/m4_pilot_producer`

subject_sha256: 5C7E19CCA35E8330BEB1F1F84E6CD34EAF02C656BED5C65C59DF5C2F2884A429

input_manifest_sha256: E3C6A20FA1BB74D9C352FE1EE978B6291F519926EBEBAAD052961D33A4E3FA79

## Canonical input manifest

The input hash is SHA-256 over the UTF-8 bytes, with no trailing newline, of the following lexicographically key-sorted compact JSON. This projection binds the tested guide, taste profile, M3 naming governance, final approved pilot payload, and root pilot adjudication. It excludes mutable receipt linkage and control-file timestamps.

```json
{"final_pilot_raw_sha256":"85831030E5F19A05D9AFAB61C1275FA8D4093D5ED45C0BE24B11BEFBF196B772","nomenclature_manifest_sha256":"E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD","pilot_governed_sha256":"1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1","producer_task_id":"/root/m4_pilot_producer","project_pilot_adjudication_sha256":"FE7A7AF3C421ED167421A90AADB72B77E766536159E168DF32BB63365098C962","schema_version":1,"scope":"PROJECT-M4-STYLE","style_governed_subject_sha256":"5C7E19CCA35E8330BEB1F1F84E6CD34EAF02C656BED5C65C59DF5C2F2884A429","style_guide_sha256":"01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5","taste_profile_sha256":"97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C","termbase_manifest_sha256":"6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B","termbase_policy_sha256":"6DDC63A268B739553FC44475765DED9BE0E2A217817FCC5B0EEFA1EA766FEAF5"}
```

Canonical inputs:

- final pilot control raw bytes: `85831030E5F19A05D9AFAB61C1275FA8D4093D5ED45C0BE24B11BEFBF196B772`
- pilot governed subject: `1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1`
- PROJECT-M4-PILOT root adjudication bytes: `FE7A7AF3C421ED167421A90AADB72B77E766536159E168DF32BB63365098C962`
- translation style-guide candidate bytes: `01988A79F701C202DECD41AB2BD4F4C4D6596D2D1DC218E2C9B1C714FF8ECEC5`
- taste-profile candidate bytes: `97FD63C364191D705D94C8999FF87B9CAAF8CBFB9D136C00EA2B5EFC81748B7C`
- nomenclature manifest: `E64DDB425B8703D6BA0671AD6C278EB6B0B5086B91570C3AEC9F61EEC9ED72AD`
- termbase manifest: `6F0F66319A5177453D072795E1ACF0AB33FA527BE33806F4E3132027FB71ED3B`
- termbase policy bytes: `6DDC63A268B739553FC44475765DED9BE0E2A217817FCC5B0EEFA1EA766FEAF5`

At production time, `data/editorial/style-freeze.json` was observed at raw SHA-256 `7856A009108F03F9A871C35FA69F89ED0772DF4B16292BCC7572BFDC96057C2D`. That observation is non-governed and is not part of the canonical input manifest: its receipt IDs and `updated_at` must change after the formal counter-review and adjudication chain. Neither its current status field nor the internal “frozen baseline” headings in the guide and taste profile substitute for that chain.

## Governance posture and accepted pilot foundation

This dossier evaluates the governed style subject, not a new translation sample. The guide and taste profile are byte-stable candidates whose rules were tested by the separately accepted pilot. The root adjudication at `FE7A7AF3C421ED167421A90AADB72B77E766536159E168DF32BB63365098C962` accepted exactly seven required categories and 49 source-exact target segments, distributed `8/5/6/6/5/10/9`. It also accepted the preserved preflight rework trail for PILOT-002 and expressly reserved formal style freeze for this distinct producer → counter-reviewer → adjudicator chain.

The accepted matrix is:

| sample | tested function | segments | decisive style evidence |
| --- | --- | ---: | --- |
| PILOT-001 | normal narrative | 8 | stable past narration, source-bounded memory, brief hesitation without invented motive |
| PILOT-002 | combat and spatial continuity | 5 | ground collapse, emergence, destination, launch, interception, penetration, dimming, and unchanged speed remain reversible |
| PILOT-003 | cultivation exposition | 6 | ordered realm system, conditions, limitations, and canonical word-family continuity |
| PILOT-004 | poetic and philosophical prose | 6 | partial `亡／忘` echo, ordered concrete images, and unforced interpretive space |
| PILOT-005 | classical and ritual register | 5 | R2 declaration, canonical artifact naming, modern pronouns, and deliberate R3 non-use |
| PILOT-006 | dialogue | 10 | relationship-sensitive address and distinct voices without false kinship or dialect caricature |
| PILOT-007 | name types | 9 | personal names, whole Daoist names, relational address, and a semantic title remain separate owners |

## S01–S14 verification

| rule | accepted evidence or explicit boundary test | producer finding |
| --- | --- | --- |
| S01 | The accepted pilot has 49 unique source IDs and 49 unique target IDs; every sample has exact set equality and one-to-one paragraph coverage. | Tested and satisfied. Moving, omitting, or importing a paragraph would be mechanically and bilingually visible. |
| S02 | PILOT-001 keeps `微顿` brief and does not invent a decision to look back; PILOT-002 keeps the attacker inference focalized; PILOT-004 preserves uncertainty rather than explaining the aphorism. | Causality, viewpoint, disclosure order, and uncertainty are enforceable rather than aspirational. |
| S03 | PILOT-001, PILOT-002, and PILOT-006 sustain natural past-tense narration. PILOT-004 uses present tense only for the source aphorism as a general proposition. | The past default and its narrow semantic exception are both evidenced. |
| S04 | PILOT-002 uses short, distinct finite actions after establishing the ground plane; PILOT-004 allows longer reflective breath and weighted endings. | Sentence length follows function, not a uniform house rhythm. |
| S05 | PILOT-004 rebuilds the `gone` recurrence instead of deleting repetition; PILOT-002 retains dimmed luster and no speed loss rather than compressing both away. | Functional repetition and state contrast survive fluent English. |
| S06 | PILOT-003 preserves Nirvana Scrying / Purification / Shattering; PILOT-002 registers TERM-0059 Formation Arts while licensing only the local phrase `formation site`; PILOT-006 and PILOT-007 retain artifact and name owners. | Canonical owners govern the prose while controlled grammar remains possible. |
| S07 | PILOT-007 distinguishes Liu Yuelong / Yilongzi and Zhenxinghan / Yixingzi, preserves whole-name strategy, and uses ALIAS-0005 only in scope. | Personal names, Daoist names, titles, and aliases do not collapse into one English naming route. |
| S08 | PILOT-006 separates the child `Mister` from the father `young man` and `come over for a bite` without adding kinship, modern slang, or generic faux deference. | Relationship and immediate purpose drive address and voice. |
| S09 | PILOT-002 preserves who moves, the downward strike, the caved ground, upward emergence, direction toward the formation site, rear-launched awl, interception, penetration, and continued pursuit. | Combat geometry, agency, direction, and state change are fully recoverable. |
| S10 | PILOT-003 states the three Nirvana Realms in order and keeps the surrounding macro-step logic, classification, and limits. | Exposition remains a system that can be reasoned through, not a decorative level list. |
| S11 | PILOT-004 keeps the sequence from aphorism through puddle, person, temple, and rain, and uses the partial `gone` echo without adding a moral summary. | Image order, recurrence, breath, and silence are source-tested. |
| S12 | PILOT-005 reaches a formal naming declaration through R2 cadence and rejects `hence / wrought / mine own` as unnecessary R3. No creation, sin, salvation, sole-god, or apocalypse doctrine is added. | Classical force is demonstrable without doctrinal import or compulsory archaism. |
| S13 | PILOT-007 uses the M3-approved whole-name and semantic-title owners in running prose and rejects `One-Dragon / One-Star` improvisation. No M4 sample invents a replacement canonical. | The six-part coinage discipline operates as a boundary: approved literary forms survive context; ad hoc forms do not enter. |
| S14 | All seven accepted samples read without notes. `鸡肋` is carried by `all-but-useless`, the `亡／忘` pressure is partially rebuilt in prose, and measurements remain canonical rather than being explained or converted. | The no-note default was actively tested; dossier research did not leak into the novel text. |

All fourteen rules therefore have either direct sample evidence or a source-specific boundary test. None depends only on a general statement of taste.

## Register ladder finding

R0 is evidenced by the ordinary narrative and dialogue of PILOT-001 and PILOT-006, with PILOT-002 retaining an R0 spatial base under compressed impact cadence. R1 is evidenced by the reflective pressure and image recurrence of PILOT-004 and by locally heightened naming and revelation without full archaism. R2 is evidenced by PILOT-005: `From this day forward … I name it the Immortal-Sealing Seal!` uses parallel, declarative authority while remaining readable in modern English.

R3 was not forced. The classical/ritual source did not contain an independently provable need for early-modern pronouns, spelling, or formulae, so `hence / wrought / mine own` was rejected. This is a successful negative boundary test, not missing category coverage. Future R3 use would require a source-located trigger and new producer, counter, and adjudication evidence.

## Source-specific accepted and rejected choices

These pairs match the accepted pilot and the guide/taste records. Each rejected form was a plausible nearby option, not a straw man.

| sample | accepted wording or handling | plausible rejected alternative and falsified rule |
| --- | --- | --- |
| PILOT-001 | `He checked his flight for the briefest instant … then he raced on without turning back.` | `Wang Lin paused to look down at his home village, then flew past …` makes a momentary check into a purposeful pause; S02/S04. |
| PILOT-002 | The sequence uses `caved in / burst / sprang / shot / forced / drove` and retains dimmed luster with unchanged speed. | `The spinning awl shattered the silver fist and continued flying at Wang Lin.` overstates penetration and deletes the state contrast; S02/S05/S09. |
| PILOT-003 | `the first is Nirvana Scrying, the second Nirvana Purification, and the third Nirvana Shattering` | `Nirvana Insight / Nirvana Cleansing / Nirvana Shattering` is fluent but breaks approved owner values and the word family; S06/S10. |
| PILOT-004 | `To die is to be gone … when the heart is gone, that is forgetting.` | `Death is loss. Lose a person … lose the heart …` shifts viewpoint and introduces misleading English idiom; S02/S05/S11. |
| PILOT-005 | `From this day forward … I name it the Immortal-Sealing Seal!` | `From this day hence, let this treasure wrought by mine own hand be named …` overloads R3 and slows the naming act; S04/S12. |
| PILOT-006 | `Mister` for the child and `young man` / `come over for a bite` for the father preserve different relations and voices. | `Uncle, did you carve all of these?` creates an English kinship commitment absent from the source; S02/S08. |
| PILOT-007 | Liu Yuelong / Yilongzi, Zhenxinghan / Yixingzi, and Scion of the Demonic Dao each remain within the approved owner relation. | `One-Dragon / Zhen Xinghan / One-Star` replaces whole-name strategy with explanation and reintroduces a rejected surname split; S06/S07/S13. |

## Naming, grammar, voice, and disclosure boundaries

M3 `approved` English is canonical under the termbase policy; it is not placeholder text. The pilot demonstrates that canonical does not mean mechanically repeating a full label in every syntactic slot. In PILOT-002, source `布置阵法之处` contains TERM-0059 `阵法` / `Formation Arts`. The accepted `formation site` is a reversible, source-local grammatical realization of the full destination phrase, not an unregistered term and not a new nomenclature candidate. The initial producer-evidence misclassification was rejected in preflight, corrected, independently re-reviewed, and expressly accepted in the root project adjudication. This trace is evidence that controlled variants must name their owner and reversibility.

PILOT-003 protects a realm family against attractive synonyms. PILOT-006 uses exact artifact ownership such as `Flood-Dragon Woodcarving` while leaving ordinary shop and object descriptions ordinary. PILOT-007 keeps Han personal-name order, whole Daoist names, relational address, and the semantic title `Scion of the Demonic Dao` in separate relation scopes. No surface resemblance authorizes cross-owner analogy.

Dialogue is natural American English without treating American kinship words as neutral Chinese address markers. The child and father in PILOT-006 sound different through sentence purpose and relation, not accent spelling or caricature. Narration remains past by default; the present-tense aphorism in PILOT-004 is licensed by its universal-proposition function. PILOT-002 proves spatial reversibility, and its attacker belief stays a character inference rather than narrator fact. PILOT-001 does not turn a physical micro-pause into an invented decision. These are disclosure rules as much as sentence-style rules.

No pilot required a note. Cultural pressure, wordplay, measures, and low-value assessment were carried by canonical forms, cadence, or reversible in-line phrasing. PILOT-005 borrows declarative rhythm but no Christian doctrine; R2 does the work, while R3 and salvation language remain outside the accepted target.

## Provenance and exclusion boundary

The style evidence derives only from the repository Chinese critical text, the M3-approved nomenclature and termbase governance, the seven producer/counter/adjudication chains, and the root-accepted project pilot. No existing English edition, novel site, platform catalog, fan terminology list, external chapter structure, or translation memory supplied wording, metadata, names, or comparisons.

The taste profile is self-contained. It does not depend on a prior session ID, hidden conversation state, another book, or an external preference file. Earlier Western-fantasy questions survive only as explicitly bounded abstract tests; they provide no facts, world model, names, or English precedent for this book.

## Self-disproof and residual risk

The strongest disproof event was real: the first isolated preflight counter rejected the PILOT-002 evidence because TERM-0059 was omitted and `formation site` was mislabeled unregistered. The producer preserved the old bytes, corrected the owner analysis without changing the target, and the root accepted the cured chain rather than waiving it. This demonstrates that fluent target text does not excuse defective nomenclature evidence.

Residual risks remain visible: `formation site` is permitted only as the recorded local realization; `亡／忘` is a partial English echo rather than a claim of full formal equivalence; `金光万丈` retains conventional distance hyperbole without metric normalization; relationship terms remain scene-specific; Zhenxinghan remains unsplit under its owner; and R3 remains unlicensed absent a new source trigger. These bounded risks do not contradict the guide. They show where future full-draft counter-review must look.

The 49-segment matrix is representative, not proof that every later chapter will be effortless. A future passage can reveal a genuine defect in a rule or canonical form. The proper response is a governed issue and revised chain, not silent drift.

## Staleness contract

This recommendation and any downstream translation depending on it become stale if any of the following changes substantively:

- the guide, taste profile, termbase policy, nomenclature manifest, or termbase manifest bytes bound above;
- the pilot governed subject, final pilot raw bytes, root pilot adjudication, accepted source mappings, target wording, or owner disposition;
- the meaning or enforcement threshold of S01–S14, R0–R3, controlled grammatical variation, naming relations, annotation limits, tense defaults, dialogue distance, spatial reversibility, disclosure order, or the non-doctrinal classical boundary;
- the exclusion of existing English editions, novel sites, platform catalogs, fan glossaries, external chapter structure, and translation memory;
- this producer dossier after a counter-review has locked its byte hash, or any later counter/adjudication dossier in the formal style chain.

An approved Chinese source correction stales every dependent target segment and any style inference that relied on it. A substantive guide/taste revision must identify the triggering sample, affected rules, and the downstream translation scope. By contrast, later changes only to style-control receipt IDs, dossier paths, or `updated_at` do not alter the governed style subject; those administrative bytes are excluded here specifically to prevent a receipt/timestamp hash cycle. The final gate may separately lock the final raw style-control bytes after adjudication.

## Producer disposition

`LOCKED-SUBMIT-FOR-INDEPENDENT-COUNTER-REVIEW`.

The producer recommends the governed style subject `5C7E19CCA35E8330BEB1F1F84E6CD34EAF02C656BED5C65C59DF5C2F2884A429` as fit to proceed through the formal PROJECT-M4-STYLE counter-review and root adjudication chain. This is a producer recommendation only. It does not declare the style freeze accepted, does not create receipts, does not update the style control, and does not authorize M5 translation.
