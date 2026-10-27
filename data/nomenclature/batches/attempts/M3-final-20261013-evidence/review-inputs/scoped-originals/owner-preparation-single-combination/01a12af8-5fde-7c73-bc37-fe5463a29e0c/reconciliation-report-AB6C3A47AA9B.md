# Single M3 owner-preparation combination

Status: isolated mechanical candidate for later literary P confirmation; not accepted and not formally written.

## Locked inputs

- EX candidate lock: 201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182 (501 files)
- EX outer lock: DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773 (506 files)
- EY01 lock: 0A9E95F1AE2FDBA2F1D84904138E8FFF2E3137D5BA1D02B182D4D0FE680AD574 (24 files)
- EY02 lock: AF8319345656985DFD4480F4AA6FB148CB590A35C0D55528E77B6B381C0FBB7D (64 files)
- EY03 lock: FDF560E088121B0C7E11B17685A92E1A39D630C81440E0CE967EA2161FF5B16E (19 files)
- EY04 lock: B82698E5B39352D1CAA594FB66C640DD652E0B215F0D76FBDF81454734A51DD8 (49 files)
- FA lock: 2760A070D20AF26BBAD3A8FC97C5C2BF016778D590CCF9FB29076534E7993CA4 (12 files)

EZ association screen:
- report SHA-256: 1FED153ACA53B75068BCCEC9377CB3BFA37397189F392BD869E361966CAB0C39
- shared object groups SHA-256: 8DD8DF1EA178E7B17D56DC0D5575D5FA148D7DA3D00D11B2ADD2516BFC9F21BE

## Combined owner preparation

- 1,236 unique local owner rows: EY01 426, EY02 399, EY03 85, EY04 326.
- 1,232 rows have an explicit table and proposed category. Four EY01 category interfaces remain unallocated: NOM-000929, 001934, 002134, and 002989.
- Actual maxima read from the locked base tables were ENT-1011 and TERM-1309. Deterministic provisional IDs: ENT-1012–ENT-1557 for 546 entities; TERM-1310–TERM-1995 for 686 terms.
- Every newly appended owner row remains status provisional. Existing canonical owner fields in nomenclature/items.tsv remain untouched.
- The 37 reserved organization items NOM-003359–NOM-003395 keep their reserved item IDs and owner carriers. No rows were added to nomenclature/items.tsv.

## Existing TERM and pinyin fields

- EY03's 652 exact field deltas are applied to the 521 already-fixed TERM-0789–TERM-1309 rows: 520 pinyin values and 132 category values. TERM-1284 pinyin remains blank. Existing status values and item-to-TERM mappings are unchanged.
- FA supplies 626 exact pinyin fills for original blanks in EY01 and EY04. The 126 prefilled EY01/EY04 values remain exact. The finite readings wu dong chan, ca gu, and pu nan zi retain their ambiguity and surname-boundary limits; 4876 stays the numeric string. FA evidence and reading limits are attached in materialization/owner-preparation-sources.
- Fixed TERM-0789–TERM-1309 and REND-004349–REND-006969 mappings were not reassigned.

## Holds and current consumers

- All 24 English fields held by EY01–EY04 stay blank in the combined owner rows. The exact EX values, conflicting locked values, reasons, and conditions are attached in materialization/owner-english-field-holds.jsonl and the copied source hold records. In particular, NOM-002021, 002578, and 003004 remain held; the EY03 NOM-001765 and NOM-002662 interfaces remain held.
- The four EY01 category interfaces remain full local draft rows with blank standard IDs. No identity, class, pronunciation, owner reuse, or table decision was inferred.
- Candidate standard owner IDs were added only to the existing standard_owner_id fields in the three current main-selection surfaces: nomenclature/english-main-selections.tsv and the two materialization selection JSONL files. The 357 EX current-field repairs and all nested raw source records remain unchanged.
- The EZ report and all 20 object-level records are attached verbatim under materialization/producer-row-association-screen. No screened English value was changed; a shared producer row is not used to infer object mapping.

## Preserved proposals and limits

- FGS source_kind, 28 TERM lifecycle changes, and the two-field ENT-0348 retirement proposal remain pending source records; no old source, approved row, alias, or term variant was rewritten.
- EY01's four owner-reuse interfaces and three conditional constructions, EY02's 11 field holds and local A after-values, EY04's 11 English holds and four multiple-expression boundaries, and FA's 626 pinyin evidence are attached from the locked inputs.
- The current M2 successor remains pending independent acceptance. No future M2 digest or summary was entered.

## Targeted validation

- owner_rows: 1236
- allocated_ids: 1232
- entity_rows: 546
- term_rows: 686
- english_holds: 24
- category_holds: 4
- FA_pinyin: 626
- prefilled_pinyin_unchanged: 126
- existing_TERM_field_deltas: 652
- fixed_rendering_rows: 2621
- protected_EX_current_consumer_files: 3
- status: targeted checks passed; candidate remains provisional and unaccepted

No m3-assemble, formal acceptance pipeline, formal writer, receipt, or independent P/C/A was run. This is a preparation candidate only.
