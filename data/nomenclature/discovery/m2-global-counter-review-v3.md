# M2 global synthesis counter-review v3

## Accepted lock

- Counter-review task: `/root/m2_curate_audit_b`
- Producer items: `CC75E438764C5A19F892B1F87EABAB909A9B9F0D06597D604A3C83289D103B7B` — 1,498 records
- Producer scopes: `C87C9F8A9EC2E48B5B7BCE3A513A11B88505DA8F2B4CD5CDC80BF1C870CD31E3` — 2,093 records
- Producer report: `05F8C74AF9F289AA95D904CF71EA7F0B91C2E13A81CD9E2258D03CDD9DB25D69`
- v2 counter JSONL: `F191B4EDF3D35DB79CE759532A9E58BE21FAB6BE55866724E199518BBE7D6A56`
- Source-resolution locks: `DDAFE0050C19219B39E971A7870A95DE7D7C6CA03175400349510036AEB4C5AD` and `AFE9D8F6786BAA8A452FC3B6AB7A53B4B57E72B1A3F8F34354FF3C1F532588C9`
- Result: **ACCEPTED**.
- v3 JSONL: 1,498 item records + 2,093 scope records = 3,591; every record is `accept` and `all_checks_passed=true`.
- v3 JSONL SHA-256: `F4AB25DAAA8E5E8D09D5C20D6D40977E33B36B78E8E88E74560FFAFAA740C36F`

This is a closed re-verification of the v2 repair set, not a new recall pass. It does not modify the producer, formal TSVs, receipts or gate state.

## v2 repair closure

- Items: **270/270** rework records closed field-for-field.
- Scopes: **117/117** rework records closed with exact ordered item/form inventories.
- First anchors: **161/161** `move-first-anchor` recommendations closed; no representative anchor now precedes its item first anchor.
- Contamination: **34/34** `remove-contaminated-representative` recommendations closed.
- Omitted critical anchors: **6/6** additions closed.
- Depth: **71/71** v2 depth changes closed.
- Names: **14/14** name-structure changes closed, including 李元封=李/元封, 楚月萱=楚/月萱, 申公虎=申公/虎 and 胡老 as surname plus honorific.

The remaining 1,227 v2-accepted items and 1,976 v2-accepted scopes were checked for locked-field continuity. The sole allowed post-v2 inventory delta is `M2G-ITEM-001501` in `SU-000054`, exactly implementing the required 黄龙 homograph split.

## Source-resolution closure

- Final resolution coverage: **131/131**, comprising 91 qualified and 40 honest downgrades.
- Every resolution has the correct item binding, resolution ID/ref, disposition and recommended depth.
- Every qualified resolution retains a nonempty bounded claim with `claim_type`, URL, locator, access date and non-extrapolation note.
- Every downgrade is C, records `whole-form-search-downgraded`, retains its finite-resolution reference and does not claim a fictitious upstream source.
- Seed obligations remain **135/135** with kind/owner/depth routing intact.

`道果` is correctly split: `M2G-ITEM-000540` is the B-depth attainment/result sense with an Education Ministry dictionary claim; `M2G-ITEM-001497` is the C-depth physical fruit and explicitly does not inherit that source claim.

## Identity and M1 boundaries

- Ancient-founder `黄龙` (`M2G-ITEM-000554`) begins at `SU-000509#heading` and retains only SU-000509 representatives.
- Hengyue `黄龙` (`M2G-ITEM-001501`) begins at `SU-000054-P0032`, retains the later `黄龙真人` occurrence, links to the title item and shares only the homograph group—not identity—with the ancient founder.
- The seven competing-form clusters retain `relation=other`; `clean` does not license substitution or claim that M1 resolved the surface relation.
- The three explicit source problems remain routed to M1. Duplicate/untitled chapter and cross-chapter quotation interfaces remain physically distinct.

## Independent self-check

- Producer and review-chain SHA locks: PASS.
- UTF-8 round-trip and no BOM: PASS.
- 1,498 unique items, each owned by exactly one scope: PASS.
- Scope ID/form parity and item `first_scope_id` parity: PASS.
- Representative-before-first count: 0.
- v2 item recommendation mismatches: 0.
- v2 rework-scope recommendation mismatches: 0.
- 131 source-resolution mismatches: 0.
- Disposition: **ACCEPTED**.
