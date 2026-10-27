# M3 delivery mechanical verification

**Status:** Mechanical checks completed; no receipt, no acceptance, no formal write. One inherited policy-file lock is stale; the stated incomplete scopes remain open.

Checks: 36 passed, 0 failed.

## Bound versions and lock result

- `build/zh-critical.txt`: `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`
- patches: `7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA`
- M2 snapshot: `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`; Chinese projection `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`
- paragraph manifest: `4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD`
- receipt registry: `5DCE6C7B54644F84F6F428B317549E92C8652B0158B233AC29C53A74366C8FC9`
- Formal baseline/source guard: 19 locked paths have identical before/after SHA-256; local report writes changed none.
- CW inputs: 119/120 matched. Only the old `AGENTS.md` hash differs: old `6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F`; current `B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E`. This is the 10-11 authorized governance update, not source-text drift.

## Key mechanical results

- **Identity:** 16/16 helper first-event IDs match the locked P/C/A records. The root A remains the locked canonical main task ID. No identity from this mechanical task is asserted as a literary receipt.
- **0078:** AT candidate normalizes byte-for-byte to BK after 19 job-path replacements. The row-diff, 2,041-use file, and six-row use diff are byte-identical between AT and BK. Against the earlier N input, exactly six rows changed; source spans and paragraph hashes bind to current B571. Old generator bytes remain un-restored.
- **0080:** 280 item records; 487 selected use rows match their locked delta; 553 coverage observations resolve to 487 selected outputs, including 67 nested spans under the locked containment rule. The 487 selected spans and all coverage spans match B571.
- **Owners:** 171 unique pointers: 10 reuse rows and 161 unprojected owner additions. The 10 reuse rows match v; the 161 new rows remain absent from v and formal tables. No alias/TERM/variant/relation operation or new English selection is present.
- **Projection gaps:** old v candidate has 85 selected REND gaps plus five source ID gaps for 0079; old 0080 has the REND-004264 gap. Its single exact row links to a selected 0080 item and is absent from both old v and formal tables. Five ENPR gaps in old 0078 v are resolved in the locked BK current candidate, but remain absent from the old v table.
- **Retirement:** six entity-object routes plus fourteen term-object routes are present; all 25 FORM references resolve. Exact row changes are 5 ENT rows (`status/description`), 14 TERM rows (`status`), and 6 ENPR rows (`status`). The candidate emits no `forms.tsv`; formal forms SHA-256 is `6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D`. Aliases, relations, and variants match formal bytes. All updates remain a candidate, not installed.
- **Receipts:** registry schema/hash match; 2838 rows, unique IDs, zero duplicate downstream references. The historical 0078 chain remains `rework-required`; selected current P/C/A artifacts are not formally receipted here. No new receipt was written.
- **Source repairs:** all three D758-to-B571 paragraph bindings match their current exact span, paragraph hash, and patch ID.

## Open boundaries

- The original 0078 generator hash 3E14DFB5FFE4806DF9B917B8828FE010906FBF031AACCCB72E89098875799AFD remains un-restored. BK verifies the current locked AT payload via its new job-local script; it does not authenticate the historical run under the old source bytes.
- The old v 0080 projection still lacks 161 owner pointers/entities and REND-004264. The exact REND-004264 row is in the accepted P/C/A chain; 161 owner additions remain only in the separate owner payload.
- The old v 0079 projection has 85 selected REND gaps and five source_id gaps; 0079 is not closed by this verification.
- ENPR-001725 through ENPR-001729 were missing from old v projection but are in the locked 0078 BK candidate after the five adopted insertions; final full candidate still requires controlled composition.
- No final combined candidate was built or verified here. Recompute all applicable package subjects, receipt bindings, actual source version bindings, and full M3 QA on the exact final candidate before the root merge.
- No handoff lock was present at the single availability check; candidate remains unexamined.

## Exact check record

Full checks, identities, all 120 upstream lock results, and formal hashes are in `delivery-verification.json`.
