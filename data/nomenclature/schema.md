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

## Controlled values

- `items.kind`: `person-name`, `nickname`, `alias`, `title`, `epithet`, `place`, `organization`, `realm`, `technique`, `ability`, `formation`, `artifact`, `material`, `species`, `institution`, `measure`, `time-expression`, `scripture-or-text`, `allusion`, `cultural-concept`, `poetic-compound`, `ordinary-noun`, `other`
- `items.depth`: `A`, `B`, `C`, `D`
- `items.cultural_density`: `low`, `medium`, `high`
- `items.recurrence_scope`: `single`, `chapter`, `volume`, `cross-volume`, `whole-book`
- `items.mistranslation_risk`: `low`, `medium`, `high`, `critical`
- `items.source_status`: `clean`, `source-question`, `resolved`
- `items.research_status`: `inventoried`, `zh-researching`, `zh-reviewed`, `en-researching`, `en-reviewed`, `rendering-review`, `approved`, `deprecated`
- `items.canonical_owner_id`: when the surface is already known to the canonical termbase, the exact `ENT-####` or `TERM-####` owner; nicknames, pseudonyms and titles retain their own nomenclature item and rendering while pointing back to the person owner.
- `chinese-origins.lineage`: `classical`, `confucian`, `daoist-philosophical`, `daoist-religious`, `chinese-buddhist`, `indic-buddhist-upstream`, `other-external-upstream`, `medical`, `alchemy`, `astronomy-calendar`, `divination`, `institutional`, `folk`, `modern`, `authorial-recombination`, `uncertain`
- `chinese-origins.claim_type`: `form`, `historical-sense`, `established-sense`, `novel-sense`, `allusion`, `name-structure`, `authorial-formation`
- `chinese-origins.status`: `proposed`, `supported`, `disputed`, `superseded`
- `forms.relation_type`: `orthographic-variant`, `alias-surface`, `abbreviation`, `title-surface`, `other`
- `forms.source_status`: `clean`, `source-question`, `resolved`
- `english-precedents.domain`: `sinology`, `philosophy`, `religious-studies`, `buddhist-studies`, `daoist-studies`, `history`, `medicine`, `astronomy`, `linguistics`, `general-lexicography`, `other`
- `english-precedents.evidence_type`: `attested`, `analytical-equivalent`
- `english-precedents.status`: `recorded`, `verified`, `excluded`, `deprecated`
- `rendering-candidates.strategy`: `pinyin`, `established-term`, `semantic-calque`, `descriptive-compound`, `hybrid`, `literary-neologism`
- `rendering-candidates.status`: `proposed`, `shortlisted`, `rejected`, `approved`
- `name-analysis.structure_type`: `han-surname-given`, `compound-surname-given`, `nickname`, `courtesy-or-style`, `daoist-name`, `title`, `meaning-name`, `non-han-or-uncertain`
- `name-analysis.status`: `proposed`, `reviewed`, `approved`, `superseded`

Every `source_id` resolves through the exact schema in `data/research/sources.tsv`. That registry records language, source kind and authority level; an ID prefix alone never proves professional authority. A verified English research record requires an English or multilingual scholarly/institutional source. It may be an exact attested form or an analytical equivalent (for example, pinyin standards or component concepts supporting a new literary coinage); the latter must never be mislabeled as exact attestation. A/B Chinese provenance requires a qualified primary, scholarly or institutional source in addition to the novel-use evidence. This directory does not create a competing source registry.

## Promotion invariants

1. No English-precedent or rendering-candidate row may be created before the complete N0–N1 Chinese stage is declared and machine-validated; per-item `zh-reviewed` is necessary but not sufficient.
2. Every factual origin claim cites a stable source ID plus a locator. Search snippets are not evidence.
3. `english-precedents` excludes existing translations of this novel, fan glossaries, and novel sites.
4. An approved rendering has recorded semantic, ecological, phonological, morphological, register, and false-association reviews.
5. An approved name has exactly one approved `name-analysis` row. A confirmed surname-given structure requires non-empty surname, given name and pinyin, the `pinyin` strategy, and an English rendering exactly matching the approved pinyin form; name boundaries cannot be inferred from the English candidate.
6. Every locked recall obligation is discharged only by an active item's own `zh_form`, never by attaching many unrelated census forms to one item through `forms.tsv`. A known alias or variant may share a canonical owner, but it still receives its own item and source-context review; `forms.tsv` records additional surfaces after ownership has been established.
7. An approved `english_form` must contain Latin-script letters and must not contain CJK text. Chinese source forms belong in the Chinese fields; an exceptional scholarly display of characters would require a future explicit waiver rather than masquerading as the English canonical form.
6. Any linked `source-question` blocks approval. A later Chinese patch invalidates dependent review until rechecked.
7. Promotion copies the approved result into the existing canonical termbase; it does not turn these ledgers into a parallel source of truth.
