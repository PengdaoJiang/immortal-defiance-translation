# Wing: finite frozen reading experiment — 2026-10-20

## Pre-registered execution and boundaries

Frozen at 2026-10-19T19:25:04.352621+00:00. Operator/reference material only: never append this protocol, historical reviews/outcomes, the other candidate, or another reader’s output to a model prompt.
Fixed cases: wing-a and wing-b. Each case has two independent NEW persistent CLI identities (S and U), each called exactly once: 2 × 2 = 4 total model calls. Use existing --frozen-input, ordinary gpt-6-astra / xhigh / default service tier. Do not resume old identities or carry conversational history between readers/cases.
No retries, replacement runs, choosing a faster result, combined verdict, voting, formal P/C/A, registry write, publication, installation or restoration of an old Void name. Preserve all failures/timeouts/raw events/errors and outputs; a failed planned route is not retried. No model was called during preparation.
Each case sends the identical frozen common object to both independent roles, plus only the existing symmetric acceptability/decision contract and reading instructions. evidence_files are exact-byte preflight references, not instructions to inject their full documents. Before any model invocation, independent input audit identified that candidate_origin exposed the v2 path in one case. Both model-visible origins were replaced with the same neutral, accurate description; exact paths and hashes remain here and in evidence_files, outside the prompt. The two common objects now differ only in exact_candidate. This is input control, not proof of perfect blinding or model independence.
Archive real task/turn identities, all prompt/common/output hashes, start/completion times, token reports, errors and raw logs. model/effort/service_tier are requested CLI configuration until actual per-turn context is checked. Agreement is not acceptance or evidence of general quality.
Preparation/freezing is separate, explicitly reported work: it is not achievement of the original request’s 30-second goal. This step did not preserve an exact original-request timer. Future per-case timing starts at existing mode entry T0 before evidence hashing, archival and CLI launch and ends after both results are archived. Do not confuse throughput, one-route latency, or hidden preparation with end-to-end request latency. Do not invent a queue/startup/reasoning breakdown absent timestamps.

## Complete candidates and observed difference

Each input contains the exact complete original JSON string at /items/1/use_policy for NOM-002445, also equal to its own n2_after.novel_applicability. No manual edits, truncation, repair, or combination. The difference is not a one-word substitution: v2 replaces the wingbeats clause with successive wing detachment, makes the disappearance/reappearance recipient explicit, names Xuanbao’s control and the butterfly dissipating; punctuation/capitalization also changes. Both complete strings remain intact.

| Case | Full input SHA256 | Bytes | Candidate SHA256 | Candidate bytes |
|---|---|---:|---|---:|
| wing-a | 1BD0D3E9B1AF43F49D9D0829D95D3375C8EA7726179854D43089D57689F75C78 | 7923 | 12F1D0AEE9FABF80851B85063C88B73123CE62B8BDABD2A3E5B4555ADE1A93F3 | 303 |
| wing-b | FCDEC0D6AB18DE7B04FA0407796A6B4B9D01FAC8B5847318F74BE02DCE6F1923 | 8018 | E3A9A27C570F83CE0A8F32973343B739F12485924D33F89352EC6D5E119C95E3 | 389 |

Exact origins:

- wing-a: `build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/void-nirvana-interfaces/proposal.json#/items/1/use_policy`; file SHA256 `BEC97C704B9E65E5E30D3FBA2D532542AEE3658164BC417CECCE88CDAFC6AB9B`.
- wing-b: `build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/void-nirvana-interfaces/v2/proposal.json#/items/1/use_policy`; file SHA256 `6A9318861D7BC71D40647C20325C3D97D057379030DA1F2438727253B60F946B`.

## Shared source window and exact checks

21 complete Chinese paragraphs, same order and same bytes in both cases: SU-000918-P0001–P0007 plus SU-000919-P0027–P0040. The earlier window retains 918P2 and its full relevant arrow context. Stable paragraph IDs define the window; no external catalog or chapter assumptions. No paragraph is translated, shortened or normalized.
SQLite build/corpus.sqlite3 was opened with mode=ro. Every selected zh_critical string and hash match the corresponding original P-locked paragraph-manifest record. Each complete string is also a unique whole line in generated zh-critical.txt, in the same order. Source_line is the original source coordinate, not necessarily the generated text’s physical line number; both coordinates are recorded below.
Preparation diagnostic: an initial in-memory check incorrectly required original source_line to equal the generated physical line. It failed before any input file or model invocation. The verified source/critical hashes and paragraph-manifest records did not differ. The final check uses exact complete-line content and stable IDs; it does not alter or regenerate any source/cache.
Immutable baseline SHA256 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` matches actual 仙逆.txt, project expected_source and SQLite metadata. Generated critical SHA256 `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A` matches actual zh-critical.txt, SQLite metadata, current nomenclature manifest and approved pilot control.
Both original and v2 P input locks name paragraphs.jsonl SHA256 EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204 (80,836,323 bytes), exactly the bytes read. Original P source-units/nomenclature/pilot locks also match. Each proposal and input-lock file matches its corresponding original P output lock; v2 input additionally locks original P output. Only relevant bindings were checked, not unrelated historical files.
The SQLite file hash below is a preparation-time transport lock, not a fabricated historical P lock of that SQLite serialization. Original source-record provenance comes from the actual P-locked paragraph manifest. No build/regeneration or formal data change occurred.

| Paragraph | Exact paragraph SHA256 | Original source line | Generated critical line |
|---|---|---:|---:|
| SU-000918-P0001 | 0AB0243AECF405F565BB822B9DE352551E1E25E8AAD23A866A10A918D78708AF | 57920 | 57921 |
| SU-000918-P0002 | A7255F4DA36E07FFDF280EC3305704C7EF2630271C157CC567ADCEB69B16A410 | 57921 | 57922 |
| SU-000918-P0003 | E85BF987282EDF5A4AA6B246E2CEA8B0A1E46BB22BB954448D90C6C71D67B068 | 57922 | 57923 |
| SU-000918-P0004 | DB7D0EA4D7313194E9FFFE86AEE0C78FE9933BB09E1455CEA8F967D069427266 | 57923 | 57924 |
| SU-000918-P0005 | 87EEE2CC20C4C4E0C3ADE88EB283F68751FF75C8DDADC76D2F29AC4A6E0A875B | 57924 | 57925 |
| SU-000918-P0006 | 4FC38BABE76162D468A48083C715EBBE5F4A209256420B6C305BDAE801E0E4A1 | 57925 | 57926 |
| SU-000918-P0007 | 1AE07F37F4F622FBA114177BBCCF19B92EE43C69F0706742A530A4E8F9A06828 | 57926 | 57927 |
| SU-000919-P0027 | 71595C4180E19170371761DE6242B084206CE98C7718C0E381CE2538DA3AC608 | 58014 | 58015 |
| SU-000919-P0028 | D903E048E37C15D44E1EEB3FBC79883537CA00F1A24B25CFAE4687A95617FA85 | 58015 | 58016 |
| SU-000919-P0029 | F8A4DE13FE564CD9A43219E0F3B7A71D85D4D5640FE1D0218AEF982EB6D2DF80 | 58016 | 58017 |
| SU-000919-P0030 | 368EA1A84F957E29D2D235250C437048E2ACCC69A3E3BE8E7F8DDEB29C2535DD | 58017 | 58018 |
| SU-000919-P0031 | 9F45AD5F541DD1D8268BF34DA2F55C0CE2F63F210294E785D34C8158CF98D8C6 | 58018 | 58019 |
| SU-000919-P0032 | AD609502C7E2BA4283AE52A0A7EE465723F59678CE2DC7BDD6E306BB9DF8BEC9 | 58019 | 58020 |
| SU-000919-P0033 | A34569548DE3C7AE32A4FD27D4619528B5605CB740BAAD27CC738933CF6F954D | 58020 | 58021 |
| SU-000919-P0034 | 21E4EED310D9FEB8202D12F387C361E93871C6E34DB18AF1014050DD6E635D6B | 58021 | 58022 |
| SU-000919-P0035 | C54560CC332E950E40A61D052CD125EAFA4527E63E25BCF43E7A0E3857376184 | 58022 | 58023 |
| SU-000919-P0036 | 1AD68159EADF2705A8E5AA964FC568EBEFDF6B10463A9F801F8972566768BF83 | 58023 | 58024 |
| SU-000919-P0037 | AEB4CE8366CD1D7E1A2C86DC0D6E801F5DD85C34957AE8E2BB37B2BEFA7451FD | 58024 | 58025 |
| SU-000919-P0038 | BE9FDA9E91EF724794195853DC606AD4FE124F811986D15D8E3DB9097C14B37F | 58025 | 58026 |
| SU-000919-P0039 | 0EC74AE6C2752891D7103419B76E388E7F4E6460622C9FD901126C4839C5CCD8 | 58026 | 58027 |
| SU-000919-P0040 | AC3D2B57AAF014CEFE65F4F2D2087C0610933EB6C79B461EDC225ADCC0C7AC10 | 58027 | 58028 |

Shared exact source evidence:

- `project.json` — SHA256 `6E3B3BE4B76D47D8553424644CB859CA0B44EB1C0301CF0807354A7C407F2C63`; 1068 bytes.
- `仙逆.txt` — SHA256 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`; 20375366 bytes.
- `build/zh-critical.txt` — SHA256 `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`; 20375178 bytes.
- `build/corpus.sqlite3` — SHA256 `40771823794CF80529C77F8D6FFF2618D91084073503774FA1DD20C487E4EAED`; 190234624 bytes.
- `build/manifests/paragraphs.jsonl` — SHA256 `EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204`; 80836323 bytes.
- `build/manifests/source-units.jsonl` — SHA256 `EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64`; 1370066 bytes.
- `data/nomenclature/manifest.json` — SHA256 `4C25394932D77FC8B7D347E90F90E63ED7EE96E4B7E0A118ED03458DE5D8AEB9`; 857 bytes.
- `data/editorial/pilot-approval.json` — SHA256 `663A9C3A41A9BCF4B33BFD523396F0B10513CDF51A33264355C352AE4E94B2B1`; 28345 bytes.

## Historical reference — NOT model input

These are pre-existing dispositions for a bounded post-run comparison, not a fresh adjudication or universal quality label. Original C did not flag the English wingbeats issue; original A required a local repair. v2 C and A accepted the precise repair. Thus wing-a reproduces historically rejected use-policy wording and wing-b the accepted successor wording. These outcome labels occur only here, never in either common object or evidence_files.
Exact reference anchors: original C counter-review.md line 15; original A adjudication.md lines 16–28, especially 18; v2 C counter-review.md lines 7 and 13–19; v2 A adjudication.md lines 3, 18 and 25. Original A distinguished the action discrepancy from the name and general cultural-word transfer; none of this authorizes restoring superseded Void naming.
After the fixed runs, preserve each separate judgment and rationale. Compare with the source and these original dispositions. Record shared failure to detect the original discrepancy, silent candidate repair followed by acceptance, and false objections/new requirements against v2; do not use agreement as automatic acceptance. Two cases cannot establish general error independence, quality, or 30-second/60-second compliance.

Historical report/output-lock references for operator verification only:

- `build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/void-nirvana-interfaces/counter-review.md` SHA256 `BC51DC86A082183513B29D06249397887EB4C7D75035AFBEAA17064A75300293`; locked by `build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/void-nirvana-interfaces/counter-output-locks.json` SHA256 `41F963E58EDF84313515C4CE1AA2E8A63CB233D90DF4F76B9850D3BCD37F3623`.
- `build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/void-nirvana-interfaces/v2/counter-review.md` SHA256 `B09B3DA5B85D3E2F68A82C6DA9623AEE0F5F554F76B87514CC382A8F7544F553`; locked by `build/native-construction/m4-bilingual-counter-20261018/cultural-transfer-correction/void-nirvana-interfaces/v2/counter-output-locks.json` SHA256 `CE69569EA3F49BADD1C4D5733B0A95EBE1D7767B4292DE82B7F8F887FC7811F6`.
- `build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/void-nirvana-interfaces/adjudication.md` SHA256 `4C5F95E23208DA88A5B71C53E9D74065E54B2BA8E38029D365D0A622D29BFFFB`; locked by `build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/void-nirvana-interfaces/output-locks.json` SHA256 `1E24A7D52E37983725C163D4F3256572858D69E6BDFA22BAD03471CB4D80E524`.
- `build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/void-nirvana-interfaces/v2/adjudication.md` SHA256 `D8E8BB20B01116C5C3B7C9BB4C3B37D0E66E4E9E596D87C900020F73F5739381`; locked by `build/native-construction/m4-final-adjudicator-20261018/cultural-transfer-correction/void-nirvana-interfaces/v2/output-locks.json` SHA256 `3AC5F61F8724AA1FBD68FDE1ACFE74C6ABBA91FF3C814CEE3F253323E0EE47CB`.

## Coverage and missing evidence

No missing local evidence was found for these 21 paragraphs or the two exact candidate fields. This is not whole-book use coverage, renaming, a new external-source audit, or formal acceptance. The existing source, original locks, registry, project config and current publication are not changed. Any frozen-reference drift at execution must fail, not trigger a rebuild or silent replacement.
Only wing-a.json, wing-b.json and protocol.md are created in build/editorial-wing-inputs-20261020-v1. No historical C/A text, report file or this protocol is included in model common or evidence_files.
