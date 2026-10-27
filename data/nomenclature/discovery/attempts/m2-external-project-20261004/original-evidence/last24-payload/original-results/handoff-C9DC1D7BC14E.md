# Last-24 M2 payload handoff

This job mechanically projects already adjudicated evidence into the current M2 v2 shape. It adds no research conclusion, receipt, or formal acceptance.

## Outputs

- payload/chinese-origins.tsv — 56 rows: all 53 rows from the locked three-social and eighteen-known projections, plus three residual claims.
- payload/sources.tsv — 13 new rows: ten source rows from those projections and three residual source records.
- payload/input-dispositions.fragment.json — 24 one-input groups, IDs M2-SCREEN-LAST24-0001 through M2-SCREEN-LAST24-0024.
- generate_payload.py — deterministic builder and scoped standard-validator entry point.

Claim IDs are the accepted projections ZHOR-007199–ZHOR-007251 and the three reserved residual IDs ZHOR-020252–ZHOR-020254. Residual source IDs are SRC-M2-LAST24-001–SRC-M2-LAST24-003. Projected claim rows differ from their locked source rows only in setting the adjudicated status to supported; receipt fields remain empty. All original claim wording, source locator, date and notes were checked byte-for-field against the two projections.

The 24 inputs are the 21 actual additions NOM-003338–NOM-003358 and the residual positive inputs NOM-000698, NOM-001109 and NOM-003336. They produce 35 required external claims: 32 for the additions (青霖之血 is the adjudicated no-additional-external case) and three residual claims. The output retains the 21 local novel-sense rows as well. No item or form row was written.

## Inherited chains and local limits

There are 23 positive inherited P/C/A groups and one no-additional-external group. Each positive member has a hash-locked scope inside the original C output, a current D758 anchor, an exact member-specific A excerpt, a recomputed v2 projection hash and its source IDs. The actual-addition route binds each of the 21 new objects using its exact Chinese form as reviewed_scope.original_member_token.

The chains are:

- Three social idioms: producer /root/r1_n0_530_541_counter, counter-review /root/r1_n1_seven_counter, adjudicator 01a1012c-710c-72e2-8fe3-efebbfe8ef65.
- Seven idioms: producer 01a1024e-f7dd-7740-9a09-c86011f61ed8, counter-review 01a0b8cd-4168-7bb2-a7fd-afa33b150d85, adjudicator 01a1026b-4562-7352-ada4-fdc7ab67ba9c.
- Eleven cultural inputs: producer 01a0b8cd-4168-7bb2-a7fd-afa33b150d85, counter-review 01a10273-4dfc-7061-bbf3-6666f4e45d76, adjudicator 01a10280-d839-70d2-bf1e-8dddb3b4b5b0. The original four runtime-evidence references are copied to each relevant group’s evidence, including 青霖之血’s no-extra group; that group has no inherited claim chain.
- 月华 and 七剑题名: producer 01a10323-a062-7ff0-8738-6b262906a341, counter-review 01a1033a-17f6-7e72-88e6-12cf5813cd46, adjudicator 01a0b8cd-4168-7bb2-a7fd-afa33b150d85. The checked-scope C/A are also attached as evidence.
- 祭祀: producer 01a102eb-9cfd-7e52-a92b-2c9d62d1ed19, counter-review 01a1042b-7c14-7322-a4d3-b713adc822b7, adjudicator 01a0b8cd-4168-7bb2-a7fd-afa33b150d85. The new narrow C/A supersede the residual map’s older combined wording; the old terminal A is retained as overridden context.

For 七剑斩天山, the group sets identity_change=true and carries the separate other-kind-form P/C/A evidence (01a103bb-e58e-77e0-a98a-54bdf3f9fc12 → 01a103e2-e669-7843-bf26-4a3c0eeb9867 → 01a0b8cd-4168-7bb2-a7fd-afa33b150d85). The title comparison itself does not decide its poetic-compound identity. The 祭祀 member carries existing NAME-000852; no name-analysis row was added.

The three residual claims retain unresolved lineage rather than infer a direct source. 月华 is limited to dictionary ordinary senses as name background, with the toxic material kept in the Tu Si memory account. 七剑下天山 is only a possible title echo for the checked 1997 edition, not direct borrowing, a confirmed intertext, plot similarity or a technique identity. 祭祀 adopts only the dictionary’s basic 祭神祀祖 sense; its occupation, species, succession and offering limits come from the new literary C/A.

Suggested single-line replacement for the stale NOM-003336 candidate notes, for the root assembler to apply after its own review:

> 本书义：“祭祀”在服务绿魔蝎复活的蝎庙语境中，是凡人持职者的职衔／称谓；“绿魔蝎”是其服务对象，不据此认定持职者族属；“代代”仅证明职分连续，不证明血缘世袭；所献为王林肉身，并非老者自献。书外仅采用教育部《重編國語辭典修訂本》“祭祀”条的祭神祀祖基础义，不据辞书认定职官制度、人祭制度或作者直接取源。

That wording follows C DAB1303D0C032DC2B2479F7926726FEB7DD32B67373F6131C4AC5265D234541C and A 370D6C9DBC44BB63B7AC4858B23BE208C94B3BC1CEB75A369D8B2A7A18C26A87, using the MOE 祭祀 page ID=88912. The candidate item row was not changed here.

## Validation and lock handling

python -B generate_payload.py completed successfully. The standard validate_m2_external_screening ran against the exact 24 rows selected from the real census: 24/24 disposed and covered, 23 inherited chains, valid=true, zero errors. This is a 24-input scoped diagnostic; its within-scope completeness says nothing about the 3,765-input PROJECT pool or M2 acceptance. The standard per-chain inherited validator also returned zero errors for all 23 positive groups. Re-running the generator produced identical output hashes.

Output SHA-256:

- chinese-origins.tsv — 645302AAB482456F46FD4541BFA768A2D0CD789FC86F4DA5570A708B97169629
- sources.tsv — 7B3154981BC1EC0A646104A85B30F944A6072E8566F9E115F6CAF8B405D77FB3
- input-dispositions.fragment.json — D26A1FEEA5CA80FDD49D759B85FB745DFB5D4BFC05F7E94EC2FB846ADBC27564
- generate_payload.py — C5D4E70EF4CE76E621636688417AF9C7AE59DBC736BA41F6AEED1777B4F1B7FF

The requested validator bytes are the preserved build/cli-construction/legacy-assets-G-consumer-counter-20261004-a/job-01/evidence/mainline-before.py at SHA FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B. Its read-only dependencies are scripts/pipeline_governance.py (29B559D8D9FB5022A5B62986FAEA0AF25A8AB0039FE5F4D097386F96D09D14AC) and scripts/m2_recall_projection.py (BE4A0F11186A5F2E89D4AC2F9E91B11CBF03BFFE34D279656FC33CC825BE5775).

At execution, the live mainline file was read as SHA 31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294, different from the short-task lock; the generator therefore used only the exact preserved FAE7 bytes and records the observed live hash as a fail-closed condition. The live mainline and all formal tables, receipts, gates, inputs and other jobs were left untouched.

No PROJECT artifact or receipt was created, and no full-pool completion or M2 acceptance is asserted. These payloads remain for the authorized root assembler to review and merge through the standard route.
