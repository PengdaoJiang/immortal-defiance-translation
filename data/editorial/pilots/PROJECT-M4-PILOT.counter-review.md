# PROJECT-M4-PILOT final isolated bilingual counter-review

counter_reviewer_task_id: `/root/m4_pilot_counter`

planned_counter_receipt_id: `RCP-20260827-1431`

immediate_upstream_producer_receipt_id: `RCP-20260827-1430`

locked_producer_sha256: `24E887C26EB5971A7141C8CE935E25895939B2E9514A450595B5DA31CBFCA439`

project_input_manifest_sha256: `8DA559BDD7B4B00A1EC47ABF0A0DB5CCB2125400E8046C9F455BDABC8828B652`

project_subject_sha256: `1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1`

context_policy: `isolated-context`

sample_producer_receipt_ids: `RCP-20260827-1400`, `RCP-20260827-1401`, `RCP-20260827-1402`, `RCP-20260827-1403`, `RCP-20260827-1404`, `RCP-20260827-1405`, `RCP-20260827-1406`

## Review history and evidence actually read

The first-pass project rejection is preserved byte-for-byte at `data/editorial/pilots/PROJECT-M4-PILOT.preflight-rework.counter-review.md`; its sample-level finding is preserved at `data/editorial/pilots/PILOT-002.preflight-rework.counter-review.md`. The accompanying note marks both as unreceipted preflight findings outside the formal 27-row receipt chain. They document why the old PILOT-002 producer evidence required rework but are not outputs of planned receipts `RCP-20260827-1411` or `RCP-20260827-1431`.

For this final review I verified the latest cleaned project producer bytes at `24E887...`, the revised PILOT-002 producer bytes at `2C2268...`, and the unchanged locked producer dossiers for the other six samples. I reread the complete revised project dossier, revised combat dossier, all 49 governed Chinese paragraphs and English segments as needed for parity, the candidate and control governed projections, TERM-0059's M3 record, the current nomenclature/termbase manifests, and the relevant editorial and governance rules. Prohibited English editions, platform catalogs, novel sites, fan glossaries, and translation memory were excluded.

## Independent project-manifest recomputation

I extracted the single-line canonical JSON from the project producer dossier and recomputed it directly over UTF-8 bytes with no trailing newline.

| check | independently recomputed result |
| --- | --- |
| canonical JSON ordering/serialization | Exact match to lexicographically key-sorted compact JSON |
| canonical project input manifest SHA-256 | `8DA559BDD7B4B00A1EC47ABF0A0DB5CCB2125400E8046C9F455BDABC8828B652` |
| governed pilot subject | `1E5453ADC2825D6405EB698AFB943A91FAD1C959C874ED1836C5D12C1527B5B1` |
| producer candidate raw SHA-256 | `A610F12EBF45B372641465F8C9D0D1F76F83BB84206BF4A3BC1BFC7DD54A21D6` |
| sample count / target count | 7 / 49 |
| globally unique target IDs | 49 |
| globally unique declared source IDs | 49 |
| candidate ↔ control literary parity | Pass; zero mismatched sample, source, target, English, or note fields |
| per-sample declared ↔ covered source sets | Pass for all seven; no omission or duplicate |
| per-sample governed subjects | All seven equal candidate, control, and manifest values |
| current producer dossier bindings | All seven byte hashes match the manifest |

The seven bound dossier hashes are:

| sample | producer dossier SHA-256 |
| --- | --- |
| `PILOT-001` | `5CB4933905F78CA93A05BD70F7198BE5A99882C1427E31786C08F5CE2EC063F6` |
| `PILOT-002` | `2C2268FAC89254FF282816FD817467BBB5DF4D87A8213BE148810F187626FEFE` |
| `PILOT-003` | `AAEDB6426F311528A53550ACA928CC19E81DDB6216A89145BFC017E982AD0C44` |
| `PILOT-004` | `535F51FE9F1E4A874A15287CF3B852067610AE79CDC81B2BD92C344188E139F2` |
| `PILOT-005` | `7198BDD5FA58D37859A5A84E399381D49D549A342CC92547B1E54F0AE80C6104` |
| `PILOT-006` | `4209E021E9B29B913BE08813348E4FB279A72EB16E5AD5E62E49DC603B50D188` |
| `PILOT-007` | `8CCE8DEDD69936D18BEADDC403A56D07404EF3EDAC385A53079EE6A56AC8D0B7` |

The raw byte hash of `pilot-approval.json` is deliberately not treated as the canonical project input or a final lock. Its receipt linkage and eventual `updated_at` are administrative and may change during finalization. The stable input is `pilot_governed_sha256`, which strips receipt IDs, dossier paths, lifecycle status, and mutable timestamp metadata under the governed-subject projection. I independently recomputed that governed value rather than trusting the producer assertion.

## Final package disposition matrix

| sample | category | segments | final recommendation | basis |
| --- | --- | ---: | --- | --- |
| `PILOT-001` | normal-narrative | 8 | `accept` | Unchanged accepted review: faithful R0 movement, geography, hearsay, chronology, and canonical `li`. |
| `PILOT-002` | combat-spatial | 5 | `accept` | Revised dossier now binds TERM-0059 and accurately limits “formation site” to a reversible local grammatical realization; all action geometry remains exact. |
| `PILOT-003` | cultivation-exposition | 6 | `accept` | Unchanged accepted review: realm order, macro-step logic, rumor, and canonical family remain precise. |
| `PILOT-004` | poetic-philosophical | 6 | `accept` | Unchanged accepted review: image order, `亡/忘` boundary, patch status, and non-explanatory cadence pass. |
| `PILOT-005` | classical-ritual | 5 | `accept` | Unchanged accepted review: R2 declaration, R3 refusal, artifact disclosure, measures, and source uncertainty pass. |
| `PILOT-006` | dialogue | 10 | `accept` | Unchanged accepted review: relationship-sensitive address, distinct voices, and canonical artifact identity pass. |
| `PILOT-007` | name-types | 9 | `accept` | Unchanged accepted review: personal names, whole Daoist names, uncertain name boundary, and title disclosure pass. |

## Cross-sample final judgment

The revised package retains exact seven-category and 49-segment coverage. R0, R1, and R2 are evidenced; R3 is validly tested by non-use. Past-tense narrative, philosophical present, action geometry, realm classification, image recurrence, address hierarchy, name structure, title validity, source uncertainty, and annotation boundaries remain as decided in the six untouched accepted reviews and the revised combat review.

The preflight defect is repaired at the evidence layer rather than hidden. The target phrase never created a new owner; the revised dossier now says so, names TERM-0059, gives the full Chinese compositional reversal, and restricts the English compound to its local destination function. The project manifest binds the revised dossier hash while leaving the unchanged governed target subject intact. The later cleanup removed premature factual descriptions of guide/taste lifecycle without changing the canonical JSON, subject, or input-manifest hash.

## Disposition recommendation

disposition_recommendation: `accept`

Reason: all seven literary samples now pass, the only preflight blocker has been resolved without owner drift or silent target mutation, and the project producer evidence is reproducibly bound through a stable governed pilot subject plus all seven current producer dossier hashes. Coverage, target parity, source-set equality, and canonical manifest recomputation all pass independently.

Remaining project risk is moderate but nonblocking and unchanged in substance: future prose must not globalize the local “formation site” realization; `亡/忘`, `金光万丈`, the `碎/封` competing artifact surface, relational address, Zhenxinghan's unsplit structure, and ALIAS-0005's legacy note remain continuity checks for later stages.
