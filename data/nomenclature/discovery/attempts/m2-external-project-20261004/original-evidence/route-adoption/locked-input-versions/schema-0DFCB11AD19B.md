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

`superseded` Chinese-origin and name-analysis rows are immutable historical evidence, not current completion evidence. Their stable row IDs, substantive text, and receipt references remain preserved, while current M2 completion counts and receipt-role validation consider only active `supported` / `reviewed` / `approved` rows as applicable.

Every governed non-canonical surface relationship receives its own `forms.tsv` row with an exact literal anchor. `relation_type=other` may preserve a bounded descriptive or competing surface without declaring free interchangeability or resolving an orthographic dispute; prose alone is not a substitute for the structured surface ledger. Likewise, `surname_zh` and `given_name_zh` retain any components explicitly established by the Chinese review even when `structure_type` routes the whole expression as a nickname or title. Those populated components record evidence already established; they do not mechanically turn the whole expression into an ordinary surname-given name. When a character first enters under a given-name-only surface and a later exact anchor supplies the full surname-given name, the full form must be registered in `forms.tsv`; the structured segmentation may reconstruct that controlled full form rather than the shorter canonical surface.

Every `source_id` resolves through the exact schema in `data/research/sources.tsv`. That registry records language, source kind and authority level; an ID prefix alone never proves professional authority. A specific Chinese scripture translation is recorded as `scripture-edition` under `primary-source`, never mislabeled as a critical edition. A verified English research record requires an English or multilingual scholarly/institutional source. It may be an exact attested form or an analytical equivalent (for example, pinyin standards or component concepts supporting a new literary coinage); the latter must never be mislabeled as exact attestation. A/B Chinese provenance requires a qualified primary, scholarly or institutional source in addition to the novel-use evidence. This directory does not create a competing source registry.

An M2 `supported` Chinese-origin claim may not cite a source whose language is English. Sanskrit or Pali evidence may be used only where the Chinese historical argument genuinely requires Buddhist upstream research; it does not begin N2 and supplies no English naming precedent. Every active M2 item requires at least one supported local-corpus claim of its actual novel use. The N1 dossier may use `local-authorial-recombination` for a low-risk transparent fictional designation when it establishes only the novel's own word boundary, components, and ecology: this disposition does **not** claim that the author coined the form first, and it does **not** claim that an exhaustive external search found no antecedent. A/B items additionally require either a qualified upstream Chinese/Indic claim or a fully reviewed `no-upstream-after-search` / bounded `unresolvable-source` conclusion in the governed N1 batch dossier; `local-authorial-recombination` never satisfies that stronger obligation by itself.

## M2 package contracts

### N0 inventory batches

`n0-inventory-coverage.tsv` has the exact columns:

```text
scope_id\tkind\tvolume_id\tinventory_status\tsource_critical_sha256\treview_batch_id\tproducer_receipt_id\treview_receipt_id\tadjudication_receipt_id\tdossier_path\tupdated_at\titem_ids\tnotes
```

The deterministic partition is volume-local and identical in capacity to M1: paratext is isolated, the volume heading joins the first volume batch, and each body batch contains at most 12 source units and 60,000 Han characters. Its ID is `M2-N0-*`. These limits bound whole-corpus coverage and task size; they do not decide literary adequacy. A final batch has one three-task receipt chain scoped to the batch ID, while all member rows retain their own governed subject hash and explicit result.

Producer, counter-review, and adjudication JSON must cover the declared scope set exactly, but array order is immaterial. The machine contract retains dossier and batch identity, input/upstream/subject hashes, scope identity and subject, source status, inventory status, item-set linkage, receipt chain, and staleness. The readable artifacts must still substantively discuss recall routes, boundaries, exclusions, omission and ownership challenges, source questions, rationale, and remaining uncertainty. Those literary responsibilities are judged by the counter-reviewer and adjudicator; Python does not impose exact prose keys, non-empty template slots, placeholder wording rules, or a prescribed scope order. Missing, repeated, cross-batch, identity/hash-drifted, stale, or unlinked scope records remain hard errors.

### N1 research packages

`dossiers.tsv` has the exact columns:

```text
dossier_id\titem_id\tstage\tresearch_batch_id\tdossier_path\tproducer_receipt_id\treview_receipt_id\tadjudication_receipt_id\tstatus\tnotes
```

`dossiers.tsv.research_batch_id` explicitly declares each active item's N1 package. A package may follow a stable relationship cluster, name family, concept system, or another editorially coherent literary unit; item count and `item_id` order do not define authority. At M2 completion, every active item is assigned to exactly one active package, and all members of that package share one producer → counter-reviewer → adjudicator chain while retaining independent M2 item subjects. An incomplete stage may contain only the packages already under review, but it cannot claim completion while items are missing.

The machine contract checks package ID validity, exact item-set coverage without duplicates or omissions, shared-chain linkage, item identity, subject/input hashes, and staleness. JSON array order is immaterial. The readable dossier remains responsible for morphology, novel sense, search scope, upstream or negative-source reasoning, counterexamples, uncertainty, counter-review, and adjudication, but Python does not prescribe a fixed set of literary prose keys or reject an item because its reasoning uses different headings or wording. Literary adequacy belongs to the hash-locked three-task review chain, not to template conformance.

`unresolvable-source` is the terminal M2 route for a surface or boundary that M1 has fully adjudicated but cannot uniquely repair. It preserves the literal local form, active M1 issue, competing possibilities, and bounded confidence. It does not assert a certain form or provenance. A later M3 conservative rendering may inherit that uncertainty explicitly; it may not silently treat it as resolved.

`local-authorial-recombination` is the deliberately narrower terminal route for transparent C/D fictional names and compounds whose project-relevant Chinese evidence is internal to this novel. It records the exact local components, syntactic head, designation scope, and counterexamples while withholding any historical-first-use claim. It exists to prevent low-stakes invented nomenclature from being padded with fictitious ancient ancestry or a fictitious exhaustive-search claim.

The M2 recall census is frozen in `m2-seed-obligations.tsv`. Its 135 rows are a tracked M2 input, not regenerated from the mutable canonical termbase. M3 may add an owner, alias, or term variant without retroactively changing the accepted M2 Chinese projection; a change to the frozen census itself is an M2 input change and makes the M2 snapshot stale.

### Repairing a captured M2 projection

A later Chinese-only full-text audit may prove that a captured M2 projection omitted an owner, misclassified a Chinese referent, or assigned a surface to the wrong owner. That finding reopens M2; it may not be hidden inside M3 English work. Historical receipts and artifacts remain immutable evidence. Every invalidated three-row chain changes only `status` and `notes` to one common `stale` or `superseded` lifecycle disposition, and the replacement attempt uses a new producer, counter-reviewer, and adjudicator chain with new receipt IDs.

`m2-repair-assemble --candidate-root ...` is the only formal replacement route after capture. Its candidate contains a complete Chinese-only `nomenclature/` tree, a full append-only `research/sources.tsv`, and a complete `task-receipts.tsv` registry projection. Before any write, the command proves that official rows were neither removed nor reordered except for an exact retirement enumerated by a code-locked incident-recovery manifest, provenance fields were not edited, stable semantic-row IDs were otherwise preserved, corrected origin/name/dossier evidence was lifecycle-superseded rather than overwritten, every invalidated receipt chain was closed as a whole, every closed scope has exactly one new accepted chain, no active chain points into staging, appended scopes belong to the declared N0/N1/PROJECT topology, timestamps follow evidence chronology, N0 coverage and N1 package membership are exact, and the replacement `PROJECT` chain governs the new snapshot subject. Because `canonical_owner_id` is deliberately an M3 promotion fact rather than an M2 subject, ordinary repair forbids changing it; Chinese conceptual ownership corrections must be represented in the governed item/form projection. The sole exception is an exact, code-locked recovery manifest for a recorded accidental prewrite: it may retire only the explicitly enumerated erroneous form rows, clear only the explicitly enumerated stale M3 owner pointers, and may neither assign a new owner nor redirect one owner to another. It archives the prior M2 snapshot under its exact hash, then replaces the source registry, receipt registry, every nomenclature table, N0 coverage, manifest, current M2 snapshot, and the snapshot's gate lock as one rollback-protected transaction. It refuses repair after accepted M3 because that case also requires explicit downstream invalidation.

## M3 N2–N4 package contract

`dossiers.tsv.research_batch_id` explicitly declares each active item's M3 package. Stable name families, relationship clusters, cultivation systems, and other literary review units may be kept together regardless of size; neither a 20-item cap nor sorted JSON order is authoritative. At M3 completion, every active item belongs to exactly one active package; work in progress may declare fewer packages without posing as complete. Each package uses one JSON producer → counter-reviewer → adjudicator chain scoped to its ID, while every member retains both its frozen M2 input subject and its independent current M3 subject. Missing, repeated, cross-package, identity/hash-drifted, stale, or unlinked records invalidate the package; a harmless change in array order does not.

The dossier should still address N2 professional correspondence, N3 rendering design, and N4 system review at the depth appropriate to the item, and the counter-reviewer and adjudicator remain accountable for those literary judgments. The validator retains only machine-bearing fields and links: item IDs and subjects, cited source/candidate IDs when supplied, the selected rendering ID, canonical linkage when supplied, and the receipt/hash chain. It does not require exact per-item prose keys or non-empty template slots.

Depth remains a risk and research-routing recommendation. Fewer than two qualified lineages for A, fewer than two rendering routes for B, or an unusual `not-applicable-low-risk-local` choice produces a warning for Codex review, not an automatic literary rejection. Source IDs must still resolve, selected IDs must still match the governed ledgers, and the review chain must explain and adjudicate any exception.

The producer receipt's input hash is a canonical manifest containing the exact captured M2 snapshot hash, its Chinese projection hash, and every member's M2 subject. M3 subjects include lifecycle status, research status, cited source metadata, English rows, and the exact termbase promotion projection. Thus a proposed/approved swap, source-registry drift, owner reassignment, or alias/variant promotion invalidates the old M3 chain.

Formal promotion is one transaction. `m3-assemble --candidate-root ... [--receipts ...]` validates a full candidate `nomenclature/`, `termbase/`, `research/sources.tsv`, and the complete declared package receipt bundle before replacing any formal table. It also proves the N0 ledger is byte-identical and the M2 Chinese projection remains the captured hash. Accepted package receipts cannot be merged separately. After formal tables exist, `m3-receipts-assemble --candidate ...` may append only the final M3 `PROJECT` chain; `m3-snapshot-capture` then freezes `data/editorial/m3-english-naming-snapshot.json`. PROJECT receipts, snapshot capture, and the editorial decision are necessarily downstream of package assembly.

## Promotion invariants

1. No English-precedent or rendering-candidate row may be created before the complete N0–N1 Chinese stage is declared and machine-validated; per-item `zh-reviewed` is necessary but not sufficient.
2. Every factual origin claim cites a stable source ID plus a locator. Search snippets are not evidence.
3. `english-precedents` excludes existing translations of this novel, fan glossaries, and novel sites.
4. The locked M3 dossier addresses semantic, ecological, phonological, morphological, register, and false-association review at the depth warranted by the item. The table may retain concise projections of that reasoning, but the validator does not reject an accepted chain merely because a prose slot is empty.
5. An approved name has exactly one approved `name-analysis` row. A confirmed surname-given structure requires non-empty surname and given-name components whose concatenation matches either the canonical Chinese form or an exact-anchor controlled form for the same owner. Standard surname-first pinyin remains the default literary route, not an exceptionless machine verdict: another strategy is permissible only when the locked producer, counter-review, and adjudication chain explicitly supports it. When the selected strategy is `pinyin`, `pinyin_form` is required and the approved English form must match it; name boundaries cannot be inferred from the English candidate.
6. Every locked recall obligation is discharged only by an active item's own `zh_form`, never by attaching many unrelated census forms to one item through `forms.tsv`. A known alias or variant may share a canonical owner, but it still receives its own item and source-context review; `forms.tsv` records additional surfaces after ownership has been established. Seed obligations lock recall, type, and any pre-existing canonical owner; they do not dictate A–D research depth. Depth is an evidence-backed Codex literary-research judgment and may not be mechanically raised because a census item is frequent, important, or mistranslation-prone.
7. An approved `english_form` must contain Latin-script letters and must not contain CJK text. Chinese source forms belong in the Chinese fields; an exceptional scholarly display of characters would require a future explicit waiver rather than masquerading as the English canonical form.
8. Any open `source-question` blocks approval. A fully adjudicated M1 uncertainty may close M2 only as `unresolvable-source`; a later Chinese patch invalidates dependent review until rechecked.
9. Promotion copies the approved result into the existing canonical termbase; it does not turn these ledgers into a parallel source of truth.

## Active M2 route: Chinese external screening v2 (2026-10-04)

For `manifest.schema_version = 2` and `acceptance_profile = zh-external-screening-v2`, this section supersedes the old full-scope N0 prerequisites above. Version 1 retains its historical behavior. TP is the completed in-book preparation input; the old 2,093 N0 review scopes remain historical evidence, not a recovery quota or a newly completed obligation.

`screening_evidence` locks one stage-evidence JSON, not a work queue. Its input census combines the exact historical formal items, the existing repair-candidate items, all 427 TP materials, and actual additional items. Every stable input must have one disposition; entries sharing supported background may share a group. The group binds input IDs, item attachments where needed, qualified external claim IDs where supported, readable evidence hashes, current source anchors, and a historical destination when applicable. `reuse`, `new-research`, `no-additional-external`, and `historical-exit` have distinct meanings. An unattached TP input may retain non-nomenclature translation guidance in its locked readable evidence; it is not forced into a new named entity. Known newly found inputs must be included in the final PROJECT accounting before acceptance; the mechanical census does not claim it can discover unregistered literary findings.

Required research uses the existing independently accepted N1 P/C/A chains. A supported external claim must cite qualified Chinese cultural evidence; a real, independently reviewed `no-upstream-after-search` or matching `unresolvable-source` conclusion may close bounded research without inventing a positive source. An empty claim list without that chain does not pass. A justified no-additional-external disposition is different from a completed exhaustive search. Optional prose fields are not completion gates: readable dossiers and their actual independent reviewers decide meaning, cultural sufficiency, local use and limits.

The existing M2 PROJECT P/C/A chain locks and reviews all disposition groups and their record hashes, not a new chain for each TP. JSON control records may carry readable reasoning in their own structure; fixed nonempty `rationale`, `limits`, `reasoning` or `conclusion` slots are not required. Current source evidence is explicit: TP's AF047 source is inherited through a locked AF047→D758 consumption explanation, not mislabeled as the old M2 852BFE source.

The standard receipt preflight, Chinese projection, `m2-assemble`, `m2-repair-assemble`, snapshot capture, milestone progress and M3 consumer all use this same version. Formal acceptance requires complete actual input dispositions, required research, the real PROJECT chain, a current snapshot and the editorial decision. Replacing a stale snapshot preserves its exact hash-named historical copy; a v2 repair transaction preserves M0/M1 receipts and the old N0 ledger. Missing evidence or an incomplete actual project remains unaccepted even when the software tests pass.

The bounded M0 compatibility evidence verifies exact before/after operational files and unchanged baseline, target language, use, source policy, governance and milestone dependencies. Its independently checked technical records do not create new M0 literary acceptance or replacement M0/M1 signatures. All historical literary P/C/A attribution remains intact. M3 still requires independently accepted current M1 and M2; M4/TP5 and translation are not authorized by this route change.
