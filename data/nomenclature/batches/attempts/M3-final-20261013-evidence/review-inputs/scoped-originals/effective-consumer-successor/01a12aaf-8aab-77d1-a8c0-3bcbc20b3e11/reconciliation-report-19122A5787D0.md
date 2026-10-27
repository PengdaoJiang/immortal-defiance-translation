# Effective-consumer successor reconciliation

Status: isolated mechanical successor candidate. This is not literary P/C/A, formal acceptance, or a data/ write.

## Locked inputs

- ET02 candidate: 500/500 source output files verified against `5E757C0464B0E950708E9815C4D67BB44B9205312E689283145B3557ED6D25E1`; generator SHA-256 `E61CA8D64C9C7265363C0934DEEF0539AE8A1C73C28320289E6725D9E114089A`. The frozen ET02 directory was read only.
- EV report SHA-256 `BA35D7D8CE19DD733BC234B4DD2E280E966E63168A6482FC8C24A51ED4C4427A` and `build/verification-locks.json` SHA-256 `1FF83133DDF80B947B4558831A1B20C34B8324C15900B84922B6A8C5ED16D718` verified. EV's 500-file replay, owner mapping, and 39,019 linked-slot inventory are inherited; those checks do not certify inner fields marked current.
- EN04 `cross-package-interfaces-for-root.jsonl` SHA-256 `BAC97DBCEDAD04477EB49C72C6DA6AE6624859FBA2ABA9743350FB5FA25A2EF7`; seven retained BX field mappings and their exact P/A locators verified. EN04 handoff-lock SHA-256 is the 64-character `BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C`.

## Current-consumer corrections

The exact BX transition is `Celestial Venerable’s Nie Trials` → `Heavenly Venerable’s Nie Trials`. A path-specific audit of the 69 main-selection deltas found 180 stale current form fields and 177 stale current use-policy fields across 177 consumer records. All 357 mismatches are now resolved; the post-copy scan found zero current-field mismatches (532 current form fields and 177 current policy fields checked). The parent already carried correct appended main/REND values, but those values did not replace the inner fields below:

- `packages/0079/effective-items-after-combination.jsonl`: current `producer_choice`, effective `use_policy`, and `current_rendering_decision.english_form`.
- `packages/0079/effective-ap-projections-after-combination.jsonl`: current top-level `selected_english`, the current A rendering decision, and current literary-record `producer_choice`/`use_policy`. The `ap_baseline_projection_reference` (including its old `selected_english` and `historical_projection_gap`) remains clearly labeled history.
- `packages/0079/actual-use-after-combination.jsonl`: all 175 rows update current `selected_english_main` and `use_policy`; `english_main_after_combination` and `REND-005235` were already correct. Exact-use text, source hashes, routing references, and source locators remain unchanged.

The seven BX values remain in `cross-package-fields-after.jsonl`. The short base use-policy is retained in that exact mapping; the BA use-policy override is the final current policy and is synchronized in the item, AP, and 175 actual-use consumers. No broad replacement was applied outside those exact current fields.

The 175 place-use rows remain byte-identical: 98 link to NOM-001389 / REND-005235 and use `the Heavenly Venerable’s Nie Trials`; 77 link to NOM-001390 / REND-005236 and use `the grounds of the Heavenly Venerable’s Nie Trials`. Their contextual short forms and adoption conditions are unchanged: use only when the same named trial system is already unambiguous locally; no automatic first-mention shortening. NOM-001390 retains `the grounds of the Nie Trials` as its conditional form.

NOM-003126 remains `the Temple of the Green Demon Scorpion` (REND-006730). `the Green Demon Temple` remains conditional only after the place has been identified; it is not a global substitute for generic temples. The three late EN03 main values were checked against their effective A after carriers and remain `the Primordial Starfield's universal kill order`, `oath of clan allegiance in the Primordial Starfield`, and `Ancient Demon star marks`.

## Exact structured fields and open boundaries

- New TERM rows: 521. All 521 pinyin cells remain empty because the locked EN03 owner projection has no pinyin field. 389 exact category values were already carried; the remaining 132 categories retain their item-level P/A source locators. No pinyin or owner ID was inferred from English.
- New REND rows: 2,621. The only explicitly structured optional N3 value found is `REND-005235.strategy=hybrid`, supported by BX field 4 (rendering-decisions selector line 65, precise-delta SHA-256 `1DE78D613E46B9AD2B5E2378BA31BCFD54615331EC2D6605BACA1B1B1A45B81A`); it is already present and its locator is recorded in `materialization/explicit-field-carryovers.tsv`. Other typed fields remain blank where the locked P/A candidate structures do not state them.
- The 1,236 empty `standard_owner_id` cells and the 85 unresolved owner routes remain as in ET02/EV. No IDs were inferred or allocated. Seven multi-expression holds remain held; 37 organization additions remain pending their accepted Chinese successor.
- NOM-000813 remains retired with no selected English main in the selection table. ENT-0348 and SU-000899 are history; NOM-000514/ENT-0199 remains the active destination. No new current form was assigned.

## Clarified notes and version binding

- The correct EN04 handoff-lock SHA-256 is `BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C` (64 characters). The 63-character `dispatch_digest` typo was corrected only in this successor manifest; frozen ET02 records were not changed.
- The FGS PDF text was read for printed pages 56–58 (zero-based PDF pages 73–75). No screenshots or original online glossary entry were obtained. The schema tier/kind incompatibility remains; this candidate makes no authority increase or literary-source change.
- Current M2 status is EO→ES→EU rework-required and closed; EW's new Chinese P is in progress. The old subject `2562A365325361EADD250003841B7C8A78A83B87C54F43CD86EA5F7C64AD25AC` is retained only as a stale historical witness, not as accepted M2. No future M2 digest or summary is prefilled.
- The inherited English witness remains historical. No M2 acceptance, new English literary P/C/A, formal data/ record, receipt, M4/TP5, pilot, or translation is asserted; the locked upstream English P/A chains remain unchanged evidence.

## Reproduction and locks

From this job directory run `python build/continue_effective_consumer_successor.py`. It verifies the listed input hashes and source tree before generating the isolated candidate. The candidate output lock contains 501 files; SHA-256 `201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182`. The outer `build/output-locks.json` locks this handoff, report, script, input lock, candidate lock, and all candidate files. Re-running against the completed output verifies it and makes no changes.
