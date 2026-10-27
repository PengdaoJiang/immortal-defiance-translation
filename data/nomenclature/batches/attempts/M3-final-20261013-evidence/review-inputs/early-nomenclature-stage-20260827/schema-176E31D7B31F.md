# Nomenclature research data contract

These UTF-8 TSV files are research ledgers, not a second canonical termbase. `items.tsv` and `chinese-origins.tsv` belong to the independent Chinese nomenclature-research stage; their completion never depends on English fields or candidates. `english-precedents.tsv` and `rendering-candidates.tsv` belong to the later English naming-design stage. Empty cells mean “not yet established”, never tacit approval. Tabs and newlines are forbidden inside fields; use concise prose and evidence IDs instead.

`manifest.json` is the explicit stage declaration. `inventory_frozen` binds N0 to the current critical-text hash; `chinese_research_complete` may become true only when every active item has supported Chinese-origin evidence and every name has reviewed structure analysis. `english_naming_complete` is later and requires one approved rendering for every active item. Header-only tables are valid scaffolding but can never satisfy completion.

## IDs

- Items: `NOM-000001`
- Chinese-origin claims: `ZHOR-000001`
- Chinese surface forms: `FORM-000001`
- English precedents: `ENPR-000001`
- Rendering candidates: `REND-000001`
- Name analyses: `NAME-000001`

IDs are stable and never recycled. `item_id` points to exactly one conceptual owner. Homographs with different senses receive different item IDs; orthographic variants of one concept share an item ID.

Canonical Chinese spelling is likewise concept-level, not a global string key. `entities.zh_canonical` and `terms.zh` form a multimap: two people or concepts may legitimately share one written surface, but every nomenclature item must select the exact conceptual owner and the owner category must be compatible with `items.kind`. Canonical forms, aliases, and term variants take their first-attestation anchor from the current generated critical text. Candidate recall counts remain tied to the immutable diplomatic baseline recorded in `data/termbase/corpus-manifest.json`; a later approved Chinese patch may therefore move a first anchor without rewriting the census count basis.

`items.first_source_unit` and `items.context_anchor` identify the earliest current-critical passage that **literally attests the row's canonical `zh_form` as the governed lexical or naming unit**. A byte substring inside a different longer word, title, place, organization, or ordinary phrase is not an attestation merely because the characters match. Chinese word boundaries remain a Codex literary judgment recorded in the dossier and independently counter-reviewed; code verifies only the selected text and anchor. A concept, unnamed object, descriptive phrase, or competing surface may appear earlier; that earlier semantic precursor remains part of the governed N0/N1 dossier and form analysis, but it must not be misreported as a literal occurrence of the canonical form. This distinction preserves literary chronology while keeping the formal surface index independently verifiable. The N0 coverage owner follows the formal canonical-form attestation; the producer, counter-review, and adjudication artifacts retain any earlier semantic precursor and explain the relationship.

## Controlled values

- `items.kind`: `person-name`, `nickname`, `alias`, `title`, `epithet`, `place`, `organization`, `realm`, `technique`, `ability`, `formation`, `artifact`, `material`, `species`, `institution`, `measure`, `time-expression`, `scripture-or-text`, `allusion`, `cultural-concept`, `poetic-compound`, `ordinary-noun`, `other`
- `items.depth`: `A`, `B`, `C`, `D`
- `items.cultural_density`: `low`, `medium`, `high`
- `items.recurrence_scope`: `single`, `chapter`, `volume`, `cross-volume`, `whole-book`
- `items.mistranslation_risk`: `low`, `medium`, `high`, `critical`
- `items.source_status`: `clean`, `source-question`, `resolved`, `unresolvable-source`
- `items.research_status`: `inventoried`, `zh-researching`, `zh-reviewed`, `en-researching`, `en-reviewed`, `rendering-review`, `approved`, `deprecated`
- `items.alignment_issue_ids`: semicolon-separated M1 issue IDs. `clean` requires this to be empty. `source-question`, `resolved`, and `unresolvable-source` require real issue IDs linked to the item's first scope and an explanatory note.
- `items.canonical_owner_id`: when the surface is already known to the canonical termbase, the exact `ENT-####` or `TERM-####` owner. It may remain empty throughout M2 for newly inventoried concepts: canonical promotion is an M3 fact and is deliberately excluded from the M2 item subject and Chinese-only snapshot. Owner-required seed obligations still require their exact existing owner. M3 completion requires every naming item to acquire and promote an owner.
- `chinese-origins.lineage`: `classical`, `confucian`, `daoist-philosophical`, `daoist-religious`, `chinese-buddhist`, `indic-buddhist-upstream`, `other-external-upstream`, `medical`, `alchemy`, `astronomy-calendar`, `divination`, `institutional`, `folk`, `modern`, `authorial-recombination`, `uncertain`
- `chinese-origins.claim_type`: `form`, `historical-sense`, `established-sense`, `novel-sense`, `allusion`, `name-structure`, `authorial-formation`
- `chinese-origins.status`: `proposed`, `supported`, `disputed`, `superseded`
- `forms.relation_type`: `orthographic-variant`, `alias-surface`, `abbreviation`, `title-surface`, `other`
- `forms.source_status`: `clean`, `source-question`, `resolved`
- `forms.alignment_issue_ids`: follows the same M1 foreign-key and scope-link rules as the owning item's field. A form may carry its own issue link when the uncertainty is confined to that surface.
- `english-precedents.domain`: `sinology`, `philosophy`, `religious-studies`, `buddhist-studies`, `daoist-studies`, `history`, `medicine`, `astronomy`, `linguistics`, `general-lexicography`, `other`
- `english-precedents.evidence_type`: `attested`, `analytical-equivalent`
- `english-precedents.status`: `recorded`, `verified`, `excluded`, `deprecated`
- `rendering-candidates.strategy`: `pinyin`, `established-term`, `semantic-calque`, `descriptive-compound`, `hybrid`, `literary-neologism`
- `rendering-candidates.status`: `proposed`, `shortlisted`, `rejected`, `approved`
- `name-analysis.structure_type`: `han-surname-given`, `compound-surname-given`, `nickname`, `courtesy-or-style`, `daoist-name`, `title`, `meaning-name`, `non-han-or-uncertain`
- `name-analysis.status`: `proposed`, `reviewed`, `approved`, `superseded`

Every governed non-canonical surface relationship receives its own `forms.tsv` row with an exact literal anchor. `relation_type=other` may preserve a bounded descriptive or competing surface without declaring free interchangeability or resolving an orthographic dispute; prose alone is not a substitute for the structured surface ledger. Likewise, `surname_zh` and `given_name_zh` retain any components explicitly established by the Chinese review even when `structure_type` routes the whole expression as a nickname or title. Those populated components record evidence already established; they do not mechanically turn the whole expression into an ordinary surname-given name.

Every `source_id` resolves through the exact schema in `data/research/sources.tsv`. That registry records language, source kind and authority level; an ID prefix alone never proves professional authority. A specific Chinese scripture translation is recorded as `scripture-edition` under `primary-source`, never mislabeled as a critical edition. A verified English research record requires an English or multilingual scholarly/institutional source. It may be an exact attested form or an analytical equivalent (for example, pinyin standards or component concepts supporting a new literary coinage); the latter must never be mislabeled as exact attestation. A/B Chinese provenance requires a qualified primary, scholarly or institutional source in addition to the novel-use evidence. This directory does not create a competing source registry.

An M2 `supported` Chinese-origin claim may not cite a source whose language is English. Sanskrit or Pali evidence may be used only where the Chinese historical argument genuinely requires Buddhist upstream research; it does not begin N2 and supplies no English naming precedent. Every active M2 item requires at least one supported local-corpus claim of its actual novel use. The N1 dossier may use `local-authorial-recombination` for a low-risk transparent fictional designation when it establishes only the novel's own word boundary, components, and ecology: this disposition does **not** claim that the author coined the form first, and it does **not** claim that an exhaustive external search found no antecedent. A/B items additionally require either a qualified upstream Chinese/Indic claim or a fully reviewed `no-upstream-after-search` / bounded `unresolvable-source` conclusion in the governed N1 batch dossier; `local-authorial-recombination` never satisfies that stronger obligation by itself.

## Bounded M2 batch contracts

### N0 inventory batches

`n0-inventory-coverage.tsv` has the exact columns:

```text
scope_id\tkind\tvolume_id\tinventory_status\tsource_critical_sha256\treview_batch_id\tproducer_receipt_id\treview_receipt_id\tadjudication_receipt_id\tdossier_path\tupdated_at\titem_ids\tnotes
```

The deterministic partition is volume-local and identical in capacity to M1: paratext is isolated, the volume heading joins the first volume batch, and each body batch contains at most 12 source units and 60,000 Han characters. Its ID is `M2-N0-*`. A final batch has one three-task receipt chain scoped to the batch ID, while all member rows retain their own governed subject hash and explicit result. Producer, counter-review, and adjudication are exact JSON documents. They must cover the ordered member list exactly and contain specific prose for recall routes, boundaries, exclusions, omission challenges, source-question challenges, rationale, and remaining uncertainty. A missing, repeated, reordered, drifted, or placeholder member invalidates the batch.

### N1 research batches

`dossiers.tsv` has the exact columns:

```text
dossier_id\titem_id\tstage\tresearch_batch_id\tdossier_path\tproducer_receipt_id\treview_receipt_id\tadjudication_receipt_id\tstatus\tnotes
```

Active item IDs are sorted and partitioned deterministically into `M2-N1-####` batches of at most 20 items. Each member retains an independent M2 item subject. The shared producer JSON must contain, for every item, machine-recognizable and substantive `morphology`, `novel_sense`, `search_scope`, `upstream_or_no_source`, `counterexamples`, and `uncertainty_confidence` fields plus exact M1 issue inheritance. Counter-review separately challenges all six dimensions for every member; adjudication records an individual accepted disposition and remaining uncertainty. Shared receipts reduce registry scale only; they never permit a batch-level paragraph to stand in for item reasoning.

`unresolvable-source` is the terminal M2 route for a surface or boundary that M1 has fully adjudicated but cannot uniquely repair. It preserves the literal local form, active M1 issue, competing possibilities, and bounded confidence. It does not assert a certain form or provenance. A later M3 conservative rendering may inherit that uncertainty explicitly; it may not silently treat it as resolved.

`local-authorial-recombination` is the deliberately narrower terminal route for transparent C/D fictional names and compounds whose project-relevant Chinese evidence is internal to this novel. It records the exact local components, syntactic head, designation scope, and counterexamples while withholding any historical-first-use claim. It exists to prevent low-stakes invented nomenclature from being padded with fictitious ancient ancestry or a fictitious exhaustive-search claim.

The M2 recall census is frozen in `m2-seed-obligations.tsv`. Its 135 rows are a tracked M2 input, not regenerated from the mutable canonical termbase. M3 may add an owner, alias, or term variant without retroactively changing the accepted M2 Chinese projection; a change to the frozen census itself is an M2 input change and makes the M2 snapshot stale.

### Repairing a captured M2 projection

A later Chinese-only full-text audit may prove that a captured M2 projection omitted an owner, misclassified a Chinese referent, or assigned a surface to the wrong owner. That finding reopens M2; it may not be hidden inside M3 English work. Historical receipts and artifacts remain immutable evidence. Every invalidated three-row chain changes only `status` and `notes` to one common `stale` or `superseded` lifecycle disposition, and the replacement attempt uses a new producer, counter-reviewer, and adjudicator chain with new receipt IDs.

`m2-repair-assemble --candidate-root ...` is the only formal replacement route after capture. Its candidate contains a complete Chinese-only `nomenclature/` tree, a full append-only `research/sources.tsv`, and a complete `task-receipts.tsv` registry projection. Before any write, the command proves that official rows were neither removed nor reordered, provenance fields were not edited, stable semantic-row IDs were preserved, corrected origin/name/dossier evidence was lifecycle-superseded rather than overwritten, every invalidated receipt chain was closed as a whole, every closed scope has exactly one new accepted chain, no active chain points into staging, appended scopes belong to the exact N0/N1/PROJECT topology, timestamps follow evidence chronology, the N0 and N1 deterministic partitions are exact, and the replacement `PROJECT` chain governs the new snapshot subject. Because `canonical_owner_id` is deliberately an M3 promotion fact rather than an M2 subject, this repair route forbids changing it; Chinese conceptual ownership corrections must be represented in the governed item/form projection. It archives the prior M2 snapshot under its exact hash, then replaces the source registry, receipt registry, every nomenclature table, N0 coverage, manifest, current M2 snapshot, and the snapshot's gate lock as one rollback-protected transaction. It refuses repair after accepted M3 because that case also requires explicit downstream invalidation.

## Bounded M3 N2–N4 batch contract

Active item IDs are sorted and partitioned into `M3-N2N4-####` batches of at most 20 items. Each batch uses one exact JSON producer → counter-reviewer → adjudicator chain scoped to the batch ID, while every member retains both its frozen M2 input subject and its independent current M3 subject. The three JSON documents must cover the ordered member list exactly. Missing, repeated, reordered, cross-batch, placeholder, or hash-drifted records invalidate the complete batch.

The producer records structured `n2_correspondence`, `n3_rendering_design`, and `n4_system_review` objects for every item. N2 depth is a hard routing gate: A requires multiple qualified professional source lineages and verified domains; B must compare at least two rendering routes; C needs a reliable, explicitly reasoned basis; D alone may use the structured `not-applicable-low-risk-local` route. Every verified precedent records its cultural assumptions, strengths, and risks. N3 locks the exact candidate set and selected TSV approval. N4 locks family membership, alias/relationship review, early–middle–late backchecking, canonical owner, canonical rendering, and owner promotion. Counter-review challenges each dimension per item, and adjudication gives each member an explicit disposition, selected rendering, owner, rationale, and remaining uncertainty.

The producer receipt's input hash is a canonical manifest containing the exact captured M2 snapshot hash, its Chinese projection hash, and every member's M2 subject. M3 subjects include lifecycle status, research status, cited source metadata, English rows, and the exact termbase promotion projection. Thus a proposed/approved swap, source-registry drift, owner reassignment, or alias/variant promotion invalidates the old M3 chain.

Formal promotion is one transaction. `m3-assemble --candidate-root ... [--receipts ...]` validates a full candidate `nomenclature/`, `termbase/`, `research/sources.tsv`, and the complete deterministic batch receipt bundle before replacing any formal table. It also proves the N0 ledger is byte-identical and the M2 Chinese projection remains the captured hash. Accepted batch receipts cannot be merged separately. After formal tables exist, `m3-receipts-assemble --candidate ...` may append only the final M3 `PROJECT` chain; `m3-snapshot-capture` then freezes `data/editorial/m3-english-naming-snapshot.json`. PROJECT receipts, snapshot capture, and the editorial decision are necessarily downstream of batch assembly.

## Promotion invariants

1. No English-precedent or rendering-candidate row may be created before the complete N0–N1 Chinese stage is declared and machine-validated; per-item `zh-reviewed` is necessary but not sufficient.
2. Every factual origin claim cites a stable source ID plus a locator. Search snippets are not evidence.
3. `english-precedents` excludes existing translations of this novel, fan glossaries, and novel sites.
4. An approved rendering has recorded semantic, ecological, phonological, morphological, register, and false-association reviews.
5. An approved name has exactly one approved `name-analysis` row. A confirmed surname-given structure requires non-empty surname, given name and pinyin, the `pinyin` strategy, and an English rendering exactly matching the approved pinyin form; name boundaries cannot be inferred from the English candidate.
6. Every locked recall obligation is discharged only by an active item's own `zh_form`, never by attaching many unrelated census forms to one item through `forms.tsv`. A known alias or variant may share a canonical owner, but it still receives its own item and source-context review; `forms.tsv` records additional surfaces after ownership has been established. Seed obligations lock recall, type, and any pre-existing canonical owner; they do not dictate A–D research depth. Depth is an evidence-backed Codex literary-research judgment and may not be mechanically raised because a census item is frequent, important, or mistranslation-prone.
7. An approved `english_form` must contain Latin-script letters and must not contain CJK text. Chinese source forms belong in the Chinese fields; an exceptional scholarly display of characters would require a future explicit waiver rather than masquerading as the English canonical form.
8. Any open `source-question` blocks approval. A fully adjudicated M1 uncertainty may close M2 only as `unresolvable-source`; a later Chinese patch invalidates dependent review until rechecked.
9. Promotion copies the approved result into the existing canonical termbase; it does not turn these ledgers into a parallel source of truth.
