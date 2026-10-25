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

`items.first_source_unit` and `items.context_anchor` identify the earliest current-critical passage that **literally attests the row's canonical `zh_form` as the governed lexical or naming unit**. A byte substring inside a different longer word, title, place, organization, or ordinary phrase is not an attestation merely because the characters match. Chinese word boundaries remain a Codex literary judgment recorded in the dossier and independently counter-reviewed; code verifies only the selected text and anchor. A concept, unnamed object, descriptive phrase, or competing surface may appear earlier; that earlier semantic precursor remains part of the governed N0/N1 dossier and form analysis, but it must not be misreported as a literal occurrence of the canonical form. This distinction preserves literary chronology while keeping the formal surface index independently verifiable. The N0 coverage owner follows the formal canonical-form attestation; the producer, counter-review, and adjudication artifacts retain any earlier semantic precursor and explain the relationship.

## Controlled values

Only the current `schema_version=2` / `acceptance_profile=zh-external-screening-v2` route permits an empty cell in `items.depth`, `items.cultural_density`, `items.recurrence_scope`, or `items.mistranslation_risk` when no planning rating was established. Populated cells must still use the enumerations below; historical v1 requires them. Empty is not `D`, `low`, approval, a no-upstream conclusion, or a waiver of screening, required N1 research, source qualification, name analysis, source anchors, or independent P/C/A. Keep all four columns and previously established values unchanged. The exact empty or populated values remain in the governed item subjects and Chinese projection; this compatibility rule neither fills nor erases ratings. Existing seed coverage and the historical v1 completion rules are unchanged.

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
